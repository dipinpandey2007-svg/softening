"""Stages 4 and 5: lattice constant, C11, C12 and C44 for every material.
The fit itself is in elastic.py.

Run from softening/:
    python src/run_elastic.py                       # all 40 with MACE-MP-0 medium
    python src/run_elastic.py --model medium-omat-0  # all 40 with MACE-OMAT-0 medium (ASL licence)
    python src/run_elastic.py --model uma-s-1p2p1    # all 40 with UMA-S (use the UMA environment)
    python src/run_elastic.py --model GRACE-2L-OMAT-medium-base-fp64  # GRACE (use the GRACE environment)
    python src/run_elastic.py --materials Cu MgCu2 --out results/test.csv
Break-it options (each needs --out):
    --no-relax-ions        keep atoms frozen inside strained cells
    --strains 0.0001       use only +-0.0001 (several sizes may be listed)

Steps for each material:
1. build the cubic cell from its structure type;
2. relax: find the lattice constant with the lowest energy (atom positions are fixed
   by symmetry in the unstrained cell for all these structure types);
3. apply a stretch along x, then a yz shear, at each +- strain, holding the cell fixed
   while the atoms relax;
4. record the stress and pass it to fit_stiffness.
The raw stresses are saved next to the CSV.
"""

import argparse
import csv
import json
import time
import warnings
from pathlib import Path

import numpy as np
from ase.optimize import BFGS
from scipy.optimize import minimize_scalar

from elastic import fit_stiffness
from structures import build

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
GPA = 160.21766  # 1 eV/A^3 in GPa
FMAX = 1e-4  # eV/A, force limit for atoms inside a strained cell
MAX_STEPS = 500

# --model name -> default results file for a full run
MODELS = {"medium": "results/mace_mp0.csv", "medium-omat-0": "results/mace_omat0.csv",
          "uma-s-1p2p1": "results/uma_s.csv",
          "GRACE-2L-OMAT-medium-base-fp64": "results/grace_2l_omat.csv"}

# Starting guesses (angstrom) for materials with no lattice constant in reference_pbe.csv.
# They only set the search window; the model decides the final value.
GUESS_A = {"K": 5.28, "Nb": 3.31, "NiTi": 3.01, "Ni3Ga": 3.59, "ZrCo2": 6.95}


def read_data(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def make_calculator(model):
    """Each model family lives in its own environment, so import only what is needed."""
    if model.startswith("GRACE"):
        from tensorpotential.calculator import grace_fm

        # The model must already be downloaded (grace_models download <name>).
        return grace_fm(model)

    if not model.startswith("uma"):
        from mace.calculators import mace_mp

        return mace_mp(model=model, device="cpu", default_dtype="float64")

    import torch
    from fairchem.core import FAIRChemCalculator, pretrained_mlip
    from fairchem.core.units.mlip_unit.api.inference import inference_settings_batch
    from huggingface_hub import hf_hub_download

    # The file must already be downloaded: this call never fetches anything. Loading by path
    # skips the per-element reference energies. Those only add a constant energy per atom,
    # which changes neither the stress nor the lattice constant with the lowest energy.
    path = hf_hub_download("facebook/UMA", f"{model}.pt", subfolder="checkpoints",
                           local_files_only=True)
    # The plain, unmerged, uncompiled mode in float64, to match the MACE runs. The default
    # modes are reduced-precision, which is risky when fitting tiny strains.
    settings = inference_settings_batch()
    settings.base_precision_dtype = torch.float64
    unit = pretrained_mlip.get_predict_unit(path, inference_settings=settings, device="cpu")
    # "omat" is the head for bulk inorganic crystals (trained on OMat24).
    return FAIRChemCalculator(unit, task_name="omat")


def relax_lattice(material, sb, guess, calc):
    def energy(a):
        atoms = build(material, sb, a)
        atoms.calc = calc
        return atoms.get_potential_energy() / len(atoms)

    low, high = 0.92 * guess, 1.08 * guess
    a0 = float(minimize_scalar(energy, bounds=(low, high), method="bounded",
                               options={"xatol": 1e-6}).x)
    if min(a0 - low, high - a0) < 1e-3:
        raise RuntimeError(f"lattice constant hit the edge of the search window ({a0:.4f} A)")
    return a0


def strained_stress(atoms0, deformation, calc, relax_ions):
    """Deform the cell (atoms move with it), optionally relax them, return the Voigt stress
    (xx, yy, zz, yz, xz, xy) in eV/A^3, the largest remaining force and whether it converged."""
    atoms = atoms0.copy()
    atoms.set_cell(atoms0.cell.array @ deformation, scale_atoms=True)
    atoms.calc = calc
    converged = True
    if relax_ions:
        converged = bool(BFGS(atoms, logfile=None).run(fmax=FMAX, steps=MAX_STEPS))
    max_force = float(np.linalg.norm(atoms.get_forces(), axis=1).max())
    return atoms.get_stress(voigt=True), max_force, converged


def deformation_matrix(kind, e):
    f = np.eye(3)
    if kind == "stretch":
        f[0, 0] += e
    else:  # engineering shear gamma = e, split evenly so the cell does not rotate
        f[1, 2] = f[2, 1] = e / 2
    return f


def stresses_for(material, sb, guess, calc, sizes, relax_ions):
    """Everything up to, but not including, the fit."""
    a0 = relax_lattice(material, sb, guess, calc)
    atoms0 = build(material, sb, a0)
    atoms0.calc = calc
    raw = {"a_A": a0,
           "residual_pressure_GPa": -float(np.mean(atoms0.get_stress(voigt=True)[:3])) * GPA,
           "strains": sorted(s for size in sizes for s in (-size, size)),
           "stretch_x_stress": [], "shear_yz_stress": [], "max_force_eV_A": 0.0,
           "ions_converged": True}
    for e in raw["strains"]:
        for kind, key in (("stretch", "stretch_x_stress"), ("shear", "shear_yz_stress")):
            stress, force, ok = strained_stress(atoms0, deformation_matrix(kind, e), calc, relax_ions)
            raw[key].append(stress.tolist())
            raw["max_force_eV_A"] = max(raw["max_force_eV_A"], force)
            raw["ions_converged"] = raw["ions_converged"] and ok
    return raw


def fit_row(material, sb, raw, sizes, relax_ions):
    strains, stretch, shear = raw["strains"], raw["stretch_x_stress"], raw["shear_yz_stress"]
    c11 = fit_stiffness(strains, [s[0] for s in stretch])
    c12 = fit_stiffness(strains, [(s[1] + s[2]) / 2 for s in stretch])
    c44 = fit_stiffness(strains, [s[3] for s in shear])
    return {
        "material": material, "strukturbericht": sb, "a_A": f"{raw['a_A']:.4f}",
        "C11": f"{c11:.2f}", "C12": f"{c12:.2f}", "C44": f"{c44:.2f}",
        "Cprime": f"{(c11 - c12) / 2:.2f}", "B": f"{(c11 + 2 * c12) / 3:.2f}",
        "residual_pressure_GPa": f"{raw['residual_pressure_GPa']:.4f}",
        # yy and zz must match by symmetry; a gap means something broke the symmetry
        "yy_zz_gap_GPa": f"{max(abs(s[1] - s[2]) for s in stretch) * GPA:.4f}",
        "max_force_eV_A": f"{raw['max_force_eV_A']:.5f}", "ions_converged": raw["ions_converged"],
        "ions_relaxed": relax_ions, "strain_sizes": " ".join(str(s) for s in sizes),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="medium", choices=list(MODELS),
                   help="medium = MACE-MP-0 (2023); medium-omat-0 = MACE-OMAT-0; uma-s-1p2p1 = UMA-S")
    p.add_argument("--materials", nargs="*")
    p.add_argument("--strains", nargs="+", type=float, default=[0.005, 0.01])
    p.add_argument("--no-relax-ions", action="store_true")
    p.add_argument("--out")
    args = p.parse_args()

    is_default = (not args.materials and args.strains == [0.005, 0.01]
                  and not args.no_relax_ions)
    if not args.out and not is_default:
        raise SystemExit("This is not the default full run: name it with --out results/<name>.csv")
    out = ROOT / (args.out or MODELS[args.model])

    materials = read_data("materials.csv")
    if args.materials:
        unknown = set(args.materials) - {m["material"] for m in materials}
        if unknown:
            raise SystemExit(f"not in materials.csv: {sorted(unknown)}")
        materials = [m for m in materials if m["material"] in args.materials]
    ref_a = {r["material"]: r["a_A"] for r in read_data("reference_pbe.csv")}

    # Fail now, not after the first material has been computed.
    fit_stiffness([-0.01, -0.005, 0.005, 0.01], [-0.01, -0.005, 0.005, 0.01])

    calc = make_calculator(args.model)
    out.parent.mkdir(parents=True, exist_ok=True)

    rows, raws, failures = [], {}, []
    for i, m in enumerate(materials, 1):
        name, sb = m["material"], m["strukturbericht"]
        guess = GUESS_A.get(name) or float(ref_a[name])
        start = time.time()
        try:
            raws[name] = stresses_for(name, sb, guess, calc, args.strains, not args.no_relax_ions)
        except Exception as err:  # keep going; report at the end
            failures.append(f"{name}: {err}")
            print(f"[{i:2d}/{len(materials)}] {name:6s} FAILED: {err}")
            continue
        row = fit_row(name, sb, raws[name], args.strains, not args.no_relax_ions)
        rows.append(row)
        print(f"[{i:2d}/{len(materials)}] {name:6s} a={row['a_A']}  C11={row['C11']:>7s} "
              f"C12={row['C12']:>7s} C44={row['C44']:>7s}  ({time.time() - start:.0f} s)")
        # Save after every material so a crash loses nothing.
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(row))
            w.writeheader()
            w.writerows(rows)
        out.with_name(out.stem + "_stresses.json").write_text(json.dumps(raws))

    print(f"\nWrote {out} ({len(rows)} materials)")
    if failures:
        print("Failures:\n  " + "\n  ".join(failures))


if __name__ == "__main__":
    main()

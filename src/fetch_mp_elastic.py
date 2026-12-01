"""Fetch PBE elastic constants from the Materials Project for the 40 cubic materials.

Stage 3 (reference data). Written by Claude.

Reads MP_API_KEY from softening/.env (gitignored), queries the MP REST API with
the standard library only (no extra packages), and writes
data/reference_pbe_mp.csv plus data/raw/mp_elasticity.json (raw responses, gitignored).

Run from the softening/ folder:
    python src/fetch_mp_elastic.py

What it does for each material in data/materials.csv:
1. asks /materials/elasticity/ for every entry in that chemical system (e.g. "Al-Ni");
2. keeps entries whose reduced composition and space-group number match ours,
   whose fit "state" is "successful" and that are not deprecated;
3. if several match, keeps the one with the lowest energy above hull (from /materials/summary/)
   and lists the others in the notes;
4. averages the cubic-equivalent tensor entries (C11 = mean of C11, C22, C33, etc.) and
   records how far the tensor is from perfect cubic symmetry as a check.

MP elastic tensors: PBE (GGA), VASP PAW, 700 eV cutoff, 7000 k-points per reciprocal atom
for metals, strains of +-0.5% and +-1%, stress-based fit, ions relaxed in each strained cell
(docs.materialsproject.org/methodology/materials-methodology/elasticity, read 1 Dec 2026).
"""

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.materialsproject.org"

# Atoms in the conventional cubic cell, by structure type. Used to turn MP's
# volume per atom into a conventional lattice constant a = (V_atom * Z)^(1/3).
ATOMS_PER_CONVENTIONAL_CELL = {"A1": 4, "A2": 2, "B2": 2, "L1_2": 4, "C15": 24, "D0_3": 16, "B32": 16}

ELASTIC_FIELDS = "material_id,formula_pretty,composition_reduced,symmetry,structure,volume,nsites,elastic_tensor,bulk_modulus,shear_modulus,state,fitting_method,deprecated,warnings,origins,last_updated"
SUMMARY_FIELDS = "material_id,energy_above_hull,is_stable,ordering,total_magnetization_normalized_formula_units,theoretical"


def read_api_key():
    env = ROOT / ".env"
    if not env.exists():
        raise SystemExit("No softening/.env file. Add a line: MP_API_KEY=your_key")
    for line in env.read_text().splitlines():
        if line.strip().startswith("MP_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("softening/.env has no MP_API_KEY line")


def get(path, params, key):
    # id_format=legacy returns familiar IDs like "mp-30" instead of the new "mp-aaaa..." form.
    url = f"{API}{path}?{urllib.parse.urlencode({**params, 'id_format': 'legacy'})}"
    # Cloudflare in front of the API blocks Python's default "Python-urllib" User-Agent (error 1010),
    # so send a plain one of our own.
    req = urllib.request.Request(url, headers={"X-API-KEY": key, "accept": "application/json",
                                               "User-Agent": "softening-fetch/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def parse_formula(formula):
    """'Ni3Al' -> {'Ni': 0.75, 'Al': 0.25} (fractions, so scale does not matter)."""
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", formula)
    counts = {el: float(n) if n else 1.0 for el, n in parts}
    total = sum(counts.values())
    return {el: c / total for el, c in counts.items()}


def same_composition(a, b):
    a, b = normalise(a), normalise(b)
    return a.keys() == b.keys() and all(abs(a[k] - b[k]) < 1e-6 for k in a)


def normalise(comp):
    total = sum(comp.values())
    return {k: v / total for k, v in comp.items()}


def cubic_constants(c):
    """Average symmetry-equivalent entries of a 6x6 Voigt matrix (GPa)."""
    c11 = (c[0][0] + c[1][1] + c[2][2]) / 3
    c12 = (c[0][1] + c[0][2] + c[1][2]) / 3
    c44 = (c[3][3] + c[4][4] + c[5][5]) / 3
    # largest departure from the ideal cubic pattern (should be ~0 for a symmetrised tensor)
    ideal = [[c11, c12, c12, 0, 0, 0], [c12, c11, c12, 0, 0, 0], [c12, c12, c11, 0, 0, 0],
             [0, 0, 0, c44, 0, 0], [0, 0, 0, 0, c44, 0], [0, 0, 0, 0, 0, c44]]
    dev = max(abs(c[i][j] - ideal[i][j]) for i in range(6) for j in range(6))
    return c11, c12, c44, dev


def main():
    key = read_api_key()
    materials = list(csv.DictReader(open(ROOT / "data" / "materials.csv", encoding="utf-8")))
    raw_dir = ROOT / "data" / "raw"
    raw_dir.mkdir(exist_ok=True)
    raw, rows = {}, []

    for m in materials:
        name = m["material"]
        target = parse_formula(name)
        sg = int(re.search(r"\((\d+)\)", m["space_group"]).group(1))
        chemsys = "-".join(sorted(target))
        docs = get("/materials/elasticity/", {"chemsys": chemsys, "_fields": ELASTIC_FIELDS, "_limit": 1000}, key)["data"]
        raw[name] = docs
        matches = [d for d in docs if same_composition(d["composition_reduced"], target)
                   and d["symmetry"]["number"] == sg]
        good = [d for d in matches if d.get("state") == "successful" and not d.get("deprecated")]

        row = {"material": name, "mp_id": "", "a_pbe_A": "", "C11_pbe": "", "C12_pbe": "", "C44_pbe": "",
               "Cprime_pbe": "", "B_pbe": "", "cubic_dev_GPa": "", "e_above_hull_eV": "", "is_stable": "",
               "ordering": "", "magmom_per_fu": "", "mp_warnings": "", "notes": ""}
        if not good:
            row["notes"] = f"no successful MP elastic tensor for this structure ({len(matches)} matching, {len(docs)} in system)"
            rows.append(row)
            print(f"{name:6s} -- none")
            continue

        ids = ",".join(d["material_id"] for d in good)
        summ = {s["material_id"]: s for s in get("/materials/summary/", {"material_ids": ids, "_fields": SUMMARY_FIELDS}, key)["data"]}
        good.sort(key=lambda d: summ.get(d["material_id"], {}).get("energy_above_hull", 99))
        d = good[0]
        s = summ.get(d["material_id"], {})
        c11, c12, c44, dev = cubic_constants(d["elastic_tensor"]["ieee_format"])
        z = ATOMS_PER_CONVENTIONAL_CELL[m["strukturbericht"]]
        a = (d["volume"] / d["nsites"] * z) ** (1 / 3)
        row.update({
            "mp_id": d["material_id"], "a_pbe_A": f"{a:.4f}",
            "C11_pbe": f"{c11:.1f}", "C12_pbe": f"{c12:.1f}", "C44_pbe": f"{c44:.1f}",
            "Cprime_pbe": f"{(c11 - c12) / 2:.1f}", "B_pbe": f"{(c11 + 2 * c12) / 3:.1f}",
            "cubic_dev_GPa": f"{dev:.2f}", "e_above_hull_eV": s.get("energy_above_hull", ""),
            "is_stable": s.get("is_stable", ""), "ordering": s.get("ordering", ""),
            "magmom_per_fu": s.get("total_magnetization_normalized_formula_units", ""),
            "mp_warnings": "; ".join(d.get("warnings") or []),
            "notes": ("other matches: " + ", ".join(x["material_id"] for x in good[1:])) if len(good) > 1 else "",
        })
        rows.append(row)
        print(f"{name:6s} {d['material_id']:>10s}  a={a:.3f}  C11={c11:6.1f} C12={c12:6.1f} C44={c44:6.1f}")
        time.sleep(0.2)  # be polite to the API

    out = ROOT / "data" / "reference_pbe_mp.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (raw_dir / "mp_elasticity.json").write_text(json.dumps(raw, indent=1))
    print(f"\nWrote {out} ({sum(1 for r in rows if r['mp_id'])} of {len(rows)} with data)")


if __name__ == "__main__":
    main()

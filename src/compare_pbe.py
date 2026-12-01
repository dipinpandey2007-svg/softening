"""First parity check of a model's elastic constants against the PBE reference.

Run from softening/:  python src/compare_pbe.py [results/mace_mp0.csv]

Flags follow data/REFERENCES.md. Statistics are given for all materials with a PBE
value, and again without the flagged ones. Materials with no PBE value are left out.
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CONSTANTS = ["C11", "C12", "C44"]

FLAGS = {
    "Cr": ["uncertain-ref", "magnetic"],
    "Fe": ["uncertain-ref", "magnetic"],
    "Cu3Au": ["uncertain-ref"],
    "Ni": ["magnetic"],
    "FeAl": ["magnetic"],
    "Fe3Al": ["magnetic"],
    "Li": ["phase"],
    "Na": ["phase"],
    "Pt3Al": ["phase"],
    "Pb": ["soft"],
    "K": ["soft"],
    "NiTi": ["unstable"],
}


def read(path):
    with open(path, encoding="utf-8") as f:
        return {r["material"]: r for r in csv.DictReader(f)}


def stats(model, ref):
    model, ref = np.array(model), np.array(ref)
    diff = model - ref
    return {
        "n": len(ref),
        # line through the origin: below 1 means the model is too soft overall
        "slope": float(model @ ref / (ref @ ref)),
        "mean_signed_GPa": float(diff.mean()),
        "mean_abs_GPa": float(np.abs(diff).mean()),
        "median_signed_pct": float(np.median(100 * diff / ref)),
        "n_below": int((diff < 0).sum()),
    }


# results file name starts with the key -> model name shown on the figure
NAMES = {"mace_mp0": "MACE-MP-0", "mace_omat0": "MACE-OMAT-0", "uma_s": "UMA-S",
         "grace_2l_omat": "GRACE-2L-OMAT"}


def main():
    path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "results/mace_mp0.csv")
    model = read(path)
    ref = read(ROOT / "data" / "reference_pbe.csv")
    used = [m for m in model if ref[m]["C11"] not in ("", "-")]
    left_out = [m for m in model if m not in used]
    print(f"Compared: {len(used)} materials. No PBE value: {', '.join(left_out)}")

    long_rows = []
    for m in used:
        for c in CONSTANTS:
            r, x = float(ref[m][c]), float(model[m][c])
            long_rows.append({
                "material": m, "constant": c, "model_GPa": x, "pbe_GPa": r,
                "diff_GPa": round(x - r, 2), "diff_pct": round(100 * (x - r) / r, 1),
                "ref_source": ref[m]["source"], "flags": " ".join(FLAGS.get(m, [])),
            })
    out = path.with_name(path.stem + "_vs_pbe.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(long_rows[0]))
        w.writeheader()
        w.writerows(long_rows)

    table = []
    for label, keep in [("all", lambda r: True), ("unflagged", lambda r: not r["flags"])]:
        for c in CONSTANTS + ["pooled"]:
            sel = [r for r in long_rows if keep(r) and c in (r["constant"], "pooled")]
            table.append({"set": label, "constant": c,
                          **stats([r["model_GPa"] for r in sel], [r["pbe_GPa"] for r in sel])})
    print(f"\n{'set':10s}{'const':8s}{'n':>4s}{'slope':>8s}{'mean diff':>11s}"
          f"{'mean |diff|':>13s}{'median %':>10s}{'below':>7s}")
    for t in table:
        print(f"{t['set']:10s}{t['constant']:8s}{t['n']:4d}{t['slope']:8.3f}{t['mean_signed_GPa']:11.1f}"
              f"{t['mean_abs_GPa']:13.1f}{t['median_signed_pct']:10.1f}{t['n_below']:7d}")
    with open(path.with_name(path.stem + "_vs_pbe_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows({k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()}
                    for t in table)

    a_pct = {m: 100 * (float(model[m]["a_A"]) / float(ref[m]["a_A"]) - 1) for m in used}
    vals = np.array(list(a_pct.values()))
    worst = max(a_pct, key=lambda m: abs(a_pct[m]))
    print(f"\nLattice constant vs PBE: mean {vals.mean():+.2f}%, mean size {np.abs(vals).mean():.2f}%, "
          f"largest {worst} {a_pct[worst]:+.2f}%")

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    for ax, c in zip(axes, CONSTANTS):
        sel = [r for r in long_rows if r["constant"] == c]
        for flagged, marker, colour, name in [(False, "o", "#2563a8", "unflagged"),
                                              (True, "x", "#c2571a", "flagged")]:
            pts = [r for r in sel if bool(r["flags"]) == flagged]
            ax.scatter([r["pbe_GPa"] for r in pts], [r["model_GPa"] for r in pts],
                       marker=marker, color=colour, s=26, label=name)
        values = [r[k] for r in sel for k in ("pbe_GPa", "model_GPa")]
        lo, hi = min(values + [0]) - 10, max(values) * 1.06
        ax.plot([lo, hi], [lo, hi], color="grey", lw=1, label="model = PBE")
        slope = stats([r["model_GPa"] for r in sel], [r["pbe_GPa"] for r in sel])["slope"]
        ax.plot([0, hi], [0, slope * hi], color="black", lw=1, ls="--", label="fit through origin")
        ax.set_title(f"{c}: slope {slope:.2f} (all points)")
        ax.set_xlabel("PBE (GPa)")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_aspect("equal")
        # name the three points furthest from the grey line
        for r in sorted(sel, key=lambda r: -abs(r["diff_GPa"]))[:3]:
            ax.annotate(r["material"], (r["pbe_GPa"], r["model_GPa"]), fontsize=8,
                        textcoords="offset points", xytext=(4, -8))
    name = next((n for key, n in NAMES.items() if path.stem.startswith(key)), path.stem)
    axes[0].set_ylabel(f"{name} (GPa)")
    axes[0].legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    figure = ROOT / "results" / "figures" / f"parity_{path.stem}_vs_pbe.png"
    fig.savefig(figure, dpi=160)
    print(f"\nWrote {out.name} and {figure.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

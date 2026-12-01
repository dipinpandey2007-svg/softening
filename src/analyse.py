"""Stage 6 analysis of the three models' elastic constants. Written by Claude.

Run from softening/:  python src/analyse.py
Writes results/analysis_summary.txt and results/figures/three_models_vs_pbe.png.

Sections:
1. headline slopes with bootstrap uncertainty (resampling materials);
2. median signed error by structure family;
3. sensitivity to the reference (flags, cross-checked rows only, alternative MP values);
4. stability calls (C44 > 0 and C' > 0) against PBE;
5. comparison with low-temperature experiment (7 fcc metals only).
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"mace_mp0": "MACE-MP-0", "mace_omat0": "MACE-OMAT-0", "uma_s": "UMA-S"}
CONSTANTS = ["C11", "C12", "C44"]
FAMILY = {"A1": "fcc", "A2": "bcc", "B2": "B2", "L1_2": "L1_2",
          "C15": "complex", "D0_3": "complex", "B32": "complex"}
FLAGGED = {"Cr", "Fe", "Cu3Au", "Ni", "FeAl", "Fe3Al", "Li", "Na", "Pt3Al", "Pb", "K", "NiTi"}
# fcc elements with an independent published PBE value (REFERENCES.md "caveat")
CROSS_CHECKED = {"Al", "Cu", "Ag", "Au", "Ni", "Pd", "Pt", "Rh", "Ir"}
RNG = np.random.default_rng(0)
out_lines = []


def say(text=""):
    print(text)
    out_lines.append(text)


def read(path):
    with open(path, encoding="utf-8") as f:
        return {r["material"]: r for r in csv.DictReader(f)}


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def slope(model, ref):
    model, ref = np.asarray(model), np.asarray(ref)
    return float(model @ ref / (ref @ ref))


def triples(row, keys=("C11", "C12", "C44")):
    return [number(row[k]) for k in keys]


materials = read(ROOT / "data" / "materials.csv")
pbe = read(ROOT / "data" / "reference_pbe.csv")
exp = read(ROOT / "data" / "reference_exp.csv")
res = {m: read(ROOT / "results" / f"{m}.csv") for m in MODELS}
with_pbe = [m for m in materials if number(pbe[m]["C11"]) is not None]


def derived(c, kind):
    c11, c12, c44 = c
    return {"C11": c11, "C12": c12, "C44": c44, "Cprime": (c11 - c12) / 2,
            "B": (c11 + 2 * c12) / 3}[kind]


def pairs(model, mats, kind, ref=None):
    ref = ref or {m: triples(pbe[m]) for m in mats}
    x = [derived(triples(res[model][m]), kind) for m in mats]
    y = [derived(ref[m], kind) for m in mats]
    return np.array(x), np.array(y)


# 1. Headline slopes with bootstrap
say("1. Slope against PBE (1 = no bias), 35 materials; 95% range from resampling materials 2000 times")
kinds = ["C11", "C12", "C44", "Cprime", "B"]
say(f"{'':13s}" + "".join(f"{k:>20s}" for k in kinds))
for model, name in MODELS.items():
    cells = []
    for k in kinds:
        x, y = pairs(model, with_pbe, k)
        boots = []
        for _ in range(2000):
            i = RNG.integers(0, len(x), len(x))
            boots.append(slope(x[i], y[i]))
        lo, hi = np.percentile(boots, [2.5, 97.5])
        cells.append(f"{slope(x, y):.2f} ({lo:.2f}-{hi:.2f})")
    say(f"{name:13s}" + "".join(f"{c:>20s}" for c in cells))

# 2. By family
say("\n2. Median signed error (%) by structure family (negative = too soft)")
families = ["fcc", "bcc", "B2", "L1_2", "complex"]
for k in ["C11", "C12", "C44", "Cprime"]:
    say(f"  {k}")
    for model, name in MODELS.items():
        cells = []
        for fam in families:
            mats = [m for m in with_pbe if FAMILY[materials[m]["strukturbericht"]] == fam]
            x, y = pairs(model, mats, k)
            cells.append(f"{fam} {np.median(100 * (x - y) / np.abs(y)):+6.0f} (n={len(mats)})")
        say(f"    {name:12s} " + "  ".join(cells))

# 3. Reference sensitivity
say("\n3. Pooled slope (C11, C12, C44 together) under different reference choices")
alt = {}
for m in with_pbe:
    alt[m] = triples(pbe[m])
    two = pbe[m]["MP2015_C11_C12_C44"]
    if "UNCERTAIN" in pbe[m]["notes"] and two:
        alt[m] = [float(v) for v in two.split("/")]
choices = [
    ("all 35, chosen reference", with_pbe, None),
    ("unflagged 25", [m for m in with_pbe if m not in FLAGGED], None),
    ("cross-checked fcc only (9)", [m for m in with_pbe if m in CROSS_CHECKED], None),
    ("all 35, MP2015 values for Cr, Fe, Cu3Au", with_pbe, alt),
    ("without Fe, Cr, Fe3Al", [m for m in with_pbe if m not in {"Fe", "Cr", "Fe3Al"}], None),
]
for label, mats, ref in choices:
    cells = []
    for model, name in MODELS.items():
        xs, ys = [], []
        for k in CONSTANTS:
            x, y = pairs(model, mats, k, ref)
            xs += list(x)
            ys += list(y)
        xs, ys = np.array(xs), np.array(ys)
        cells.append(f"{name} {slope(xs, ys):.2f} | med|err| {np.median(np.abs(xs - ys)):.1f}")
    say(f"  {label:42s} " + "   ".join(cells))

# 4. Stability calls
say("\n4. Stability: a cubic crystal is stable if C44 > 0 and C' > 0. Disagreements with PBE:")
for model, name in MODELS.items():
    wrong = []
    for m in materials:
        c = triples(res[model][m])
        model_stable = c[2] > 0 and c[0] > c[1]
        r = triples(pbe[m])
        if r[0] is None:
            if not model_stable:
                wrong.append(f"{m} (no PBE; model C44 {c[2]:.1f}, C' {(c[0] - c[1]) / 2:.1f})")
            continue
        if model_stable != (r[2] > 0 and r[0] > r[1]):
            wrong.append(f"{m} (C44 {c[2]:.1f} vs {r[2]:.1f}, C' {(c[0] - c[1]) / 2:.1f} vs {(r[0] - r[1]) / 2:.1f})")
    say(f"  {name:12s} " + ("; ".join(wrong) if wrong else "none"))
say("  NiTi (B2 should be unstable at 0 K; no PBE value here): C' = "
    + ", ".join(f"{MODELS[m]} {(number(res[m]['NiTi']['C11']) - number(res[m]['NiTi']['C12'])) / 2:.1f}"
                for m in MODELS) + " GPa")

# 5. Experiment
lowT = [m for m in exp if exp[m]["tier"] == "lowT"]
say(f"\n5. Against low-temperature experiment ({', '.join(lowT)}): median signed error (%)")
expv = {m: triples(exp[m], ("C11_exp", "C12_exp", "C44_exp")) for m in lowT}
rows = [("PBE reference", lambda m: triples(pbe[m]))] + \
       [(name, lambda m, mod=model: triples(res[mod][m])) for model, name in MODELS.items()]
for label, get in rows:
    cells = []
    for i, k in enumerate(CONSTANTS):
        d = [100 * (get(m)[i] - expv[m][i]) / expv[m][i] for m in lowT]
        cells.append(f"{k} {np.median(d):+5.0f}")
    say(f"  {label:14s} " + "  ".join(cells))
say("  Au C44: experiment 45.4; PBE " + f"{number(pbe['Au']['C44']):.1f}; "
    + "; ".join(f"{MODELS[m]} {number(res[m]['Au']['C44']):.1f}" for m in MODELS))

(ROOT / "results" / "analysis_summary.txt").write_text("\n".join(out_lines) + "\n", encoding="utf-8")

# Figure: C44 and C' for the three models side by side
fig, axes = plt.subplots(2, 3, figsize=(12, 8))
for row, kind in enumerate(["C44", "Cprime"]):
    for col, (model, name) in enumerate(MODELS.items()):
        ax = axes[row, col]
        x, y = pairs(model, with_pbe, kind)
        flag = np.array([m in FLAGGED for m in with_pbe])
        ax.scatter(y[~flag], x[~flag], s=22, color="#2563a8", label="unflagged")
        ax.scatter(y[flag], x[flag], s=26, marker="x", color="#c2571a", label="flagged")
        lo = min(0, x.min(), y.min()) - 10
        hi = max(x.max(), y.max()) * 1.08
        ax.plot([lo, hi], [lo, hi], color="grey", lw=1)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_aspect("equal")
        label = "C44" if kind == "C44" else "C' = (C11 - C12)/2"
        ax.set_title(f"{name}: {label}, slope {slope(x, y):.2f}", fontsize=10)
        if row == 1:
            ax.set_xlabel("PBE (GPa)")
        if col == 0:
            ax.set_ylabel("model (GPa)")
axes[0, 0].legend(fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig(ROOT / "results" / "figures" / "three_models_vs_pbe.png", dpi=150)
print("\nWrote results/analysis_summary.txt and results/figures/three_models_vs_pbe.png")

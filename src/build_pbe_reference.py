"""Merge PBE elastic constants into one reference table (stage 3, hybrid choice).

Written by Claude. Run from softening/:
    python src/build_pbe_reference.py

Inputs
- data/reference_pbe_mp.csv            today's Materials Project (from fetch_mp_elastic.py)
- data/raw/dejong2015/ec.json          2015 MP elastic dataset (de Jong et al., Dryad
                                       doi:10.5061/dryad.h505v); optional, downloaded by hand
- data/pbe_literature.csv              published PBE values read from papers

Output
- data/reference_pbe.csv               one row per material: chosen C11, C12, C44, a, source,
                                       and why; the other candidates are kept for comparison

Rule (decided 1 Dec 2026): take a source only if it passes the checks below, in the order
MP (today) -> MP 2015 -> published paper. Checks:
  1. a value exists and the tensor is cubic to within 2 GPa;
  2. it is mechanically stable (C44 > 0, C11 > |C12|), except NiTi, whose B2 phase is
     expected to be unstable;
  3. if an independent published PBE value exists (cross-check), each constant is within
     15% or 5 GPa of it, whichever is larger.
"""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATOMS_PER_CONVENTIONAL_CELL = {"A1": 4, "A2": 2, "B2": 2, "L1_2": 4, "C15": 24, "D0_3": 16, "B32": 16}
EXPECTED_UNSTABLE = {"NiTi"}
LIT_PRIORITY = ["Shang2010", "LLV2021", "Wang2020"]  # first complete set is the fallback value


def parse_formula(formula):
    parts = re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", formula)
    counts = {}
    for el, n in parts:
        counts[el] = counts.get(el, 0) + (float(n) if n else 1.0)
    total = sum(counts.values())
    return {el: c / total for el, c in counts.items()}


def same(a, b):
    return a.keys() == b.keys() and all(abs(a[k] - b[k]) < 1e-6 for k in a)


def cubic(c):
    c11 = (c[0][0] + c[1][1] + c[2][2]) / 3
    c12 = (c[0][1] + c[0][2] + c[1][2]) / 3
    c44 = (c[3][3] + c[4][4] + c[5][5]) / 3
    ideal = [[c11, c12, c12, 0, 0, 0], [c12, c11, c12, 0, 0, 0], [c12, c12, c11, 0, 0, 0],
             [0, 0, 0, c44, 0, 0], [0, 0, 0, 0, c44, 0], [0, 0, 0, 0, 0, c44]]
    dev = max(abs(c[i][j] - ideal[i][j]) for i in range(6) for j in range(6))
    return c11, c12, c44, dev


def load_dejong(materials):
    """Return {material: candidate} from the 2015 dataset, if the file is present."""
    path = ROOT / "data" / "raw" / "dejong2015" / "ec.json"
    if not path.exists():
        return {}, False
    text = path.read_text(encoding="utf-8")
    try:
        docs = json.loads(text)
        if isinstance(docs, dict):
            docs = docs.get("data", list(docs.values()))
    except json.JSONDecodeError:  # one JSON document per line
        docs = [json.loads(line) for line in text.splitlines() if line.strip()]
    out = {}
    for m in materials:
        target = parse_formula(m["material"])
        sg = int(re.search(r"\((\d+)\)", m["space_group"]).group(1))
        hits = [d for d in docs if int(d.get("space_group", -1)) == sg and same(parse_formula(d["formula"]), target)]
        if not hits:
            continue
        d = hits[0]
        c11, c12, c44, dev = cubic(d["elastic_tensor"])
        z = ATOMS_PER_CONVENTIONAL_CELL[m["strukturbericht"]]
        a = (d["volume"] / d["nsites"] * z) ** (1 / 3)
        note = f"{len(hits)} matches" if len(hits) > 1 else ""
        out[m["material"]] = dict(source="MP2015", id=d["material_id"], a=a, C11=c11, C12=c12, C44=c44, dev=dev, note=note)
    return out, True


def num(x):
    return float(x) if x.strip() else None


def complete(c):
    return c is not None and all(c[k] is not None for k in ("C11", "C12", "C44"))


def check(name, cand, cross):
    if cand is None:
        return "no value"
    if cand["dev"] > 2:
        return f"not cubic (deviation {cand['dev']:.0f} GPa)"
    if name not in EXPECTED_UNSTABLE and not (cand["C44"] > 0 and cand["C11"] > abs(cand["C12"])):
        return "mechanically unstable"
    if cross:
        for k in ("C11", "C12", "C44"):
            ref = cross[k]
            if ref is None:  # paper gives only some constants
                continue
            if abs(cand[k] - ref) > max(0.15 * abs(ref), 5):
                return f"{k} {cand[k]:.0f} vs {ref:.0f} in {cross['source']}"
    return ""


def main():
    materials = list(csv.DictReader(open(ROOT / "data" / "materials.csv", encoding="utf-8")))
    mp = {r["material"]: r for r in csv.DictReader(open(ROOT / "data" / "reference_pbe_mp.csv", encoding="utf-8"))}
    lit = {}
    for r in csv.DictReader(open(ROOT / "data" / "pbe_literature.csv", encoding="utf-8")):
        lit.setdefault(r["material"], {})[r["source"]] = dict(
            source=r["source"], id="", a=num(r["a_A"]), C11=num(r["C11"]), C12=num(r["C12"]),
            C44=num(r["C44"]), dev=0.0, note=r["notes"])
    dj, have_dj = load_dejong(materials)

    rows = []
    for m in materials:
        name = m["material"]
        r = mp[name]
        mp_cand = None
        if r["mp_id"]:
            mp_cand = dict(source="MP", id=r["mp_id"], a=float(r["a_pbe_A"]), C11=float(r["C11_pbe"]),
                           C12=float(r["C12_pbe"]), C44=float(r["C44_pbe"]), dev=float(r["cubic_dev_GPa"]), note="")
        papers = [lit[name][s] for s in LIT_PRIORITY + sorted(lit.get(name, {})) if s in lit.get(name, {})]
        papers = list({p["source"]: p for p in papers}.values())  # unique, priority order
        cross = papers[0] if papers else None  # published PBE value used to cross-check database entries
        full = [p for p in papers if complete(p)]
        lit_cand = full[0] if full else None  # only a complete set can be used as the value

        chosen, reasons = None, []
        for cand in (mp_cand, dj.get(name)):
            if cand is None:
                continue
            why = check(name, cand, cross)
            if why:
                reasons.append(f"{cand['source']} rejected: {why}")
            elif chosen is None:
                chosen = cand
        if chosen is None and lit_cand is not None:
            other = next((p for p in papers if p is not lit_cand), None)
            why = check(name, lit_cand, other)
            chosen = lit_cand
            if why:
                reasons.append(f"{lit_cand['source']} differs from {other['source']}: {why.split(' in ')[0]}")

        def fmt(c, k):
            return f"{c[k]:.1f}" if c and c[k] is not None else "-"
        dj_c = dj.get(name)
        # Where both databases give a cubic tensor, flag disagreement between them
        # (same method, different years and settings), since many rows have no paper to check against.
        if mp_cand and dj_c and not cross and mp_cand["dev"] <= 2 and dj_c["dev"] <= 2:
            worst = max((abs(mp_cand[k] - dj_c[k]) - max(0.15 * abs(dj_c[k]), 5), k) for k in ("C11", "C12", "C44"))
            if worst[0] > 0:
                k = worst[1]
                reasons.append(f"UNCERTAIN: MP and MP2015 disagree on {k} ({mp_cand[k]:.0f} vs {dj_c[k]:.0f})")
        rows.append({
            "material": name,
            "source": chosen["source"] if chosen else "none",
            "id": chosen["id"] if chosen else "",
            "a_A": f"{chosen['a']:.3f}" if chosen else "",
            "C11": fmt(chosen, "C11"), "C12": fmt(chosen, "C12"), "C44": fmt(chosen, "C44"),
            "Cprime": f"{(chosen['C11'] - chosen['C12']) / 2:.1f}" if chosen else "",
            "B": f"{(chosen['C11'] + 2 * chosen['C12']) / 3:.1f}" if chosen else "",
            "MP_C11_C12_C44": "/".join(fmt(mp_cand, k) for k in ("C11", "C12", "C44")) if mp_cand else "",
            "MP2015_C11_C12_C44": "/".join(fmt(dj_c, k) for k in ("C11", "C12", "C44")) if dj_c else ("" if have_dj else "file not present"),
            "paper_C11_C12_C44": "; ".join(p["source"] + " " + "/".join(fmt(p, k) for k in ("C11", "C12", "C44")) for p in papers),
            "notes": "; ".join(reasons),
        })

    out = ROOT / "data" / "reference_pbe.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for row in rows:
        counts[row["source"]] = counts.get(row["source"], 0) + 1
    for row in rows:
        print(f"{row['material']:6s} {row['source']:9s} {row['C11']:>6s} {row['C12']:>6s} {row['C44']:>6s}  {row['notes']}")
    print(f"\nWrote {out}; sources: {counts}; 2015 file {'used' if have_dj else 'NOT present'}")


if __name__ == "__main__":
    main()

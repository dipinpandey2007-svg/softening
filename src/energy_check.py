"""Cross-check of C' for cubic AuZn from energies instead of stress. Written by Claude.

Run from softening/, once in each environment:
    python src/energy_check.py medium medium-omat-0     # MACE environment
    python src/energy_check.py uma-s-1p2p1              # UMA environment
Writes results/energy_check_AuZn_<model>.txt.

Deformation: stretch x by e, compress y by e, and set z so the volume does not change.
The energy per volume then rises as 2 C' e^2 (plus higher even powers of e). A negative
C' means the deformed cell has LOWER energy than the cubic one. B2 atoms are fixed by
symmetry here, so no atom relaxation is needed.
"""

import sys
import warnings

import numpy as np

from run_elastic import GPA, ROOT, make_calculator, relax_lattice
from structures import build

warnings.filterwarnings("ignore")

MATERIAL, SB, GUESS_A = "AuZn", "B2", 3.195
SIZES = [0.005, 0.01]

for model in sys.argv[1:]:
    calc = make_calculator(model)
    a0 = relax_lattice(MATERIAL, SB, GUESS_A, calc)
    atoms0 = build(MATERIAL, SB, a0)
    atoms0.calc = calc
    e0, volume = atoms0.get_potential_energy(), atoms0.get_volume()

    lines = [f"{MATERIAL}, model {model}, a = {a0:.4f} A, volume-conserving strain",
             "strain   C' from the +strain and -strain mean (GPa)"]
    for e in SIZES:
        rises = []
        for s in (-e, e):
            atoms = atoms0.copy()
            atoms.set_cell(atoms0.cell.array @ np.diag([1 + s, 1 - s, 1 / (1 - s * s)]),
                           scale_atoms=True)
            atoms.calc = calc
            rises.append(atoms.get_potential_energy() - e0)
        cprime = np.mean(rises) / volume / (2 * e * e) * GPA
        lines.append(f"{e:<8g} {cprime:8.2f}")
    text = "\n".join(lines)
    print(text)
    (ROOT / "results" / f"energy_check_{MATERIAL}_{model}.txt").write_text(text + "\n",
                                                                           encoding="utf-8")

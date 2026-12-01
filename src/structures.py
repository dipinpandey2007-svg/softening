"""Build the conventional cubic cell of each material from its structure type. Written by Claude."""

import re

from ase.build import bulk
from ase.spacegroup import crystal


def split_formula(formula):
    """'Ni3Al' -> [('Ni', 3), ('Al', 1)], keeping the order written."""
    return [(el, int(n or 1)) for el, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula)]


def build(material, strukturbericht, a):
    """Conventional cubic cell with lattice constant a (angstrom)."""
    parts = split_formula(material)
    if strukturbericht in ("A1", "A2"):
        return bulk(parts[0][0], "fcc" if strukturbericht == "A1" else "bcc", a=a, cubic=True)

    x, y = parts[0][0], parts[1][0]
    cellpar = [a, a, a, 90, 90, 90]
    if strukturbericht == "B2":
        return crystal([x, y], [(0, 0, 0), (0.5, 0.5, 0.5)], spacegroup=221, cellpar=cellpar)
    if strukturbericht == "L1_2":  # X3Y: Y at the cube corners, X at the face centres
        return crystal([y, x], [(0, 0, 0), (0, 0.5, 0.5)], spacegroup=221, cellpar=cellpar)
    if strukturbericht == "C15":  # XY2: X on 8a, Y on 16d
        return crystal([x, y], [(0.125,) * 3, (0.5,) * 3], spacegroup=227, setting=2, cellpar=cellpar)
    if strukturbericht == "D0_3":  # X3Y: Y on 4a, X on 4b and 8c
        return crystal([y, x, x], [(0, 0, 0), (0.5,) * 3, (0.25,) * 3], spacegroup=225, cellpar=cellpar)
    if strukturbericht == "B32":  # two interpenetrating diamond lattices
        return crystal([x, y], [(0.125,) * 3, (0.375,) * 3], spacegroup=227, setting=2, cellpar=cellpar)
    raise ValueError(f"unknown structure type {strukturbericht}")

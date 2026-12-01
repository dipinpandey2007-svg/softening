"""Stage 1: copper under equal stretch (e, e, e) with MACE-MP-0 (medium).

Prints energies only. Turning an energy into a bulk modulus is done by hand.
"""

import warnings

warnings.filterwarnings("ignore")

from ase.build import bulk
from mace.calculators import mace_mp
from scipy.optimize import minimize_scalar

# Change this list for the "break it" step.
STRAINS = [-0.01, -0.005, 0.0, 0.005, 0.01]

calc = mace_mp(model="medium", device="cpu", default_dtype="float64")


def energy_per_atom(a):
    """Energy (eV/atom) of the 4-atom cubic fcc cell with lattice constant a (angstrom)."""
    atoms = bulk("Cu", "fcc", a=a, cubic=True)
    atoms.calc = calc
    return atoms.get_potential_energy() / len(atoms)


# Relax: in fcc every atom sits on a symmetry site, so the only free number is a.
a0 = minimize_scalar(
    energy_per_atom, bounds=(3.4, 3.9), method="bounded", options={"xatol": 1e-6}
).x
e0 = energy_per_atom(a0)

print(f"\nRelaxed a0 = {a0:.4f} A   (experiment: 3.615 A)")
print(f"Volume per atom = {a0**3 / 4:.4f} A^3")
print(f"Energy at a0 = {e0:.6f} eV/atom\n")
print("  strain    change in energy (meV/atom)")
for e in STRAINS:
    de = (energy_per_atom(a0 * (1 + e)) - e0) * 1000
    print(f"  {e:+.4f}   {de:10.4f}")

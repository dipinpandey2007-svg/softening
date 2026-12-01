"""Check fit_stiffness on made-up data with a known answer. Written by Claude.

Run from softening/:  python src/check_elastic.py
"""

from elastic import fit_stiffness

GPA_PER_EV_A3 = 160.21766
STRAINS = [-0.01, -0.005, 0.005, 0.01]


def made_up_stress(true_gpa, offset_gpa=0.0, bend_gpa=0.0):
    """Stress (eV/A^3) = offset + true * e + bend * e^2."""
    return [(offset_gpa + true_gpa * e + bend_gpa * e**2) / GPA_PER_EV_A3 for e in STRAINS]


CASES = [
    ("perfect straight line, 100 GPa", 100.0, {}),
    ("negative stiffness (unstable direction), -20 GPa", -20.0, {}),
    ("with a small leftover stress at zero strain", 75.0, {"offset_gpa": 0.3}),
    ("with a slightly bent curve", 150.0, {"bend_gpa": 500.0}),
]

failed = 0
for name, true, extra in CASES:
    got = fit_stiffness(STRAINS, made_up_stress(true, **extra))
    ok = abs(got - true) < 0.01
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: got {got:.3f}")
print("All checks passed." if not failed else f"{failed} check(s) failed.")

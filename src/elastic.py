"""Fit an elastic constant from stress against strain.

THIS FUNCTION IS WRITTEN BY ME (see CLAUDE.md). The pipeline in run_elastic.py
calls it once for each of C11, C12 and C44.
"""

import numpy as np


def fit_stiffness(strains, stresses):
    """Return one elastic constant in GPa.

    Parameters
    ----------
    strains : list of float
        The applied strains, e.g. [-0.01, -0.005, 0.005, 0.01] (no units).
        For C11 and C12 this is the stretch along x.
        For C44 it is the engineering shear strain gamma: the change in angle
        between the y and z edges, in radians (gamma = 2 * epsilon_yz).
    stresses : list of float
        One stress component for each strain, in the same order, in eV/A^3
        (ASE's unit). Positive means tension.
            C11 call: stress xx under a stretch along x
            C12 call: stress yy (averaged with zz) under the same stretch
            C44 call: stress yz under the shear

    Returns
    -------
    float
        The elastic constant in GPa.
    """
    slope, intercept = np.polyfit(strains, stresses, 1)
    return slope*160.217

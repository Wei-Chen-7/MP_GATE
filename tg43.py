"""The functions of the TG-43 report that we need, and the published curve.

[ME] The plan says that the student writes G_L and g_L first. On 2026-12-26 the student
asked for the whole project in one run, so this version was written by Claude.
The student's own version is still to come.
"""

import json
from pathlib import Path

import numpy as np

RADII_CM = np.arange(5, 51) / 10  # 0.5, 0.6, ... 5.0 cm
CHECK_CM = [0.5, 1.5, 2.0, 3.0, 4.0, 5.0]  # the radii of the checks in the plan
R0_CM = 1.0  # the reference radius: g_L(r0) = 1

PUBLISHED = json.loads((Path(__file__).parent / "reference/carleton_6711.json").read_text())


def G_L(rho, z, L):
    """Geometry function of a line source: length L on the z axis, centre at z = 0.

    rho is the distance of the point from the z axis, z its height (all in cm).
    beta is the angle under which the point sees the line. For z = 0 this is the
    formula of the plan, 2 arctan(L / 2r) / (L r).
    """
    beta = np.arctan((z + L / 2) / rho) - np.arctan((z - L / 2) / rho)
    return beta / (L * rho)


def mean_dose_over_G(dose, voxel_cm, L):
    """Mean of D / G_L around each radius in RADII_CM.

    dose is the 3D grid, axes in the order z, y, x, with the seed in its centre.
    Used voxels: centre within 0.05 cm of the radius, and close to the middle plane.
    """
    z, y, x = [(np.arange(n) - (n - 1) / 2) * voxel_cm for n in dose.shape]
    z, y, x = np.meshgrid(z, y, x, indexing="ij")
    rho = np.sqrt(x**2 + y**2)
    r = np.sqrt(rho**2 + z**2)
    dose_over_G = dose / G_L(rho, z, L)  # every voxel by its own G_L
    means = []
    for radius in RADII_CM:
        use = (np.abs(r - radius) <= 0.05) & (np.abs(z) <= 0.1 * radius)
        means.append(dose_over_G[use].mean())
    return np.array(means)


def g_L(dose_over_G):
    """Radial dose function: D / G_L divided by its value at 1 cm."""
    return dose_over_G / dose_over_G[RADII_CM == R0_CM]


def g_published(r):
    """The published curve: the formula on the Carleton page, r in cm."""
    a = PUBLISHED["a"]
    polynomial = a[0] / r**2 + a[1] / r + a[2] + a[3] * r + a[4] * r**2 + a[5] * r**3
    return polynomial * np.exp(-a[6] * r)

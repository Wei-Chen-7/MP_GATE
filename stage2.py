"""Stage 2: the seed, a first look with one run of 8e6 photons.

Checks:
(a) G_L is the mean of 1 / distance^2 over the line, and it goes to 1 / r^2 far away;
(b) a first g_L(r) from run 1, plotted on the published curve. One run has no error bar;
    the error bars come in stage 3.

Run it from the repository folder:
    venv/bin/python seed.py --run 1
    venv/bin/python stage2.py
It writes results/stage2.json and figures/stage2.png.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from tg43 import CHECK_CM, PUBLISHED, RADII_CM, G_L, g_L, g_published

L_CM = 0.30  # length of the line source

# ------------------------------------------------------ (a) the geometry function


def mean_over_line(rho, z):
    """Cut the line into many small pieces and average 1 / distance^2 over them."""
    n = 100_000
    pieces = ((np.arange(n) + 0.5) / n - 0.5) * L_CM
    return np.mean(1 / (rho**2 + (z - pieces) ** 2))


points = [(0.5, 0.0), (0.5, 0.05), (1.0, 0.1), (5.0, 0.5)]  # (rho, z) in cm
worst = max(abs(G_L(rho, z, L_CM) / mean_over_line(rho, z) - 1) for rho, z in points)
far = {r: float(G_L(r, 0, L_CM) * r**2) for r in (0.5, 1, 5, 10, 50)}
check_a = worst < 1e-6 and abs(far[50] - 1) < 1e-5

# --------------------------------------------------------------- (b) a first g_L(r)
dose_over_G = np.loadtxt("results/runs/base/01.csv", delimiter=",", skiprows=1)[:, 1]
first = g_L(dose_over_G)
published = g_published(RADII_CM)
at = [int(np.argmin(np.abs(RADII_CM - r))) for r in CHECK_CM]

# The published formula is a fit to a published table. How well does it fit?
table_r = np.array(PUBLISHED["table_r_cm"])
used = (table_r >= 0.5) & (table_r <= 5)
fit_over_table = g_published(table_r[used]) / np.array(PUBLISHED["table_g_L"])[used]

result = {
    "G_L_times_r2": {f"{r} cm": round(value, 6) for r, value in far.items()},
    "largest_relative_difference_G_L_and_mean_over_line": float(f"{worst:.1e}"),
    "check_a_geometry_function": bool(check_a),
    "published_formula_over_published_table_0.5_to_5_cm": [
        round(float(fit_over_table.min()), 4), round(float(fit_over_table.max()), 4)],
    "run_1": [{"r_cm": r, "g_L": round(float(first[i]), 4),
               "published": round(float(published[i]), 4),
               "difference_percent": round(float(100 * (first[i] / published[i] - 1)), 2)}
              for r, i in zip(CHECK_CM, at)],
}
Path("results/stage2.json").write_text(json.dumps(result, indent=2) + "\n")

fig, (left, right) = plt.subplots(1, 2, figsize=(9.6, 4.2), layout="constrained")
line = np.geomspace(0.1, 10, 200)
left.axhline(1, color="0.6", linewidth=1)
left.plot(line, G_L(line, 0, L_CM) * line**2, color="#257de0", linewidth=2)
left.set(xscale="log", xlim=(0.1, 10), xlabel="r (cm)", ylabel=r"$G_L(r)\; r^2$",
         title=r"Line of 3 mm: far away, $G_L$ becomes $1/r^2$")
left.set_xticks([0.1, 0.3, 1, 3, 10], labels=["0.1", "0.3", "1", "3", "10"])

line = np.linspace(0.4, 5.1, 200)
right.plot(line, g_published(line), color="0.35", linewidth=2, label="published (Carleton)")
right.plot(RADII_CM, first, "o", color="#257de0", markersize=4, label="GATE, one run")
right.set(xlim=(0.3, 5.2), ylim=(0, 1.2), xlabel="r (cm)", ylabel=r"$g_L(r)$",
          title=r"First $g_L(r)$, no error bars yet")
right.legend()
fig.savefig("figures/stage2.png", dpi=200)

print("check (a), geometry function:", "passed" if check_a else "FAILED")
print("check (b): look at figures/stage2.png")
if not check_a:
    raise SystemExit("a check of stage 2 failed")

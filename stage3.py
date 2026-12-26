"""Stage 3: error bars, the checks and the main figure.

It reads the tables of runs 1 to 8. seed.py made them, each run with its own random seed.
The error bar is the spread BETWEEN the runs, divided by sqrt(number of runs).
Checks at 0.5, 1.5, 2, 3, 4 and 5 cm: error at most 1 %, distance to the published curve
at most 3 %.

run.sh makes the 8 runs and then starts this script. By hand:  venv/bin/python stage3.py
It writes results/stage3.csv, results/stage3.json and figures/g_L.png.

The repository also holds the tables of runs 9 to 32 (made for stage 4). To see what more runs
change:  venv/bin/python stage3.py --runs 32
Then the names of the three files end in _32_runs.
"""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from tg43 import CHECK_CM, R0_CM, RADII_CM, g_L, g_published

parser = argparse.ArgumentParser()
parser.add_argument("--runs", type=int, default=8)
n_runs = parser.parse_args().runs
ending = "" if n_runs == 8 else f"_{n_runs}_runs"

# One g_L curve per run: each run is divided by its own value at 1 cm.
curves = np.array([
    g_L(np.loadtxt(f"results/runs/base/{run:02d}.csv", delimiter=",", skiprows=1)[:, 1])
    for run in range(1, n_runs + 1)
])
mean = curves.mean(axis=0)
error = curves.std(axis=0, ddof=1) / np.sqrt(n_runs)

published = g_published(RADII_CM)
ratio = mean / published
ratio_error = error / published

np.savetxt(f"results/stage3{ending}.csv",
           np.column_stack([RADII_CM, mean, error, published, ratio, ratio_error]),
           delimiter=",", fmt=["%.1f"] + ["%.5f"] * 5, comments="",
           header="r_cm,g_L,error,published,ratio,ratio_error")

checks = []
print("  r (cm)   g_L      error    published   difference")
for r in CHECK_CM:
    i = int(np.argmin(np.abs(RADII_CM - r)))
    error_percent = 100 * error[i] / mean[i]
    difference_percent = 100 * (ratio[i] - 1)
    passed = error_percent <= 1 and abs(difference_percent) <= 3
    checks.append({
        "r_cm": r, "g_L": round(float(mean[i]), 4), "error_percent": round(float(error_percent), 2),
        "published": round(float(published[i]), 4),
        "difference_percent": round(float(difference_percent), 2), "passed": bool(passed),
    })
    print(f"  {r:4.1f}   {mean[i]:.4f}   {error_percent:5.2f} %   {published[i]:.4f}     "
          f"{difference_percent:+5.2f} %    {'passed' if passed else 'FAILED'}")
all_passed = all(check["passed"] for check in checks)

# Not part of the check, but worth knowing: how do all other radii do? Without 1 cm, where g_L
# is 1 by definition.
others = RADII_CM != R0_CM
outside = np.abs(ratio - 1) > 0.03
print(f"all {others.sum()} radii except 1 cm: largest error {100 * (error / mean).max():.2f} %, "
      f"outside 3 %: {outside.sum()} point(s) {RADII_CM[outside].tolist()}")

Path(f"results/stage3{ending}.json").write_text(json.dumps({
    "runs": n_runs, "photons_per_run": 8_000_000,
    "limit_error_percent": 1, "limit_difference_percent": 3,
    "checks": checks, "all_passed": all_passed,
    "all_radii_except_1_cm": {
        "points": int(others.sum()),
        "largest_error_percent": round(float(100 * (error / mean).max()), 2),
        "largest_difference_percent": round(float(100 * np.abs(ratio - 1).max()), 2),
        "radii_outside_3_percent_cm": RADII_CM[outside].tolist()},
}, indent=2) + "\n")

fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(6.4, 6.4), layout="constrained",
                                  height_ratios=[2.4, 1])
line = np.linspace(0.4, 5.1, 200)
top.plot(line, g_published(line), color="0.35", linewidth=2, label="published: Carleton, EGSnrc")
top.errorbar(RADII_CM, mean, error, fmt="o", color="#257de0", markersize=4, linewidth=1,
             label=f"this project: GATE 10, {n_runs} runs")
top.set(ylim=(0, 1.2), ylabel=r"radial dose function $g_L(r)$", title="I-125 seed 6711 in water")
top.legend()

bottom.axhspan(0.97, 1.03, color="0.92")  # the limit of the check: 3 %
bottom.axhline(1, color="0.35", linewidth=2)
bottom.errorbar(RADII_CM, ratio, ratio_error, fmt="o", color="#257de0", markersize=4, linewidth=1)
bottom.set(xlim=(0.3, 5.2), ylim=(0.94, 1.06), xlabel="r (cm)", ylabel="GATE / published",
           yticks=[0.94, 0.97, 1.00, 1.03, 1.06])
fig.savefig(f"figures/g_L{ending}.png", dpi=200)

print("all checks of stage 3:", "passed" if all_passed else "FAILED")
if not all_passed:
    raise SystemExit(1)

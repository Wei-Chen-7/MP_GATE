"""Stage 4: change one thing at a time and see how g_L moves.

run_stage4.sh makes 32 runs of the plan's seed and 32 runs of every change. Here run
number i with the change is divided by run number i without it. The mean of the 32 ratios,
minus 1, is the effect of the change. Its error is the spread of the ratios / sqrt(32).

[ME] The predictions below are the student's: sign and size, written BEFORE the results
are opened. Change (g) needs none: it tests a shortcut of our own method.

By hand:  venv/bin/python stage4.py
It writes results/stage4.csv, results/stage4.md and figures/stage4.png.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from tg43 import CHECK_CM, RADII_CM, g_L, g_published

RUNS = range(1, 33)
COLUMN = {0.30: 1, 0.28: 2}  # seed.py writes D / G_L for two lengths L (in cm)

NOT_YET = "(not given yet)"
CHANGES = [
    # letter, change, folder of the runs, L in the analysis, prediction of the student
    ("a", 'hit_type "random" instead of "post"', "hit_random", 0.30, NOT_YET),
    ("b", "fluorescence off", "no_fluorescence", 0.30, NOT_YET),
    ("c", "L = 2.80 mm in the analysis", "base", 0.28, NOT_YET),
    ("d", "real 6711 geometry, L = 2.80 mm", "real_6711", 0.28, NOT_YET),
    ("e", "Penelope physics list", "penelope", 0.30, NOT_YET),
    ("f", "water ball of 30 cm, not 15 cm", "ball_30cm", 0.30, NOT_YET),
    ("g", "source on 16 lines around the rod, not on 1", "source_ring", 0.30, "(none: test of our method)"),
]


def curves(variant, L):
    """g_L of all runs of one variant: one row per run, one column per radius."""
    files = [f"results/runs/{variant}/{run:02d}.csv" for run in RUNS]
    tables = [np.loadtxt(file, delimiter=",", skiprows=1) for file in files]
    return np.array([g_L(table[:, COLUMN[L]]) for table in tables])


def percent(ratios):
    """Mean and error of (ratio - 1) over the runs, in percent."""
    mean = 100 * (ratios.mean(axis=0) - 1)
    error = 100 * ratios.std(axis=0, ddof=1) / np.sqrt(len(ratios))
    return mean, error


base = curves("base", 0.30)
effects = {letter: percent(curves(variant, L) / base) for letter, _, variant, L, _ in CHANGES}
published = g_published(RADII_CM)
to_published = {
    "seed of the plan": percent(base / published),
    "the same, source on 16 lines": percent(curves("source_ring", 0.30) / published),
    "real 6711 geometry, L = 2.80 mm": percent(curves("real_6711", 0.28) / published),
}

# ------------------------------------------------------------------ the tables
columns = [RADII_CM] + [part for effect in effects.values() for part in effect]
columns += [part for effect in to_published.values() for part in effect]
names = [f"{letter}{part}" for letter in effects for part in ("_percent", "_error")]
names += [f"{seed}_to_published{part}" for seed in ("plan", "16_lines", "real")
          for part in ("_percent", "_error")]
np.savetxt("results/stage4.csv", np.column_stack(columns), delimiter=",", comments="",
           fmt=["%.1f"] + ["%.3f"] * (len(columns) - 1), header=",".join(["r_cm"] + names))

at = [int(np.argmin(np.abs(RADII_CM - r))) for r in CHECK_CM]
head = "".join(f" {r:g} cm |" for r in CHECK_CM)
rule = "---|" * len(CHECK_CM)


def row(effect):
    mean, error = effect
    return "".join(f" {mean[i]:+.1f} ± {error[i]:.1f} |" for i in at)


lines = ["# Stage 4: change one thing at a time", "",
         "Written by stage4.py. The predictions are entered in that file, and in LOG.md.", "",
         "| | change | my prediction: sign and size |", "|---|---|---|"]
lines += [f"| {letter} | {change} | {guess} |" for letter, change, _, _, guess in CHANGES]
lines += ["", "<details>", "<summary>Results. Open them only after the predictions.</summary>", "",
          "Change of g_L in percent, 32 runs of 8e6 photons with and 32 without the change.", "",
          f"| | change |{head}", f"|---|---|{rule}"]
lines += [f"| {letter} | {change} |{row(effects[letter])}" for letter, change, *_ in CHANGES]
lines += ["", "Distance to the published curve in percent, 32 runs each.", "",
          f"| seed |{head}", f"|---|{rule}"]
lines += [f"| {seed} |{row(effect)}" for seed, effect in to_published.items()]
lines += ["", "</details>"]
Path("results/stage4.md").write_text("\n".join(lines) + "\n")

# ------------------------------------------------------------------ the figure
fig, axes = plt.subplots(2, 4, sharex=True, figsize=(12, 5.6), layout="constrained")
for ax, (letter, change, *_) in zip(axes.flat, CHANGES):
    ax.axhspan(-3, 3, color="0.92")
    ax.axhline(0, color="0.6", linewidth=1)
    ax.errorbar(RADII_CM, *effects[letter], fmt="o", color="#257de0", markersize=3, linewidth=1)
    ax.set_title(f"({letter}) {change}", fontsize=9)
    low, high = ax.get_ylim()
    ax.set_ylim(min(low, -4), max(high, 4))
axes.flat[-1].axis("off")
axes.flat[-1].text(0, 0.5, "Grey band: 3 %, the limit\nof the check in stage 3.\nMind the different scales.")
for ax in axes[:, 0]:
    ax.set_ylabel("change of $g_L$ (%)")
for ax in [*axes[1, :3], axes[0, 3]]:
    ax.set_xlabel("r (cm)")
    ax.tick_params(labelbottom=True)
fig.savefig("figures/stage4.png", dpi=200)
print("stage 4: see results/stage4.md and figures/stage4.png")

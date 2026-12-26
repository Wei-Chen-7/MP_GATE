# Radial dose function of an I-125 seed with GATE 10

A small learning project in Monte Carlo dose calculation. It repeats one published curve:
the radial dose function $g_L(r)$ of the brachytherapy seed 6711, from 0.5 to 5 cm in
water. Nothing here is new. The same seed has been simulated with GATE before:
https://doi.org/10.3390/cancers13215315.

```math
g_L(r) = \frac{D(r) / G_L(r)}{D(r_0) / G_L(r_0)}, \qquad r_0 = 1\ \text{cm}, \qquad
G_L(r) = \frac{2 \arctan(L / 2r)}{L r}
```

$D(r)$ is the dose at the side of the seed. $G_L$ is the pure geometry of a line of length
$L$. What is left in $g_L$ is absorption and scatter in the water.

## Result

![Our points, the published curve and their ratio](figures/g_L.png)

Before the runs we fixed two limits at six radii: statistical error at most 1 %, distance
to the published curve at most 3 %. All six pass (8 runs of 8 million photons):

| r (cm) | our g_L | statistical error | published | difference | |
|---|---|---|---|---|---|
| 0.5 | 1.0816 | 0.50 % | 1.0761 | +0.5 % | passed |
| 1.5 | 0.9000 | 0.58 % | 0.9079 | -0.9 % | passed |
| 2.0 | 0.8123 | 0.64 % | 0.8128 | -0.1 % | passed |
| 3.0 | 0.6290 | 0.30 % | 0.6336 | -0.7 % | passed |
| 4.0 | 0.4767 | 0.68 % | 0.4821 | -1.1 % | passed |
| 5.0 | 0.3558 | 0.67 % | 0.3615 | -1.6 % | passed |

The figure shows 46 radii. At 1 cm both curves are 1 by definition. Of the other 45 points, 44
are within 3 %. The point at 4.2 cm is 3.2 % too low, with a statistical error of 0.7 %.

## How solid is it?

We tested this with more runs, and with photons from all around the rod. Difference from the
published curve in percent, with our statistical error:

| | 0.5 cm | 1.5 cm | 2 cm | 3 cm | 4 cm | 5 cm |
|---|---|---|---|---|---|---|
| 8 runs (the figure) | +0.5 ± 0.5 | -0.9 ± 0.6 | -0.1 ± 0.6 | -0.7 ± 0.3 | -1.1 ± 0.7 | -1.6 ± 0.7 |
| 32 runs | +0.6 ± 0.2 | -0.1 ± 0.3 | -0.3 ± 0.3 | -0.9 ± 0.3 | -1.7 ± 0.3 | -2.1 ± 0.3 |
| 32 runs, source all around the rod | +0.8 ± 0.2 | -0.2 ± 0.3 | -0.3 ± 0.3 | -1.3 ± 0.2 | -1.5 ± 0.3 | -2.4 ± 0.4 |

- More runs bring all 45 points inside 3 %. They also show that the two curves are not quite the
  same: from 3 to 5 cm ours is lower, by 3 to 6 times our statistical error. So this is not
  noise of our runs.
- In the plan, the photons start on one line on one side of the silver rod. This is a shortcut.
  With 16 lines all around the rod, $g_L$ at the six radii changes by less than 0.4 %. That is
  within the statistical error.
- At 5 cm there is not much room left: the difference is about 2 %, and 8 runs have an error of
  0.7 % there. So another set of 8 runs can miss the limit of 3 % by chance (`LOG.md` has an
  estimate of how often).
- A new Claude session that had not seen the work followed the README on another machine, at
  commit 2713656. It got the same files, byte for byte. It repeated the 8 runs with other
  random seeds, and all six radii passed again. What it criticised is listed in `LOG.md`.

The numbers are in `results/stage3.json`, `results/stage3_32_runs.json` (made with
`venv/bin/python stage3.py --runs 32`) and `results/stage4.csv`.

## Run it

You need Linux, [uv](https://docs.astral.sh/uv/), 8 GB of free disk and internet: the first
script downloads GATE 10.1.2 and 2 GB of Geant4 data. Tested on Ubuntu 24.04 (x86-64) with 4
cores.

```bash
bash setup.sh
```

```bash
bash run.sh
```

`setup.sh` takes about 3 minutes. Wait until it is finished. `run.sh` takes about 2 minutes
on 4 cores: it makes the 8 runs and the figure `figures/g_L.png`, and it prints the checks.
The random seeds are fixed, so you should get the numbers of the table again.

The other stages, one by one:

| command | what it does | time |
|---|---|---|
| `venv/bin/python stage0.py` | 1000 photons in a box of water: does GATE run? | 5 s |
| `venv/bin/python stage1.py` | point source in a water ball: a case with a known answer | 15 s |
| `venv/bin/python stage2.py` | checks $G_L$, plots the first run on the published curve | 2 s |
| `venv/bin/python stage3.py` | error bars, checks and the main figure (last step of `run.sh`) | 2 s |
| `bash run_stage4.sh` | changes one thing at a time: 32 runs for each change | 1 h, 4 cores |

The results of stage 4 are in `results/stage4.md`. They are folded there, because the student
writes down a prediction first.

## Files

- `seed.py`: one run of the seed. `geometry.py`: its volumes and the source. `tg43.py`: $G_L$,
  $g_L$ and the published curve.
- `reference/carleton_6711.json`: the published numbers, cut out of the web page by a script.
- `results/`: all numbers. `results/runs/`: one small table per run. `figures/`: all figures.
- `CLAUDE.md`: the plan. `LOG.md`: what was done, with commands and numbers. `STATUS.md`: what
  is open. `ANSWERS.md`: expected results. The student does not read it before predicting.

## What this does not show

- The published curve is a simulation too (EGSnrc). Agreement means that two codes agree.
  No measurement is involved. The published curve has a statistical error of its own: 0.4 % at
  4 cm and 0.6 % at 5 cm. We compare with the published formula; the published table differs from
  it by up to 0.6 %.
- Our seed is simplified: three cylinders, a silver rod of 3.0 mm and a titanium wall of
  0.05 mm, in a ball of water with a radius of 15 cm. The published curve belongs to a rod of
  2.80 mm and a wall of 0.07 mm, in a box of water of 30 x 30 x 30 cm.
- We tested one direction (the side of the seed), 0.5 to 5 cm, and only the shape of the
  curve. We did not calculate the dose in Gy, or the dose in other directions.
- Every point is divided by the point at 1 cm. If that point is a little too high, all others
  are a little too low together.

## Who wrote what

- Claude (an AI) wrote all code, the figures, the log and this README, on 26 December 2026.
  That includes the parts that the plan marks with [ME] (`tg43.py`, `geometry.py`). The student
  asked for it, to have the whole project run in one day.
- From the student: the plan in `CLAUDE.md`.
- Still to come from the student: an own version of the [ME] parts, the predictions, the
  answers to the questions in `STATUS.md`, and the one-page note.

## Sources

- Published curve: R. E. P. Taylor and D. W. O. Rogers, Med. Phys. 35, 4228 (2008), and the
  page of the Carleton Laboratory,
  https://physics.carleton.ca/clrp/seed_database/I125/OncoSeed_6711
- Definition of $g_L$ and $G_L$: AAPM TG-43U1, https://doi.org/10.1118/1.1646040
- Photon energies of I-125: S. M. Seltzer et al., J. Res. Natl. Inst. Stand. Technol. 108, 337
  (2003), table 5, https://doi.org/10.6028/jres.108.030
- Attenuation of water: NIST,
  https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/water.html

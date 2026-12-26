# Log

Facts only: commands, numbers, decisions. Newest entries at the end.

## 2026-12-26, session 1

### Plan saved
- CLAUDE.md and ANSWERS.md were cut out of the first message by line number, not retyped.
  Check: message = pieces put back together, compared byte by byte with `cmp`: identical.
- The GitHub repository was empty (no branch at all) and is public.
- The first push created the branch `claude/sharp-planck-h1g5xl`. GitHub then made it the
  default branch, because `main` did not exist.

### Sources in the plan, opened today
- Carleton page of the 6711 seed: opens from here. The curve belongs to a model with a
  silver rod of 2.80 mm (active length 2.80 mm), in a water box of 30 x 30 x 30 cm^3.
  Our plan has a rod of 3.0 mm and a water ball of radius 15 cm. The fit range of the
  formula is 0.05 to 10.00 cm.
  https://physics.carleton.ca/clrp/seed_database/I125/OncoSeed_6711
- NIST table for water: opens from here.
  https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/water.html
- Earlier GATE paper, https://doi.org/10.3390/cancers13215315: the publisher blocks
  scripts (HTTP 403), the open-access copy PMC8582469 opens. It models the Amersham 6711
  seed with GATE 8.2 in a water ball of radius 15 cm.
- TG-43U1: not opened yet (PDF needed). So the photon energies in CLAUDE.md are not yet
  checked against their source.

### setup.sh
- First try: failed. Cause: Claude started another Python program with opengate during the
  download. The import started a second download into the same file. Not a fault of
  setup.sh. A warning is now at the top of setup.sh.
- Second try, from nothing (venv deleted first), alone: exit code 0, 150 s. The data came
  from cern.ch.
- Versions: GATE 10.1.2, Geant4 11.4.3, Python 3.12.3.
- Decision: constraints.txt fixes the version of all 69 Python packages. The setup.sh in
  the plan fixed only opengate.

### Stage 0: 1000 photons of 30 keV in a box of water (30 cm side)
- Command: `venv/bin/python stage0.py`. Seed 1. It takes 5 s, start-up included.
- SimulationStatisticsActor: 1000 photons asked, 1000 ran. 1000 tracks, all photons, no
  electron. 2301 steps. No error. Numbers in results/stage0.json.
- Check of stage 0: passed.
- Same seed again: result file and every recorded step identical. Seed 2: 1000 photons,
  2341 steps.
- Energy left by photon 1 on its way: 2.505 + 0.885 + 26.610 = 30.000 keV.
- Figure: figures/stage0.png.

### Branches and pull request
- The student said yes. `main` was created on GitHub from the first commit, 939e474 (only
  the plan). So the pull request shows only the files of stage 0.
- Claude tried to make `main` the default branch: refused (HTTP 403, repository settings
  are not open to this session). The student has to do it on GitHub.
- Pull request 1 opened, `claude/sharp-planck-h1g5xl` into `main`: 7 files, no conflict.
  https://github.com/Wei-Chen-7/MP_GATE/pull/1

### Decision of the student: run everything at once
- The student wrote: start stage 1 today and, if possible, run the whole project to the
  end. So on this day the rule "one stage at a time, then stop" does not hold.
- What follows from it: Claude also wrote the parts marked [ME] (tg43.py, geometry.py; it
  says so at the top of both files), and the runs were made BEFORE the student gave a
  prediction. The student's own versions, predictions and answers are still open. They
  are listed in STATUS.md.

### Sources, opened today
- Photon energies and intensities of I-125: the five lines in CLAUDE.md are identical to
  table 5 of Seltzer et al. (NIST), J. Res. Natl. Inst. Stand. Technol. 108, 337 (2003),
  https://doi.org/10.6028/jres.108.030 (open copy: PMC4847582). So we do not need the PDF
  of TG-43U1 for them.
- Published curve: the seven coefficients and the table of g_L were cut out of the two
  Carleton pages by a script, not typed: reference/carleton_6711.json. Both pages show the
  same coefficients. The table is for an active length of 2.80 mm.
- TG-43U1 from the AAPM site: refused (HTTP 403):
  https://www.aapm.org/pubs/reports/RPT_84.pdf

### Stage 1: point source of 30 keV in a ball of water, 1e6 photons, seed 11
- Command: `venv/bin/python stage1.py`, 12 s.
- Check (a), energy balance: passed. Check (b), mu within 2 % of NIST: passed.
- Numbers: results/stage1.json, results/stage1_dose.csv. Figure: figures/stage1.png. They
  are not repeated here, because the student has not made the paper calculation yet.
- The script ran twice: identical numbers.

### Stage 2: the seed, tg43.py, geometry.py, seed.py
- Tests before the first long run (small runs, scripts not kept):
  - Straight rays through both seeds, and the volume of every piece of the way: radii and
    lengths are the ones in the plan (simple seed) and on the Carleton page (real seed). No
    overlap.
  - Start points of 50000 photons, read back from the simulation. Simple seed: a line at
    x = 0.2515 mm from z = -1.5 to 1.5 mm. Real seed: all inside the layer on the rod.
  - Silver x rays of 22 and 25 keV leave the seed when fluorescence is on, and are gone
    when it is off.
  - The dose grid is centred on the seed: first voxel centre at -60.75 mm, step 0.5 mm.
- These tests found two mistakes of Claude. GATE 10.1.2 gave no error for either of them:
  - a source of type "cylinder" with radius 0 is a point, not a line. Now it is a "box" with
    two sides of 0;
  - a cone (`Cons`) is by default only 45 degrees wide. Now `dphi` is 360 degrees.
- Check (a): G_L times r^2 is 0.9715 at 0.5 cm, 0.9926 at 1 cm, 0.99993 at 10 cm. G_L equals the
  mean of 1 / distance^2 over the line, to 3e-12. Passed.
- Check (b): one run of 8e6 photons (seed 1, about 55 s with four runs at a time) lies within
  1.9 % of the published curve at the six radii. Numbers: results/stage2.json. Figure:
  figures/stage2.png.
- The published formula and the published table agree within 0.6 % from 0.5 to 5 cm. We compare
  with the formula, as the plan says.

### Stage 3: 8 runs of 8e6 photons, seeds 1 to 8
- Commands: `bash run.sh` does all of it: 8 times `seed.py --run N`, then `stage3.py`.
- Error bar: spread between the 8 runs / sqrt(8). Each run is divided by its own 1 cm value.
- Check at 0.5, 1.5, 2, 3, 4, 5 cm: passed at all six. Largest error 0.68 %. Differences from
  the published curve: +0.5, -0.9, -0.1, -0.7, -1.1, -1.6 %. Numbers: results/stage3.json.
- All 46 radii: largest error 0.90 %. One point is outside 3 %: 4.2 cm, -3.2 % with an error
  of 0.7 %. It stays in the figure.
- The number of runs for this figure (8) was fixed in run.sh before the first result.
- Main figure: figures/g_L.png. All 46 radii: results/stage3.csv.

### Stage 4: started
- 32 runs of 8e6 photons (seeds 1 to 32) of the plan's seed and of each change, 4 at a time.
- Runs 9 to 32 of the plan's seed also test the error bars of stage 3. Runs 1 to 8 against runs
  9 to 32: the differences are as large as the error bars say (rms 0.8 error bars, largest
  2.0). With all 32 runs no radius is outside 3 %, also not 4.2 cm.
- With 32 runs the differences from the published curve at 0.5, 1.5, 2, 3, 4, 5 cm are +0.6,
  -0.1, -0.3, -0.9, -1.7, -2.1 %, with errors of 0.2 to 0.33 %. So at 3 to 5 cm there is a small
  difference that is not noise. The main figure keeps its 8 runs.
- One change is added to the plan, (g): photons start on 16 lines around the rod instead of
  one line on one side. Reason: a ring of square voxels is not a perfect circle, and with one
  line the rod shades one side. A calculation without random numbers (sharp shadow, no
  scatter) gives an error of up to 0.6 % at the six radii. The run will show the real size.
- For the plan's seed the changed seed.py and geometry.py give exactly the same table as
  before (tested with 2e5 photons).
- `stage3.py --runs 32` does the checks of stage 3 with all 32 runs: passed at all six radii.
  Largest error 0.33 % there, 0.44 % at any radius. Numbers: results/stage3_32_runs.json. Figure:
  figures/g_L_32_runs.png. With 8 runs the script still writes exactly the same three files.
- Fresh-eyes test started in a new session, from commit 2713656. It has its own machine.

### Fresh-eyes test: a new session that had not seen the work
- It cloned commit 2713656 on its own machine and followed the README. setup.sh 2 min 46 s,
  run.sh 1 min 40 s. All result files and figures came out byte for byte the same.
- It tried to break the main claim and could not. It compared the coefficients and the table
  with the Carleton pages, wrote its own analysis of the dose grid, read start points,
  spectrum, cuts and grid back from the simulation, and made 8 runs with new seeds (101 to
  108): +0.65, -0.58, -0.87, -1.28, -1.78, -2.23 % at the six radii, errors at most 0.73 %.
- It found 8 smaller things. What we did with them:
  1. The README did not say that the difference at 3 to 5 cm is real. Now it does (32 runs).
  2. One line on one side of the rod seems to hide a part of the difference. With 16 lines its
     32 runs gave -2.5 +- 0.4 % at 5 cm, and there 2 of its 4 groups of 8 runs were outside 3 %.
     We make our own runs, change (g), and put the result in the README.
  3. "The number of runs was fixed before the first result" can not be seen in git, because
     run.sh and the results are in one commit. That is right. The plan says "at least 4,
     better 8".
  4. A quick test with fewer photons could overwrite a real table. Fixed: seed.py writes only
     full runs of 8e6 photons to results/, all others to output/test_runs.
  5. The published curve has a statistical error of its own, 0.43 % at 4 cm and 0.62 % at 5 cm.
     Added to the README.
  6. The published curve was calculated in a box of water, ours in a ball. Added to the README.
  7. At 1 cm both curves are 1 by definition, so this point can not fail. Now we count the
     other 45 radii: 44 are within 3 % with 8 runs, all 45 with 32 runs.
  8. Real seed: on the cut ends of the rod the layer was only 0.0012 to 0.0017 mm thick, not
     0.00175. Fixed and measured again with straight rays: 0.00175 mm. The 32 runs of change
     (d) are made again.
- Correction: the calculation without random numbers for one line against a full ring depends
  strongly on the exact edge of the shadow. A better version (rays through the rod and the
  capsule, no scatter in water) gives other signs and up to 1.7 % at 0.5 cm. So only the runs count.

### Stage 4: change (g), source on 16 lines around the rod (32 runs, seeds 1 to 32)
- 16 lines divided by one line, g_L at the six radii: +0.2 +- 0.3, -0.1 +- 0.4, 0.0 +- 0.4, -0.4 +-
  0.4, +0.2 +- 0.4, -0.3 +- 0.5 %. Mean from 3 to 5 cm: 0.0 +- 0.2 %. So we see no effect of the
  shortcut. The fresh-eyes session, with other seeds, saw a change of 0.2 to 0.7 % that was at
  most 1.8 error bars.
- Distance to the published curve with 16 lines: +0.8, -0.2, -0.3, -1.3, -1.5, -2.4 %, errors 0.2 to
  0.4 %. No radius is outside 3 %.
- How safe is a pass with 8 runs? 20000 random draws of 8 out of the 32 runs: 93 % pass the check of
  stage 3 with one line, 71 % with 16 lines. The others are too far from the curve at one
  radius, or have an error above 1 %.
- Correction to "Stage 4: started": the difference from 3 to 5 cm is not noise of OUR runs. The
  published curve has a statistical error of its own, 0.3 to 0.6 % there.

### Stage 4: all runs done
- Commands: seed.py for runs 1 to 32 of the plan's seed and of six changes, 4 at a time, then
  `venv/bin/python stage4.py`. `bash run_stage4.sh` does all of it in one go. 224 runs of 8e6
  photons. 57 minutes on 4 cores. No run failed.
- Numbers: results/stage4.csv and results/stage4.md. Figure: figures/stage4.png. They are not
  repeated here, because the student has not made the predictions (a) to (f) yet.
- Change (d) with the corrected layer against the first version: the difference is at most 0.23 %
  at any radius. So the thin layer had no visible effect.
- Compared with ANSWERS.md: (a), (b) and (c) have the same signs. The sizes differ by at most 2.3
  points. One pair of runs scatters by about 2 points at one radius. ANSWERS.md does not say
  how many runs it used. With 1 or 2 pairs the numbers fit together, with 4 or more they
  would not fit for (a). There are no expected numbers for (d) to (g).
- Side test, script not kept: stage 1 with the Penelope physics list gives the same mu as with
  the Livermore list, within the statistical error of 0.3 %.

### Final test from a clean clone
- New clone of commit de37c52 from GitHub, new environment, same machine as the runs. setup.sh
  156 s, run.sh 124 s. Then run 32 of each of the seven sets of stage 4, stage0.py to stage4.py,
  and `stage3.py --runs 32`.
- All these files were written again and are byte for byte the same: `git status` stays empty.
- Not repeated: the other runs of stage 4.

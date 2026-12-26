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

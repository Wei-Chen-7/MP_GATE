# Radial dose function of an I-125 seed, with GATE 10

## Goal
Reproduce one published curve: the radial dose function g_L(r) of the I-125 seed model
6711 (brachytherapy), from r = 0.5 to 5 cm, within 3 %, with a statistical error of at
most 1 %. This has been done before, also with GATE:
https://doi.org/10.3390/cancers13215315. The point is to learn Monte Carlo dose
calculation and to show that I can check a simulation. Never call the result new.
We end with one figure (our points with error bars, the published curve, their ratio
below), one page of text that I write, and a repository that reruns from a fresh clone.

## How we work
- Talk to me in simple Chinese and short sentences, as if we sat at one table. Write
  formulas in LaTeX. Code, comments, figures and the README are in English.
- I am in my second year of physics and maths. In the end I must be able to explain
  every line of the code to a professor. Before you use a new idea, show it to me on one
  small example.
- [ME] marks work that I do first. Review my attempt, and give a hint before you give a
  solution. Never fill it in silently.
- Before a run that can teach me something, ask for my prediction and note it in LOG.md.
  ANSWERS.md is there for your checks. Open it after my prediction, never quote it
  before.
- We do one stage at a time. A stage ends like this: run its check, show me the numbers
  and one figure, ask me 3 short questions (if I can't answer, teach me and ask again in
  another way), update STATUS.md and LOG.md, commit, push, open a pull request into
  main, ask me to merge it, stop.
- Every later session starts from main. Read STATUS.md and the end of LOG.md first, then
  tell me in 3 lines where we are.
- A run longer than 10 minutes goes to the background and saves its results as it goes.
  Push small result tables. Never commit raw data, environments or files over 5 MB.

## Honest results
- If a check fails, say so and look for the cause. Never loosen a check, drop a point or
  put simulated data in the place of real data to make it pass.
- If a result looks too good, name 3 ways it could be wrong and test them.
- Never write a published number from memory. Open the source and note its DOI and
  table. If a page or a file is blocked, stop and give me the exact link; I'll fetch it.
- Change one thing at a time. Fix the random seeds and pin the versions. Every figure
  comes from one script that runs from a fresh clone.
- A result that goes against us counts too. Claim only what we tested.
- LOG.md holds facts. The interpretation and the final text are mine. Write nothing for
  my applications or my personal statement: AAPM's summer programs forbid AI text there.
- The last step is the fresh-eyes test: a new session that has not seen the work follows
  the README from a clean clone and tries to break the main claim. We fix what it finds.

## The physics
g_L(r) = [D(r) / G_L(r)] / [D(r0) / G_L(r0)], with r0 = 1 cm, at the side of the seed
(theta = 90 degrees). G_L(r) = 2 arctan(L / 2r) / (L r) removes the pure geometry of a
line source of length L. What is left is absorption and scatter in water.

## Facts (another Claude session tested them for me on 26 Dec 2026; 4 cores, 15 GB)
- opengate 10.1.2 on Python 3.12. Put this in setup.sh and run it at the start of every
  session (2 to 3 minutes; 2 GB of Geant4 data come from cern.ch):
      set -euo pipefail
      [ -d venv ] || uv venv --python 3.12 venv
      uv pip install --python venv/bin/python opengate==10.1.2 matplotlib
      venv/bin/opengate_info
  If cern.ch is blocked: conda-forge has the same data in packages named geant4-data-*.
  Link their folders into opengate_core/geant4_data with G4 in front of the name (not
  for PhotonEvaporation and RadioactiveDecay). That was tested too.
- A simplified seed is good enough for 3 %. Three cylinders share the z axis (radius,
  half length in mm): titanium 0.40, 2.25; air inside it 0.35, 1.85; silver rod inside
  that 0.25, 1.50. So L = 3.0 mm. It sits in the centre of a water ball of radius 15 cm.
- Source: a line along the side of the rod, just outside the silver (x = 0.2515 mm,
  3.0 mm long), photons in all directions. Energies in keV (photons per decay):
  27.202 (0.406), 27.472 (0.757), 30.98 (0.202), 31.71 (0.0439), 35.492 (0.0668). This
  is the spectrum of TG-43U1.
- Physics list G4EmLivermorePhysics. Production cuts: 1 um for photons, 1 mm for
  electrons, so an electron leaves its energy where it starts. That is fine here: at
  30 keV it would travel less than 0.02 mm.
- Speed: 8e6 photons from the seed take about 45 s on one core. Run 4 at the same time.
- Dose grid: 244 x 244 x 24 voxels of 0.5 mm. For D(r) use voxels close to the middle
  plane (|z| <= 0.1 r) in a thin shell around r. Divide each voxel by its own G_L first,
  then average.
- Traps in opengate: the number of photons is `number_of_primaries`. `dz` is a HALF
  length, for `Tubs` and for the cylinder source. Set `rmin = 0`. Fluorescence is off
  until you set `em_parameters.fluo` and `em_switches_world.deex`; set auger and pixe to
  False. DoseActor needs `hit_type = "post"`; the default "random" is wrong here, and
  stage 4 shows why. To count what leaves the ball, PhaseSpaceActor needs
  `steps_to_store = "exiting"`.
- Published curve: https://physics.carleton.ca/clrp/seed_database/I125/OncoSeed_6711
  (a formula with 7 coefficients, good for 0.05 to 10 cm). Copy them from the page.
  This curve is a simulation too (EGSnrc), so agreement means that two codes agree.
- The official table is in TG-43U1, https://doi.org/10.1118/1.1646040. The publisher
  blocks scripts, so ask me for the PDF. Keep it out of the repository.
- Attenuation of water:
  https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/water.html

## Stages
Stage 0, first session. Run setup.sh, then 1000 photons in a box of water. Check: no
  error, and SimulationStatisticsActor says that 1000 photons ran.

Stage 1, by Jan 3: a case with a known answer. A point source of 30 keV photons in the
  centre of the empty water ball, 1e6 photons (about 10 s).
  [ME] On paper: what fraction leaves the ball without touching anything? What is D(r)
  very close to the source, written with mu_en?
  Checks: (a) energy left in the water + energy that escaped = energy sent in;
  (b) the untouched fraction gives a mu within 2 % of NIST; (c) a plot of D r^2 against
  r next to exp(-mu r). I explain why the two curves are different.

Stage 2, Jan 4 to 10: the seed.
  [ME] I draw the seed in cross-section, then write the geometry code and the functions
  G_L(r) and g_L(r). You write the rest of the script.
  Checks: G_L goes to 1/r^2 far away; one run with 8e6 photons gives a first g_L(r),
  plotted on the published curve.

Stage 3, Jan 11 to 17: error bars. At least 4 runs, better 8, each with its own seed.
  The error bar is the spread BETWEEN runs, divided by sqrt(number of runs).
  Checks at 0.5, 1.5, 2, 3, 4 and 5 cm: error at most 1 %, distance to the published
  curve at most 3 %. I write the one-page note. You only mark sentences that are unclear
  or not backed by our numbers.

Stage 4, optional, before Feb 10: change one thing at a time. I predict the sign and the
  size first, then we run it. We keep a table: change, my prediction, result.
  (a) hit_type "random" instead of "post"; (b) fluorescence off; (c) L = 2.80 mm in the
  analysis; (d) the real 6711 geometry from the Carleton page; (e) the Penelope physics
  list; (f) a larger water ball.

## Done means
- From a fresh clone, setup.sh and one run script give the figure.
- Every number in my note is in a result file of the repository.
- The README says what Claude wrote and what I wrote.
- I can explain every line.

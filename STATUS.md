# Status

Last update: 2026-12-26

## Where we are
The student asked to run the whole project in one go. All runs are done, stages 0 to 4, and
so is the fresh-eyes test. What is left is the student's part, see below.

| stage | check | result |
|---|---|---|
| 0 | 1000 photons run without error | passed |
| 1 | energy balance; mu within 2 % of NIST | passed |
| 2 | G_L goes to 1/r^2; first curve on the published one | passed |
| 3 | six radii: error at most 1 %, difference at most 3 % | passed |
| 4 | seven changes, one at a time | done, results closed until the predictions |
| end | fresh-eyes test: a new session tries to break the main claim | not broken, 8 findings handled |

The main figure is figures/g_L.png, the numbers are in results/stage3.json.

## Next step: the student's part
Claude wrote all code, also the parts marked [ME]. These things are still open, in this
order. Each one is a good topic for one session.

1. Stage 0: answer the 3 questions below.
2. Stage 1: calculate on paper, BEFORE opening results/stage1.json, figures/stage1.png or
   ANSWERS.md. What fraction of the photons leaves the ball without touching anything? What
   is D(r) very close to the source, written with mu_en? Then compare with the run, and
   explain why the two curves in the figure are different.
3. Stage 2: draw the seed in cross-section. Write an own G_L(r) and g_L(r), and an own
   geometry. Only then read tg43.py and geometry.py, and compare.
4. Stage 4: for each change (a) to (f), predict sign and size of the change of g_L, BEFORE
   opening results/stage4.md, results/stage4.csv or figures/stage4.png. Enter the predictions
   in stage4.py and in LOG.md. (Change (g) is a test of our own method. It is in the README.)
5. The one-page note. Claude only marks unclear sentences and numbers without a source.

## Questions, 3 for each stage
Stage 0
1. In figures/stage0.png, what happened to photon 1 at each corner and at the end? And to
   photon 2?
2. Why are the grey dots dense in the middle and rare outside? Give two reasons.
3. The same seed gives exactly the same run. In stage 3 we make 8 runs. If all 8 had the
   same seed, how large would the error bar be, and why would it be wrong?

Stage 1
1. Some photons leave the ball with all their 30 keV, and still we do not count them as
   untouched. What happened to them?
2. We compare two sums in check (a). Which mistakes would it find, and which not?
3. We run 4 times as many photons. What happens to the error of mu?

Stage 2
1. Why do we divide the dose by G_L before we compare two radii? What would the curve look
   like without it?
2. Why do we take only voxels close to the middle plane?
3. The photons start just outside the silver. What would change if they started in the
   middle of the rod?

Stage 3
1. The error bar at 1 cm is exactly 0. Why? Do we know this point perfectly?
2. With 32 runs instead of 8, what happens to the error bars? And to the distance to the
   published curve at 5 cm?
3. One point of 46 lies outside 3 %. Is that a reason to worry? How can we find out?

Stage 4 (after the predictions)
1. Which change moves the curve most, and why?
2. "random" and "post" leave the same energy in the water. Why is g_L different?
3. Which part of the distance to the published curve can we explain now, and which not?

## What blocks us
- Nothing for the simulations.
- `main` was not the default branch on GitHub when this was written. Claude may not change
  repository settings, so the student does it: Settings, then "Default branch", choose
  `main`, Update. Until then a new session starts from the old working branch.
- Optional: the PDF of TG-43U1 (https://doi.org/10.1118/1.1646040), for a comparison with the
  official table. It stays out of the repository.

## Keep in mind
- The published curve belongs to a rod of 2.80 mm, our rod has 3.0 mm. The note must say so.
- The published curve is a simulation too. Agreement means that two codes agree.

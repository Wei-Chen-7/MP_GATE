# Status

Last update: 2026-12-26

## Where we are
Stage 0 is done and its check passed: GATE 10.1.2 runs here, 1000 photons asked, 1000 ran.
Pull request of stage 0: https://github.com/Wei-Chen-7/MP_GATE/pull/1
Not finished: the 3 questions below have no answer yet.

1. In figures/stage0.png, what happened to photon 1 at each corner and at the end? And to
   photon 2?
2. Why are the grey dots dense in the middle and rare outside? Give two reasons.
3. The same seed gives exactly the same run. In stage 3 we make 8 runs. If all 8 had the
   same seed, how large would the error bar be, and why would it be wrong?

## Next step
Stage 1 (by Jan 3). The student starts, on paper, without opening ANSWERS.md:
- What fraction of the photons leaves the ball without touching anything?
- What is D(r) very close to the source, written with mu_en?

Then we note the predictions in LOG.md, and only then we run.

## What blocks us
- `main` exists now, but it was not the default branch on GitHub when this was written.
  Claude may not change repository settings, so the student does it: Settings, then
  "Default branch", choose `main`, Update. Until then a new session starts from the old
  working branch. Every new session: check this first.
- Before stage 2: the PDF of TG-43U1 (https://doi.org/10.1118/1.1646040), to check the
  photon energies. It stays out of the repository.

## Keep in mind
- The published curve belongs to a rod of 2.80 mm, our rod has 3.0 mm. The note must say so.
- The facts in CLAUDE.md come from another session. We check each one when we use it.
  Checked so far: setup.sh, cern.ch, `number_of_primaries`, the default of `hit_type`, and
  that no electron is followed with these cuts.

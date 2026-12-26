# Answers for Claude. The student predicts first.
The numbers come from test runs of another Claude session on 26 Dec 2026, unless a
source is given.

Stage 1 (30 keV, 1e6 photons, ball of 15 cm)
- NIST: mu/rho = 0.3756, mu_en/rho = 0.1557 cm^2/g. Close to the source,
  D 4 pi r^2 rho / (N E) goes to mu_en.
- 98.21 % of the energy stays in the water, 1.79 % escapes.
- Untouched photons: 0.343 +- 0.006 %; exp(-0.3756 x 15) = 0.357 %. So mu comes out
  0.7 +- 0.3 % above NIST: Geant4 uses another cross-section library.
- Trap: 0.61 % leave with their full 30 keV. Rayleigh scattering changes the direction
  and keeps the energy. "Untouched" needs full energy AND a radial direction.
- D r^2 first rises above exp(-mu r) because scattered photons add dose.

Stages 2 and 3 (difference from the published curve in %, g_L = 1 at 1 cm)
- r in cm:                        0.5    1.5     2      3      4      5
- 3 runs of 8e6 photons:         +0.6   +0.7   +0.3   -0.2   -2.1   -1.0
- 8 runs of 8e6 (94 s, 4 cores): +1.0   +0.7   -0.3   -0.7   -1.4   -1.9
- Statistical error of g_L with 8 runs: at most 0.7 %. If all points lie too low or too
  high together, look at the noise of the point at 1 cm: it scales the whole curve.
- The formula on the Carleton page is
  g = (a0/r^2 + a1/r + a2 + a3 r + a4 r^2 + a5 r^3) exp(-a6 r) with a0 to a6 =
  5.9638e-4, -1.3360e-2, 1.1634, 0.40710, -5.5487e-3, 1.7421e-3, 0.44080.

Stage 4 (same radii)
- (a) hit_type "random":         +32.9  -14.6  -22.9  -30.9  -36.0  -37.6
  A photon crosses many voxels between two hits. "random" puts the energy anywhere on
  that way; "post" puts it where the hit happened.
- (b) fluorescence off:           -0.3   +4.4   +6.7  +10.7  +14.2  +15.6
  Without the soft silver x rays (22 and 25 keV) the beam is harder on average, so the
  dose falls more slowly.
- (c) about 0.3 % at 0.5 cm, less further out.
- (d) to (f): not run. The dose rate constant is not a target of this project; published
  values run from 0.924 to 0.971 cGy/(h U).

If we are stuck for more than an hour: the student has working reference scripts
(seed.py and gl.py, in the project document). Ask for them then, not earlier.

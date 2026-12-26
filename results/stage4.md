# Stage 4: change one thing at a time

Written by stage4.py. The predictions are entered in that file, and in LOG.md.

| | change | my prediction: sign and size |
|---|---|---|
| a | hit_type "random" instead of "post" | (not given yet) |
| b | fluorescence off | (not given yet) |
| c | L = 2.80 mm in the analysis | (not given yet) |
| d | real 6711 geometry, L = 2.80 mm | (not given yet) |
| e | Penelope physics list | (not given yet) |
| f | water ball of 30 cm, not 15 cm | (not given yet) |
| g | source on 16 lines around the rod | (none: test of our method) |

<details>
<summary>Results. Open them only after the predictions.</summary>

Change of g_L in percent, 32 runs of 8e6 photons with and 32 without the change.

| | change | 0.5 cm | 1.5 cm | 2 cm | 3 cm | 4 cm | 5 cm |
|---|---|---|---|---|---|---|---|
| a | hit_type "random" instead of "post" | +33.4 ± 0.3 | -14.3 ± 0.3 | -22.0 ± 0.3 | -29.9 ± 0.2 | -33.7 ± 0.3 | -35.9 ± 0.3 |
| b | fluorescence off | -2.5 ± 0.3 | +3.1 ± 0.5 | +5.2 ± 0.4 | +9.8 ± 0.4 | +12.9 ± 0.4 | +16.2 ± 0.4 |
| c | L = 2.80 mm in the analysis | -0.3 ± 0.0 | +0.1 ± 0.0 | +0.1 ± 0.0 | +0.1 ± 0.0 | +0.1 ± 0.0 | +0.1 ± 0.0 |
| d | real 6711 geometry, L = 2.80 mm | -1.2 ± 0.3 | +0.2 ± 0.5 | +0.0 ± 0.4 | +0.3 ± 0.6 | +0.8 ± 0.4 | +1.0 ± 0.5 |
| e | Penelope physics list | +0.2 ± 0.3 | +0.5 ± 0.4 | +0.5 ± 0.4 | +0.9 ± 0.5 | +1.8 ± 0.4 | +1.7 ± 0.4 |
| f | water ball of 30 cm, not 15 cm | -0.1 ± 0.1 | -0.0 ± 0.1 | -0.0 ± 0.1 | +0.0 ± 0.1 | -0.0 ± 0.1 | -0.2 ± 0.1 |
| g | source on 16 lines around the rod | +0.2 ± 0.3 | -0.1 ± 0.4 | -0.0 ± 0.4 | -0.4 ± 0.4 | +0.2 ± 0.4 | -0.3 ± 0.5 |

Distance to the published curve in percent, 32 runs each.

| seed | 0.5 cm | 1.5 cm | 2 cm | 3 cm | 4 cm | 5 cm |
|---|---|---|---|---|---|---|
| seed of the plan | +0.6 ± 0.2 | -0.1 ± 0.3 | -0.3 ± 0.3 | -0.9 ± 0.3 | -1.7 ± 0.3 | -2.1 ± 0.3 |
| the same, source on 16 lines | +0.8 ± 0.2 | -0.2 ± 0.3 | -0.3 ± 0.3 | -1.3 ± 0.2 | -1.5 ± 0.3 | -2.4 ± 0.4 |
| real 6711 geometry, L = 2.80 mm | -0.6 ± 0.3 | +0.1 ± 0.3 | -0.3 ± 0.4 | -0.7 ± 0.4 | -0.9 ± 0.3 | -1.1 ± 0.3 |

</details>

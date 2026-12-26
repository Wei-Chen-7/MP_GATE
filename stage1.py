"""Stage 1: a case with a known answer.

1e6 photons of 30 keV start in the centre of a ball of water (radius 15 cm).
Checks:
(a) energy left in the water + energy that escaped = energy sent in;
(b) the photons that touched nothing give mu within 2 % of the NIST value;
(c) a plot of D r^2 against r, next to exp(-mu r).

Run it from the repository folder:  venv/bin/python stage1.py
It writes results/stage1.json, results/stage1_dose.csv and figures/stage1.png.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import opengate as gate
import uproot

N_PHOTONS = 1_000_000
ENERGY_KEV = 30.0
BALL_CM = 15.0  # radius of the water ball
SEED = 11

# NIST, liquid water, 30 keV: mass coefficients in cm^2/g. The density is 1 g/cm^3,
# so the same numbers are mu and mu_en in 1/cm.
# https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/water.html
MU_NIST = 0.3756
MU_EN_NIST = 0.1557

cm = gate.g4_units.cm
mm = gate.g4_units.mm
um = gate.g4_units.um
keV = gate.g4_units.keV

# ---------------------------------------------------------------- simulation
sim = gate.Simulation()
sim.random_seed = SEED
sim.output_dir = "output"

sim.world.size = [40 * cm, 40 * cm, 40 * cm]
sim.world.material = "G4_Galactic"  # vacuum
ball = sim.add_volume("Sphere", "ball")
ball.rmax = BALL_CM * cm
ball.material = "G4_WATER"

sim.physics_manager.physics_list_name = "G4EmLivermorePhysics"
sim.physics_manager.global_production_cuts.gamma = 1 * um
sim.physics_manager.global_production_cuts.electron = 1 * mm

source = sim.add_source("GenericSource", "source")
source.particle = "gamma"
source.energy.mono = ENERGY_KEV * keV
source.position.type = "point"
source.direction.type = "iso"
source.number_of_primaries = N_PHOTONS

# Two separate records, so that check (a) compares two independent sums.
inside = sim.add_actor("PhaseSpaceActor", "inside")  # every step in the water
inside.attached_to = "ball"
inside.steps_to_store = "all"
inside.attributes = ["EventID", "PostPosition", "TotalEnergyDeposit"]
inside.output_filename = "stage1_inside.root"
escaped = sim.add_actor("PhaseSpaceActor", "escaped")  # photons that leave the ball
escaped.attached_to = "ball"
escaped.steps_to_store = "exiting"
escaped.attributes = ["PostPosition", "PostDirection", "PostKineticEnergy"]
escaped.output_filename = "stage1_escaped.root"

sim.run()

# ------------------------------------------------------------------- reading
steps = uproot.open("output/stage1_inside.root")["inside"].arrays(library="np")
left = steps["TotalEnergyDeposit"] / keV
r = np.sqrt(sum(steps[f"PostPosition_{axis}"] ** 2 for axis in "XYZ")) / cm
photon = steps["EventID"]

out = uproot.open("output/stage1_escaped.root")["escaped"].arrays(library="np")
out_energy = out["PostKineticEnergy"] / keV
position = np.stack([out[f"PostPosition_{axis}"] for axis in "XYZ"], axis=1)
direction = np.stack([out[f"PostDirection_{axis}"] for axis in "XYZ"], axis=1)

# ---------------------------------------------------- (a) is any energy lost?
sent = N_PHOTONS * ENERGY_KEV
balance = (left.sum() + out_energy.sum()) / sent
check_a = abs(balance - 1) < 1e-6

# ------------------------------------------------ (b) photons that touched nothing
# Such a photon comes straight from the centre: at the wall it still has its full
# energy AND it flies exactly outwards, along the radius.
outwards = (position * direction).sum(axis=1) / np.linalg.norm(position, axis=1)
untouched = (out_energy > ENERGY_KEV - 1e-6) & (outwards > 1 - 1e-9)
n_untouched = int(untouched.sum())
fraction = n_untouched / N_PHOTONS
mu = -np.log(fraction) / BALL_CM  # from fraction = exp(-mu R)
mu_error = 1 / (np.sqrt(n_untouched) * BALL_CM)  # counting error sqrt(n), carried to mu
check_b = abs(mu / MU_NIST - 1) < 0.02

# ------------------------------------------------------- (c) dose against radius
# The energy left between r and r + dr is dE = D * rho * 4 pi r^2 dr. So dE/dr, divided by
# the energy sent in, is 4 pi rho r^2 D / (N E): this is "D r^2", without a free scale.
# Error bars: 10 groups of photons, spread between the groups / sqrt(10).
edges = np.linspace(0, BALL_CM, 76)  # shells of 2 mm
width = edges[1] - edges[0]
middle = (edges[:-1] + edges[1:]) / 2
N_GROUPS = 10
group = photon * N_GROUPS // N_PHOTONS
groups = np.array([
    np.histogram(r[group == k], bins=edges, weights=left[group == k])[0]
    for k in range(N_GROUPS)
]) / (sent / N_GROUPS) / width
dose_r2 = groups.mean(axis=0)
dose_r2_error = groups.std(axis=0, ddof=1) / np.sqrt(N_GROUPS)

result = {
    "photons": N_PHOTONS,
    "random_seed": SEED,
    "energy_sent_keV": sent,
    "energy_left_in_water_keV": round(float(left.sum()), 3),
    "energy_escaped_keV": round(float(out_energy.sum()), 3),
    "left_plus_escaped_over_sent": round(float(balance), 9),
    "escaped_fraction_of_energy": round(float(out_energy.sum() / sent), 6),
    "check_a_energy_balance": bool(check_a),
    "photons_untouched": n_untouched,
    "fraction_untouched": fraction,
    "fraction_untouched_from_NIST_mu": round(float(np.exp(-MU_NIST * BALL_CM)), 6),
    "mu_per_cm": round(float(mu), 5),
    "mu_error_per_cm": round(float(mu_error), 5),
    "mu_NIST_per_cm": MU_NIST,
    "mu_over_NIST": round(float(mu / MU_NIST), 4),
    "check_b_mu_within_2_percent": bool(check_b),
    "first_shell_4pi_rho_r2_D_over_NE_per_cm": round(float(dose_r2[0]), 5),
    "first_shell_error_per_cm": round(float(dose_r2_error[0]), 5),
    "mu_en_NIST_per_cm": MU_EN_NIST,
}
Path("results").mkdir(exist_ok=True)
Path("results/stage1.json").write_text(json.dumps(result, indent=2) + "\n")
np.savetxt("results/stage1_dose.csv",
           np.column_stack([middle, dose_r2, dose_r2_error, MU_EN_NIST * np.exp(-MU_NIST * middle)]),
           delimiter=",", fmt="%.6g", comments="",
           header="r_cm,4pi_rho_r2_D_over_NE_per_cm,error_per_cm,mu_en_exp_minus_mu_r_per_cm")

fig, ax = plt.subplots(figsize=(6.4, 4.8), layout="constrained")
ax.errorbar(middle, dose_r2, dose_r2_error, fmt="o", color="#257de0", markersize=3.5,
            linewidth=1, label="simulation")
line = np.linspace(0, BALL_CM, 200)
ax.plot(line, MU_EN_NIST * np.exp(-MU_NIST * line), color="#f47230", linewidth=2,
        label=r"$\mu_{en}\, e^{-\mu r}$, NIST values")
ax.set(yscale="log", xlim=(0, BALL_CM), xlabel="r (cm)", ylabel=r"$4\pi\rho\, r^2 D(r)\, /\, (N E)$   (1/cm)",
       title="Point source of 30 keV photons in a water ball")
ax.legend()
Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/stage1.png", dpi=200)

print("check (a), energy balance:", "passed" if check_a else "FAILED")
print("check (b), mu within 2 % of NIST:", "passed" if check_b else "FAILED")
print("check (c): look at figures/stage1.png")
if not (check_a and check_b):
    raise SystemExit("a check of stage 1 failed")

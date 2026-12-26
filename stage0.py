"""Stage 0: does GATE 10 run on this machine?

1000 photons of 30 keV start in the centre of a box of water.
Check: no error, and the statistics actor says that 1000 photons ran.

Run it from the repository folder:  venv/bin/python stage0.py
It writes results/stage0.json and figures/stage0.png.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import opengate as gate
import uproot

N_PHOTONS = 1000
ENERGY_KEV = 30
BOX_CM = 30  # side of the water box
SEED = 1  # same seed, same random numbers: the run can be repeated exactly

# GATE has its own unit system: multiply to go in, divide to come out.
cm = gate.g4_units.cm
mm = gate.g4_units.mm
um = gate.g4_units.um
keV = gate.g4_units.keV

sim = gate.Simulation()
sim.random_seed = SEED
sim.output_dir = "output"

# 1. Geometry: a box of water in the middle of an empty world.
sim.world.size = [50 * cm, 50 * cm, 50 * cm]
sim.world.material = "G4_Galactic"  # Geant4's name for vacuum
water = sim.add_volume("Box", "water")
water.size = [BOX_CM * cm, BOX_CM * cm, BOX_CM * cm]
water.material = "G4_WATER"

# 2. Physics: the same settings as in the plan (CLAUDE.md, "Facts").
# A new particle that would travel less than its cut is not followed:
# its energy stays where it was made.
sim.physics_manager.physics_list_name = "G4EmLivermorePhysics"
sim.physics_manager.global_production_cuts.gamma = 1 * um
sim.physics_manager.global_production_cuts.electron = 1 * mm

# 3. Source: photons from one point, the same energy, in all directions.
source = sim.add_source("GenericSource", "source")
source.particle = "gamma"
source.energy.mono = ENERGY_KEV * keV
source.position.type = "point"
source.direction.type = "iso"
source.number_of_primaries = N_PHOTONS

# 4. What we record. An "actor" is a helper that watches the run.
# The first one only counts. The second one writes down every step in the water.
stats = sim.add_actor("SimulationStatisticsActor", "stats")
stats.track_types_flag = True
steps = sim.add_actor("PhaseSpaceActor", "steps")
steps.attached_to = "water"
steps.steps_to_store = "all"
steps.attributes = ["EventID", "PostPosition", "TotalEnergyDeposit"]
steps.output_filename = "stage0_steps.root"

# 5. Run.
sim.run()

# 6. Check.
counts = stats.counts
if counts.events != N_PHOTONS:
    raise SystemExit(f"FAILED: asked for {N_PHOTONS} photons, {counts.events} ran")
print(f"OK: {counts.events} photons ran")

# 7. Save the numbers.
result = {
    "photons_asked": N_PHOTONS,
    "photons_run": int(counts.events),
    "tracks": int(counts.tracks),
    "tracks_by_particle": {name: int(n) for name, n in counts.track_types.items()},
    "steps": int(counts.steps),
    "random_seed": SEED,
}
Path("results").mkdir(exist_ok=True)
Path("results/stage0.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))

# 8. Figure: the box seen from the side (x to the right, z up, y into the page).
# Grey: every place where energy was left. Colour: the paths of the first 3 photons.
table = uproot.open("output/stage0_steps.root")["steps"].arrays(library="np")
x = table["PostPosition_X"] / cm  # "Post" is the end of a step
z = table["PostPosition_Z"] / cm
left_energy = table["TotalEnergyDeposit"] > 0

fig, ax = plt.subplots(figsize=(6, 6.8), layout="constrained")
ax.scatter(x[left_energy], z[left_energy], s=5, color="0.72", linewidths=0,
           label="energy left in the water")
for photon, colour in enumerate(["#257de0", "#f47230", "#00b894"]):
    path = table["EventID"] == photon
    ax.plot([0, *x[path]], [0, *z[path]], "-o", color=colour, linewidth=1.6,
            markersize=4, label=f"path of photon {photon + 1}")
half = BOX_CM / 2
ax.set(xlim=(-half, half), ylim=(-half, half), aspect="equal",
       xlabel="x (cm)", ylabel="z (cm)",
       title=f"{N_PHOTONS} photons of {ENERGY_KEV} keV in a box of water")
fig.legend(loc="outside lower center", ncols=2)  # below the plot: it hides no point
Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/stage0.png", dpi=200)

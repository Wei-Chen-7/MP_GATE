"""One run of the I-125 seed in a ball of water.

    venv/bin/python seed.py --run 1                        the seed of the plan
    venv/bin/python seed.py --run 1 --variant ball_30cm    one thing changed (stage 4)

The number of the run is also its random seed. A full run has 8e6 photons. The result is one
small table, results/runs/<variant>/<run>.csv: the mean of D / G_L at 46 radii, per photon,
in keV cm^2 / g. It does not contain g_L yet. For a quick test add  --photons 1e5 ; that table
goes to output/test_runs.
"""

import argparse
from pathlib import Path

import itk
import numpy as np
import opengate as gate

from geometry import add_real_seed, add_simple_seed
from tg43 import RADII_CM, mean_dose_over_G

# The settings of the plan. A variant changes exactly one of them.
BASE = {
    "seed": "simple",
    "hit_type": "post",
    "fluorescence": True,
    "physics_list": "G4EmLivermorePhysics",
    "ball_cm": 15,
    "source_lines": 1,
}
VARIANTS = {
    "base": {},
    "hit_random": {"hit_type": "random"},
    "no_fluorescence": {"fluorescence": False},
    "real_6711": {"seed": "real"},
    "penelope": {"physics_list": "G4EmPenelopePhysics"},
    "ball_30cm": {"ball_cm": 30},
    "source_ring": {"source_lines": 16},
}

# Photons of I-125: energy in keV and photons per decay. Seltzer et al. (NIST), J. Res.
# Natl. Inst. Stand. Technol. 108, 337 (2003), table 5, https://doi.org/10.6028/jres.108.030
ENERGIES_KEV = [27.202, 27.472, 30.98, 31.71, 35.492]
INTENSITIES = [0.406, 0.757, 0.202, 0.0439, 0.0668]

VOXEL_CM = 0.05
GRID = [244, 244, 24]  # voxels in x, y, z
FULL_RUN = 8_000_000  # photons

parser = argparse.ArgumentParser()
parser.add_argument("--run", type=int, required=True)
parser.add_argument("--variant", choices=VARIANTS, default="base")
parser.add_argument("--photons", type=float, default=FULL_RUN)
args = parser.parse_args()
settings = BASE | VARIANTS[args.variant]

cm = gate.g4_units.cm
mm = gate.g4_units.mm
um = gate.g4_units.um
keV = gate.g4_units.keV

sim = gate.Simulation()
sim.random_seed = args.run
sim.output_dir = "output"

# Geometry: the seed in the centre of a ball of water, vacuum outside.
sim.world.size = [2.2 * settings["ball_cm"] * cm] * 3
sim.world.material = "G4_Galactic"
ball = sim.add_volume("Sphere", "ball")
ball.rmax = settings["ball_cm"] * cm
ball.material = "G4_WATER"
if settings["seed"] == "simple":
    source_pieces = add_simple_seed(sim, "ball", settings["source_lines"])
else:
    source_pieces = add_real_seed(sim, "ball")

# Physics.
physics = sim.physics_manager
physics.physics_list_name = settings["physics_list"]
physics.global_production_cuts.gamma = 1 * um
physics.global_production_cuts.electron = 1 * mm
physics.em_parameters.fluo = settings["fluorescence"]
physics.em_parameters.auger = False
physics.em_parameters.pixe = False
physics.em_switches_world.deex = settings["fluorescence"]
physics.em_switches_world.auger = False
physics.em_switches_world.pixe = False

# Source: photons in all directions, with the lines of I-125.
n_photons = 0
for number, piece in enumerate(source_pieces):
    source = sim.add_source("GenericSource", f"photons_{number}")
    source.particle = "gamma"
    source.position.update(piece["position"])
    source.direction.type = "iso"
    source.energy.type = "spectrum_discrete"
    source.energy.spectrum_energies = [energy * keV for energy in ENERGIES_KEV]
    source.energy.spectrum_weights = INTENSITIES
    source.number_of_primaries = round(piece["share"] * args.photons)
    n_photons += source.number_of_primaries

# What we record: the energy left in every voxel of a flat grid around the seed.
dose = sim.add_actor("DoseActor", "dose")
dose.attached_to = "ball"
dose.size = GRID
dose.spacing = [VOXEL_CM * cm] * 3
dose.hit_type = settings["hit_type"]
stats = sim.add_actor("SimulationStatisticsActor", "stats")

sim.run()
if stats.counts.events != n_photons:
    raise SystemExit(f"asked for {n_photons} photons, {stats.counts.events} ran")

# Dose per photon in keV/g. All voxels that we use hold water, 1 g/cm^3.
energy_left = itk.array_from_image(dose.edep.image) / keV  # axes: z, y, x
dose_per_photon = energy_left / VOXEL_CM**3 / n_photons
table = np.column_stack([
    RADII_CM,
    mean_dose_over_G(dose_per_photon, VOXEL_CM, L=0.30),
    mean_dose_over_G(dose_per_photon, VOXEL_CM, L=0.28),
])
# Only full runs go to results/. A quick test with fewer photons must not overwrite them.
folder = Path("results/runs" if args.photons == FULL_RUN else "output/test_runs") / args.variant
folder.mkdir(parents=True, exist_ok=True)
np.savetxt(folder / f"{args.run:02d}.csv", table, delimiter=",", comments="",
           fmt=["%.1f", "%.6e", "%.6e"],
           header="r_cm,D_over_G_for_L_3.0mm,D_over_G_for_L_2.8mm")
print(f"{args.variant}, run {args.run}: {n_photons} photons done")

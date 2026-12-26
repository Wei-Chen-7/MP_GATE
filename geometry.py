"""The seed: its volumes and the places where its photons start. All lengths in mm.

[ME] The plan says that the student draws the seed and writes this code first. On
2026-12-26 the student asked for the whole project in one run, so this version was
written by Claude. The student's own version is still to come.

Each function adds the volumes and returns a list of source pieces. "share" is the part
of all photons that starts in this piece.
"""

import numpy as np
import opengate as gate
from scipy.spatial.transform import Rotation

mm = gate.g4_units.mm


def add_cylinder(sim, name, mother, material, radius, half_length, inner_radius=0, z=0):
    cylinder = sim.add_volume("Tubs", name)
    cylinder.mother = mother
    cylinder.material = material
    cylinder.rmin = inner_radius * mm
    cylinder.rmax = radius * mm
    cylinder.dz = half_length * mm  # dz is HALF the length
    cylinder.translation = [0, 0, z * mm]


def add_simple_seed(sim, mother, n_lines=1):
    """The seed of the plan: three cylinders, one inside the other."""
    add_cylinder(sim, "capsule", mother, "G4_Ti", radius=0.40, half_length=2.25)
    add_cylinder(sim, "gas", "capsule", "G4_AIR", radius=0.35, half_length=1.85)
    add_cylinder(sim, "rod", "gas", "G4_Ag", radius=0.25, half_length=1.50)
    # The source is a line beside the rod, 0.0015 mm outside the silver. The plan has one
    # line. That should be enough, because we average the dose over the whole ring around
    # the seed. Stage 4 tests it with 16 lines, spread evenly around the rod.
    pieces = []
    for number in range(n_lines):
        angle = 2 * np.pi * number / n_lines
        place = [0.2515 * np.cos(angle) * mm, 0.2515 * np.sin(angle) * mm, 0]
        # A box takes FULL lengths. Trap in GATE 10.1.2: a "cylinder" source with radius 0
        # gives a point, not a line, and no error message.
        line = {"type": "box", "size": [0, 0, 3.00 * mm], "translation": place}
        pieces.append({"share": 1 / n_lines, "position": line})
    return pieces


def add_real_seed(sim, mother):
    """The 6711 of the Carleton page (used in stage 4 only).

    https://physics.carleton.ca/clrp/seed_database/I125/OncoSeed_6711
    Titanium tube 3.75 mm long, outer radius 0.40, wall 0.07, with a half ball on each
    end. Silver rod 2.80 mm long, radius 0.25; its ends are cut at 45 degrees down to a
    radius of 0.175. A radioactive layer of AgI and AgBr, 0.00175 thick, covers the rod.
    The page does not name the gas inside; we take air.
    """
    layer = 0.00175
    gram_per_cm3 = gate.g4_units.g / gate.g4_units.cm3
    # 2.5 AgI to 1 AgBr: 7 silver, 5 iodine and 2 bromine atoms.
    sim.volume_manager.material_database.add_material_nb_atoms(
        "SilverHalide", ["Ag", "I", "Br"], [7, 5, 2], 6.2 * gram_per_cm3)

    add_cylinder(sim, "tube", mother, "G4_Ti", radius=0.40, half_length=1.875, inner_radius=0.33)
    add_cylinder(sim, "gas", mother, "G4_AIR", radius=0.33, half_length=1.875)
    for name, side in [("top", 1), ("bottom", -1)]:
        weld = sim.add_volume("Sphere", f"weld_{name}")
        weld.mother = mother
        weld.material = "G4_Ti"
        weld.rmax = 0.40 * mm
        weld.stheta = (0 if side == 1 else 90) * gate.g4_units.deg  # upper or lower half
        weld.dtheta = 90 * gate.g4_units.deg
        weld.translation = [0, 0, side * 1.875 * mm]

    # The rod in three parts: a straight middle and two cut ends. The layer is a slightly
    # larger body of the same shape, with the silver inside it. On the 45 degree cut, a layer
    # of this thickness needs a radius that is larger by thickness * sqrt(2).
    add_cylinder(sim, "layer_middle", "gas", "SilverHalide", radius=0.25 + layer, half_length=1.325)
    add_cylinder(sim, "rod_middle", "layer_middle", "G4_Ag", radius=0.25, half_length=1.325)
    for name, side in [("top", 1), ("bottom", -1)]:
        for body, inside, material, wide, narrow, z_end in [
            ("layer", "gas", "SilverHalide", 0.25 + layer * np.sqrt(2),
             0.175 + layer * (np.sqrt(2) - 1), 1.40 + layer),
            ("rod", f"layer_{name}", "G4_Ag", 0.25, 0.175, 1.40),
        ]:
            cone = sim.add_volume("Cons", f"{body}_{name}")
            cone.mother = inside
            cone.material = material
            cone.rmin1 = cone.rmin2 = 0
            cone.sphi, cone.dphi = 0, 360 * gate.g4_units.deg  # a full turn; the default is less
            # radius 1 is at the lower end, radius 2 at the upper end
            cone.rmax1, cone.rmax2 = (wide * mm, narrow * mm) if side == 1 else (narrow * mm, wide * mm)
            cone.dz = (z_end - 1.325) / 2 * mm
            # A daughter is placed relative to the centre of its mother.
            shift = 0 if body == "layer" else -layer / 2
            centre = (1.325 + z_end) / 2 if body == "layer" else 0
            cone.translation = [0, 0, side * (centre + shift) * mm]

    # The photons start inside the layer. Shares: the areas of side, cut and end faces. Side
    # and cut are lines on one side of the rod, like in the simple seed.
    cut_length = 0.075 * np.sqrt(2)
    areas = {"side": 2 * np.pi * 0.25 * 2.65,
             "cut": np.pi * (0.25 + 0.175) * cut_length,
             "end": np.pi * 0.175**2}
    total = areas["side"] + 2 * areas["cut"] + 2 * areas["end"]
    pieces = [{"share": areas["side"] / total,
               "position": {"type": "box", "size": [layer * mm, 0, 2.65 * mm],
                            "translation": [(0.25 + layer / 2) * mm, 0, 0]}}]
    out = layer / 2 / np.sqrt(2)  # to the middle of the layer, at 45 degrees
    for side in (1, -1):
        pieces.append({"share": areas["cut"] / total,
                       "position": {"type": "box", "size": [0, 0, cut_length * mm],
                                    "rotation": Rotation.from_euler("y", -side * 45, degrees=True).as_matrix(),
                                    "translation": [(0.2125 + out) * mm, 0, side * (1.3625 + out) * mm]}})
        pieces.append({"share": areas["end"] / total,
                       "position": {"type": "cylinder", "radius": 0.175 * mm, "dz": layer / 2 * mm,
                                    "translation": [0, 0, side * (1.40 + layer / 2) * mm]}})
    return pieces

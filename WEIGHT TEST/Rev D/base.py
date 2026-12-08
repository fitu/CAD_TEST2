"""Steel base and rubber pads for one standalone Rev D support."""
import cadquery as cq

BENCH_Z = -243.5
PAD_THICKNESS = 4
PLATE_THICKNESS = 12
PLATE_BOTTOM_Z = BENCH_Z + PAD_THICKNESS
PLATE_TOP_Z = PLATE_BOTTOM_Z + PLATE_THICKNESS
PLATE_X = 300
PLATE_Y = 220
CORNER_RADIUS = 8
PAD_SIZE = 45
PAD_X = 122.5
PAD_Y = 82.5
MOUNT_X = 38
MOUNT_Y = 90
TAP_DRILL = 5.0

STEEL_DENSITY_KG_MM3 = 7.85e-6
STANDARD_GRAVITY = 9.80665


def base_plate():
    """Fabrication geometry at the origin with an M6 x 1 tap-drill representation."""
    plate = (
        cq.Workplane("XY")
        .box(PLATE_X, PLATE_Y, PLATE_THICKNESS, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_RADIUS)
    )
    return (
        plate.faces(">Z")
        .workplane()
        .pushPoints(((-MOUNT_X, MOUNT_Y), (MOUNT_X, MOUNT_Y)))
        .hole(TAP_DRILL)
    )


def rubber_pad():
    """One cut 45×45×4 pad. Mount four to the underside of each plate."""
    return cq.Workplane("XY").box(
        PAD_SIZE, PAD_SIZE, PAD_THICKNESS, centered=(True, True, False)
    )


def make_base(station, orient):
    """Return positioned steel and rubber for the positive-Y stand.

    A positive orientation places the plate inboard of its holes. A negative
    orientation places the plate outboard of its holes.
    """
    if orient not in (-1, 1):
        raise ValueError("Base orientation must be −1 (holes inboard) or +1 (holes outboard).")

    center_y = station - orient * MOUNT_Y
    plate = base_plate()
    if orient < 0:
        plate = plate.rotate((0, 0, 0), (0, 0, 1), 180)
    parts = [("steel_base", plate.translate((0, center_y, PLATE_BOTTOM_Z)), "metal")]

    pad = rubber_pad()
    for side, x in (("left", -PAD_X), ("right", PAD_X)):
        for end, y in (("inboard", -PAD_Y), ("outboard", PAD_Y)):
            parts.append((
                f"pad_{side}_{end}",
                pad.translate((x, center_y + y, BENCH_Z)),
                "rubber",
            ))
    return parts


def stability(journal_z, upper_mass_kg=0.0, upper_y_mm=MOUNT_Y):
    """Estimate quasi-static tipping thresholds for a level, flat bench.

    The base is centered in X. Upper mass is treated as symmetric in X and
    its Y center is specified relative to the plate center. Report each axis
    separately using the conservative pad-center support polygon and the
    nominal full-contact pad footprint. Sliding depends on bench friction.
    """
    plate_mass_kg = base_plate().val().Volume() * STEEL_DENSITY_KG_MM3
    total_mass_kg = plate_mass_kg + upper_mass_kg
    center_y_mm = upper_mass_kg * upper_y_mm / total_mass_kg
    load_height_mm = journal_z - BENCH_Z
    scale = total_mass_kg * STANDARD_GRAVITY / load_height_mm
    full_pad_half = PAD_SIZE / 2
    return {
        "plate_mass_kg": plate_mass_kg,
        "total_mass_kg": total_mass_kg,
        "center_y_mm": center_y_mm,
        "load_height_mm": load_height_mm,
        "center_polygon_x_tip_n": scale * PAD_X,
        "center_polygon_y_tip_n": scale * (PAD_Y - abs(center_y_mm)),
        "full_footprint_x_tip_n": scale * (PAD_X + full_pad_half),
        "full_footprint_y_tip_n": scale * (PAD_Y + full_pad_half - abs(center_y_mm)),
    }

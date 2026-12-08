"""Freestanding hand-adjustable frame for Rev C, coordinates in mm."""
import cadquery as cq

BENCH_Z = -243.5
PAD_X = 40
PAD_Y = 60
PAD_THICKNESS = 4
RAIL_BOTTOM = BENCH_Z + PAD_THICKNESS
PROFILE_TOP = RAIL_BOTTOM + 40
RAIL_X = 165
RAIL_LENGTH = 860
PAD_STATION = 400
BEAM_LENGTH = 290
PLATE_THICKNESS = 5

# Right-hand plate at the positive guide station; its mirror fits each corner.
PLATE_OUTLINE = ((103, -10), (153, -10), (153, -57),
                 (177, -57), (177, 10), (103, 10))
RAIL_HOLES = ((165, -42), (165, -18))
BEAM_HOLES = ((112, 0), (132, 0))


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane("XY").box(x, y, z).translate(center)


def cylinder(d, length, z=0):
    return cq.Workplane("XY", origin=(0, 0, z)).circle(d / 2).extrude(length)


def joining_plate():
    plate = cq.Workplane("XY").polyline(PLATE_OUTLINE).close().extrude(PLATE_THICKNESS)
    for x, y in RAIL_HOLES + BEAM_HOLES:
        plate = plate.cut(cylinder(5.5, PLATE_THICKNESS).translate((x, y, 0)))
    return plate


def metal_parts():
    """Flat part stock for STEP and drawing exports."""
    plate = joining_plate().translate((-103, 57, 0))
    return {"frame_joining_plate": plate}


def print_parts():
    """Pads use cut rubber sheet. This subassembly has no printed parts."""
    return {}


def side_rail(x):
    # A representative top T-slot provides the fastener interface. The rest
    # of the profile is a clearance envelope, not a vendor-specific section.
    rail = box(40, RAIL_LENGTH, 40, (x, 0, RAIL_BOTTOM + 20))
    mouth = box(8.2, RAIL_LENGTH, 2, (x, 0, PROFILE_TOP - 1))
    channel = box(16, RAIL_LENGTH, 4.2, (x, 0, PROFILE_TOP - 4.1))
    return rail.cut(mouth).cut(channel)


def crossbeam(station):
    beam = box(BEAM_LENGTH, 20, 40, (0, station, RAIL_BOTTOM + 20))
    mouth = box(BEAM_LENGTH, 6.2, 2, (0, station, PROFILE_TOP - 1))
    channel = box(BEAM_LENGTH, 12, 4.2, (0, station, PROFILE_TOP - 4.1))
    return beam.cut(mouth).cut(channel)


def fastener(crossbeam_joint):
    # Fastener envelopes represent M5 ×12 button-head, washer and drop-in nut.
    z = PROFILE_TOP + PLATE_THICKNESS
    washer = cylinder(10, 1, z).cut(cylinder(5.3, 1, z))
    screw = cylinder(5, 12, z + 1 - 12).union(cylinder(9.5, 2.8, z + 1))
    if crossbeam_joint:
        nut = box(12, 10, 4, (0, 0, PROFILE_TOP - 4))
    else:
        nut = box(14, 16, 4, (0, 0, PROFILE_TOP - 4))
    nut = nut.cut(cylinder(5.2, 8, PROFILE_TOP - 7))
    return (("bolt", screw), ("washer", washer), ("t_nut", nut))


def make_frame(station):
    """Positioned parts as (assembly label, Workplane, material role)."""
    parts = []
    for side, x in (("left", -RAIL_X), ("right", RAIL_X)):
        parts.append((f"side_rail_{side}", side_rail(x), "metal"))
        for end, y in (("front", -PAD_STATION), ("back", PAD_STATION)):
            pad = box(PAD_X, PAD_Y, PAD_THICKNESS, (x, y, BENCH_Z + PAD_THICKNESS / 2))
            parts.append((f"rubber_pad_{side}_{end}", pad, "rubber"))

    for end, direction in (("front", -1), ("back", 1)):
        y = direction * station
        parts.append((f"crossbeam_{end}", crossbeam(y), "metal"))
        for side, sign_x in (("left", -1), ("right", 1)):
            slug = f"{side}_{end}"
            plate = joining_plate().translate((0, station, PROFILE_TOP))
            if direction < 0:
                plate = plate.mirror("XZ")
            if sign_x < 0:
                plate = plate.mirror("YZ")
            parts.append((f"joining_plate_{slug}", plate, "metal"))
            for i, (x_mount, y_mount) in enumerate(RAIL_HOLES + BEAM_HOLES, start=1):
                for label, shape in fastener(i > len(RAIL_HOLES)):
                    shape = shape.translate((sign_x * x_mount, y + direction * y_mount, 0))
                    parts.append((f"joining_{label}_{slug}_{i}", shape, "hardware"))
    return parts

"""Rev B weight carrier and independent rolling restraints, dimensions in mm."""

import cadquery as cq


STACK_MIN = 12
STACK_MAX = 180
WEIGHT_DIAMETER = 70
POCKET_FLOOR = 14
ROD_SPACING = 96
RAIL_FACE = 55
FOLLOWER_SIZE = 16
FOLLOWER_LEVELS = (38, 88)
FOLLOWER_GAP = 0.30
CATCH_TOP = 1.5
TAB_BOTTOM = 4
POST_X = 180
POST_BOTTOM = -234
POST_LENGTH = 435
ARM_BOLT_PITCH = 32


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane("XY").box(x, y, z).translate(center)


def cylinder(d, h, x=0, y=0, z=0):
    return cq.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(h)


def bore_x(d, length, x=0, y=0, z=0):
    return cylinder(d, length).rotate((0, 0, 0), (0, 1, 0), 90).translate((x, y, z))


def bore_y(d, length, x=0, y=0, z=0):
    return cylinder(d, length).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y, z))


def saddle():
    """The load path from pocket floor to cylinder runs through a single print."""
    cradle = box(68, 62, 40, (0, 0, -10))
    notch = (cq.Workplane("XZ").polyline([(-37,-37), (0,0), (37,-37)])
             .close().extrude(70, both=True))
    cradle = cradle.cut(notch)
    tray = cradle.union(box(88, 110, 10, (0, 0, 9)))
    rim = cylinder(83, 15, z=14).cut(cylinder(72, 15, z=14))
    for angle in (30, 150, 270):
        tap = bore_x(3.3, 8, 34.5, 0, 22).rotate((0,0,0), (0,0,1), angle)
        rim = rim.cut(tap)
    tray = tray.union(rim)
    for direction in (-1, 1):
        tab = box(25, 28, 10, (51.5, 0, 9))
        rib = box(12, 20, 114, (47, 0, 66))
        tab = tab.union(rib)
        for z in (21, 119):
            tab = tab.cut(bore_x(4.0, 5, 48, 0, z))
        if direction == -1:
            tab = tab.mirror("YZ")
        tray = tray.union(tab)
    for y in (-ROD_SPACING/2, ROD_SPACING/2):
        tray = tray.cut(cylinder(5.5, 10, y=y, z=4))
    return tray


def stack_keeper():
    """A hand-tight keeper clamps the stack to its seat using two M5 rods."""
    # The ears clear the pocket rim when the lowest stack is clamped.
    keeper = cq.Workplane("XY", origin=(0, 0, 4)).slot2D(110, 19, 90).extrude(5)
    keeper = keeper.union(cylinder(54, 9))
    for y in (-ROD_SPACING/2, ROD_SPACING/2):
        keeper = keeper.cut(cylinder(5.5, 9, y=y))
    return keeper


def mounting_flange():
    flange = box(8, 36, 42, (156, 0, 0))
    for z in (-ARM_BOLT_PITCH/2, ARM_BOLT_PITCH/2):
        flange = flange.cut(bore_x(6.6, 8, 152, 0, z))
    return flange


def bearing_arm():
    """One horizontal cantilever with a through-axle fork."""
    arm = mounting_flange().union(box(84, 32, 18, (114, 0, 0)))
    for y in (-8.5, 8.5):
        ear = box(23.5, 8, 18, (70.25, y, 0))
        arm = arm.union(ear)
    x = RAIL_FACE + FOLLOWER_GAP + FOLLOWER_SIZE/2
    arm = arm.cut(bore_y(5.3, 30, x, -15, 0))
    return arm


def emergency_catch():
    """Catches a falling carrier and limits its axial drift with side lips."""
    arm = mounting_flange().union(box(103, 40, 17, (106.5, 0, 0)))
    for y in (-17.75, 17.75):
        arm = arm.union(box(18, 4.5, 14, (64, y, 10)))
    return arm


def print_parts():
    return {
        "saddle": saddle(),
        "stack_keeper": stack_keeper(),
        "bearing_arm": bearing_arm(),
        "emergency_catch": emergency_catch(),
    }


def steel_strip():
    strip = box(2, 20, 110, (54, 0, 70))
    for z in (21, 119):
        strip = strip.cut(bore_x(3.3, 2, 53, 0, z))
        countersink = cq.Workplane(obj=cq.Solid.makeCone(
            1.65, 3.15, 1.5, cq.Vector(53.5, 0, z), cq.Vector(1, 0, 0)))
        strip = strip.cut(countersink)
    return strip


def make_carrier(apex, stack_height=165):
    """Return list of (assembly label, positioned Workplane, role)."""
    if not STACK_MIN <= stack_height <= STACK_MAX:
        raise ValueError(f"Stack height must be {STACK_MIN}–{STACK_MAX} mm")
    parts = print_parts()
    items = []

    def put(label, shape, role, z=0, side=1):
        placed = shape if side == 1 else shape.mirror("YZ")
        items.append((label, placed.translate((0, 0, z)), role))

    put("saddle", parts["saddle"], "live", apex)
    keeper_z = apex + POCKET_FLOOR + stack_height
    put("stack_keeper", parts["stack_keeper"], "live", keeper_z)
    put("reference_weight_stack",
        cylinder(WEIGHT_DIAMETER, stack_height, z=apex + POCKET_FLOOR), "reference")

    for end, y in (("front", -ROD_SPACING/2), ("back", ROD_SPACING/2)):
        rod = cylinder(5, 210, y=y, z=apex - 1)
        put(f"rod_{end}", rod, "reference")
        for label, z in (("under", apex - 1), ("above", apex + POCKET_FLOOR),
                         ("keeper", keeper_z + 9)):
            nut = cq.Workplane("XY", origin=(0, y, z)).polygon(6, 9.2).extrude(4)
            nut = nut.cut(cylinder(5, 4, y=y, z=z))
            put(f"rod_nut_{end}_{label}", nut, "reference")

    follower_x = RAIL_FACE + FOLLOWER_GAP + FOLLOWER_SIZE/2
    bearing = (bore_y(FOLLOWER_SIZE, 5, follower_x, -2.5)
               .cut(bore_y(5, 5, follower_x, -2.5)))
    axle = bore_y(5, 35, follower_x, -16.5)
    post = box(40, 40, POST_LENGTH, (POST_X, 0, POST_BOTTOM + POST_LENGTH/2))
    for tag, side in (("right", 1), ("left", -1)):
        put(f"guide_strip_{tag}", steel_strip(), "live", apex, side)
        put(f"antiroll_post_{tag}", post, "post", side=side)
        for level, offset in zip(("lower", "upper"), FOLLOWER_LEVELS):
            slug = f"{tag}_{level}"
            put(f"bearing_arm_{slug}", parts["bearing_arm"], "stationary", apex+offset, side)
            put(f"bearing_{slug}", bearing, "stationary", apex+offset, side)
            put(f"bearing_axle_{slug}", axle, "reference", apex+offset, side)
        put(f"emergency_catch_{tag}", parts["emergency_catch"], "stationary",
            apex + CATCH_TOP - 8.5, side)
    return items

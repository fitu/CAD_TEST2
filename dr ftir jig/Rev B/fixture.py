"""Rev B drop-in axial carriage and swing-away gravity press, in mm."""

from dataclasses import dataclass
from functools import cache
from math import radians, sin, sqrt
from pathlib import Path
import sys

import cadquery as cq

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from geometry import (  # noqa: E402
    BENCH_Z, BLOCK_TOP_Z, CARRIAGE_PLATE_T, RAIL_BASE_Z, RAIL_LENGTH, RAIL_X,
    ROLLERS, axial, box, carriage_plate, cyl, hole_z, pressure_shoe,
    rail, rail_block, ring, roller_model, slab, stop_parts,
)

INDEX_GAP = 0.8
SHOE_LIFT = 28.0
SPRING_RATE = 4.0                     # N/mm, working selection per support
LIMIT_N = 2.5 * 9.80665
SPRING_X = 47
GUIDE_X = 72
BRIDGE_BOTTOM = 1.5
BRIDGE_TOP = 11.5
SWING_X = 285
HINGE_BOTTOM = 165
HINGE_TOP = 207
LEVER_X = 74
LEVER_Z = 243
LIFT_ANGLE = 18
NOSE_RADIUS = 4
INDEX_PICK_Z = LEVER_Z + LEVER_X * sin(radians(LIFT_ANGLE)) + NOSE_RADIUS
COLLAR_Z = INDEX_PICK_Z - SHOE_LIFT
STRIP_X = -266
STRIP_Z = -52
INDEX_POINTS = sorted({*range(-325, 326, 25), -345, 345})

COLORS = {
    'machine': cq.Color(.48, .55, .62),
    'roller': cq.Color(.72, .78, .84),
    'aluminum': cq.Color(.63, .70, .76),
    'steel': cq.Color(.23, .30, .37),
    'insert': cq.Color(1., .57, .17),
    'spring': cq.Color(.48, .54, .60),
    'sensor': cq.Color(.18, .43, .66),
    'press': cq.Color(.16, .39, .42),
    'lever': cq.Color(.92, .42, .11),
    'weight': cq.Color(.42, .49, .54),
}

# For axes parallel to X. Origin is the left end.
def cross_cyl(d, length, x=0, y=0, z=0):
    return cq.Workplane('YZ', origin=(x, y, z)).circle(d / 2).extrude(length)


def cross_ring(d, bore, length, x=0, y=0, z=0):
    return cross_cyl(d, length, x, y, z).cut(cross_cyl(bore, length, x, y, z))


@dataclass(frozen=True)
class Station:
    key: str
    mass_height: float

    @property
    def spec(self):
        return ROLLERS[self.key]

    @property
    def spring_top(self):
        # Layout length only. The actual springs are preset with the actual roller.
        return 38.5 + self.mass_height

    def seat(self, lift):
        return self.spec.radius + lift - self.spec.journal_d / 2


SIZES = {'large': Station('large', 65), 'small': Station('small', 91)}


def transfer_bridge():
    beam = slab(420, 72, BRIDGE_BOTTOM, BRIDGE_TOP, cy=18)
    pocket = slab(56, 27, BRIDGE_BOTTOM - 1, BRIDGE_TOP + 1)
    bond_holes = [(x, y) for x in (-RAIL_X, RAIL_X) for y in (0, 35)]
    pin_holes = [(-GUIDE_X, 0), (GUIDE_X, 0)]
    beam = hole_z(beam.cut(pocket), bond_holes, 6.6, BRIDGE_BOTTOM, 10)
    return hole_z(beam, pin_holes, 9, BRIDGE_BOTTOM, 10)


def spring_wing():
    # The left and right springs act in the journal plane, with no
    # fore/aft eccentricity through the vertical guide bearings.
    wing = slab(64, 36, 0, 10, cx=50)
    return hole_z(wing, [(GUIDE_X, 0)], 12.7, 0, 10)


def insert(d):
    r = d / 2
    base = slab(33.4, 9.8, -3, d + 5)
    rounded = axial(d + .7, 12, -6, r + .35)
    throat = slab(d + .7, 12, r + .35, d + 6)
    # This funnel guides a slung roller into the narrow measuring seat.
    lead = (cq.Workplane('XY', origin=(0, 0, d + 1)).rect(d + .7, 12)
            .workplane(offset=4.2).rect(d + 7.7, 12).loft())
    base = base.cut(rounded.union(throat).union(lead))
    return hole_z(base, [(-13.5, 0), (13.5, 0)], 4.4, -3, d + 8)


def carrier_frame(station):
    z = station.seat(0)
    floor = slab(54, 14, z - 8, z - 3)
    floor = hole_z(floor, [(-13.5, 0), (13.5, 0)], 3.3, z - 8, 5)
    side = slab(8, 22, z - 8, station.spring_top + 4, cx=21)
    wing = spring_wing().translate((0, 0, station.spring_top))
    return floor.union(side).union(side.mirror('YZ')).union(wing).union(wing.mirror('YZ'))


def stop_angle(station):
    axis = station.spec.radius
    front = station.spec.stop + 1
    wall = slab(42, 6, axis - 5, axis + 7, cy=front + 3)
    tab = slab(7, front + 6 - 11, axis - 5, axis + 7, cx=20.5, cy=(front + 17) / 2)
    body = wall.union(tab).union(tab.mirror('YZ'))
    return body.cut(axial(5.0, 6, front, axis))


def index_strip():
    strip = slab(6, 750, STRIP_Z - 14, STRIP_Z + 14, cx=STRIP_X)
    for y in INDEX_POINTS:
        strip = strip.cut(cross_cyl(8.5, 8, STRIP_X - 4, y, STRIP_Z))
    return strip


def hinge_disk():
    disk = ring(66, 16.3, HINGE_TOP - HINGE_BOTTOM, x=SWING_X, z=HINGE_BOTTOM)
    holes = [(SWING_X - 22, 0), (SWING_X, -22)]
    return hole_z(disk, holes, 8.5, HINGE_BOTTOM, HINGE_TOP - HINGE_BOTTOM)


def lift_fork():
    arm = slab(105, 7, LEVER_Z - 3, LEVER_Z + 3, cx=55.5, cy=12.5)
    arm = arm.union(cross_link()).union(axial(17, 7, 9, LEVER_Z, x=LEVER_X))
    # Fork pin bores are along Y so the fork pivots in a vertical plane.
    bore = axial(10.4, 36, -18, LEVER_Z, x=LEVER_X)
    return arm.union(arm.mirror('XZ')).cut(bore)


def cross_link():
    return slab(15, 32, LEVER_Z - 3, LEVER_Z + 3, cx=101)


def lever_sector():
    # Fixed holes agree with both lever angles. The spring pin supports the
    # raised follower without the operator holding the hand lever.
    sector = slab(40, 6, 219, 258, cx=114, cy=-32)
    foot = slab(40, 20, HINGE_TOP - 1, 221, cx=114, cy=-24)
    sector = sector.union(foot)
    for angle in (LIFT_ANGLE, -7):
        hole = axial(6.5, 7, -35.5, LEVER_Z, x=117)
        hole = hole.rotate((LEVER_X, 0, LEVER_Z), (LEVER_X, 1, LEVER_Z), angle)
        sector = sector.cut(hole)
    return sector


def gravity_core():
    return ring(80, 12.5, 38)


@cache
def build_fixed():
    lower = slab(86, 82, 153, HINGE_BOTTOM, cx=SWING_X)
    back = slab(12, 58, HINGE_BOTTOM, 219, cx=328)
    upper = slab(86, 82, HINGE_TOP, 219, cx=SWING_X)
    hanger = lower.union(back).union(upper)
    hanger = hanger.cut(cyl(16.2, 66, x=SWING_X, z=153))
    hanger = hanger.cut(cyl(8.5, 12, x=SWING_X - 22, z=HINGE_TOP))
    parts = [
        ('index_strip', index_strip(), 'steel'),
        ('press_base_extension', slab(95, 80, BENCH_Z, BENCH_Z+40, cx=257.5), 'aluminum'),
        ('press_column', slab(40, 80, BENCH_Z+40, 153, cx=SWING_X), 'press'),
        ('fixed_hinge_weldment', hanger, 'steel'),
        ('hinge_shaft', cyl(16, 70, x=SWING_X, z=153), 'steel'),
    ]
    for side, x in (('left', -RAIL_X), ('right', RAIL_X)):
        parts.extend([
            (f'runner_{side}', slab(40, RAIL_LENGTH, BENCH_Z, RAIL_BASE_Z, cx=x), 'aluminum'),
            (f'linear_rail_{side}', rail().translate((x, 0, 0)), 'steel'),
        ])
    for end, y in (('negative', -820), ('positive', 820)):
        parts.append((f'cross_tie_{end}', slab(340, 40, BENCH_Z, BENCH_Z+40, cy=y), 'aluminum'))
    for i, y in enumerate((-326, 0, 326)):
        base = slab(56, 18, RAIL_BASE_Z - 35, RAIL_BASE_Z - 27, cx=-238, cy=y)
        riser = slab(8, 18, RAIL_BASE_Z - 27, STRIP_Z - 14, cx=STRIP_X, cy=y)
        parts.extend([(f'index_bracket_base_{i}', base, 'steel'),
                      (f'index_bracket_riser_{i}', riser, 'steel')])
    return parts


@cache
def station_parts(station, lift):
    axis = station.spec.radius + lift
    seat = station.seat(lift)
    zslide = station.spring_top + lift
    parts = [
        ('transfer_bridge', transfer_bridge(), 'steel'),
        ('open_cradle_weldment', carrier_frame(station).translate((0, 0, lift)), 'steel'),
        ('open_journal_insert', insert(station.spec.journal_d).translate((0, 0, seat)), 'insert'),
        ('axial_stop_angle', stop_angle(station).translate((0, 0, lift)), 'steel'),
        ('soft_tip_stop', axial(4.9, 7, station.spec.stop, axis), 'insert'),
    ]
    for side, sign in (('left', -1), ('right', 1)):
        x = sign * RAIL_X
        sx = sign * SPRING_X
        gx = sign * GUIDE_X
        parts.extend([
            (f'linear_block_{side}', rail_block().translate((x, 0, 0)), 'steel'),
            (f'block_adapter_{side}', carriage_plate().translate((x, 0, BLOCK_TOP_Z)), 'steel'),
            (f'bridge_upright_{side}',
             slab(40, 76, BLOCK_TOP_Z + CARRIAGE_PLATE_T, BRIDGE_BOTTOM, cx=x, cy=17), 'aluminum'),
            (f'end_load_cell_{side}_envelope', cyl(34, 20, x=sx, z=BRIDGE_TOP), 'sensor'),
            (f'adjustable_spring_perch_{side}', ring(34, 12, 7, x=sx, z=31.5), 'steel'),
            (f'spring_{side}_envelope', ring(30, 14, zslide - 38.5, x=sx, z=38.5), 'spring'),
            (f'vertical_guide_{side}', cyl(12, 145, x=gx, z=BRIDGE_TOP), 'steel'),
            (f'guide_retainer_{side}', ring(22, 10.5, 4, x=gx, z=156.5), 'steel'),
        ])
    return parts


def parts_moving(station, shift, lift, latched):
    parts = []
    for sense, end in ((1, 'positive'), (-1, 'negative')):
        for label, obj, role in station_parts(station, lift):
            model = obj if sense == 1 else obj.rotate((0, 0, 0), (0, 0, 1), 180)
            parts.append((f'{end}_{label}', model.translate((0, shift + sense*station.spec.station, 0)), role))
    for side, x in (('left', -230), ('right', 230)):
        parts.append((f'moving_tie_{side}', slab(40, 920, -111, -71, cx=x, cy=shift), 'aluminum'))
        flange = slab(19, 6, -109, -73, cx=200.5, cy=-24)
        return_leg = slab(6, 32, -109, -73, cx=207, cy=-37)
        angle = flange.union(return_leg)
        if x < 0:
            angle = angle.mirror('YZ')
        for sense, end in ((1, 'positive'), (-1, 'negative')):
            joint = angle if sense > 0 else angle.mirror('XZ')
            parts.append((f'tie_gusset_{side}_{end}',
                          joint.translate((0, shift + sense * station.spec.station, 0)), 'steel'))
    # Moving index pin is at the midpoint of the roller. Pull it to move.
    foot = slab(18, 44, -71, -40, cx=-249, cy=shift)
    foot = foot.cut(cross_cyl(16.2, 20, -259, shift, STRIP_Z))
    parts.extend([
        ('index_plunger_mount', foot, 'steel'),
        ('index_plunger_shell', cross_ring(16, 8.2, 19, -263, shift, STRIP_Z), 'steel'),
        ('index_pin', cross_cyl(8, 35, -272 if latched else -261, shift, STRIP_Z), 'steel'),
        ('index_pull_knob', cross_ring(27, 8.1, 9, -237 if latched else -226, shift, STRIP_Z), 'lever'),
        ('index_hand_grip', slab(33, 46, -31, -15, cx=-243, cy=shift), 'lever'),
        ('grip_standoff', slab(18, 29, -40, -31, cx=-249, cy=shift), 'steel'),
    ])
    return parts


@cache
def head_parts(station, test=False, swing=0, pin_locked=True):
    spec = station.spec
    apex = spec.radius * (1 + sqrt(2)) + (0 if test else SHOE_LIFT)
    collar = COLLAR_Z + (0 if test else SHOE_LIFT)
    shaft_top = apex + 235
    beam = slab(251, 40, HINGE_BOTTOM + 1, HINGE_TOP - 1, cx=159.5)
    beam = beam.union(hinge_disk())
    beam = hole_z(beam, [(SWING_X, 0)], 16.3, HINGE_BOTTOM, HINGE_TOP-HINGE_BOTTOM)
    beam = hole_z(beam, [(SWING_X - 22, 0), (SWING_X, -22)],
                  8.5, HINGE_BOTTOM, HINGE_TOP-HINGE_BOTTOM)
    # The arm end carries a vertical two-bushing block clear of the lift shaft.
    bushing_frame = slab(16, 42, 173, 224, cx=26)
    for z in (173, 205):
        bearing_block = slab(52, 40, z, z + 19, cx=8)
        bushing_frame = bushing_frame.union(bearing_block).cut(cyl(36.2, 19, z=z))
    dashpot_mount = slab(48, 40, 205, 212, cx=10, cy=37)
    dashpot_mount = dashpot_mount.cut(cyl(10, 7, y=44, z=205))
    bushing_frame = bushing_frame.union(dashpot_mount)
    bushing_frame = bushing_frame.cut(cyl(36.2, 19, z=205))
    collar_ring = ring(40, 12.3, 8, z=collar)
    damper_link = slab(16, 33, collar + 2, collar + 7, cy=27.5)
    collar_with_link = collar_ring.union(damper_link).cut(cyl(6.5, 8, y=44, z=collar))
    fork = lift_fork()
    for y in (-16, 9):
        fork = fork.union(axial(8, 7, y, LEVER_Z))
    grip_riser = slab(8, 16, LEVER_Z - 2, LEVER_Z + 25, cx=107)
    handle = cross_cyl(15, 90, x=109, z=LEVER_Z + 23)
    latch_mount = slab(16, 12, LEVER_Z - 5, LEVER_Z + 5, cx=117, cy=-10)
    latch_mount = latch_mount.cut(axial(6.3, 12.2, -16.1, LEVER_Z, x=117))
    lever = fork.union(grip_riser).union(handle).union(latch_mount)
    angle = -7 if test else LIFT_ANGLE
    lever = lever.rotate((LEVER_X, 0, LEVER_Z), (LEVER_X, 1, LEVER_Z), angle)
    latch_pin = axial(6, 31, -35, LEVER_Z, x=117).rotate(
        (LEVER_X, 0, LEVER_Z), (LEVER_X, 1, LEVER_Z), angle)

    # The only connection from the lever to the load is an upward lift under the collar.
    moving = [
        ('v_contact_shoe', pressure_shoe().translate((0, 0, apex)), 'insert'),
        ('gravity_puck', gravity_core().translate((0, 0, apex + 12)), 'weight'),
        ('floating_shaft', cyl(12, shaft_top - (apex+12), z=apex + 12), 'steel'),
        ('lift_collar_and_dashpot_link', collar_with_link, 'steel'),
        ('dashpot_piston', cyl(6, collar+2-240, y=44, z=240), 'steel'),
    ]
    parts = [
        ('swing_arm_and_bushing_mount', beam.union(bushing_frame), 'press'),
        ('lower_shaft_bushing', ring(36, 12.5, 19, z=173), 'steel'),
        ('upper_shaft_bushing', ring(36, 12.5, 19, z=205), 'steel'),
        ('one_way_dashpot_envelope', ring(20, 6.5, 28, y=44, z=212), 'sensor'),
        ('test_index_lever', lever, 'lever'),
        ('lever_latch_sector', lever_sector(), 'steel'),
        ('lever_latch_pin', latch_pin, 'steel'),
        ('lever_shaft', axial(10, 48, -24, LEVER_Z, x=LEVER_X), 'steel'),
    ]
    for side, y in (('left', -20), ('right', 20)):
        ear = slab(26, 6, HINGE_TOP - 1, LEVER_Z + 12, cx=LEVER_X, cy=y)
        ear = ear.cut(axial(10.2, 7, y-3.5, LEVER_Z, x=LEVER_X))
        parts.append((f'lever_pivot_ear_{side}', ear, 'steel'))
    parts.extend(moving)
    if swing:
        parts = [(name, shape.rotate((SWING_X, 0, 0), (SWING_X, 0, 1), swing), role)
                 for name, shape, role in parts]
    # Retract the captive pin before swinging between its two registered positions.
    pin_z = 183 if pin_locked else 209
    parts.append(('swing_lock_pin', cyl(8, 56, x=SWING_X - 22, z=pin_z), 'lever'))
    return parts

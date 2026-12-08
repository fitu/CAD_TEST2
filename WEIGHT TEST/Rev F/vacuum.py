"""Bench and vacuum-cup interfaces for the Rev F standalone supports."""

import cadquery as cq

BENCH_Z = -243.5
PAD_THICKNESS = 4.0
PAD_SIZE = 24.0
PAD_X = 83.0
PAD_Y = (-195.0, 15.0)
CUP_Y = (-154.0, -42.0)

# RAM RAP-224-1U diameter and two-hole AMPS pitch are catalog dimensions.
CUP_DIAMETER = 3.3 * 25.4
MOUNT_PITCH = 1.912 * 25.4
# The manufacturer does not give the locked seating height. The modeled
# hardware is an envelope. Trim the spacer stack to the actual locked cup.
CUP_HEIGHT_REFERENCE = 38.0
MOUNT_HEIGHT = 55.0
MOUNT_Z = BENCH_Z + MOUNT_HEIGHT
ACTUATION_RADIUS = 46.0
ACTUATION_HEIGHT = MOUNT_HEIGHT
MOUNT_PAD_THICKNESS = 12.0
MOUNT_WEB_THICKNESS = 6.0


def cylinder(diameter, length, x=0, y=0, z=0):
    return cq.Workplane('XY', origin=(x, y, z)).circle(diameter / 2).extrude(length)


def pads():
    parts = []
    for x, side in ((-PAD_X, 'left'), (PAD_X, 'right')):
        for y, end in zip(PAD_Y, ('rear', 'front')):
            pad = (cq.Workplane('XY')
                   .box(PAD_SIZE, PAD_SIZE, PAD_THICKNESS)
                   .translate((x, y, BENCH_Z + PAD_THICKNESS / 2)))
            parts.append((f'pad_{side}_{end}', pad, 'rubber'))
    return parts


def cup_reference(y):
    """Simplified hardware envelope for layout, with catalog diameter/pitch."""
    disc = cylinder(CUP_DIAMETER, 5.0, y=y, z=BENCH_Z)
    cup_body = cq.Workplane(obj=cq.Solid.makeCone(
        37, 23, 21, cq.Vector(0, y, BENCH_Z + 5), cq.Vector(0, 0, 1)))
    top = (cq.Workplane('XY')
           .box(65, 18, CUP_HEIGHT_REFERENCE - 25)
           .translate((0, y, BENCH_Z + (CUP_HEIGHT_REFERENCE + 25) / 2)))
    grip = (cq.Workplane('XY')
            .box(15, 71, 8)
            .translate((0, y, BENCH_Z + 22)))
    cup = disc.union(cup_body).union(top).union(grip)
    for x in (-MOUNT_PITCH / 2, MOUNT_PITCH / 2):
        cup = cup.cut(cylinder(4.0, 12, x=x, y=y,
                               z=BENCH_Z + CUP_HEIGHT_REFERENCE - 12))
    return cup


def spacers(y):
    """Illustrative metal sleeves for the assumed cup seating height."""
    stand_off = MOUNT_HEIGHT - CUP_HEIGHT_REFERENCE
    for x, side in ((-MOUNT_PITCH / 2, 'left'), (MOUNT_PITCH / 2, 'right')):
        z = BENCH_Z + CUP_HEIGHT_REFERENCE
        spacer = cylinder(12, stand_off, x, y, z).cut(
            cylinder(5.5, stand_off, x, y, z))
        yield side, spacer


def vacuum_hardware():
    parts = []
    for y, end in zip(CUP_Y, ('rear', 'front')):
        parts.append((f'vacuum_{end}', cup_reference(y), 'vacuum'))
        for side, spacer in spacers(y):
            parts.append((f'spacer_{end}_{side}', spacer, 'metal'))
    return parts


def hold_down_demands(journal_height, journal_y, pull=15.0):
    """Static demands at nominal pad/cup centers under a journal-height pull.

    Stand mass and pad friction are omitted. These are interface forces, not
    ratings for the suction cups. Horizontal shear includes the eccentricity
    of the journal with respect to the fore/aft footprint.
    """
    moment = pull * (journal_height - BENCH_Z)
    rear_cup, front_cup = CUP_Y
    front_shear = pull * (journal_y - rear_cup) / (front_cup - rear_cup)
    return {
        'pitch_n': moment / min(PAD_Y[1] - rear_cup, front_cup - PAD_Y[0]),
        'roll_total_n': moment / PAD_X,
        'yaw_front_shear_n': abs(front_shear),
        'yaw_rear_shear_n': abs(pull - front_shear),
    }

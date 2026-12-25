"""Mechanical interfaces for the axial roller jig. All lengths are mm."""

from dataclasses import dataclass
from math import sqrt

import cadquery as cq

BENCH_Z = -243.5
RAIL_X = 190
RAIL_LENGTH = 1720
RAIL_BASE_Z = BENCH_Z + 80
BLOCK_TOP_Z = RAIL_BASE_Z + 30
CARRIAGE_PLATE_T = 10
SUPPORT_BEAM_Z = 175
SUPPORT_BEAM_TOP = SUPPORT_BEAM_Z + 40
SPRING_PLATE_T = 8
PRESS_X = 285
PRESS_BEAM_Z = 246
PRESS_BEAM_T = 40
GUIDE_X = 43
INDEX_LIFT = 3.0
APPROACH_GAP = 0.20
LIMIT_N = 2.5 * 9.80665


@dataclass(frozen=True)
class Roller:
    radius: float
    length: float
    shoulder_d: float
    shoulder_l: float
    journal_d: float
    journal_l: float
    station: float
    travel: float

    @property
    def tip(self):
        return self.length / 2 + self.shoulder_l + self.journal_l

    @property
    def stop(self):
        return self.tip - self.station + 0.8


ROLLERS = {
    'large': Roller(36, 770, 17, 28, 15, 18, 419, 345),
    'small': Roller(20, 330, 10, 14, 8, 30, 194, 125),
}

COLORS = {
    'machine': cq.Color(.58, .62, .66),
    'roller': cq.Color(.76, .79, .83),
    'aluminum': cq.Color(.60, .67, .72),
    'steel': cq.Color(.28, .35, .41),
    'sensor': cq.Color(.15, .40, .58),
    'insert': cq.Color(.92, .55, .20),
    'spring': cq.Color(.43, .46, .50),
    'press': cq.Color(.30, .48, .39),
}


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)


def slab(x, y, lower, upper, cx=0, cy=0):
    return box(x, y, upper - lower, (cx, cy, (lower + upper) / 2))


def cyl(d, length, x=0, y=0, z=0):
    return cq.Workplane('XY', origin=(x, y, z)).circle(d / 2).extrude(length)


def axial(d, length, y, z, x=0):
    return cq.Workplane('XZ', origin=(x, y, z)).circle(d / 2).extrude(-length)


def ring(outer, inner, height, x=0, y=0, z=0):
    return cyl(outer, height, x, y, z).cut(cyl(inner, height, x, y, z))


def hole_z(part, positions, diameter, z, length):
    for x, y in positions:
        part = part.cut(cyl(diameter, length, x, y, z))
    return part


def roller_model(spec):
    part = axial(2 * spec.radius, spec.length, -spec.length / 2, spec.radius)
    shoulder = axial(spec.shoulder_d, spec.shoulder_l, spec.length / 2, spec.radius)
    journal = axial(spec.journal_d, spec.journal_l,
                    spec.length / 2 + spec.shoulder_l, spec.radius)
    return part.union(shoulder).union(shoulder.mirror('XZ')).union(journal).union(journal.mirror('XZ'))


def rail():
    part = slab(20, RAIL_LENGTH, RAIL_BASE_Z, RAIL_BASE_Z + 17.5)
    ys = range(-840, 841, 60)
    part = hole_z(part, [(0, y) for y in ys], 6, RAIL_BASE_Z, 17.5)
    return hole_z(part, [(0, y) for y in ys], 9.5, RAIL_BASE_Z + 9, 8.5)


def rail_block():
    # HGH20CA interface. The internal raceway is a clearance envelope.
    bottom = RAIL_BASE_Z + 4.6
    part = slab(44, 77.5, bottom, BLOCK_TOP_Z)
    slot = slab(20.2, 78, bottom - 1, RAIL_BASE_Z + 17.5)
    holes = [(x, y) for x in (-16, 16) for y in (-18, 18)]
    return hole_z(part.cut(slot), holes, 4.2, BLOCK_TOP_Z - 6, 6)


def carriage_plate():
    part = slab(64, 78, 0, CARRIAGE_PLATE_T)
    positions = [(x, y) for x in (-16, 16) for y in (-18, 18)]
    part = hole_z(part, positions, 5.5, 0, CARRIAGE_PLATE_T)
    part = hole_z(part, positions, 9, 4, 6)
    part = hole_z(part, [(26, -10), (26, 10)], 5, 2, 8)
    return part.cut(cyl(8.5, CARRIAGE_PLATE_T))


def spring_plate():
    part = slab(118, 94, 0, SPRING_PLATE_T)
    part = hole_z(part, [(x, y) for x in (-38, 38) for y in (-27, 27)],
                  6.6, 0, SPRING_PLATE_T)
    part = hole_z(part, [(-GUIDE_X, 0), (GUIDE_X, 0)], 10.2, 0, SPRING_PLATE_T)
    return part.cut(cyl(12.5, SPRING_PLATE_T))


def hanger_plate():
    part = slab(60, 10, -22, 28)
    part = part.cut(slab(24.4, 12, -14, 16))
    # Bottom of window is the load-bearing saddle datum.
    part = hole_z(part, [(-19, 0), (19, 0)], 4.2, 20, 8)
    # Radial set-screw pilot, below the journal contact region.
    pilot = cyl(3.3, 19).rotate((0, 0, 0), (0, 1, 0), 90).translate((11, 0, -10.5))
    return part.cut(pilot)


def crosshead():
    part = slab(110, 24, 0, 16)
    part = hole_z(part, [(-GUIDE_X, 0), (GUIDE_X, 0)], 12.7, 0, 16)
    part = hole_z(part, [(-19, 0), (19, 0)], 5.5, 0, 16)
    part = hole_z(part, [(-19, 0), (19, 0)], 9, 10, 6)
    part = part.cut(cyl(6.8, 16))
    for x in (-7, 7):
        part = part.cut(axial(4.2, 8, 4, 9, x))
    return part


def end_stop():
    flange = slab(24, 13, 5, 15, cy=18.5)
    web = slab(24, 5, -30, 15, cy=22.5)
    part = flange.union(web)
    for x in (-7, 7):
        part = part.cut(axial(5.5, 8, 11.8, 9, x))
    return part.cut(axial(5, 6, 19.5, -28))


def saddle_insert(diameter):
    # The rounded base contacts at exactly -diameter/2. The open slot
    # gives 0.35 mm per-side clearance above the seat.
    seat_d = diameter + .7
    part = slab(24, 9.8, -14, 11)
    rounded = axial(seat_d, 11, -5.5, .35)
    throat = slab(seat_d, 11, .35, 12)
    return part.cut(rounded.union(throat))


def pressure_shoe():
    body = slab(70, 32, -33, 12)
    notch = (cq.Workplane('XZ')
             .polyline([(-42, -42), (0, 0), (42, -42)])
             .close().extrude(18, both=True))
    return body.cut(notch).cut(cyl(6.8, 8, z=4))


def press_top_plate():
    part = slab(122, 94, 0, 10)
    part = hole_z(part, [(x, y) for x in (-51, 51) for y in (-27, 27)], 6.6, 0, 10)
    part = hole_z(part, [(-GUIDE_X, 0), (GUIDE_X, 0)], 10.2, 0, 10)
    return part.cut(cyl(9, 10))


def press_slider():
    part = slab(108, 38, 0, 12)
    part = hole_z(part, [(-GUIDE_X, 0), (GUIDE_X, 0)], 12.5, 0, 12)
    part = hole_z(part, [(-20, 0), (20, 0)], 5, 0, 12)
    return part.cut(cyl(8.5, 12))


def brake_angle():
    # 6 mm bent-angle envelope. Mount to one outboard moving carriage.
    top = slab(24, 38, 0, 6, cx=7)
    lip = slab(6, 38, -72, 6, cx=16)
    part = top.union(lip)
    part = hole_z(part, [(0, -10), (0, 10)], 6.6, 0, 6)
    slot = (cq.Workplane('YZ', origin=(12, 0, -60))
            .slot2D(15, 8.6, angle=90).extrude(9))
    return part.cut(slot)


def travel_stop():
    """Positive-Y, right-hand stop. Rotate or mirror for the other three."""
    web = slab(14, 14, RAIL_BASE_Z - 28, BLOCK_TOP_Z + 8, cx=217, cy=7)
    bumper = slab(26, 14, BLOCK_TOP_Z - 10, BLOCK_TOP_Z + 8, cx=211, cy=7)
    body = web.union(bumper)
    for y in (4, 10):
        bolt = cyl(5.5, 16).rotate((0, 0, 0), (0, 1, 0), 90)
        body = body.cut(bolt.translate((209, y, RAIL_BASE_Z - 20)))
    return body


def stop_parts(spec):
    limit = spec.station + spec.travel + 39
    parts = []
    for side, xsign in (('left', -1), ('right', 1)):
        for end, ysign in (('positive', 1), ('negative', -1)):
            stop = travel_stop()
            if xsign < 0:
                stop = stop.mirror('YZ')
            if ysign < 0:
                stop = stop.mirror('XZ')
            parts.append((f'travel_stop_{side}_{end}',
                          stop.translate((0, ysign * limit, 0)), 'steel'))
    return parts


def bench_hold_down_tab():
    foot = slab(44, 55, 0, 8, cx=22)
    flange = slab(8, 55, 0, 38, cx=4)
    tab = foot.union(flange)
    for y in (-16, 16):
        bolt = cyl(8.6, 10).rotate((0, 0, 0), (0, 1, 0), 90)
        tab = tab.cut(bolt.translate((-1, y, 20)))
    return tab


def fixed_parts():
    parts = [
        (f'fixed_press_crossbeam_{side}',
         slab(610, 40, PRESS_BEAM_Z, PRESS_BEAM_Z + PRESS_BEAM_T, cy=y), 'press')
        for side, y in (('front', -27), ('rear', 27))
    ]
    parts.append(('press_spindle_plate', press_top_plate().translate(
        (0, 0, PRESS_BEAM_Z + PRESS_BEAM_T)), 'steel'))
    for name, x in (('left', -RAIL_X), ('right', RAIL_X)):
        runner = slab(40, RAIL_LENGTH, BENCH_Z, RAIL_BASE_Z, cx=x)
        parts.append((f'base_profile_{name}', runner, 'aluminum'))
        parts.append((f'fixed_rail_{name}', rail().translate((x, 0, 0)), 'steel'))
    for end, y in (('front', 820), ('rear', -820)):
        parts.append((f'base_crossmember_{end}', slab(340, 40, BENCH_Z, BENCH_Z + 40,
                                                     cy=y), 'aluminum'))
    for side, sign in (('left', -1), ('right', 1)):
        foot = slab(95, 80, BENCH_Z, BENCH_Z + 40, cx=sign * 257.5)
        post = slab(40, 80, BENCH_Z + 40, PRESS_BEAM_Z, cx=sign * PRESS_X)
        parts.extend([(f'press_outrigger_{side}', foot, 'aluminum'),
                      (f'fixed_press_post_{side}', post, 'press')])
    for side, x in (('left', -210), ('right', 210)):
        for end, y in (('front', 740), ('rear', -740)):
            tab = bench_hold_down_tab()
            if x < 0:
                tab = tab.mirror('YZ')
            parts.append((f'bench_clamp_tab_{side}_{end}',
                          tab.translate((x, y, BENCH_Z)), 'steel'))
    for side, x in (('left', -GUIDE_X), ('right', GUIDE_X)):
        beam_top = PRESS_BEAM_Z + PRESS_BEAM_T
        parts.append((f'fixed_press_guide_{side}', cyl(12, beam_top - 111, x=x, z=111), 'steel'))
        parts.append((f'fixed_press_guide_thread_{side}', cyl(9.8, 10, x=x, z=beam_top), 'steel'))
    return parts


def support_station(spec, lift):
    axis = spec.radius + lift
    parts = []
    for side, x in (('left', -RAIL_X), ('right', RAIL_X)):
        parts.append((f'linear_block_{side}', rail_block().translate((x, 0, 0)), 'steel'))
        parts.append((f'block_plate_{side}', carriage_plate().translate((x, 0, BLOCK_TOP_Z)), 'steel'))
        post = slab(40, 80, BLOCK_TOP_Z + CARRIAGE_PLATE_T, SUPPORT_BEAM_Z, cx=x)
        parts.append((f'gantry_post_{side}', post, 'aluminum'))
    for side, y in (('in', -27), ('out', 27)):
        parts.append((f'gantry_roof_{side}', slab(420, 40, SUPPORT_BEAM_Z, SUPPORT_BEAM_TOP,
                                                 cy=y), 'aluminum'))
    parts.append(('spring_anchor', spring_plate().translate((0, 0, SUPPORT_BEAM_TOP)), 'steel'))
    for side, x in (('left', -GUIDE_X), ('right', GUIDE_X)):
        parts.append((f'hanger_guide_{side}', cyl(12, SUPPORT_BEAM_TOP - 8, x=x, z=8), 'steel'))
        parts.append((f'guide_thread_{side}', cyl(9.8, SPRING_PLATE_T, x=x,
                                                  z=SUPPORT_BEAM_TOP), 'steel'))
    parts.extend([
        ('hanger', hanger_plate().translate((0, 0, axis)), 'steel'),
        ('hanger_crosshead', crosshead().translate((0, 0, axis + 28)), 'aluminum'),
        ('journal_insert', saddle_insert(spec.journal_d).translate((0, 0, axis)), 'insert'),
        ('nylon_tip_stop_bracket', end_stop().translate((0, 0, axis + 28)), 'steel'),
        ('axial_stop_tip', axial(4.9, 24 - spec.stop, spec.stop, axis), 'insert'),
        ('lower_cell_eye', cyl(8, 9, z=axis + 44), 'steel'),
        ('end_reaction_cell_envelope', slab(48, 24, axis + 53, axis + 103), 'sensor'),
    ])
    spring_bottom = SUPPORT_BEAM_TOP + SPRING_PLATE_T
    spring_loaded_height = 42 if spec.radius == 36 else 53
    spring_top = spring_bottom + 3 + spring_loaded_height
    parts.extend([
        ('hanging_drawbar', cyl(10, 220, z=axis + 103), 'steel'),
        ('bottom_spring_seat', ring(34, 12.5, 3, z=spring_bottom), 'steel'),
        ('end_compression_spring_envelope', ring(30, 13, spring_loaded_height,
                                                z=spring_bottom + 3), 'spring'),
        ('top_spring_seat', ring(34, 12.5, 3, z=spring_top), 'steel'),
        ('drawbar_adjuster', ring(38, 10.2, 12, z=spring_top + 3), 'aluminum'),
    ])
    return parts


def press_parts(spec, lift, pressed):
    # Index with the shoe visibly clear. Contact is nominally tangent.
    apex = spec.radius * (1 + sqrt(2)) + lift + (0 if pressed else 9)
    shoe = pressure_shoe().translate((0, 0, apex))
    cell_bottom = apex + 22
    cell_top = cell_bottom + 46
    slide_z = cell_top + 8
    slider = press_slider().translate((0, 0, slide_z))
    spring_z = slide_z + 12
    press_spring_h = 26 if pressed else 30
    cap_z = spring_z + press_spring_h
    cap = hole_z(slab(56, 34, cap_z, cap_z + 6), [(-20, 0), (20, 0)], 6.6, cap_z, 6)
    swivel_z = cap_z + 6
    shaft_base = swivel_z + 6
    shaft_top = shaft_base + 200
    plate_z = PRESS_BEAM_Z + PRESS_BEAM_T
    spindle = cyl(9.8, plate_z - shaft_base, z=shaft_base)
    spindle = spindle.union(cyl(8.8, 10, z=plate_z))
    spindle = spindle.union(cyl(9.8, shaft_top - (plate_z + 10), z=plate_z + 10))
    parts = [
        ('pressure_shoe', shoe, 'insert'),
        ('pressure_cell_lower_stud', cyl(8, cell_bottom - (apex + 12), z=apex + 12), 'steel'),
        ('press_compression_cell_envelope', slab(40, 23, cell_bottom, cell_top), 'sensor'),
        ('press_cell_upper_stud', cyl(8, 8, z=cell_top), 'steel'),
        ('press_guided_slider', slider, 'steel'),
        ('press_compliance_spring_envelope', ring(27, 12, press_spring_h, z=spring_z), 'spring'),
        ('press_return_cap', cap, 'steel'),
        ('press_swivel_thrust_pad', cyl(22, 6, z=swivel_z), 'steel'),
        ('press_spindle', spindle, 'steel'),
        ('press_wheel', ring(74, 10.3, 16, z=shaft_top - 16), 'press'),
    ]
    for side, x in (('left', -20), ('right', 20)):
        parts.append((f'press_lift_pin_{side}', cyl(6, 44, x=x, z=spring_z), 'steel'))
        parts.append((f'press_lift_nut_{side}', ring(11, 6.1, 5, x=x,
                                                    z=spring_z + 36), 'steel'))
    return parts


def format_two_ends(spec, delta, lift):
    parts = []
    for side, sign in (('positive', 1), ('negative', -1)):
        for label, shape, role in support_station(spec, lift):
            if sign < 0:
                shape = shape.rotate((0, 0, 0), (0, 0, 1), 180)
            parts.append((f'{side}_{label}', shape.translate((0, sign * spec.station + delta, 0)), role))
    # Side links keep both end gantries at the chosen journal spacing.
    for side, x in (('left', -230), ('right', 230)):
        tie = slab(40, 920, 112, 152, cx=x, cy=delta)
        parts.append((f'moving_tie_{side}', tie, 'aluminum'))
        for end, sign in (('positive', 1), ('negative', -1)):
            flange = slab(20, 6, 113, 151, cx=200, cy=-43)
            web = slab(6, 34, 113, 151, cx=207, cy=-57)
            joint = flange.union(web)
            if sign < 0:
                joint = joint.mirror('XZ')
            if x < 0:
                joint = joint.mirror('YZ')
            joint = joint.translate((0, sign * spec.station + delta, 0))
            parts.append((f'tie_angle_{side}_{end}', joint, 'steel'))
    brake = brake_angle().translate((216, spec.station + delta, BLOCK_TOP_Z + CARRIAGE_PLATE_T))
    parts.append(('moving_brake_angle', brake, 'steel'))
    return parts

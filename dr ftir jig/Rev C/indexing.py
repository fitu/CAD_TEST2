"""Bearing cradles and keyed angular index for the Rev C FTIR fixture, in mm."""

from dataclasses import dataclass
from functools import cache
from math import cos, radians, sin, sqrt
from pathlib import Path
import sys

import cadquery as cq

ROOT = Path(__file__).resolve().parent
REV_B = ROOT.parent / 'Rev B'
sys.path.insert(0, str(REV_B))
from fixture import (  # noqa: E402
    BRIDGE_BOTTOM, BRIDGE_TOP, axial, cyl, parts_moving, roller_model, slab, spring_wing,
    transfer_bridge,
)
# Keep the Rev B build helpers ahead of the original Rev A build script.
sys.path.remove(str(REV_B))
sys.path.insert(0, str(REV_B))

ANGLES = tuple(range(0, 360, 45))
LOAD_INDEX = 125
DIAL_RADIUS = 19.0
PITCH_RADIUS = 13.5
MARK_RADIUS = 8.8
DIAL_THICKNESS = 8.0
DIAL_STANDOFF = 13.5
TRACK_RADIUS = 12.0
TRACK_START = -5.25
TRACK_END = 5.75
BORE_CLEARANCE = .07
BEARING_RADIUS = 6.5                # 624-ZZ, 4 × 13 × 5
BEARING_WIDTH = 5.0
PIN_DIAMETER = 5.0
SLOT_WIDTH = 5.05
SLOT_LENGTH = 5.65
PIN_ENGAGEMENT = 6.0
PIN_RETREAT = 3.0
AXIAL_END_GAP = .8


@dataclass(frozen=True)
class Keyway:
    width: float
    depth: float
    length: float

    @property
    def insert_length(self):
        return self.length - 2.0


KEYWAYS = {'large': Keyway(4, 2, 12), 'small': Keyway(4, 2, 12)}


def tip_local(station):
    return station.spec.tip - station.spec.station


def dial_face(station):
    return tip_local(station) + DIAL_STANDOFF + DIAL_THICKNESS


def bearing_offset(station, keyed):
    track = TRACK_RADIUS if keyed else station.spec.journal_d / 2
    return (track + BEARING_RADIUS) / sqrt(2)


def axial_ring(diameter, hole, length, y, z=0, x=0):
    outer = axial(diameter, length, y, z, x)
    return outer.cut(axial(hole, length + .2, y - .1, z, x))


def dial_slot_location(angle):
    return PITCH_RADIUS * sin(radians(angle)), PITCH_RADIUS * cos(radians(angle))


def rotate_about_axis(shape, clockwise, height=0):
    return shape.rotate((0, 0, height), (0, 1, height), -clockwise)


@cache
def nominal_keyed_roller(station):
    spec, key = station.spec, KEYWAYS[station.key]
    radius = spec.journal_d / 2
    cut = slab(key.width, key.length + .2, spec.radius + radius - key.depth,
               spec.radius + radius + 1, cy=spec.tip - key.length/2 + .1)
    return roller_model(spec).cut(cut)


@cache
def index_hub(station):
    """One-piece turned dial, blind journal socket and continuous bearing land."""
    tip, face = tip_local(station), dial_face(station)
    radius, key = station.spec.journal_d / 2, KEYWAYS[station.key]
    runner = axial(2*TRACK_RADIUS, TRACK_END-TRACK_START, TRACK_START, 0)
    collar = axial(34, face-DIAL_THICKNESS-TRACK_END, TRACK_END, 0)
    dial = axial(2*DIAL_RADIUS, DIAL_THICKNESS, face-DIAL_THICKNESS, 0)
    part = runner.union(collar).union(dial)
    part = part.cut(axial(2*radius + BORE_CLEARANCE, tip-TRACK_START+.5, TRACK_START-.5, 0))
    keyseat = slab(key.width, tip-TRACK_START+.25, radius-key.depth+.02, radius+1.45,
                   cy=(tip+TRACK_START-.25)/2)
    part = part.cut(keyseat)
    for direction in (-1, 1):
        radial_start = -18 if direction < 0 else radius + 1.36
        radial_end = -radius+.04 if direction < 0 else 18
        part = part.cut(cyl(2.5, radial_end-radial_start, y=tip-3.25, z=radial_start))
    # At engagement the slot is vertical, giving the shaft room to pitch
    # as the end cradles settle while locating the angle across the slot.
    slot = (cq.Workplane('XZ', origin=(0, face+.2, 0)).center(0, PITCH_RADIUS)
            .slot2D(SLOT_LENGTH, SLOT_WIDTH, 90).extrude(DIAL_THICKNESS+.4))
    for angle in ANGLES:
        part = part.cut(rotate_about_axis(slot, -angle))
    return part


@cache
def drive_key(station):
    radius, key = station.spec.journal_d / 2, KEYWAYS[station.key]
    return slab(key.width-.02, key.insert_length, radius-key.depth+.13, radius+1.40,
                cy=tip_local(station)-.5-key.insert_length/2)


@cache
def dial_markings():
    """Rendering overlays. Engraving layout is defined on the shop drawing."""
    face = cq.Plane(origin=(0, 0, 0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    labels = []
    for angle in ANGLES:
        stamp = cq.Workplane(face).center(MARK_RADIUS, 0).text(
            str(angle), 2.65, .04, combine=False, font='DejaVu Sans', kind='bold')
        labels.append((f'dial_mark_{angle}', rotate_about_axis(stamp, -angle), 'marking'))
    return labels


@cache
def bearing_yoke(station, keyed):
    axis = station.spec.radius
    offset = bearing_offset(station, keyed)
    z = axis - offset
    weldment = slab(2*(offset+5.5), 7, z-5.5, z-2, cy=-6.5)
    for sign in (-1, 1):
        boss = axial(11, 7, -10, z, sign*offset)
        cheek = slab(8, 22, 14.5, station.spring_top+4, cx=sign*25.8)
        link_start = offset + 2.8
        link = slab(25.3-link_start, 7, z-3, max(27, axis+4),
                    cx=sign*(25.3+link_start)/2, cy=-6.5)
        wing = spring_wing() if sign > 0 else spring_wing().mirror('YZ')
        weldment = weldment.union(boss).union(link).union(cheek).union(
            wing.translate((0, 0, station.spring_top)))
        weldment = weldment.cut(axial(2.5, 7.2, -10.1, z, sign*offset))
        for height in (axis-4, axis+4):
            weldment = weldment.cut(axial(3.3, 8.2, 3, height, sign*27))
    return weldment


@cache
def keyed_transfer_bridge():
    neck_and_dial = slab(42, 27, BRIDGE_BOTTOM-1, BRIDGE_TOP+1, cy=25.5)
    edge = slab(420, 8, BRIDGE_BOTTOM, BRIDGE_TOP, cy=58)
    return transfer_bridge().union(edge).cut(neck_and_dial)


def wheel_pin_mount(station):
    axis, face = station.spec.radius, dial_face(station)
    arm = slab(7.5, face+1, axis-7, axis+17, cx=-25.75, cy=(face+23)/2)
    top_bar = slab(37, 8, axis+8, axis+22, cx=-11, cy=face+8)
    lower_bar = slab(35, 8, axis-7, axis-4, cx=-12, cy=face+8)
    thrust_mount = slab(10, 8, axis-5, axis+5, cy=face+8)
    part = arm.union(top_bar).union(lower_bar).union(thrust_mount)
    part = part.cut(axial(10.15, 8.2, face+3.9, axis+PITCH_RADIUS))
    part = part.cut(axial(5.05, 8.2, face+3.9, axis))
    for height in (axis-4, axis+4):
        part = part.cut(axial(4.4, face+1.2, 10.9, height, -27))
    return part


def plain_thrust_bracket(station):
    axis, stop = station.spec.radius, station.spec.stop
    crossbar = slab(59, 6, axis-8, axis+8, cy=stop+7)
    part = crossbar
    for sign in (-1, 1):
        leg = slab(7.5, stop-1, axis-8, axis+8, cx=sign*25.75, cy=(stop+21)/2)
        part = part.union(leg)
        for height in (axis-4, axis+4):
            part = part.cut(axial(4.4, stop-.8, 10.9, height, sign*27))
    return part.cut(axial(5.05, 6.2, stop+3.9, axis))


@cache
def support_parts(station, lift, keyed, latched):
    axis = station.spec.radius + lift
    offset = bearing_offset(station, keyed)
    z = axis-offset
    parts = [('bearing_yoke', bearing_yoke(station, keyed).translate((0, 0, lift)), 'steel')]
    for side, x in (('near', -offset), ('far', offset)):
        parts.extend([
            (f'bearing_{side}_624_zz', axial_ring(13, 4.05, BEARING_WIDTH, -2.5, z, x), 'bearing'),
            (f'bearing_{side}_inner_spacer', axial_ring(6.6, 4.05, .5, -3, z, x), 'steel'),
            (f'bearing_{side}_shoulder', axial(4, 5.5, -3, z, x), 'steel'),
            (f'bearing_{side}_keeper', axial(6.5, 2, 2.5, z, x), 'steel'),
        ])
    if keyed:
        face = dial_face(station)
        nose = face - PIN_ENGAGEMENT if latched else face + PIN_RETREAT
        pointer = (cq.Workplane('XZ', origin=(0, face+4, axis))
                   .polyline([(-22, -3.4), (-22, 3.4), (-10.9, 0)])
                   .close().extrude(1.1))
        parts.extend([
            ('rotary_pin_bracket', wheel_pin_mount(station).translate((0, 0, lift)), 'press'),
            ('angle_reading_pointer', pointer, 'lever'),
            ('rotary_plunger_body', axial_ring(10, 5.2, 20, face+4, axis+PITCH_RADIUS), 'steel'),
            ('rotary_pin', axial(PIN_DIAMETER, 36, nose, axis+PITCH_RADIUS), 'steel'),
            ('rotary_pull_knob', axial_ring(14, 5.1, 8, nose+31, axis+PITCH_RADIUS), 'lever'),
            ('hub_thrust_stop', axial(5, 11.5, face+AXIAL_END_GAP, axis), 'insert'),
        ])
    else:
        parts.extend([
            ('thrust_bracket', plain_thrust_bracket(station).translate((0, 0, lift)), 'steel'),
            ('journal_thrust_stop', axial(5, 11, station.spec.stop, axis), 'insert'),
        ])
    return parts


@cache
def drive_parts(station, angle):
    radius = station.spec.journal_d/2
    screw_y = tip_local(station)-3.25
    parts = [('rotary_index_hub', index_hub(station), 'dial'),
             ('replaceable_drive_key', drive_key(station), 'insert'),
             ('drive_key_retaining_screw', cyl(2.45, 16.55-radius-1.4, y=screw_y, z=radius+1.4), 'steel'),
             ('brass_tip_hub_retainer', cyl(2.45, 16.55-radius, y=screw_y, z=-16.55), 'insert')]
    return [(name, rotate_about_axis(part, angle), role) for name, part, role in parts]


REPLACED = ('open_cradle_weldment', 'open_journal_insert', 'axial_stop_angle', 'soft_tip_stop')


def carriage_parts(station, delta, lift, axial_locked, rotary_locked):
    parts = [part for part in parts_moving(station, delta, lift, axial_locked)
             if not part[0].endswith(REPLACED) and part[0] != 'positive_transfer_bridge']
    parts.append(('positive_rotary_bridge', keyed_transfer_bridge().translate(
        (0, delta+station.spec.station, 0)), 'steel'))
    for sign, end in ((1, 'positive'), (-1, 'negative')):
        for label, body, role in support_parts(station, lift, sign > 0, rotary_locked):
            if sign < 0:
                body = body.rotate((0, 0, 0), (0, 0, 1), 180)
            parts.append((f'{end}_{label}', body.translate((0, delta+sign*station.spec.station, 0)), role))
    return parts


def rotating_parts(station, delta, lift, angle, suspended=0, float_y=0, markings=False):
    height = station.spec.radius + lift + suspended
    all_parts = [('keyed_roller', rotate_about_axis(nominal_keyed_roller(station), angle, station.spec.radius)
                  .translate((0, delta+float_y, lift+suspended)), 'roller')]
    wheel_parts = drive_parts(station, angle)
    if markings:
        wheel_parts += [(name, rotate_about_axis(stamp, angle).translate((0, dial_face(station)+.008, 0)), role)
                        for name, stamp, role in dial_markings()]
    for name, part, role in wheel_parts:
        offset = delta + station.spec.station + float_y
        all_parts.append((name, part.translate((0, offset, height)), role))
    return all_parts

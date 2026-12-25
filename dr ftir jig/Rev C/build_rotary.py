"""Export and check Rev C CAD at its axial and angular settings."""

from dataclasses import dataclass
from itertools import combinations
from math import dist

import cadquery as cq

from indexing import (
    ANGLES, AXIAL_END_GAP, LOAD_INDEX, PIN_ENGAGEMENT, PIN_DIAMETER, PITCH_RADIUS, SLOT_LENGTH, SLOT_WIDTH,
    ROOT, TRACK_END, TRACK_START, axial, bearing_yoke, carriage_parts, dial_face,
    dial_slot_location, drive_key, index_hub, keyed_transfer_bridge, plain_thrust_bracket,
    rotate_about_axis, rotating_parts, wheel_pin_mount,
)
from build import DISTANCE_TOL, VOLUME_TOL, assembly, check_clear, contact_volume, machine_model  # noqa: E402
from fixture import (  # noqa: E402
    COLORS, INDEX_GAP, INDEX_POINTS, LIMIT_N, SIZES, build_fixed, cyl, head_parts, stop_parts,
)

CAD = ROOT / 'CAD'
COLORS.update({'dial': cq.Color(.11, .23, .31), 'bearing': cq.Color(.51, .61, .70),
               'marking': cq.Color(.94, .95, .98)})


@dataclass(frozen=True)
class Pose:
    name: str
    delta: float = 0
    angle: float = 0
    lift: float = INDEX_GAP
    test: bool = False
    swing: float = 0
    swing_pin: bool = True
    axial_locked: bool = True
    rotary_locked: bool = True
    suspended: float = 0
    float_y: float = 0


def groups(size, pose, markings=False):
    station = SIZES[size]
    return (
        [('machine', machine_model(), 'machine')],
        build_fixed() + stop_parts(station.spec),
        carriage_parts(station, pose.delta, pose.lift, pose.axial_locked, pose.rotary_locked),
        head_parts(station, pose.test, pose.swing, pose.swing_pin),
        rotating_parts(station, pose.delta, pose.lift, pose.angle, pose.suspended, pose.float_y, markings),
    )


def scene(size, pose):
    return [part for group in groups(size, pose, markings=True) for part in group]


def check_group(first, second, context):
    for name_a, a, _ in first:
        for name_b, b, _ in second:
            check_clear(a, b, f'{context}: {name_a} / {name_b}')


def contact(a, b, description):
    assert a.val().distance(b.val()) < DISTANCE_TOL, description


def check_case(size, pose, save=False, check_internals=False):
    label = f'{size} {pose.name}'
    machine, fixed, carriage, press, rotary = groups(size, pose)
    parts = dict((name, shape) for group in (machine, fixed, carriage, press, rotary)
                 for name, shape, _ in group)
    for name, shape in parts.items():
        assert shape.val().isValid(), (label, name)
    for first, second in combinations((machine, fixed, carriage, press, rotary), 2):
        check_group(first, second, label)
    for first, second in combinations(rotary, 2):
        check_group([first], [second], label)
    if check_internals:
        for first, second in combinations(carriage, 2):
            check_group([first], [second], label)

    roller = parts['keyed_roller']
    dial = parts['rotary_index_hub']
    assert abs(parts['machine'].val().distance(roller.val()) - pose.lift - pose.suspended) < DISTANCE_TOL, label
    if not pose.suspended:
        for side in ('near', 'far'):
            contact(parts[f'positive_bearing_{side}_624_zz'], dial, label)
            contact(parts[f'negative_bearing_{side}_624_zz'], roller, label)
    if pose.test:
        contact(parts['v_contact_shoe'], roller, label)
        face = cyl(61.9, .1, z=-.1).cut(cyl(3, .1, z=-.1))
        probe = roller.translate((0, 0, -.02))
        assert contact_volume(face, probe) > .01, label
        assert abs(contact_volume(face, probe) - contact_volume(parts['machine'], probe)) < VOLUME_TOL, label

    if pose.rotary_locked:
        assert pose.angle in ANGLES and not pose.suspended, label
        room = dial.val().distance(parts['positive_rotary_pin'].val())
        assert abs(room - (SLOT_WIDTH - PIN_DIAMETER)/2) < DISTANCE_TOL, (label, room)
        face_y = pose.delta + SIZES[size].spec.station + dial_face(SIZES[size]) + pose.float_y
        engagement = face_y - parts['positive_rotary_pin'].val().BoundingBox().ymin
        assert engagement >= PIN_ENGAGEMENT - AXIAL_END_GAP - DISTANCE_TOL, (label, engagement)
    else:
        assert dial.val().distance(parts['positive_rotary_pin'].val()) >= 2.2 - DISTANCE_TOL, label

    if save:
        assembly([(name, shape, role) for group in (machine, fixed, carriage, press, rotary)
                  for name, shape, role in group], f'{size}_{pose.name}').save(str(CAD / f'{size}_{pose.name}.step'))
    print(f'{label}: axial {pose.delta:+g} mm, angle {pose.angle:g}°, checked', flush=True)


def check_dial(station):
    dial = index_hub(station)
    step = 45
    assert len(ANGLES) == 8 and ANGLES[-1] == 360-step
    assert TRACK_START + AXIAL_END_GAP < -2.5 and TRACK_END - AXIAL_END_GAP > 2.5
    assert min(dist(a, b) for a, b in combinations(map(dial_slot_location, ANGLES), 2)) > SLOT_LENGTH
    for angle in ANGLES:
        x, z = dial_slot_location(angle)
        bore = axial(PIN_DIAMETER, 6, dial_face(station)-7, z, x)
        aligned = rotate_about_axis(bore, angle).val().Center()
        assert abs(aligned.x) < DISTANCE_TOL and abs(aligned.z-PITCH_RADIUS) < DISTANCE_TOL
        assert contact_volume(dial, bore) < VOLUME_TOL
        for radial_float in (-.25, .25):
            shifted = axial(PIN_DIAMETER, 6, dial_face(station)-7,
                            z+radial_float*z/PITCH_RADIUS, x+radial_float*x/PITCH_RADIUS)
            assert contact_volume(dial, shifted) < VOLUME_TOL


def check_load_sweep(size, station):
    assert LOAD_INDEX in INDEX_POINTS and LOAD_INDEX <= station.spec.travel
    machine, fixed, carriage, _, rotary = groups(size, Pose('loading_sweep', LOAD_INDEX))
    for angle in range(0, -91, -5):
        head = head_parts(station, swing=angle, pin_locked=False)
        check_group(head, machine + fixed + carriage + rotary, f'{size} loading sweep {angle}°')
    print(f'{size} swing to park at axial {LOAD_INDEX:+g} mm, checked every 5°', flush=True)


def export(model, name):
    assert model.val().isValid() and len(model.val().Solids()) == 1, name
    cq.exporters.export(model, str(CAD / 'machined' / f'{name}.step'))


def main():
    (CAD / 'machined').mkdir(parents=True, exist_ok=True)
    export(keyed_transfer_bridge(), 'keyed_transfer_bridge')
    for size, station in SIZES.items():
        check_dial(station)
        check_load_sweep(size, station)
        export(index_hub(station), f'{size}_keyed_handwheel')
        export(drive_key(station), f'{size}_drive_key_example')
        export(bearing_yoke(station, True), f'{size}_keyed_bearing_yoke')
        export(bearing_yoke(station, False), f'{size}_plain_bearing_yoke')
        export(wheel_pin_mount(station), f'{size}_rotary_pin_bracket')
        export(plain_thrust_bracket(station), f'{size}_plain_thrust_bracket')
        check_case(size, Pose('load', LOAD_INDEX, swing=-90, rotary_locked=False, suspended=75), save=True)
        check_case(size, Pose('free_turn', 100, 22.5, rotary_locked=False), save=True)
        check_case(size, Pose('test_045', 100, 45, lift=0, test=True), save=True, check_internals=True)
        for sign in (-1, 1):
            suffix = 'minus' if sign < 0 else 'plus'
            delta = sign * station.spec.travel
            check_case(size, Pose(f'end_test_{suffix}', delta, 315, lift=0, test=True,
                                  float_y=sign*AXIAL_END_GAP), save=sign > 0)
            check_case(size, Pose(f'end_index_{suffix}', delta, 112.5, axial_locked=False,
                                  rotary_locked=False, float_y=sign*AXIAL_END_GAP))
        check_case(size, Pose('drop_midway', LOAD_INDEX, swing=-90, rotary_locked=False, suspended=19))
    print(f'Nominal travel verified. Commission the actual face force at or below {LIMIT_N:.2f} N.', flush=True)


if __name__ == '__main__':
    main()

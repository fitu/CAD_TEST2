"""Generate and check the Rev B operator positions."""

from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import sqrt
from pathlib import Path

import cadquery as cq

from fixture import (
    COLORS, INDEX_GAP, INDEX_POINTS, LIMIT_N, ROOT, SHOE_LIFT, SIZES,
    build_fixed, carrier_frame, gravity_core, head_parts, index_strip, insert,
    lever_sector, lift_fork, parts_moving, pressure_shoe, roller_model, stop_angle, stop_parts,
    transfer_bridge,
)
from geometry import cyl

CAD = ROOT / 'CAD'
MACHINE = ROOT.parent.parent / 'WEIGHT TEST' / 'MACHINE.stp'
VOLUME_TOL = 1e-4
DISTANCE_TOL = 1e-5


@dataclass(frozen=True)
class Pose:
    name: str
    delta: float = 0
    lift: float = INDEX_GAP
    test: bool = False
    swing: float = 0
    pin: bool = True
    index_lock: bool = True
    suspended: float = 0


def contact_volume(first, second):
    return first.val().intersect(second.val()).Volume()


def check_clear(a, b, context):
    first, second = a.val().BoundingBox(), b.val().BoundingBox()
    if (first.xmax <= second.xmin or second.xmax <= first.xmin or
            first.ymax <= second.ymin or second.ymax <= first.ymin or
            first.zmax <= second.zmin or second.zmax <= first.zmin):
        return
    volume = contact_volume(a, b)
    if volume > VOLUME_TOL:
        raise ValueError(f'{context}: {volume:.5f} mm³ overlap')


@cache
def machine_model():
    return cq.importers.importStep(str(MACHINE)).rotate((0, 0, 0), (1, 0, 0), 90)


@cache
def fixed_for_size(size):
    return build_fixed() + stop_parts(SIZES[size].spec)


@cache
def nominal_roller(size):
    return roller_model(SIZES[size].spec)


def stan_model(size, pose):
    station = SIZES[size]
    machine = machine_model()
    roller = nominal_roller(size).translate((0, pose.delta, pose.lift + pose.suspended))
    fixed = fixed_for_size(size)
    moving = parts_moving(station, pose.delta, pose.lift, pose.index_lock)
    head = head_parts(station, pose.test, pose.swing, pose.pin)
    return machine, roller, fixed, moving, head


def scene(size, pose):
    machine, roller, fixed, moving, head = stan_model(size, pose)
    return [('machine', machine, 'machine'), ('roller', roller, 'roller'), *fixed, *moving, *head]


def assembly(parts, name):
    model = cq.Assembly(name=name)
    for label, solid, role in parts:
        model.add(solid, name=label, color=COLORS[role])
    return model


def check_case(size, pose, save=False):
    description = f'{size} {pose.name}'
    machine, roller, fixed, moving, head = stan_model(size, pose)
    check_clear(machine, roller, f'{description}: roller / machine')
    assert abs(roller.val().distance(machine.val()) - pose.lift - pose.suspended) < DISTANCE_TOL
    if pose.test:
        face = cyl(61.9, .1, z=-.1).cut(cyl(3, .1, z=-.1))
        probe = roller.translate((0, 0, -.02))
        assert contact_volume(face, probe) > .01
        assert abs(contact_volume(face, probe) - contact_volume(machine, probe)) < VOLUME_TOL

    for label, solid, _ in fixed + moving + head:
        assert solid.val().isValid(), label
        check_clear(machine, solid, f'{description}: machine / {label}')
        check_clear(roller, solid, f'{description}: roller / {label}')
    for group_a, group_b in ((moving, fixed), (head, fixed), (head, moving)):
        for label_a, a, _ in group_a:
            for label_b, b, _ in group_b:
                check_clear(a, b, f'{description}: {label_a} / {label_b}')

    if pose.test and pose.delta == 100:
        for group in (fixed, moving, head):
            for (name_a, a, _), (name_b, b, _) in combinations(group, 2):
                check_clear(a, b, f'{description}: {name_a} / {name_b}')

    if not pose.suspended:
        for end in ('positive', 'negative'):
            journal = next(solid for name, solid, _ in moving if name == f'{end}_open_journal_insert')
            assert journal.val().distance(roller.val()) < DISTANCE_TOL
    if not pose.swing:
        h = {name: shape for name, shape, _ in head}
        shoe_gap = h['v_contact_shoe'].val().distance(roller.val())
        if pose.test:
            assert shoe_gap < DISTANCE_TOL, shoe_gap
        else:
            # At the raised position the nearest point can be at the end of a
            # finite V face, so this expression is a lower bound.
            assert shoe_gap >= (SHOE_LIFT - pose.lift) / sqrt(2) - 2e-4, shoe_gap
        # Lever picks up the collar during indexing. It is clear of the collar
        # and hence out of the vertical test force path at the TEST stop.
        fork, collar = h['test_index_lever'], h['lift_collar_and_dashpot_link']
        check_clear(fork, collar, f'{description}: fork / gravity collar')
        if pose.test:
            assert fork.val().distance(collar.val()) >= 2.0

    if save:
        model = assembly([('machine', machine, 'machine'), ('roller', roller, 'roller'),
                          *fixed, *moving, *head], f'{size}_{pose.name}')
        model.save(str(CAD / f'{size}_{pose.name}.step'))
    print(f'{description}: Y {pose.delta:+g}, journal lift {pose.lift:g}, checked')


def export_part(model, name, printable=False):
    assert model.val().isValid() and len(model.val().Solids()) == 1, name
    folder = CAD / ('print' if printable else 'machined')
    folder.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(model, str(folder / f'{name}.step'))
    if printable:
        z_min = model.val().BoundingBox().zmin
        cq.exporters.export(model.translate((0, 0, -z_min)),
                            str(folder / f'{name}.stl'), tolerance=.04)


def main():
    CAD.mkdir(exist_ok=True)
    export_part(transfer_bridge(), 'transfer_bridge')
    export_part(index_strip(), 'index_strip_25_mm')
    export_part(lift_fork(), 'lever_fork')
    export_part(lever_sector(), 'lever_latch_sector')
    export_part(gravity_core(), 'gravity_core')
    export_part(pressure_shoe(), 'pressure_shoe', True)
    for name, station in SIZES.items():
        spec = station.spec
        export_part(carrier_frame(station), f'{name}_cradle_weldment')
        export_part(stop_angle(station), f'{name}_axial_stop_angle')
        export_part(insert(spec.journal_d), f'{name}_open_insert', True)
        assert spec.travel in INDEX_POINTS
        check_case(name, Pose('load', swing=-90, suspended=75), save=True)
        check_case(name, Pose('index', delta=100, index_lock=False), save=True)
        check_case(name, Pose('test', delta=100, lift=0, test=True), save=True)
        check_case(name, Pose('end_test', delta=spec.travel, lift=0, test=True), save=True)
        check_case(name, Pose('negative_end_test', delta=-spec.travel, lift=0, test=True))
        check_case(name, Pose('negative_end_index', delta=-spec.travel, index_lock=False))
        check_case(name, Pose('positive_end_index', delta=spec.travel, index_lock=False))
        check_case(name, Pose('drop_midway', suspended=24, swing=-90))
        # Swing with the shoe raised and pin withdrawn before loading.
        for angle in (-10, -25, -55, -80):
            check_case(name, Pose(f'swing_{-angle}', swing=angle, pin=False))
    print(f'Face-force ceiling for commissioning remains {LIMIT_N:.2f} N.')


if __name__ == '__main__':
    main()

"""Export fixtures and check the FTIR positioning and contact envelope."""

from pathlib import Path

import cadquery as cq

from geometry import (
    APPROACH_GAP, COLORS, INDEX_LIFT, LIMIT_N, RAIL_BASE_Z, ROLLERS, carriage_plate,
    cyl, crosshead, end_stop, fixed_parts, format_two_ends, hanger_plate,
    press_parts, press_slider, press_top_plate, pressure_shoe, roller_model,
    saddle_insert, spring_plate, brake_angle, stop_parts, travel_stop, bench_hold_down_tab,
)

ROOT = Path(__file__).resolve().parent
CAD = ROOT / 'CAD'
EPS_VOLUME = 1e-4
EPS_DISTANCE = 1e-5


def volume(first, second):
    return first.val().intersect(second.val()).Volume()


def check_clear(first, second, context):
    # Skip boolean cuts for disjoint envelopes.
    a = first.val().BoundingBox()
    b = second.val().BoundingBox()
    if (a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or
            b.ymax < a.ymin or a.zmax < b.zmin or b.zmax < a.zmin):
        return
    overlap = volume(first, second)
    if overlap > EPS_VOLUME:
        raise ValueError(f'{context}: {overlap:.5f} mm³ interference')


def asset(model, name, folder, printable=False):
    if not model.val().isValid() or len(model.val().Solids()) != 1:
        raise ValueError(f'{name}: expected one valid solid')
    folder.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(model, str(folder / f'{name}.step'))
    if printable:
        plate_pose = model.translate((0, 0, -model.val().BoundingBox().zmin))
        cq.exporters.export(plate_pose, str(folder / f'{name}.stl'), tolerance=.04)


def export_parts():
    for name, shape in (
        ('block_adapter_plate', carriage_plate()), ('spring_anchor_plate', spring_plate()),
        ('journal_hanger_plate', hanger_plate()), ('hanger_crosshead', crosshead()),
        ('axial_stop_angle', end_stop()), ('press_spindle_plate', press_top_plate()),
        ('press_slider', press_slider()), ('carriage_brake_angle', brake_angle()),
        ('bench_hold_down_tab', bench_hold_down_tab()),
        ('travel_stop', travel_stop().translate((-210, 0, -RAIL_BASE_Z))),
    ):
        asset(shape, name, CAD / 'machined')
    for name, spec in ROLLERS.items():
        asset(saddle_insert(spec.journal_d), f'{name}_journal_insert', CAD / 'print', True)
    asset(pressure_shoe(), 'common_pressure_shoe', CAD / 'print', True)


def build_case(name, spec, delta, lift, pressed, machine, fixed, export_name=None):
    roller = roller_model(spec).translate((0, delta, lift))
    moving = format_two_ends(spec, delta, lift)
    press = press_parts(spec, lift, pressed)
    fixture = fixed + moving + press

    check_clear(roller, machine, f'{name}: roller / machine')
    machine_gap = roller.val().distance(machine.val())
    assert abs(machine_gap - lift) < EPS_DISTANCE, (name, delta, lift, machine_gap)
    if pressed:
        # Distinguish the annular face at Z=0 from shoulders and housing.
        face = cyl(61.9, .1, z=-.1).cut(cyl(3, .1, z=-.1))
        dipped = roller.translate((0, 0, -.02))
        intended = volume(face, dipped)
        assert intended > .01
        assert abs(volume(machine, dipped) - intended) < EPS_VOLUME
    for label, solid, _ in fixture:
        assert solid.val().isValid(), label
        check_clear(machine, solid, f'{name}: {label} / machine')
        check_clear(roller, solid, f'{name}: {label} / roller')
    for side in ('positive', 'negative'):
        insert = next(part for label, part, _ in moving if label == f'{side}_journal_insert')
        assert insert.val().distance(roller.val()) < EPS_DISTANCE
    shoe = press[0][1]
    target_shoe_gap = 0 if pressed else 9 / (2 ** .5)
    assert abs(shoe.val().distance(roller.val()) - target_shoe_gap) < 1e-4

    for label_a, first, _ in moving:
        for label_b, second, _ in fixed + press:
            check_clear(first, second, f'{name}: {label_a} / {label_b}')
    for label_a, first, _ in press:
        for label_b, second, _ in fixed:
            check_clear(first, second, f'{name}: {label_a} / {label_b}')

    if delta == 0 and pressed:
        for group in (fixed, moving, press):
            for index, (label_a, first, _) in enumerate(group):
                for label_b, second, _ in group[index + 1:]:
                    check_clear(first, second, f'{name}: {label_a} / {label_b}')

    if export_name is not None:
        assembly = cq.Assembly(name=export_name)
        for label, part, role in [('machine', machine, 'machine'), ('roller', roller, 'roller'), *fixture]:
            assembly.add(part, name=label, color=COLORS[role])
        assembly.save(str(CAD / f'{export_name}.step'))
    print(f'{name:5s}  translation {delta:+6.1f}  face gap {machine_gap:.2f}  '
          f'{"press engaged" if pressed else "press raised"}')


def run_cases(machine, fixed):
    for name, spec in ROLLERS.items():
        fixed_with_stops = fixed + stop_parts(spec)
        build_case(name, spec, 0, 0, True, machine, fixed_with_stops, f'{name}_test')
        build_case(name, spec, 0, INDEX_LIFT, False, machine, fixed_with_stops, f'{name}_index')
        build_case(name, spec, 0, APPROACH_GAP, False, machine, fixed_with_stops)
        for sense in (-1, 1):
            delta = sense * spec.travel
            build_case(name, spec, delta, INDEX_LIFT, False, machine, fixed_with_stops)
            out = f'{name}_end_test' if sense > 0 else None
            build_case(name, spec, delta, 0, True, machine, fixed_with_stops, out)
            build_case(name, spec, delta / 2, INDEX_LIFT, False, machine, fixed_with_stops)


def main():
    export_parts()
    machine = cq.importers.importStep(str(ROOT.parent / 'WEIGHT TEST' / 'MACHINE.stp'))
    machine = machine.rotate((0, 0, 0), (1, 0, 0), 90)
    fixed = fixed_parts()
    print(f'FTIR total-force design ceiling: {LIMIT_N:.2f} N')
    run_cases(machine, fixed)


if __name__ == '__main__':
    main()

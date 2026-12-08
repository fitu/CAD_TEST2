"""CadQuery model and interference audit for the Weight Test Rev B fixture."""
from pathlib import Path
from math import sqrt
import cadquery as cq
from carrier import FOLLOWER_LEVELS, make_carrier, print_parts, steel_strip

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CAD'
PRINT = OUT / 'print'
PRINT.mkdir(parents=True, exist_ok=True)
BENCH_Z = -243.5
POST_BASE = -234
POST_TOP = 8
LINEAR_TOL = 1e-5
VOLUME_TOL = 1e-4
colors = {
    'machine': cq.Color(.55, .59, .64), 'roller': cq.Color(.75, .78, .81),
    'printed': cq.Color(.10, .43, .62), 'live': cq.Color(.12, .46, .63),
    'stationary': cq.Color(.88, .43, .19), 'post': cq.Color(.35, .39, .43),
    'reference': cq.Color(.42, .46, .49), 'hardware': cq.Color(.59, .62, .66),
    'weight': cq.Color(.32, .34, .38),
}
configs = {
    'large': dict(radius=36, body=770, inner_d=17, inner_l=28, outer_d=15, outer_l=18, station=422),
    'small': dict(radius=20, body=330, inner_d=10, inner_l=14, outer_d=8, outer_l=30, station=194),
}


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)


def z_cylinder(d, h, x=0, y=0, z=0):
    return cq.Workplane('XY', origin=(x, y, z)).circle(d / 2).extrude(h)


def y_cylinder(d, h, y, z):
    return cq.Workplane('XZ', origin=(0, y, z)).circle(d / 2).extrude(-h)


def volume(first, second):
    return first.val().intersect(second.val()).Volume()


def export(solid, path, printable=False):
    shape = solid.val()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError(f'Expected one valid solid for {path}')
    cq.exporters.export(solid, str(path.with_suffix('.step')))
    if printable:
        flat = solid.translate((0, 0, -shape.BoundingBox().zmin))
        cq.exporters.export(flat, str(path.with_suffix('.stl')), tolerance=.05)


def bench_foot():
    foot = box(90, 68, 12, (0, 0, 6))
    foot = foot.cut(box(40.6, 40.6, 2.5, (0, 0, 10.75)))
    foot = foot.cut(z_cylinder(8.5, 12)).cut(z_cylinder(15, 5))
    for x in (-34, 34):
        for y in (-23, 23):
            slot = cq.Workplane('XY').center(x, y).slot2D(11.8, 6.8).extrude(12)
            foot = foot.cut(slot)
    return foot


def bridge(z=0):
    cap = box(46, 12, 6, (0, 0, z + 3))
    for x in (-17.5, 17.5):
        cap = cap.cut(z_cylinder(4.5, 6, x, z=z))
    return cap


def journal_guide(radius, diameter, tip_offset):
    guide_floor = radius - diameter / 2 - 2.5
    guide_top = radius + diameter / 2 + 6
    base = guide_floor - 6
    guide = box(46, 12, guide_top - base, (0, 0, (guide_top + base) / 2))
    guide = guide.cut(box(diameter + .6, 14, guide_top - guide_floor + 1,
                          (0, 0, (guide_top + guide_floor + 1) / 2)))
    for x in (-17.5, 17.5):
        web = box(11, tip_offset + 12, 13, (x, (tip_offset + 6) / 2, base + 6.5))
        guide = guide.union(web)
        guide = guide.cut(z_cylinder(5.5, 6, x, z=guide_top - 6))
    back = box(46, 8, radius + 1, (0, tip_offset + 8, (radius + 17) / 2))
    guide = guide.union(back)
    socket_y = tip_offset + 25
    socket = box(46, 46, 16, (0, socket_y, 10))
    socket = socket.cut(z_cylinder(8.6, 10, y=socket_y, z=8))
    socket = socket.cut(z_cylinder(15.4, 5, y=socket_y, z=13))
    guide = guide.union(socket).cut(box(40.6, 40.6, 6, (0, socket_y, 5)))
    # Cut the tunnel through the combined wall and socket. Recess is sized
    # for an M5 insert selected for this pilot, or adjust to vendor dimensions.
    guide = guide.cut(y_cylinder(5.2, 9, tip_offset + 4, radius))
    guide = guide.cut(y_cylinder(6.4, 6, tip_offset + 6, radius))
    return guide, guide_top


def machine_model():
    return cq.importers.importStep(str(ROOT.parent / 'MACHINE.stp')).rotate(
        (0, 0, 0), (1, 0, 0), 90)


def assert_no_overlap(first, second, context):
    common = volume(first, second)
    if common > VOLUME_TOL:
        raise ValueError(f'{context}: {common:.4f} mm³ overlap')


def build(name, radius, body, inner_d, inner_l, outer_d, outer_l, station):
    machine = machine_model()
    tip = body / 2 + inner_l + outer_l
    roller = y_cylinder(radius * 2, body, -body / 2, radius)
    for d, length, start in ((inner_d, inner_l, body / 2),
                              (outer_d, outer_l, body / 2 + inner_l)):
        journal = y_cylinder(d, length, start, radius)
        roller = roller.union(journal).union(journal.mirror('XZ'))

    active_ring = z_cylinder(61.9, .1, z=-.1).cut(z_cylinder(3, .1, z=-.1))
    first_contact = roller.translate((0, 0, -.02))
    active_overlap = volume(first_contact, active_ring)
    assert active_overlap > .01
    assert abs(volume(first_contact, machine) - active_overlap) < VOLUME_TOL
    assert_no_overlap(roller, machine, f'{name} roller at Z=0')
    assert roller.val().distance(machine.val()) < LINEAR_TOL

    guide, guide_top = journal_guide(radius, outer_d, tip - station)
    export(guide, PRINT / f'{name}_journal_guide', True)
    export(roller, OUT / f'{name}_roller_reference')
    foot = bench_foot()
    parts = []
    for side, suffix in ((1, 'pos'), (-1, 'neg')):
        def place(solid):
            oriented = solid.translate((0, station, 0))
            return oriented if side == 1 else oriented.mirror('XZ')
        yc = side * (tip + 25)
        post = box(40, 40, POST_TOP - POST_BASE, (0, yc, (POST_TOP + POST_BASE) / 2))
        stop_shaft = y_cylinder(4.9, 18.5, tip - station + .8, radius)
        stop_head = y_cylinder(8.5, 3.5, tip - station + 19.3, radius)
        parts.extend([
            (f'guide_{suffix}', place(guide), 'printed'),
            (f'bridge_{suffix}', place(bridge(guide_top)), 'printed'),
            (f'axial_stop_{suffix}', place(stop_shaft.union(stop_head)), 'hardware'),
            (f'journal_post_{suffix}', post, 'post'),
            (f'journal_foot_{suffix}', foot.translate((0, yc, BENCH_Z)), 'printed'),
            (f'tower_foot_{suffix}', foot.translate((side * 180, 0, BENCH_Z)), 'printed'),
        ])

    apex = radius * (1 + sqrt(2))
    center_parts = make_carrier(apex, stack_height=165)
    parts.extend(center_parts)
    all_labels = [label for label, _, _ in parts]
    assert len(set(all_labels)) == len(all_labels)
    for label, part, role in parts:
        if role in {'hardware', 'reference'}:
            continue
        if not part.val().isValid():
            raise ValueError(f'{name}: invalid shape {label}')
        assert_no_overlap(part, machine, f'{name} {label}/machine')
        assert_no_overlap(part, roller, f'{name} {label}/roller')
        if label.startswith(('guide_', 'bridge_')):
            for dz in (-2, 2):
                assert_no_overlap(part, roller.translate((0, 0, dz)), f'{name} {label}/roller dz={dz}')
    # Roller alone slides vertically through the journal safety windows.
    for label, part, _ in parts:
        if label.startswith('axial_stop_'):
            for dz in (-2, 0, 2):
                assert_no_overlap(part, roller.translate((0, 0, dz)), f'{name} {label}/roller dz={dz}')

    live = [(label, part) for label, part, role in center_parts if role == 'live']
    stationary = [(label, part) for label, part, role in center_parts if role in ('post','stationary')]
    for live_label, live_part in live:
        for stationary_label, stationary_part in stationary:
            assert_no_overlap(live_part, stationary_part, f'{name} {live_label}/{stationary_label}')
            for dz in (-2, 2):
                assert_no_overlap(live_part.translate((0, 0, dz)), stationary_part,
                                  f'{name} {live_label}/{stationary_label} dz={dz}')

    # The centered carrier touches only the roller. Exercise two deliberately
    # out-of-window poses to confirm that the guards become effective.
    saddle = dict(live)['saddle']
    assert saddle.val().distance(roller.val()) < LINEAR_TOL
    bearings = {label: part for label, part in stationary if label.startswith('bearing_')
                and not label.startswith('bearing_arm')}
    for bearing in bearings.values():
        gap = min(part.val().distance(bearing.val()) for label, part in live
                  if label.startswith('guide_strip'))
        assert abs(gap - .30) < LINEAR_TOL, (name, gap)
    z_pivot = apex + sum(FOLLOWER_LEVELS) / 2
    for sign in (-1, 1):
        strips = [part.rotate((0, 0, z_pivot), (0, 1, z_pivot), sign * .8)
                  for label, part in live if label.startswith('guide_strip')]
        engaged = [label for label, bearing in bearings.items()
                   if any(volume(strip, bearing) > VOLUME_TOL for strip in strips)]
        assert len(engaged) == 2, (name, sign, engaged)
        assert {label.rsplit('_', 1)[1] for label in engaged} == {'upper', 'lower'}
    catches = [part for label, part in stationary if label.startswith('emergency_catch')]
    assert len(catches) == 2
    for catch in catches:
        assert abs(saddle.val().distance(catch.val()) - 1.5) < LINEAR_TOL
        assert volume(saddle.translate((0, 0, -2.6)), catch) > VOLUME_TOL
    for sign in (-1, 1):
        translated = saddle.translate((0, sign * 1.6, 0))
        assert any(volume(translated, catch) > VOLUME_TOL for catch in catches)

    fixed = [(label, part) for label, part, role in parts if role in ('printed', 'post', 'stationary')]
    for index, (left_label, left) in enumerate(fixed):
        for right_label, right in fixed[index + 1:]:
            assert_no_overlap(left, right, f'{name} {left_label}/{right_label}')

    fixture = cq.Assembly(name=f'{name}_fixture')
    installed = cq.Assembly(name=f'{name}_installed')
    exploded = cq.Assembly(name=f'{name}_exploded')
    installed.add(machine, name='machine', color=colors['machine'])
    installed.add(roller, name='roller', color=colors['roller'])
    exploded.add(machine, name='machine', color=colors['machine'])
    exploded.add(roller.translate((0, 0, 120)), name='roller', color=colors['roller'])
    for label, solid, role in parts:
        color = colors['weight' if 'weight' in label and role == 'reference' else role]
        installed.add(solid, name=label, color=color)
        if not ('weight' in label and role == 'reference'):
            fixture.add(solid, name=label, color=color)
        shift = (0, 0, 0)
        if role in ('live', 'reference') and not label.startswith('axial'):
            shift = (0, 0, 185)
        if label.startswith(('bridge_', 'guide_', 'axial_stop_')):
            shift = (0, 0, 72 if label.startswith('bridge_') else 36)
        elif role == 'stationary':
            shift = (75 if solid.val().Center().x > 0 else -75, 0, 15)
        exploded.add(solid.translate(shift), name=label, color=color)

    for model in (fixture, installed, exploded):
        model.save(str(OUT / f'{model.name}.step'))
    print(f'{name}: first contact confined to sensor face; journals ±2 mm; '
          'moving carrier ±2 mm; opposing follower and fault-catch engagement verified.')
    return installed, exploded


def build_all():
    export(bench_foot(), PRINT / 'bench_foot', True)
    export(bridge(), PRINT / 'journal_bridge', True)
    export(steel_strip(), OUT / 'steel_guide_strip')
    for name, part in print_parts().items():
        export(part, PRINT / name, True)
    for name, config in configs.items():
        build(name, **config)


if __name__ == '__main__':
    build_all()

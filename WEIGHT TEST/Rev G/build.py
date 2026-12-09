"""Build the Rev G tripod stands and verify the two roller installations."""

from pathlib import Path

import cadquery as cq

from adapter import make_adapter
from tripod import BENCH_Z, box, foot_margin, support_body

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CAD'
PRINT = OUT / 'print'
OVERLAP_TOL = 1e-4

configs = {
    'large': dict(radius=36, body=770, inner_d=17, inner_l=28, outer_d=15,
                  outer_l=18, station=419, stand_y=419, adapted=False),
    'small': dict(radius=20, body=330, inner_d=10, inner_l=14, outer_d=8,
                  outer_l=30, station=194, stand_y=236, adapted=True),
}

COLORS = {
    'machine': cq.Color(.55, .59, .64),
    'roller': cq.Color(.76, .80, .84),
    'support': cq.Color(.12, .43, .65),
    'adapter': cq.Color(.94, .57, .23),
}


def vertical_cylinder(diameter, length, z):
    return cq.Workplane('XY', origin=(0, 0, z)).circle(diameter / 2).extrude(length)


def axial_cylinder(diameter, length, y, z):
    return cq.Workplane('XZ', origin=(0, y, z)).circle(diameter / 2).extrude(-length)


def volume_overlap(first, second):
    return first.val().intersect(second.val()).Volume()


def check_clear(first, second, label):
    overlap = volume_overlap(first, second)
    if overlap > OVERLAP_TOL:
        raise ValueError(f'{label}: {overlap:.4f} mm³ solid interference')


def export(solid, file, printable=False, mesh_rotation=0):
    shape = solid.val()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError(f'{file}: expected one valid solid')
    file.parent.mkdir(parents=True, exist_ok=True)
    if printable:
        origin = solid.translate((0, 0, -shape.BoundingBox().zmin))
        cq.exporters.export(origin, str(file.with_suffix('.step')))
        mesh = solid.rotate((0, 0, 0), (1, 0, 0), mesh_rotation)
        bed_pose = mesh.translate((0, 0, -mesh.val().BoundingBox().zmin))
        cq.exporters.export(bed_pose, str(file.with_suffix('.stl')), tolerance=.05)
    else:
        cq.exporters.export(solid, str(file.with_suffix('.step')))


def print_static_geometry(adapted, radius, guide_offset):
    body = support_body().val()
    parts = [body, make_adapter().val()] if adapted else [body]
    total = sum(shape.Volume() for shape in parts)
    center = sum((shape.Center() * shape.Volume() for shape in parts), cq.Vector()) / total
    center_margin = foot_margin(center.x, center.y)
    guide_margin = foot_margin(0, guide_offset)
    assert center_margin > 0 and guide_margin > 0
    tip_per_kg = 9.80665 * center_margin / (radius - BENCH_Z)
    print(f'  Uniform-density CAD center of mass {center.toTuple()}; '
          f'pad-center margin {center_margin:.1f} mm; guide projection margin {guide_margin:.1f} mm. '
          f'Static tip estimate {tip_per_kg:.2f} N per kg of finished stand mass.')

def build(name, radius, body, inner_d, inner_l, outer_d, outer_l, station, stand_y, adapted):
    machine = cq.importers.importStep(str(ROOT.parent / 'MACHINE.stp')).rotate(
        (0, 0, 0), (1, 0, 0), 90)
    roller = axial_cylinder(radius * 2, body, -body / 2, radius)
    for d, length, start in ((inner_d, inner_l, body / 2),
                              (outer_d, outer_l, body / 2 + inner_l)):
        journal = axial_cylinder(d, length, start, radius)
        roller = roller.union(journal).union(journal.mirror('XZ'))
    check_clear(roller, machine, f'{name}: roller/machine')
    assert roller.val().distance(machine.val()) < 1e-5
    first_contact = roller.translate((0, 0, -.02))
    surface = vertical_cylinder(61.9, .1, -.1).cut(vertical_cylinder(3, .1, -.1))
    contact_volume = volume_overlap(first_contact, surface)
    assert contact_volume > .01
    assert abs(volume_overlap(first_contact, machine) - contact_volume) < OVERLAP_TOL

    positive = []
    contents = [('support', support_body(), 'support')]
    if adapted:
        contents.append(('adapter', make_adapter(), 'adapter'))
    for label, part, role in contents:
        if adapted:
            part = part.rotate((0, 0, 0), (0, 0, 1), 180)
        positive.append((label, part.translate((0, stand_y, 0)), role))
    for index, (label, first, _) in enumerate(positive):
        for other, second, _ in positive[index + 1:]:
            check_clear(first, second, f'{name}: {label}/{other}')
    if adapted:
        pieces = dict((label, shape) for label, shape, _ in positive)
        body_shape = pieces['support']
        adapter_shape = pieces['adapter']
        for raise_mm in (0.5, 3, 10, 20, 30, 42):
            check_clear(body_shape, adapter_shape.translate((0, 0, raise_mm)),
                        f'Adapter sliding transit, lift {raise_mm} mm')
        assert adapter_shape.val().distance(body_shape.val()) < 1e-5
    parts = []
    for label, part, role in positive:
        parts.append((f'{label}_pos', part, role))
        parts.append((f'{label}_neg', part.rotate((0, 0, 0), (0, 0, 1), 180), role))
    for label, part, _ in parts:
        check_clear(part, machine, f'{name}: {label}/machine')
        check_clear(part, roller, f'{name}: {label}/roller')
        if label.startswith(('support_', 'adapter_')):
            for dy in (-.8, 0, .8):
                for dz in (-2, 0, 2):
                    moved = roller.translate((0, dy, dz))
                    check_clear(part, moved, f'{name}: {label} {dy=}, {dz=}')
            sign = 1 if label.endswith('_pos') else -1
            for travel in (2, 6, 10, 16, 22, 28):
                staged = part.translate((0, sign * travel, 0))
                check_clear(staged, roller, f'{name}: axial installation {label} {travel=}')
    guiding = next(part for label, part, _ in positive if label == ('adapter' if adapted else 'support'))
    assert abs(guiding.val().distance(roller.val()) - .3) < 1e-5
    # Check that a slender feeler can reach the blind end from above.
    journal_tip = body / 2 + inner_l + outer_l
    feeler = box(4, .6, 48, (0, journal_tip + .4, radius + 24))
    check_clear(guiding, feeler, f'{name}: axial witness opening')
    check_clear(roller, feeler, f'{name}: axial witness/roller')
    minimum_gap = min(part.val().distance(machine.val()) for _, part, _ in parts)
    print(f'{name}: machine gap {minimum_gap:g} mm; clearance verified at combined '
          f'journal limits and along axial installation; guide station ±{station}.')
    print_static_geometry(adapted, radius, stand_y - station if adapted else 0)

    fixture = cq.Assembly(name=f'{name}_fixture')
    installed = cq.Assembly(name=f'{name}_installed')
    exploded = cq.Assembly(name=f'{name}_exploded')
    stand = cq.Assembly(name=f'{name}_stand')
    installed.add(machine, name='machine', color=COLORS['machine'])
    installed.add(roller, name='roller', color=COLORS['roller'])
    exploded.add(machine, name='machine', color=COLORS['machine'])
    exploded.add(roller.translate((0, 0, 55)), name='roller', color=COLORS['roller'])
    for label, part, role in parts:
        color = COLORS[role]
        fixture.add(part, name=label, color=color)
        installed.add(part, name=label, color=color)
        direction = 1 if label.endswith('_pos') else -1
        dz = 52 if role == 'adapter' else 0
        exploded.add(part.translate((0, direction * 52, dz)), name=label, color=color)
    for label, part, role in positive:
        stand.add(part.translate((0, -stand_y, -BENCH_Z)), name=label, color=COLORS[role])

    for assembly in (fixture, installed, exploded, stand):
        assembly.save(str(OUT / f'{assembly.name}.step'))
    export(roller, OUT / f'{name}_roller_reference')
    return installed, exploded


def build_all():
    export(support_body(), PRINT / 'support_body', printable=True)
    export(make_adapter(), PRINT / 'small_adapter', printable=True, mesh_rotation=-90)
    for name, configuration in configs.items():
        build(name, **configuration)


if __name__ == '__main__':
    build_all()

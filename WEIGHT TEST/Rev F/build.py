"""Build the ballast-free Rev F stands and verify the two roller installations."""

from pathlib import Path

import cadquery as cq

from adapter import make_adapter, tongue
from vacuum import (
    ACTUATION_HEIGHT, ACTUATION_RADIUS, BENCH_Z, CUP_Y, MOUNT_PAD_THICKNESS,
    MOUNT_PITCH, MOUNT_WEB_THICKNESS, MOUNT_Z, PAD_THICKNESS,
    hold_down_demands, pads, vacuum_hardware,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CAD'
PRINT = OUT / 'print'
BASE_BOTTOM = BENCH_Z + PAD_THICKNESS
BASE_HEIGHT = 18
BASE_TOP = BASE_BOTTOM + BASE_HEIGHT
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
    'rubber': cq.Color(.16, .17, .19),
    'vacuum': cq.Color(.29, .34, .39),
    'metal': cq.Color(.62, .66, .69),
}


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)


def vertical_cylinder(diameter, length, z):
    return cq.Workplane('XY', origin=(0, 0, z)).circle(diameter / 2).extrude(length)


def axial_cylinder(diameter, length, y, z):
    return cq.Workplane('XZ', origin=(0, y, z)).circle(diameter / 2).extrude(-length)


def support_body():
    """Single printable body with an open base and two vacuum-cup stations."""
    beam_y = ((-209, -200), (-108, -88), (5, 29))
    body = box(30, 238, BASE_HEIGHT, (-83, -90, BASE_BOTTOM + BASE_HEIGHT / 2))
    body = body.union(body.mirror('YZ'))
    for back, front in beam_y:
        body = body.union(box(196, front - back, BASE_HEIGHT,
                              (0, (back + front) / 2, BASE_BOTTOM + BASE_HEIGHT / 2)))

    # The stepped front pedestal preserves hand clearance around the cup.
    shoulder_base = MOUNT_Z + 2.5
    shoulder_top = shoulder_base + 36
    pedestal_top = shoulder_base + 4.5
    web_top = shoulder_base + 3
    pedestal = box(78, 24, pedestal_top - BASE_BOTTOM,
                   (0, 17, (BASE_BOTTOM + pedestal_top) / 2))
    webs = (cq.Workplane('XZ', origin=(0, 6, 0))
            .polyline([(-98, BASE_BOTTOM), (98, BASE_BOTTOM), (98, BASE_TOP),
                       (39, web_top), (-39, web_top), (-98, BASE_TOP)])
            .close().extrude(-22))
    shoulder = (cq.Workplane('YZ', origin=(-29, 0, 0))
                .polyline([(5, shoulder_base), (29, shoulder_base),
                           (29, shoulder_base + 15), (18, shoulder_top), (-14, shoulder_top)])
                .close().extrude(58))
    mast_bottom = shoulder_top - 1
    mast = box(58, 32, 22 - mast_bottom, (0, 2, (mast_bottom + 22) / 2))
    head = box(58, 23, 36.5, (0, 6.5, 37.25))
    body = body.union(pedestal).union(webs).union(shoulder).union(mast).union(head).union(tongue())

    mount_top = MOUNT_Z + MOUNT_PAD_THICKNESS
    for y in CUP_Y:
        arm = (cq.Workplane('XZ', origin=(0, y - 10, 0))
               .polyline([(69, BASE_TOP - 3), (98, BASE_TOP - 3), (98, mount_top),
                          (13, mount_top), (13, MOUNT_Z), (48, MOUNT_Z)])
               .close().extrude(-20))
        body = body.union(arm).union(arm.mirror('YZ'))
        for x in (-MOUNT_PITCH / 2, MOUNT_PITCH / 2):
            pilot = vertical_cylinder(5.5, MOUNT_PAD_THICKNESS + 2, MOUNT_Z - 1)
            seat = vertical_cylinder(11, MOUNT_PAD_THICKNESS - MOUNT_WEB_THICKNESS + 1,
                                     MOUNT_Z + MOUNT_WEB_THICKNESS)
            body = body.cut(pilot.translate((x, y, 0))).cut(seat.translate((x, y, 0)))

    # The blind pocket and roof witness opening carry over from Rev E.
    journal = box(15.6, 18, 23.5, (0, 3.8, 37.75))
    witness = box(6, 2.8, 6.2, (0, 11.4, 52.5))
    return body.cut(journal).cut(witness)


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


def stand_contents(adapted):
    parts = [('support', support_body(), 'support'), *pads(), *vacuum_hardware()]
    if adapted:
        parts.append(('adapter', make_adapter(), 'adapter'))
    return parts


def check_vacuum_access():
    body = support_body()
    for y in CUP_Y:
        clearance = vertical_cylinder(ACTUATION_RADIUS * 2, ACTUATION_HEIGHT, BENCH_Z)
        check_clear(body, clearance.translate((0, y, 0)), f'vacuum lever access at Y={y}')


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
    for label, part, role in stand_contents(adapted):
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
        parts.append((f'{label}_neg', part.mirror('XZ'), role))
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
    demands = hold_down_demands(radius, stand_y - station if adapted else 0)
    print(f"{name}: under a 15 N journal-height pull, axial hold-down "
          f"{demands['pitch_n']:.1f} N, lateral total {demands['roll_total_n']:.1f} N, "
          f"front mount shear up to {demands['yaw_front_shear_n']:.1f} N.")
    print(f'{name}: machine gap {minimum_gap:g} mm; clearance verified at combined '
          f'journal limits and along axial installation; guide station ±{station}.')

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
        dz = {'rubber': -13, 'vacuum': -29, 'metal': -13, 'adapter': 52}.get(role, 0)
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
    check_vacuum_access()
    for name, configuration in configs.items():
        build(name, **configuration)


if __name__ == '__main__':
    build_all()

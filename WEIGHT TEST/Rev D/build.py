"""Build and verify the independent roller journal stands."""

from pathlib import Path

import cadquery as cq

from base import BENCH_Z, MOUNT_Y, PLATE_TOP_Z, base_plate, make_base, rubber_pad, stability

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CAD'
PRINT = OUT / 'print'
PLATE = OUT / 'fabrication'
MAST_TOP = 4.0
MAST_BOTTOM = -218.0
OVERLAP_TOL = 1e-4

configs = {
    'large': dict(radius=36, body=770, inner_d=17, inner_l=28,
                  outer_d=15, outer_l=18, station=419, orientation=1),
    'small': dict(radius=20, body=330, inner_d=10, inner_l=14,
                  outer_d=8, outer_l=30, station=194, orientation=-1),
}

COLORS = {
    'machine': cq.Color(.55, .59, .64),
    'roller': cq.Color(.75, .79, .84),
    'printed': cq.Color(.11, .44, .64),
    'metal': cq.Color(.37, .42, .46),
    'rubber': cq.Color(.19, .21, .23),
    'hardware': cq.Color(.66, .63, .56),
}


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)


def z_cylinder(d, length, x=0, y=0, z=0):
    return cq.Workplane('XY', origin=(x, y, z)).circle(d / 2).extrude(length)


def y_cylinder(d, length, y, z):
    return cq.Workplane('XZ', origin=(0, y, z)).circle(d / 2).extrude(-length)


def mast_shoe():
    shoe = box(100, 46, 12, (0, 0, 6))
    shoe = shoe.cut(box(40.6, 40.6, 2.5, (0, 0, 10.75)))
    shoe = shoe.cut(z_cylinder(8.5, 10)).cut(z_cylinder(15, 5))
    for x in (-38, 38):
        shoe = shoe.cut(z_cylinder(6.6, 12, x=x))
    return shoe


def journal_bridge(z=0):
    bridge = box(46, 10, 6, (0, 0, z + 3))
    for x in (-17.5, 17.5):
        bridge = bridge.cut(z_cylinder(4.5, 6, x=x, z=z))
    return bridge


def journal_guide(radius, diameter, journal_tip):
    slot_floor = radius - diameter / 2 - 2.5
    top = radius + diameter / 2 + 6
    # A keyed collar locates the head. Two side bolts lock it to the mast
    # slots without obstructing the narrow journal opening.
    collar = box(46, 46, 14.5, (0, 0, 5.25))
    for x in (-23.65, 23.65):
        collar = collar.union(box(6.7, 32, 23, (x, 0, -8.5)))
    tunnel = z_cylinder(5.5, 58).rotate((0, 0, 0), (0, 1, 0), 90)
    collar = collar.cut(tunnel.translate((-29, 0, -10)))
    slot_block = box(46, 10, top - 7, (0, 0, (top + 7) / 2))
    guide = collar.union(slot_block)
    for x in (-17.5, 17.5):
        guide = guide.union(box(11, journal_tip + 9, 14,
                                (x, (journal_tip + 5) / 2, 14)))
    # The outer cross wall carries only the adjustable axial stop.
    guide = guide.union(box(46, 8, radius + 2,
                            (0, journal_tip + 8, (radius + 16) / 2)))
    guide = guide.cut(box(40.6, 40.6, 6, (0, 0, 1)))
    guide = guide.cut(box(diameter + .6, 10, top - slot_floor + 1,
                         (0, 0, (top + slot_floor + 1) / 2)))
    for x in (-17.5, 17.5):
        guide = guide.cut(z_cylinder(5.5, 6, x=x, z=top - 6))
    guide = guide.cut(y_cylinder(5.2, 8, journal_tip + 4, radius))
    guide = guide.cut(y_cylinder(6.4, 6, journal_tip + 6, radius))
    return guide, top


def export(solid, output, printable=False):
    shape = solid.val()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError(f'Invalid single part: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(solid, str(output.with_suffix('.step')))
    if printable:
        bed_pose = solid.translate((0, 0, -shape.BoundingBox().zmin))
        cq.exporters.export(bed_pose, str(output.with_suffix('.stl')), tolerance=.05)


def overlap(first, second):
    return first.val().intersect(second.val()).Volume()


def check_clear(first, second, description):
    common = overlap(first, second)
    if common > OVERLAP_TOL:
        raise ValueError(f'{description}: {common:.4f} mm³ solid interference')


def build(name, radius, body, inner_d, inner_l, outer_d, outer_l, station, orientation):
    machine = cq.importers.importStep(str(ROOT.parent / 'MACHINE.stp')).rotate(
        (0, 0, 0), (1, 0, 0), 90)
    roller = y_cylinder(radius * 2, body, -body / 2, radius)
    for diameter, length, start in ((inner_d, inner_l, body / 2),
                                     (outer_d, outer_l, body / 2 + inner_l)):
        journal = y_cylinder(diameter, length, start, radius)
        roller = roller.union(journal).union(journal.mirror('XZ'))
    check_clear(roller, machine, f'{name}: roller and machine')
    assert roller.val().distance(machine.val()) < 1e-5
    # A 0.02 mm perturbation identifies the actual first contact region.
    depressed = roller.translate((0, 0, -.02))
    ring = z_cylinder(61.9, .1, z=-.1).cut(z_cylinder(3, .1, z=-.1))
    ring_overlap = overlap(depressed, ring)
    assert ring_overlap > .01
    assert abs(ring_overlap - overlap(depressed, machine)) < OVERLAP_TOL

    tip = body / 2 + inner_l + outer_l
    stop_y = tip - station
    guide, top = journal_guide(radius, outer_d, stop_y)
    shoe = mast_shoe()
    bridge = journal_bridge(top)
    export(guide, PRINT / f'{name}_journal_guide', printable=True)
    export(roller, OUT / f'{name}_roller_reference')
    positive_base = make_base(station, orientation)
    positive_mast = box(40, 40, MAST_TOP - MAST_BOTTOM,
                        (0, 0, (MAST_TOP + MAST_BOTTOM) / 2))
    axial_stop = y_cylinder(4.9, 17.2, stop_y + .8, radius)
    positive_head = [
        ('mast_shoe', shoe.translate((0, 0, PLATE_TOP_Z)), 'printed'),
        ('journal_mast', positive_mast, 'metal'),
        ('guide', guide, 'printed'),
        ('bridge', bridge, 'printed'),
        ('axial_stop', axial_stop, 'hardware'),
    ]
    for x, label in ((-38, 'left'), (38, 'right')):
        # An M6 screw uses a simplified minor thread diameter at the tap.
        shaft = z_cylinder(4.8, 25, x=x, z=PLATE_TOP_Z - 10)
        head = z_cylinder(10.4, 3.3, x=x, z=PLATE_TOP_Z + 15)
        washer = (z_cylinder(17, 3, x=x, z=PLATE_TOP_Z + 12)
                  .cut(z_cylinder(6.4, 3, x=x, z=PLATE_TOP_Z + 12)))
        positive_head.extend([
            (f'base_screw_{label}', shaft.union(head), 'hardware'),
            (f'base_washer_{label}', washer, 'hardware'),
        ])
    positive_head = [(label, shape.translate((0, station, 0)), role)
                     for label, shape, role in positive_head]

    def both_ends(components):
        paired = []
        for label, part, role in components:
            paired.append((f'{label}_pos', part, role))
            paired.append((f'{label}_neg', part.mirror('XZ'), role))
        return paired

    base_parts = both_ends(positive_base)
    mast_parts = both_ends(positive_head)
    parts = base_parts + mast_parts
    labels = [label for label, _, _ in parts]
    assert len(set(labels)) == len(labels), 'Duplicate assembly name'
    for label, shape, role in parts:
        assert shape.val().isValid(), label
        bounds = shape.val().BoundingBox()
        assert bounds.zmin >= BENCH_Z - 1e-5, label
        if abs(bounds.zmin - BENCH_Z) < 1e-5:
            assert role == 'rubber', label
        check_clear(shape, machine, f'{name}: {label}/machine')
        check_clear(shape, roller, f'{name}: {label}/roller')

    for index, (left_label, left, _) in enumerate(parts):
        for right_label, right, _ in parts[index + 1:]:
            check_clear(left, right, f'{name}: {left_label}/{right_label}')

    plate_gap = min(part.val().distance(machine.val())
                    for _, part, role in base_parts if role == 'metal')
    mast_gap = min(part.val().distance(machine.val()) for _, part, _ in mast_parts)
    assert plate_gap >= 6.5 - 1e-5, (name, plate_gap)
    assert mast_gap >= 3.5 - 1e-5, (name, mast_gap)
    for label, shape, _ in mast_parts:
        if label.startswith(('guide_', 'bridge_', 'axial_stop_')):
            for dy in (-.8, 0, .8):
                for dz in (-2, 0, 2):
                    moved = roller.translate((0, dy, dz))
                    check_clear(shape, moved, f'{name}: {label} dy={dy}, dz={dz}')
        if label.startswith('guide_'):
            assert abs(shape.val().distance(roller.val()) - .3) < 1e-5
        if label.startswith('axial_stop_'):
            assert abs(shape.val().distance(roller.val()) - .8) < 1e-5

    installed = cq.Assembly(name=f'{name}_installed')
    fixture = cq.Assembly(name=f'{name}_fixture')
    exploded = cq.Assembly(name=f'{name}_exploded')
    installed.add(machine, name='machine', color=COLORS['machine'])
    installed.add(roller, name='roller', color=COLORS['roller'])
    exploded.add(machine, name='machine', color=COLORS['machine'])
    exploded.add(roller.translate((0, 0, 115)), name='roller', color=COLORS['roller'])
    for label, shape, role in parts:
        color = COLORS[role]
        installed.add(shape, name=label, color=color)
        fixture.add(shape, name=label, color=color)
        dz = 0
        if label.startswith(('guide_', 'axial_stop_')):
            dz = 30
        elif label.startswith('bridge_'):
            dz = 60
        elif label.startswith('journal_mast_'):
            dz = 12
        elif label.startswith('mast_shoe_'):
            dz = 5
        elif label.startswith(('base_screw_', 'base_washer_')):
            dz = 28
        elif label.startswith('pad_'):
            dz = -10
        dy = 0
        if label.startswith('axial_stop_'):
            dy = 10 if shape.val().Center().y > 0 else -10
        exploded.add(shape.translate((0, dy, dz)), name=label, color=color)

    stand = cq.Assembly(name=f'{name}_stand')
    for label, shape, role in positive_base + positive_head:
        stand.add(shape.translate((0, -station, -BENCH_Z)), name=label, color=COLORS[role])

    # Bound the adverse moment of the upper assembly by placing its full
    # mass allowance at the furthest Y point. Pads' center lines define the
    # conservative tipping axis. Sliding remains an on-bench test.
    center_y = station - orientation * MOUNT_Y
    upper_reach = max(abs(y - center_y) for _, part, _ in positive_head
                      for y in (part.val().BoundingBox().ymin, part.val().BoundingBox().ymax))
    estimates = stability(radius, upper_mass_kg=1.5, upper_y_mm=upper_reach)
    assert estimates['center_polygon_y_tip_n'] >= 15
    print(f"{name}: modeled lower bound on axial tipping force "
          f"{estimates['center_polygon_y_tip_n']:.1f} N on a level nonslipping bench")

    for assembly in (fixture, installed, exploded, stand):
        assembly.save(str(OUT / f'{assembly.name}.step'))
    print(f'{name}: active-face contact, ±2 mm journal clearance, '
          f'{plate_gap:g} mm base/machine gap, {mast_gap:g} mm mast parts/machine gap; '
          'no nominal interference.')
    return installed, exploded


def build_all():
    export(mast_shoe(), PRINT / 'mast_shoe', printable=True)
    export(journal_bridge(), PRINT / 'journal_bridge', printable=True)
    export(base_plate(), PLATE / 'steel_base')
    export(rubber_pad(), PLATE / 'rubber_pad')
    for name, dimensions in configs.items():
        build(name, **dimensions)


if __name__ == '__main__':
    build_all()

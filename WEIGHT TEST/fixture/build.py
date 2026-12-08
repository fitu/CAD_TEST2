"""Generate fixture STEP, print STL and drawing views. Dimensions are mm."""
from pathlib import Path
import cadquery as cq
import math

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CAD'
OUT.mkdir(exist_ok=True)
PRINT = OUT / 'print'
PRINT.mkdir(exist_ok=True)

def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)

def cylinder(d, h, x=0, y=0, z=0):
    return cq.Workplane('XY', origin=(x, y, z)).circle(d/2).extrude(h)

def along_y(d, h, y, z):
    return cq.Workplane('XZ', origin=(0, y, z)).circle(d/2).extrude(-h)

def export(part, name, printable=False):
    shape = part.val()
    assert shape.isValid() and len(shape.Solids()) == 1, name
    cq.exporters.export(part, str((PRINT if printable else OUT) / (name + '.step')))
    if printable:
        at_bed = part.translate((0, 0, -shape.BoundingBox().zmin))
        cq.exporters.export(at_bed, str(PRINT / (name + '.stl')), tolerance=0.06)

# Sensor at (0,0,0), Z vertical, Y along the roller.
machine = cq.importers.importStep(str(ROOT.parent / 'MACHINE.stp')).rotate(
    (0, 0, 0), (1, 0, 0), 90)
bench_z = -243.5

# Weight saddle: 90-degree V; its local apex is at Z=0.
saddle = box(68, 62, 35, (0, 0, -11.5))
vee = cq.Workplane('XZ').polyline([(-37, -37), (0, 0), (37, -37)]).close().extrude(70, both=True)
saddle = saddle.cut(vee)
saddle = saddle.union(box(90, 86, 8, (0, 0, 6)))
ring = cylinder(84, 18, z=10).cut(cylinder(72, 19, z=10))
# Three radial M4 pilot bores for nylon centering screws, 120 degrees apart.
for angle in (0, 120, 240):
    pilot = cylinder(3.3, 8).rotate((0,0,0), (0,1,0), 90).translate((35,0,19))
    ring = ring.cut(pilot.rotate((0,0,0), (0,0,1), angle))
saddle = saddle.union(ring)
for side in (-1,1):
    ear = box(31, 34, 10, (side*54.5, 0, 7))
    ear = ear.cut(box(5, 27, 12, (side*63, 0, 7)))
    saddle = saddle.union(ear)
export(saddle.rotate((0,0,0), (0,1,0), 180), 'weight_saddle', True)

# Bench foot: capture the extrusion in a shallow pocket and bolt through
# from underneath. Bench mounting holes remain accessible outside the post.
foot = box(90, 68, 12, (0,0,6)).cut(box(40.6,40.6,3,(0,0,11)))
foot = foot.cut(cylinder(8.5, 12)).cut(cylinder(15, 5))
for x in (-34,34):
    for y in (-23,23):
        foot = foot.cut(cylinder(6.6,12,x,y))
export(foot, 'bench_foot', True)

# Safety catch arm. Its top is 2 mm below the saddle ear. It has zero
# contact during an accepted reading.
arm = box(156, 40, 30, (56,0,15)).cut(cylinder(8.5,30)).cut(cylinder(15,8,z=22))
export(arm, 'catch_arm', True)

configs = {
    'large': dict(radius=36, body=770, inner_d=17, inner_l=28, outer_d=15, outer_l=18, station=422),
    'small': dict(radius=20, body=330, inner_d=10, inner_l=14, outer_d=8, outer_l=30, station=194),
}
colors = dict(machine=cq.Color(.59,.63,.69), roller=cq.Color(.74,.77,.80),
              print=cq.Color(.15,.43,.68), catch=cq.Color(.90,.49,.18),
              extrusion=cq.Color(.42,.46,.50))

def add(assembly, obj, name, color):
    assembly.add(obj, name=name, color=colors[color])

def volume(a,b):
    return a.val().intersect(b.val()).Volume()

def build(name, radius, body, inner_d, inner_l, outer_d, outer_l, station):
    tip = body/2 + inner_l + outer_l
    roller = along_y(radius*2, body, -body/2, radius)
    for d, h, y in ((inner_d,inner_l,body/2),(outer_d,outer_l,body/2+inner_l)):
        journal = along_y(d,h,y,radius)
        roller = roller.union(journal).union(journal.mirror('XZ'))
    export(roller, f'{name}_roller_reference')
    assert volume(machine, roller) < 1e-5
    active_face = cylinder(61.9, 0.1, z=-0.1).cut(cylinder(3, 0.1, z=-0.1))
    slight_penetration = roller.translate((0,0,-0.02))
    predicted_contact = volume(slight_penetration, active_face)
    assert predicted_contact > 0.01
    assert abs(volume(slight_penetration, machine) - predicted_contact) < 1e-4
    a = cq.Assembly(name=f'{name}_installed')
    fixture = cq.Assembly(name=f'{name}_fixture')
    items = []
    def part(obj, label, color='print'):
        items.append((obj,label,color))
        add(a,obj,label,color)
        add(fixture,obj,label,color)
    add(a,machine,'machine','machine')
    add(a,roller,'roller','roller')

    width = outer_d + 0.6
    # External post lands at Z=15. Keep journal slot open upward.
    post_top = 15
    # Small guide requires a dropped, side-mounted cradle. Both guides
    # use this same offset mounting arrangement on the outer side of the post.
    guide_bottom = radius - outer_d/2 - 6
    guide_top = radius + outer_d/2 + 6
    tip_local = tip - station
    guide = box(46, 10, guide_top-guide_bottom, (0,0,(guide_top+guide_bottom)/2))
    opening_bottom = radius - outer_d/2 - 2.5
    guide = guide.cut(box(width, 12, guide_top-opening_bottom+1,
                          (0,0,(guide_top+opening_bottom+1)/2)))
    # Connect only the side wings to the mounting plate. The journals
    # and the full vertical settling window remain clear down the middle.
    for side in (-1,1):
        guide = guide.union(box(11,tip_local+5,12,(side*17.5,(tip_local+5)/2,guide_bottom+6)))
    stop = box(46, 4, radius-1, (0,tip_local+2.75,(radius+15)/2))
    guide = guide.union(stop)
    # Horizontal flange bolts down to the post, which sits beyond the tip.
    post_y = tip_local + 25
    flange_z = 18
    flange = box(46, 44, 10, (0, post_y, flange_z-5))
    flange = flange.cut(cylinder(8.5,10,0,post_y,flange_z-10))
    flange = flange.cut(cylinder(15,6,0,post_y,flange_z-6))
    guide = guide.union(flange)
    # M4 insert bores for the removable anti-lift bridge.
    for x in (-17.5,17.5):
        guide = guide.cut(cylinder(5.5,6,x,0,guide_top-6))
    cap = box(46,10,6,(0,0,guide_top+3))
    for x in (-17.5,17.5):
        cap = cap.cut(cylinder(4.5,6,x,0,guide_top))
    export(guide, f'{name}_journal_guide', True)
    export(cap, f'{name}_retainer', True)

    for side in (1,-1):
        def end(obj):
            placed = obj.translate((0,station,0))
            return placed if side == 1 else placed.mirror('XZ')
        post_center = side*(tip+25)
        part(end(guide),f'guide_{side}')
        part(end(cap),f'retainer_{side}')
        foot_top = bench_z+9.5
        post_h = flange_z-10-foot_top
        part(box(40,40,post_h,(0,post_center,foot_top+post_h/2)),f'journal_post_{side}','extrusion')
        part(foot.translate((0,post_center,bench_z)),f'journal_foot_{side}')

    apex = radius*(1+math.sqrt(2))
    holder = saddle.translate((0,0,apex))
    part(holder,'weight_saddle')
    catch_top = apex  # ear underside is apex+2
    for side in (1,-1):
        x = -side*180
        arm_positioned = (arm if side==1 else arm.mirror('YZ')).translate((x,0,catch_top-30))
        part(arm_positioned,f'catch_arm_{side}','catch')
        foot_top = bench_z+9.5
        post_h = catch_top-30-foot_top
        part(box(40,40,post_h,(x,0,foot_top+post_h/2)),f'catch_post_{side}','extrusion')
        part(foot.translate((x,0,bench_z)),f'catch_foot_{side}')

    for direction in (-1,1):
        tilted = holder.rotate((0,0,radius),(0,1,radius),direction*3)
        catch_arms = [obj for obj,label,_ in items if label.startswith('catch_arm')]
        assert any(volume(tilted, arm) > 0.1 for arm in catch_arms), name
    for obj,label,_ in items:
        assert volume(machine,obj) < 1e-5, (name,'machine',label)
        assert volume(roller,obj) < 1e-5, (name,'roller',label)
        if label.startswith(('guide_', 'retainer_')):
            for dz in (-2,2):
                assert volume(roller.translate((0,0,dz)),obj) < 1e-5, (name,label,dz)
        if label.startswith('catch'):
            assert volume(holder,obj) < 1e-5, (name,label)
    for i,(left,ll,_) in enumerate(items):
        for right,rl,_ in items[i+1:]:
            assert volume(left,right) < 1e-4, (name,ll,rl,volume(left,right))

    fixture.save(str(OUT / f'{name}_fixture.step'))
    a.save(str(OUT / f'{name}_installed.step'))
    exploded = cq.Assembly(name=f'{name}_exploded')
    add(exploded,machine,'machine','machine')
    add(exploded,roller.translate((0,0,85)),'roller','roller')
    for obj,label,color in items:
        dz = 0
        if label.startswith('guide_'): dz=35
        elif label.startswith('retainer_'): dz=55
        elif label.startswith('catch_arm_'): dz=35
        elif label=='weight_saddle': dz=160
        elif label.endswith(('post_1','post_-1')): dz=18
        add(exploded,obj.translate((0,0,dz)),label,color)
    exploded.save(str(OUT / f'{name}_exploded.step'))
    print(f'{name}: contact confined to active face; guide travel ±2 mm; '
          'catch engages within ±3 degrees; no nominal solid interference.')
    return a, exploded

if __name__ == '__main__':
    for name, dimensions in configs.items():
        build(name, **dimensions)

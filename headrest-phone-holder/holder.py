"""Rev B. Run with CadQuery 2.7, mm. X right, Y up, Z toward passenger."""
import cadquery as cq
from cadquery import exporters as out
L,H,D = 168,82,14  # pocket
pitch = 140
a=L/2
k=a+5
assert H>60 and 60<pitch<=L-20 and D>=10
def box(x,y,z,w,h,d):
    return cq.Workplane().box(w,h,d,centered=False).translate((x,y,z))
# Flat left end is the build surface. All long rails run up the print.
body=box(-a-4,-4,0,L+17,H+36,3)
body=body.union(box(-a-4,-4,0,4,H+8,D+6))
for y,lip in [(-4,-4),(H,H-6)]:
    body=body.union(box(-a-4,y,0,L+17,4,D+6))
    body=body.union(box(-a-4,lip,D+3,L+17,10,3))
# Round cord seats with 45 degree roofs facing the print direction.
for side in (-1,1):
    for offset in (-10,10):
        x=side*pitch/2+offset
        y=H+18
        hole=cq.Workplane().center(x,y).circle(3.6).extrude(5)
        roof=cq.Workplane().polyline([(x,y-5.1),(x+5.1,y),(x,y+5.1)]).close().extrude(5)
        body=body.cut(hole.union(roof).translate((0,0,-1)))
# Short bridges over the pin sockets.
body=body.cut(box(k-3.9,-6,3+D/2-3.4,7.8,H+12,6.8))
body=body.edges('|X').fillet(.6)
# Split snap key with 28 mm flexible legs and tapered insertion tips.
half=[(0,H+10),(7,H+10),(7,H+4),(3.5,H+4),(3.5,-4.8),
      (4.8,-4.8),(4.8,-6),(3.2,-11),(1.7,-11),(1.7,21)]
pts=half+[(-x,y) for x,y in reversed(half[1:])]
pin=cq.Workplane().polyline(pts).close().extrude(6)
pin=pin.cut(cq.Workplane().center(0,21).circle(1.7).extrude(6))
pin=pin.edges('|Z').fillet(.35)
key=pin.translate((k,0,D/2))
phone=box(-a+.5,1,3.5,L-1,H-2,D-1)
for p in (pin,body):
    assert p.val().isValid() and len(p.solids().vals())==1
for p,q in [(body,key),(body,phone),(key,phone),(body,box(-a+.5,1,3.5,2*L,H-2,D-1))]:
    assert p.val().intersect(q.val()).Volume()<1e-5
assy=cq.Compound.makeCompound([body.val(),key.val()])
upright=body.rotate((0,0,0),(0,1,0),-90).translate((D+6,4,a+4))
for name,obj in [('holder',upright),('pin',pin.translate((7,11,0)))]:
    out.export(obj,name+'.stl',tolerance=.04,angularTolerance=.18)
out.export(assy,'holder.step')
out.export(assy,'holder.svg',opt={'projectionDir':(.55,.45,1),'showHidden':False,'showAxes':False,'width':900,'height':650,'strokeWidth':.35})

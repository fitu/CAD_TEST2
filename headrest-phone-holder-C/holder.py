"""Rev C. CadQuery 2.7. XY on bed. Y up when installed. mm."""
import cadquery as cq
from cadquery import exporters as ex
L,H,D=165,80,12.5
a=L/2+.8
h=H+1.6
b=3.2
pitch=155
def block(x,y,w,t,z,d,r=0):
    p=cq.Workplane().box(w,t,d,centered=(True,True,False)).translate((x,y,z))
    return p.edges('|Z').fillet(r) if r else p
# Back, cable eyelets, lightening window
mount_width=pitch+40
p=block(0,(h+30)/2,2*a+8,h+30,0,b,4)
p=p.union(block(0,h+17,mount_width,26,0,b,5))
p=p.cut(block(0,40,123,54,-1,b+2,11))
for s in (-1,1):
    for dx in (-10,10):
        hole=cq.Workplane().center(s*pitch/2+dx,h+17).circle(3.6).extrude(b)
        p=p.cut(hole)
p=p.faces('>Z or <Z').edges('%Circle').fillet(.65)
for s in (-1,1):
    p=p.union(block(s*(a+2),40,4,49,0,b+9,1.6))
    x=s*53
    p=p.union(block(x,h+2.5,21,5,0,b+D+4.7,1))
    p=p.union(block(x,h,21,10,b+D+1.7,3,1.5))
    # Fixed weight-bearing shelves
    p=p.union(block(s*73,-1.5,18,6,0,b+10,1))
    p=p.cut(block(s*73,1.5,19,3,b,11))
# Arm separated from back by 2.5 mm, rooted at left shelf.
root=block(-77,-4,10,10,0,10,1.5)
# Keep root behind the phone edge
root=root.cut(block(-77,1,12,2,b,8))
arm=block(-39,-4.1,78,3.2,0,10)
p=p.union(root).union(arm)
p=p.cut(block(1,1,26,6,-1,b+2,2))
p=p.edges(cq.selectors.NearestToPointSelector((-64,-2.5,5))).fillet(1.4)
# Thumb pad and latch
catch=block(1,-5.5,18,11,0,b+D+4,2)
catch=catch.union(block(1,-1.5,18,13,b+D+1,3,1.5))
p=p.union(catch)
p=p.faces('>Z').edges().fillet(.55)
assert len(p.solids().vals())==1 and p.val().isValid()
phone=block(0,H/2,L,H,b,D)
assert p.val().intersect(phone.val()).Volume()<1e-6
ex.export(p,'holder.step')
ex.export(p,'holder.stl',tolerance=.035,angularTolerance=.42)
ex.export(p,'holder.svg',opt={'projectionDir':(.45,-.6,1),'showHidden':False,'showAxes':False,'width':900,'height':650,'strokeWidth':.35})

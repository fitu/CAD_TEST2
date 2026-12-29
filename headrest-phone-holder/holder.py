"""Run with CadQuery 2.7+ in this directory. All dimensions in mm."""
import cadquery as cq
from cadquery import exporters as ex

length, height, depth = 168, 82, 14  # clear pocket including padding
pitch = 140                         # strap pair centre spacing
assert 70 <= pitch <= length-22 and height >= 70 and depth >= 8
width = length+10
def block(x,y,z,w,h,t,r=0):
    p=cq.Workplane("XY").box(w,h,t)
    if r: p=p.edges("|Z").fillet(r)
    return p.translate((x,y,z+t/2))

# Back face on build plate. Y increases toward the headrest.
p=block(0,(height+28)/2,0,width,height+38,5,7)
p=p.cut(block(0,height/2,-1,length-46,height-22,7,12))
for side in (-1,1):
    for offset in (-10,10):
        p=p.cut(block(side*pitch/2+offset,height+16,-1,5,21,7,2.4))
    # Short end stops keep the top clear for loading.
    p=p.union(block(side*(length/2+2.5),height*.37,4,5,height*.65,depth+1,2))
    x=side*(length/2-22)
    p=p.union(block(x,-2.5,4,36,5,depth+5,2))
    p=p.union(block(x,1,5+depth,36,12,4,2))
p=p.faces(">Z").edges().fillet(1)
assert p.val().isValid() and len(p.solids().vals())==1
phone=block(0,height/2,5,length,height,depth)
assert p.val().intersect(phone.val()).Volume()<1e-5
ex.export(p,'holder.step')
ex.export(p,'holder.stl',tolerance=.06,angularTolerance=.25)
ex.export(p,'holder.svg',opt={'projectionDir':(0.45,-0.55,1),'showHidden':False,'showAxes':False,'width':900,'height':650,'strokeWidth':0.35})

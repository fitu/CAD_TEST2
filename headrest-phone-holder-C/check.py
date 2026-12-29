"""Sample insertion with latch represented separately at 6 mm downward travel."""
import cadquery as cq, trimesh
m=trimesh.load('holder.stl')
print(m.is_volume,m.extents,len(m.split()))
assert m.is_volume and len(m.split())==1
s=cq.importers.importStep('holder.step').val()
assert s.isValid()
def box(x,y,z,w,h,d):
    return cq.Solid.makeBox(w,h,d,cq.Vector(x,y,z))
zone=box(-11,-13,-1,24,19,25)
latch=s.intersect(zone)
fixed=s.cut(zone)
test=fixed.fuse(latch.translate((0,-6,0)))
phone=box(-82.5,1.45,3.25,165,80,12.5)
for deg in range(13):
    obj=phone.rotate((0,81.45,15.75),(1,81.45,15.75),-deg)
    vol=test.intersect(obj).Volume()
    print(deg,vol)
    assert vol<1e-5

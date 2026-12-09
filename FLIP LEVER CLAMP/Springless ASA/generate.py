"""Generate the springless ASA rocker clamp in millimetres with CadQuery 2.7."""
import argparse
import json
from math import cos, pi, radians, sin, sqrt
from pathlib import Path
import struct
import tempfile

import cadquery as cq
import numpy as np

X = cq.Vector(1, 0, 0)
Y = cq.Vector(0, 1, 0)
Z = cq.Vector(0, 0, 1)
O = cq.Vector(0, 0, 0)

THROAT = 13.0
GAP = 60.3
MAX_STROKE = 3.0
CLAMP_ANGLE = 97.0
MAX_OFFSET = MAX_STROKE / sin(radians(CLAMP_ANGLE))
AX_Y = 77.0
INNER_Z = 8.25
PLATE = 6.0
OUTER_Z = INNER_Z + PLATE
FRAME_BACK = -20.0
FRAME_FRONT = 34.0
FRAME_FLOOR = -12.0
FRAME_ROOF = 92.0
GUIDE_LOW = 63.6
GUIDE_TOP = 72.2
GUIDE_PLAY = 0.30
STEM_Z0 = -5.04
STEM_Z1 = 1.47
STEM_X = 8.0
JOURNAL_R = 10.08
BORE_R = 10.42
FLANGE_R = 11.70
BACK_FACE = -14.62
CAM_FACE = -5.55
DIAL_OUT = -22.20
CAM_SEAT = -10.12
FOLLOWER_R = 3.0
FOLLOWER_HEAD_BOTTOM = CAM_SEAT+12.0
FOLLOWER_SLOT_R = 3.25
PUSH_Z = -17.88
PUSH_NUT_X = -10.70
DRAG_X = THROAT
DRAG_Z = -11.26
PEG_ANGLE = 217.0
PEG_R = 3.10
PEG_DISTANCE = 15.7
EAR_R = 2.70
STOP_SEPARATION = 180/pi*np.arcsin((PEG_R+EAR_R)/PEG_DISTANCE)+0.08
MOUNTS = ((-3.7,-6.9),(17,-6.9),(-8.0,33.0),(-10.7,67.8),(26.0,67.8))
DIAL_BOLTS = ((-0.85,-7.19),(-0.85,7.19))
BOLT_R = 2.325

PRINTED = (
    "01_drive_plate", "02_cover_plate", "03_fixed_pad", "04_jaw_guide",
    "05_spine_spacer", "06_captured_jaw", "07_eccentric_rotor", "08_thumb_rocker",
)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, cq.Vector(x0, y0, z0))


def cylinder(radius, height, origin, direction=Z):
    return cq.Solid.makeCylinder(radius, height, cq.Vector(*origin), direction)


def cone(r0, r1, height, origin, direction=Z):
    return cq.Solid.makeCone(r0, r1, height, cq.Vector(*origin), direction)


def plate(points, low, high):
    return cq.Workplane("XY", origin=(0, 0, low)).polyline(points).close().extrude(high-low).val()


def profile_y(points, low, high):
    plane = cq.Plane(origin=(0, low, 0), xDir=X, normal=Y)
    return cq.Workplane(plane).polyline([(x, -z) for x, z in points]).close().extrude(high-low).val()


def tear_wire(origin, ex, axis, r):
    """Circular shank clearance with a 45-degree upward crown."""
    a = r / sqrt(2)
    plane = cq.Plane(origin=origin, xDir=ex, normal=axis)
    return (
        cq.Workplane(plane).moveTo(-a, a)
        .threePointArc((0, -r), (a, a))
        .lineTo(0, 2*a).close().wire().val()
    )


def teardrop(origin, axis, ex, length, r, lead=0.32):
    start = cq.Vector(*origin)
    # Matching tapers on the ends preserve the pointed roof into the lead-in.
    stations = ((0, r+lead), (lead, r), (length-lead, r), (length, r+lead))
    return cq.Solid.makeLoft(
        [tear_wire(start+axis*t, ex, axis, radius) for t, radius in stations], ruled=True
    )


def fixed_pad():
    outline = [
        (-9.6, FRAME_FLOOR), (21.2, FRAME_FLOOR), (22.2, FRAME_FLOOR+1.0),
        (22.2, -2.05), (-9.6, -2.05),
    ]
    pad = plate(outline, -INNER_Z, INNER_Z)
    land = (
        cq.Workplane(cq.Plane(origin=(THROAT-7.5,0,0),xDir=Y,normal=X))
        .polyline([(-2.12,-INNER_Z),(-0.75,-INNER_Z),(0,-7.5),
                   (0,7.5),(-0.75,INNER_Z),(-2.12,INNER_Z)])
        .close().extrude(15.0).val()
    )
    pad = pad.fuse(land)
    for x, y in MOUNTS[:2]:
        pad = pad.cut(cylinder(BOLT_R, 2*INNER_Z+0.04, (x, y, -INNER_Z-0.02)))
        for sign in (-1, 1):
            pad = pad.cut(cone(BOLT_R+0.35, BOLT_R, 0.35,
                               (x, y, sign*INNER_Z), -sign*Z))
    # The raised contact land narrows the part by 0.75 mm a side.
    return pad.clean()


def mount_screw():
    head = cone(4.03, 2.0, 2.03, (0,0,0))
    shaft = cylinder(2, 33.0, (0,0,2))
    socket = plate([
        (1.46*cos(pi/6+i*pi/3), 1.46*sin(pi/6+i*pi/3)) for i in range(6)
    ], -0.01, 1.8)
    return head.fuse(shaft).cut(socket).clean()


def write_stl(path, shape, scale):
    """Scale in print axes. Keep nominal STEP dimensions for inspection."""
    bounds = shape.BoundingBox()
    origin = np.array([-bounds.xmin,-bounds.ymin,-bounds.zmin])
    with tempfile.TemporaryDirectory() as tmp:
        nominal = Path(tmp)/"mesh.stl"
        shape.exportStl(str(nominal), tolerance=0.025, angularTolerance=0.10)
        data = nominal.read_bytes()
    result = bytearray(data[:84])
    for record in struct.iter_unpack("<12fH",data[84:]):
        xyz = (np.array(record[3:12]).reshape(3,3)+origin)*scale
        xyz[np.abs(xyz)<1e-6] = 0
        normal = np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
        length = np.linalg.norm(normal)
        if length > 1.0e-12:
            normal /= length
        result.extend(struct.pack("<12fH", *normal, *xyz.ravel(), 0))
    path.write_bytes(result)



def polar(radius, angle):
    return radius*cos(radians(angle)), radius*sin(radians(angle))


def hex_points(af):
    r = af/sqrt(3)
    return [(r*cos(i*pi/3),r*sin(i*pi/3)) for i in range(6)]


def z_hex(af, height, origin):
    return plate(hex_points(af), 0, height).translate(origin)


def capsule(a, b, radius, z0, z1):
    ax,ay = a
    bx,by = b
    length = sqrt((bx-ax)**2+(by-ay)**2)
    if length < 1e-7:
        return cylinder(radius,z1-z0,(ax,ay,z0))
    dx,dy = (bx-ax)/length,(by-ay)/length
    points = [(ax-dy*radius,ay+dx*radius),(bx-dy*radius,by+dx*radius),
              (bx+dy*radius,by-dx*radius),(ax+dy*radius,ay-dx*radius)]
    return plate(points,z0,z1).fuse(
        cylinder(radius,z1-z0,(ax,ay,z0)),cylinder(radius,z1-z0,(bx,by,z0))
    ).clean()


def frame_plate(drive):
    z0 = -OUTER_Z if drive else INNER_Z
    solid = (
        cq.Workplane("XY", origin=(0,0,z0))
        .moveTo(FRAME_BACK+1,FRAME_FLOOR)
        .lineTo(22.8,FRAME_FLOOR).lineTo(24,-10.8).lineTo(24,-2)
        .lineTo(8,-2).threePointArc((2.343146,0.343146),(0,6))
        .lineTo(0,55.6).threePointArc((2.343146,61.256854),(8,GUIDE_LOW))
        .lineTo(29.6,GUIDE_LOW).lineTo(FRAME_FRONT,77)
        .lineTo(FRAME_FRONT,FRAME_ROOF-1.2).lineTo(FRAME_FRONT-1.2,FRAME_ROOF)
        .lineTo(FRAME_BACK+1.2,FRAME_ROOF).lineTo(FRAME_BACK,FRAME_ROOF-1.2)
        .lineTo(FRAME_BACK,FRAME_FLOOR+1).close().extrude(PLATE).val()
    )

    for x,y in MOUNTS:
        solid = solid.cut(cylinder(BOLT_R,PLATE+0.04,(x,y,z0-0.02)))
        if drive:
            entry = 4.33
            solid = solid.cut(cone(entry,BOLT_R,entry-BOLT_R,(x,y,z0)))
    access = BORE_R if drive else 5.75
    solid = solid.cut(cylinder(access,PLATE+0.04,(THROAT,AX_Y,z0-0.02)))
    if drive:
        px,py = polar(PEG_DISTANCE,PEG_ANGLE)
        p = (THROAT+px,AX_Y+py,-OUTER_Z+0.02)
        peg = cone(PEG_R+0.33,PEG_R,0.35,p,-Z).fuse(
            cylinder(PEG_R,5.80,(p[0],p[1],p[2]-0.33),-Z)
        )
        solid = solid.fuse(peg)
        # Tap this radial roof pilot for the optional plain nylon-tip drag screw.
        solid = solid.cut(teardrop((DRAG_X,FRAME_ROOF+0.02,DRAG_Z),-Y,-X,5.7,1.28,0.17))
    return solid.clean()


def jaw_guide():
    guide = box(-14.9,29.9,GUIDE_LOW,GUIDE_TOP,-INNER_Z,INNER_Z)
    guide = guide.cut(box(THROAT-STEM_X-GUIDE_PLAY,THROAT+STEM_X+GUIDE_PLAY,
                          GUIDE_LOW-0.01,GUIDE_TOP+0.01,STEM_Z0-GUIDE_PLAY,STEM_Z1+GUIDE_PLAY))
    for x,y in MOUNTS[3:]:
        guide = guide.cut(teardrop((x,y,-INNER_Z-0.02),Z,X,2*INNER_Z+0.04,BOLT_R))
    guide = guide.cut(cylinder(FLANGE_R+0.34,3.04,(THROAT,AX_Y,-INNER_Z-0.02)))
    # Scallop for the steel follower head on the far side of the stem.
    lowest_y = AX_Y-MAX_OFFSET
    clearance = capsule((THROAT-0.55,lowest_y),(THROAT+MAX_OFFSET,lowest_y),
                        5.32,FOLLOWER_HEAD_BOTTOM-0.22,FOLLOWER_HEAD_BOTTOM+4.72)
    return guide.cut(clearance).clean()


def spacer():
    x,y = MOUNTS[2]
    return cylinder(5.0,2*INNER_Z,(x,y,-INNER_Z)).cut(
        cylinder(BOLT_R,2*INNER_Z+0.02,(x,y,-INNER_Z-0.01))
    ).clean()


def jaw():
    contact = box(THROAT-7.5,THROAT+7.5,GAP,GUIDE_LOW,-7.5,7.5)
    stem = plate([
        (THROAT-7.48,GUIDE_LOW-0.06), (THROAT+7.48,GUIDE_LOW-0.06),
        (THROAT+STEM_X,GUIDE_LOW+0.55), (THROAT+STEM_X,AX_Y+4.74),
        (THROAT-STEM_X,AX_Y+4.74), (THROAT-STEM_X,GUIDE_LOW+0.55),
    ], STEM_Z0, STEM_Z1)
    # Through-slot faces up on the bed; the hard shoulder pulls the jaw back open.
    slot = capsule(
        (THROAT+MAX_OFFSET*cos(radians(CLAMP_ANGLE))-0.24,AX_Y),
        (THROAT+MAX_OFFSET+0.24,AX_Y),
        FOLLOWER_SLOT_R,STEM_Z0-0.02,STEM_Z1+0.02,
    )
    return contact.fuse(stem).cut(slot).clean()


def rotor():
    hub = cylinder(JOURNAL_R,-INNER_Z-BACK_FACE+0.04,(0,0,BACK_FACE))
    rise = FLANGE_R-JOURNAL_R
    lead = cone(JOURNAL_R,FLANGE_R,rise,(0,0,-INNER_Z))
    flange = cylinder(FLANGE_R,CAM_FACE+INNER_Z-rise,(0,0,-INNER_Z+rise))
    hub = hub.fuse(lead,flange)
    umin,umax = -0.19,MAX_OFFSET+0.19
    shoulder = capsule((umin,0),(umax,0),3.19,CAM_SEAT-0.01,CAM_FACE+0.01)
    thread = capsule((umin,0),(umax,0),2.71,BACK_FACE-0.02,CAM_SEAT+0.01)
    hub = hub.cut(shoulder,thread)
    for x,y in DIAL_BOLTS:
        hub = hub.cut(cylinder(1.69,CAM_FACE-BACK_FACE+0.04,(x,y,BACK_FACE-0.02)))
        hub = hub.cut(z_hex(5.85,3.55,(x,y,-9.08)))
    return hub.clean()


def dial():
    low,high = DIAL_OUT,BACK_FACE
    body = cylinder(12.55,high-low,(0,0,low))
    for heading in (PEG_ANGLE-STOP_SEPARATION,PEG_ANGLE+CLAMP_ANGLE+STOP_SEPARATION):
        ear = capsule(polar(10.50,heading),polar(PEG_DISTANCE,heading),EAR_R,low,high)
        body = body.fuse(ear)
    grip = capsule(polar(9.70,105),polar(16.45,105),2.65,low,high)
    body = body.fuse(grip)
    # Anti-rotation walls keep the plain M5 nut keyed as the follower slides.
    body = body.cut(box(-4.98,MAX_OFFSET+4.91,-4.22,4.22,low-0.02,high+0.02))
    body = body.cut(box(PUSH_NUT_X,PUSH_NUT_X+2.67,-2.92,2.92,low-0.03,PUSH_Z+2.91))
    body = body.cut(teardrop((-18.6,0,PUSH_Z),X,-Y,13.78,1.76,0.20))
    for x,y in DIAL_BOLTS:
        body = body.cut(cylinder(1.70,high-low+0.04,(x,y,low-0.02)))
        body = body.cut(cone(3.18,1.70,1.48,(x,y,low)))
    return body.clean()


def calibration():
    coupon = box(0,44,0,26,0,12)
    coupon = coupon.cut(cylinder(BORE_R,12.03,(12.2,13,-0.01)))
    coupon = coupon.cut(cylinder(BOLT_R,12.03,(29.9,7.5,-0.01)))
    coupon = coupon.cut(cone(4.33,BOLT_R,4.33-BOLT_R,(29.9,7.5,0)))
    coupon = coupon.cut(teardrop((38,-0.01,5.2),Y,-X,26.02,BOLT_R))
    return coupon.clean()


def parts():
    return {
        "01_drive_plate":frame_plate(True), "02_cover_plate":frame_plate(False),
        "03_fixed_pad":fixed_pad(), "04_jaw_guide":jaw_guide(), "05_spine_spacer":spacer(),
        "06_captured_jaw":jaw(), "07_eccentric_rotor":rotor(), "08_thumb_rocker":dial(),
        "ASA_fit_coupon_unscaled":calibration(),
    }


def shoulder_screw():
    # ISO 7379, nominal 6 mm shoulder x 12 mm, M5 x 9.5 mm thread.
    head = cylinder(5.0,4.5,(0,0,FOLLOWER_HEAD_BOTTOM))
    shoulder = cylinder(FOLLOWER_R,12.02,(0,0,CAM_SEAT-0.01))
    thread = cylinder(2.5,9.51,(0,0,CAM_SEAT-9.5))
    recess = z_hex(3.0,2.75,(0,0,FOLLOWER_HEAD_BOTTOM+1.78))
    return head.fuse(shoulder,thread).cut(recess).clean()


def plain_nut(af, height, bore):
    return z_hex(af,height,(0,0,0)).cut(cylinder(bore,height+0.02,(0,0,-0.01))).clean()


def flange_nut():
    return plain_nut(7,4.15,2.05).fuse(
        cylinder(5.0,1.05,(0,0,0)).cut(cylinder(2.05,1.07,(0,0,-0.01)))
    ).clean()


def dial_screw():
    body = cone(2.95,1.50,1.45,(0,0,0)).fuse(cylinder(1.50,14.56,(0,0,1.44)))
    return body.cut(z_hex(2.0,1.16,(0,0,-0.02))).clean()


def push_screw():
    model = cylinder(1.50,12.0,(0,0,0),X)
    return model.cut(cylinder(0.86,1.21,(-0.01,0,0),X)).clean()


def square_nut():
    nut = box(0,2.4,-2.75,2.75,-2.75,2.75)
    return nut.cut(cylinder(1.54,2.42,(-0.01,0,0),X)).clean()


def drag_screw():
    return cylinder(1.50,7.2,(0,0,0),Y).fuse(
        cone(0.92,1.42,0.82,(0,-0.8,0),Y)
    ).clean()


def hardware():
    return {
        "M4x35_countersunk_screw":mount_screw(), "M4_flange_nut":flange_nut(),
        "M5_6x12_ISO7379_shoulder_screw":shoulder_screw(),
        "M5_plain_nut":plain_nut(8,4.0,2.53),
        "M3x16_countersunk_screw":dial_screw(), "M3_plain_nut":plain_nut(5.5,2.4,1.54),
        "M3x12_set_screw":push_screw(), "M3_square_nut":square_nut(),
        "M3x8_nylon_tip_drag_screw":drag_screw(),
    }


def offset_for(stroke):
    return stroke/sin(radians(CLAMP_ANGLE))


def drive_angle(position):
    return -CLAMP_ANGLE*position


def mounted_rotor(shape,position):
    return shape.rotate(O,Z,drive_angle(position)).translate((THROAT,AX_Y,0))


def jaw_drop(position,stroke):
    return offset_for(stroke)*sin(radians(-drive_angle(position)))


def mounted_prints(models,position,stroke):
    result = {name:part for name,part in models.items() if name in PRINTED}
    result["06_captured_jaw"] = result["06_captured_jaw"].translate((0,-jaw_drop(position,stroke),0))
    for name in ("07_eccentric_rotor","08_thumb_rocker"):
        result[name] = mounted_rotor(result[name],position)
    return result


def assembly(models, hw, position, stroke):
    assy = cq.Assembly(name="Springless ASA rocker clamp")
    blue = cq.Color(0.23,0.40,0.49)
    metal = cq.Color(0.66,0.68,0.71)
    for name,shape in mounted_prints(models,position,stroke).items():
        color = cq.Color(0.92,0.45,0.10) if name.startswith(("07","08")) else blue
        if name.startswith(("03","06")):
            color = cq.Color(0.47,0.69,0.71)
        assy.add(shape,name=name,color=color)

    for i,(x,y) in enumerate(MOUNTS,1):
        screw = hw["M4x35_countersunk_screw"].translate((x,y,-OUTER_Z))
        nut = hw["M4_flange_nut"].translate((x,y,OUTER_Z))
        assy.add(screw,name=f"frame_screw_{i}",color=metal)
        assy.add(nut,name=f"frame_flange_nut_{i}",color=metal)

    e = offset_for(stroke)
    moving = {
        "follower": hw["M5_6x12_ISO7379_shoulder_screw"].translate((e,0,0)),
        "follower_M5": hw["M5_plain_nut"].translate((e,0,BACK_FACE-4.0)),
        "stroke_stop": hw["M3x12_set_screw"].translate((e-8/sqrt(3)-12.0,0,PUSH_Z)),
        "stroke_stop_nut": hw["M3_square_nut"].translate((PUSH_NUT_X+0.1,0,PUSH_Z)),
    }
    for i,(x,y) in enumerate(DIAL_BOLTS,1):
        moving[f"rocker_screw_{i}"] = hw["M3x16_countersunk_screw"].translate((x,y,DIAL_OUT))
        moving[f"rocker_nut_{i}"] = hw["M3_plain_nut"].translate((x,y,-9.08))
    for name,shape in moving.items():
        assy.add(mounted_rotor(shape,position),name=name,color=metal)
    tip_y = AX_Y+JOURNAL_R
    assy.add(hw["M3x8_nylon_tip_drag_screw"].translate((DRAG_X,tip_y+0.8,DRAG_Z)),
             name="optional_drag_screw",color=metal)
    return assy


def print_orientation(name,shape):
    if name in ("01_drive_plate","08_thumb_rocker"):
        return shape.rotate(O,X,180)
    if name in ("04_jaw_guide","06_captured_jaw"):
        return shape.rotate(O,X,90)
    return shape


def emit(root, shrink_xy, shrink_z):
    models,hw = parts(),hardware()
    print_dir,step_dir = root/"print",root/"step"
    for path in (print_dir,step_dir/"hardware"):
        path.mkdir(parents=True,exist_ok=True)

    scale = 1/(1-np.array([shrink_xy,shrink_xy,shrink_z]))
    for name,part in models.items():
        assert part.isValid() and len(part.Solids()) == 1, name
        part.exportStep(str(step_dir/(name+".step")))
        write_stl(print_dir/(name+".stl"),print_orientation(name,part),
                  scale if name in PRINTED else np.ones(3))
    for name,part in hw.items():
        assert part.isValid() and len(part.Solids()) == 1, name
        part.exportStep(str(step_dir/"hardware"/(name+".step")))
    for label,p in (("open",0),("closed",1)):
        assembly(models,hw,p,MAX_STROKE).export(str(step_dir/f"assembly_{label}_3mm.step"),"STEP")
    meta = {
        "open_gap_mm":GAP, "stroke_mm":[0,MAX_STROKE],
        "throat_to_pad_center_mm":THROAT, "rocker_angle_deg":CLAMP_ANGLE,
        "maximum_overcenter_extra_travel_mm":round(MAX_OFFSET-MAX_STROKE,4),
        "shrink_fractions":dict(zip("xyz",(shrink_xy,shrink_xy,shrink_z))),
        "print_scale_factors":dict(zip("xyz",scale.tolist())),
    }
    (root/"dimensions.json").write_text(json.dumps(meta,indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=Path(__file__).resolve().parent)
    cli.add_argument("--shrink-xy",type=float,default=0.006)
    cli.add_argument("--shrink-z",type=float,default=0.002)
    args = cli.parse_args()
    if not all(0 <= n < 0.03 for n in (args.shrink_xy,args.shrink_z)):
        cli.error("use shrink fractions from 0 to under 0.03")
    emit(args.out,args.shrink_xy,args.shrink_z)

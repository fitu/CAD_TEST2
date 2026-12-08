"""Build the clamp in mm with CadQuery 2.7. Print axes have +Z up."""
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
THUMB_TRAVEL = 15.2
FRAME_BACK = -14.0
FRAME_FRONT = 35.25
FRAME_FLOOR = -12.0
FRAME_ROOF = 92.05
INNER_Z = 8.25
PLATE = 6.0
OUTER_Z = INNER_Z + PLATE
GUIDE_LOW = 63.6
GUIDE_TOP = 73.15
JAW_STEM_TOP = 71.82
JAW_HALF_X = 5.4
JAW_HALF_Z = 5.75
GUIDE_PLAY = 0.30
WASHER_LOWER_T = 1.20
WASHER_UPPER_T = 0.80
NUT_BOTTOM = 65.50
NUT_THICK = 5.0
FOLLOWER_RADIUS = 3.5
FOLLOWER_HEAD = 2.8
FOLLOWER_THREAD = 16.0
FOLLOWER_ZERO = 80.4
RAIL_TOP = 87.95
RAIL_LOW = 84.95
FLANGE_LOW = 85.40
RAIL_DEPTH = 2.03
FLANGE_Z = 9.95
SLIDE_Z = 7.93
SLIDE_LEFT = -4.25
SLIDE_RIGHT = 19.60
STOP_PLAY = 0.15
THUMB_TOP = 93.15
CAM = (
    (SLIDE_LEFT, FOLLOWER_ZERO),
    (4.15, FOLLOWER_ZERO),
    (4.95, 80.54),
    (10.84, 83.05),
    (11.90, 84.25),
    (SLIDE_RIGHT, 84.25),
)
PINS = ((-3.7, -6.90), (17.0, -6.90), (-6.1, 33), (-2.5, 68.3), (25.0, 68.3))
BOLT_R = 2.325
DETENT_X = 10.28
DETENT_Y = 86.66
PLUNGER_PIN_TIP = 9.47
COMPENSATED = (
    "01_frame_countersunk", "02_frame_detent", "03_fixed_pad",
    "04_jaw_guide", "05_spine_spacer", "06_moving_jaw", "07_thumb_slide",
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


def frame_plate(countersunk):
    # Exact in-plane arcs in the roots carry bending within the printed layers.
    z0 = -OUTER_Z if countersunk else INNER_Z
    w = cq.Workplane("XY", origin=(0, 0, z0))
    solid = (
        w.moveTo(FRAME_BACK+1, FRAME_FLOOR)
        .lineTo(22.8, FRAME_FLOOR).lineTo(24.0, -8.3).lineTo(24.0, -2.0)
        .lineTo(8, -2.0).threePointArc((2.343146, 0.343146), (0, 6.0))
        .lineTo(0, 55.6).threePointArc((2.343146, 61.256854), (8, GUIDE_LOW))
        .lineTo(28.6, GUIDE_LOW).lineTo(FRAME_FRONT, 77.4)
        .lineTo(FRAME_FRONT, FRAME_ROOF-1.2).lineTo(FRAME_FRONT-1.2, FRAME_ROOF)
        .lineTo(FRAME_BACK+1.2, FRAME_ROOF).lineTo(FRAME_BACK, FRAME_ROOF-1.2)
        .lineTo(FRAME_BACK, FRAME_FLOOR+1).close().extrude(PLATE).val()
    )

    rail_x0 = THROAT-THUMB_TRAVEL+SLIDE_LEFT-STOP_PLAY
    rail_x1 = THROAT+SLIDE_RIGHT+STOP_PLAY
    rail_z0 = -INNER_Z-RAIL_DEPTH if countersunk else INNER_Z-0.02
    rail_z1 = -INNER_Z+0.02 if countersunk else INNER_Z+RAIL_DEPTH
    solid = solid.cut(box(rail_x0, rail_x1, RAIL_LOW, RAIL_TOP, rail_z0, rail_z1))

    for x, y in PINS:
        center = (x, y, z0-0.02)
        solid = solid.cut(cylinder(BOLT_R, PLATE+0.04, center))
        if countersunk:
            # 90 degree cone opens on the print bed and converges at 45 degrees.
            entry = 4.33
            solid = solid.cut(cone(entry, BOLT_R, entry-BOLT_R, (x, y, z0)))
        else:
            solid = solid.cut(cone(BOLT_R+0.30, BOLT_R, 0.30, (x, y, z0)))
    if not countersunk:
        # Tap the pilot M4 x 0.7 for the lightly loaded spring plunger.
        pilot = (DETENT_X, DETENT_Y, z0-0.02)
        solid = solid.cut(cylinder(1.725, PLATE+0.04, pilot))
        solid = solid.cut(cone(2.18, 1.725, 0.46, (DETENT_X, DETENT_Y, z0+PLATE), -Z))
    return solid.clean()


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
    for x, y in PINS[:2]:
        pad = pad.cut(cylinder(BOLT_R, 2*INNER_Z+0.04, (x, y, -INNER_Z-0.02)))
        for sign in (-1, 1):
            pad = pad.cut(cone(BOLT_R+0.35, BOLT_R, 0.35,
                               (x, y, sign*INNER_Z), -sign*Z))
    # The raised contact land narrows the part by 0.75 mm a side.
    return pad.clean()


def jaw_guide():
    guide = box(-6.2, 29.3, GUIDE_LOW, GUIDE_TOP, -INNER_Z, INNER_Z)
    guide = guide.cut(box(
        THROAT-JAW_HALF_X-GUIDE_PLAY, THROAT+JAW_HALF_X+GUIDE_PLAY,
        GUIDE_LOW-0.02, GUIDE_TOP+0.02, -JAW_HALF_Z-GUIDE_PLAY, JAW_HALF_Z+GUIDE_PLAY
    ))
    # Drop in the M5 fender washer from above to seat the return spring.
    guide = guide.cut(cylinder(7.72, WASHER_LOWER_T+0.02,
                               (THROAT, GUIDE_TOP-WASHER_LOWER_T, 0), Y))
    for x, y in PINS[3:]:
        guide = guide.cut(teardrop((x, y, -INNER_Z-0.01), Z, X, 2*INNER_Z+0.02, BOLT_R))
    return guide.clean()


def spacer():
    x, y = PINS[2]
    return cylinder(5.0, 2*INNER_Z, (x,y,-INNER_Z)).cut(
        cylinder(BOLT_R, 2*INNER_Z+0.02, (x,y,-INNER_Z-0.01))
    )


def jaw():
    pad = box(THROAT-7.5, THROAT+7.5, GAP, GUIDE_LOW, -7.5, 7.5)
    stem = box(THROAT-JAW_HALF_X, THROAT+JAW_HALF_X, GUIDE_LOW-0.10, JAW_STEM_TOP,
               -JAW_HALF_Z, JAW_HALF_Z)
    bottom = GAP+0.78
    core = cylinder(2.37, JAW_STEM_TOP-bottom+0.02, (THROAT, bottom, 0), Y)
    # Trapped M4 nyloc slips in from +Z. Its flat floor takes the clamp load.
    af_over_2 = 3.71
    half_point = af_over_2/sqrt(3)
    nut_mouth = profile_y([
        (THROAT-af_over_2, -half_point), (THROAT, -2*half_point),
        (THROAT+af_over_2, -half_point), (THROAT+af_over_2, JAW_HALF_Z+0.04),
        (THROAT-af_over_2, JAW_HALF_Z+0.04),
    ], NUT_BOTTOM, NUT_BOTTOM+NUT_THICK+0.34)
    return pad.fuse(stem).cut(core, nut_mouth).clean()


def slider():
    body = plate([*CAM, (SLIDE_RIGHT, FLANGE_LOW+0.05), (SLIDE_LEFT, FLANGE_LOW+0.05)],
                 -SLIDE_Z, SLIDE_Z)
    flanges = box(SLIDE_LEFT, SLIDE_RIGHT, FLANGE_LOW, RAIL_TOP, -FLANGE_Z, FLANGE_Z)
    grip = plate([
        (2.29, RAIL_TOP-0.05), (13.0, RAIL_TOP-0.05), (11.45, THUMB_TOP),
        (7.62, THUMB_TOP),
    ], -4.7, 4.7)
    slide = body.fuse(flanges, grip)
    for x in (8.45, 9.8, 11.15):
        groove = plate([(x-0.51,THUMB_TOP+0.02),(x+0.51,THUMB_TOP+0.02),
                        (x+0.08,THUMB_TOP-0.34),(x-0.08,THUMB_TOP-0.34)], -4.8, 4.8)
        slide = slide.cut(groove)
    # The Allen-key port aligns with the follower screw in OPEN.
    slide = slide.cut(teardrop((THUMB_TRAVEL, FOLLOWER_ZERO-0.12, 0),
                              Y, Z, 15.5, 2.27, lead=0.18))
    for t in (0.0, 1.0):
        x = DETENT_X-slide_x(t)
        slide = slide.cut(cone(1.16, 0.52, 0.57, (x, DETENT_Y, FLANGE_Z), -Z))
    return slide.clean()


def coupon():
    body = box(0, 40, 0, 18, 0, 12)
    body = body.cut(cylinder(BOLT_R, 12.03, (6, 7, -0.01)))
    body = body.cut(cone(4.33, BOLT_R, 4.33-BOLT_R, (6, 7, 0)))
    body = body.cut(cylinder(1.725, 12.03, (16, 7, -0.01)))
    body = body.cut(teardrop((29, -0.01, 5), Y, -X, 18.02, BOLT_R))
    return body.clean()


def parts():
    return {
        "01_frame_countersunk": frame_plate(True),
        "02_frame_detent": frame_plate(False),
        "03_fixed_pad": fixed_pad(),
        "04_jaw_guide": jaw_guide(),
        "05_spine_spacer": spacer(),
        "06_moving_jaw": jaw(),
        "07_thumb_slide": slider(),
        "ASA_fit_coupon_unscaled": coupon(),
    }


def slide_x(t):
    return THROAT-THUMB_TRAVEL*(1-t)


def cam_y(x):
    for (xa, ya), (xb, yb) in zip(CAM, CAM[1:]):
        if x <= xb:
            return ya+(yb-ya)*max(0, x-xa)/(xb-xa)
    return CAM[-1][1]


def jaw_drop(t, stroke):
    edge = THROAT-slide_x(t)-FOLLOWER_RADIUS
    return max(0, FOLLOWER_ZERO+stroke-cam_y(edge))


def nut_y(af, height, bore_r):
    radius = af/sqrt(3)
    vertices = [(radius*cos(radians(30+60*i)), radius*sin(radians(30+60*i))) for i in range(6)]
    hexagon = profile_y(vertices, 0, height)
    return hexagon.cut(cylinder(bore_r, height+0.02, (0,-0.01,0), Y))


def washer_y(radius, bore, height):
    return cylinder(radius, height, (0,0,0), Y).cut(
        cylinder(bore, height+0.02, (0,-0.01,0), Y)
    )


def follower_screw():
    head = cylinder(FOLLOWER_RADIUS, FOLLOWER_HEAD-0.22, (0,-FOLLOWER_HEAD,0), Y).fuse(
        cone(FOLLOWER_RADIUS, FOLLOWER_RADIUS-0.22, 0.22, (0,-0.22,0), Y)
    )
    shaft = cylinder(2.0, FOLLOWER_THREAD+0.01, (0,-FOLLOWER_HEAD-FOLLOWER_THREAD,0), Y)
    socket = profile_y([
        (1.46*cos(pi/6+i*pi/3), 1.46*sin(pi/6+i*pi/3)) for i in range(6)
    ], -1.7, 0.02)
    return head.fuse(shaft).cut(socket).clean()


def mount_screw():
    head = cone(4.03, 2.0, 2.03, (0,0,0))
    shaft = cylinder(2, 33.0, (0,0,2))
    socket = plate([
        (1.46*cos(pi/6+i*pi/3), 1.46*sin(pi/6+i*pi/3)) for i in range(6)
    ], -0.01, 1.8)
    return head.fuse(shaft).cut(socket).clean()


def spring(height):
    wire = 0.55
    center_r = 2.975
    axial = height-wire
    path = cq.Wire.makeHelix(axial/5, axial, center_r)
    coil = cq.Workplane("XZ").center(center_r, 0).circle(wire/2).sweep(path, isFrenet=True).val()
    coil = coil.rotate(O, X, -90)
    return coil.translate((0,-coil.BoundingBox().ymin,0))


def plunger():
    body = cylinder(1.96, 8.0, (0,0,0))
    ball = cq.Solid.makeSphere(1.08, cq.Vector(0,0,-0.18), angleDegrees1=-90)
    return body.fuse(ball).clean()


def hardware():
    return {
        "M4x35_90deg_countersunk_screw": mount_screw(),
        "M4_plain_nut": nut_y(7, 3.2, 2.05),
        "M4_plain_washer": washer_y(4.5, 2.15, WASHER_UPPER_T),
        "M4x16_low_head_adjuster": follower_screw(),
        "M4_nyloc_nut": nut_y(7, NUT_THICK, 2.05),
        "M5_fender_washer_OD15": washer_y(7.5, 2.65, WASHER_LOWER_T),
        "compression_spring_free_9p5": spring(9.5),
        "M4x8_ball_plunger": plunger(),
    }


def steel_location(t, stroke):
    drop = jaw_drop(t, stroke)
    screw_top = FOLLOWER_ZERO+stroke-drop
    top_washer_y = screw_top-FOLLOWER_HEAD-WASHER_UPPER_T
    return drop, screw_top, top_washer_y, top_washer_y-GUIDE_TOP


def mounted_prints(models, t, stroke):
    return {
        name: (
            shape.translate((0,-jaw_drop(t, stroke),0)) if name == "06_moving_jaw" else
            shape.translate((slide_x(t),0,0)) if name == "07_thumb_slide" else shape
        )
        for name, shape in models.items() if name in COMPENSATED
    }


def assembly(models, hw, t, stroke):
    result = cq.Assembly(name="ASA thumb-slide clamp")
    frame_color = cq.Color(0.22, 0.35, 0.43)
    light_color = cq.Color(0.39, 0.60, 0.63)
    metal_color = cq.Color(0.68, 0.69, 0.72)
    for name, solid in mounted_prints(models, t, stroke).items():
        color = cq.Color(0.91, 0.48, 0.12) if name == "07_thumb_slide" else (
            light_color if name in ("03_fixed_pad","06_moving_jaw") else frame_color)
        result.add(solid, name=name, color=color)

    flat = hw["M4_plain_washer"]
    plain_nut = hw["M4_plain_nut"]
    for index, (x,y) in enumerate(PINS, start=1):
        screw = hw["M4x35_90deg_countersunk_screw"].translate((x,y,-OUTER_Z))
        washer = flat.rotate(O,X,90).translate((x,y,OUTER_Z))
        nut = plain_nut.rotate(O,X,90).translate((x,y,OUTER_Z+WASHER_UPPER_T))
        for kind, shape in (("screw",screw),("washer",washer),("nut",nut)):
            result.add(shape, name=f"frame_{kind}_{index:02d}", color=metal_color)

    drop, screw_top, top_washer_y, spring_length = steel_location(t, stroke)
    internals = {
        "adjuster": hw["M4x16_low_head_adjuster"].translate((THROAT,screw_top,0)),
        "adjuster_locknut": hw["M4_nyloc_nut"].translate((THROAT,NUT_BOTTOM-drop,0)),
        "spring_top_washer": flat.translate((THROAT,top_washer_y,0)),
        "spring_bottom_washer": hw["M5_fender_washer_OD15"].translate(
            (THROAT,GUIDE_TOP-WASHER_LOWER_T,0)
        ),
        "compression_spring": spring(spring_length).translate((THROAT,GUIDE_TOP,0)),
        "position_detent": hw["M4x8_ball_plunger"].translate(
            (DETENT_X,DETENT_Y,PLUNGER_PIN_TIP+1.26)
        ),
    }
    for name, shape in internals.items():
        result.add(shape, name=name, color=metal_color)
    return result


def print_orientation(name, shape):
    if name == "02_frame_detent":
        return shape.rotate(O, X, 180)
    if name in ("04_jaw_guide", "06_moving_jaw"):
        return shape.rotate(O, X, 90)
    if name == "07_thumb_slide":
        return shape.rotate(O, Y, -90)
    return shape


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


def emit(root, shrink_xy, shrink_z):
    models = parts()
    hw = hardware()
    print_dir = root/"print"
    step_dir = root/"step"
    for folder in (print_dir,step_dir,step_dir/"hardware"):
        folder.mkdir(parents=True, exist_ok=True)

    scale = 1/(1-np.array([shrink_xy,shrink_xy,shrink_z]))
    for name, shape in models.items():
        assert shape.isValid() and len(shape.Solids()) == 1, name
        shape.exportStep(str(step_dir/(name+".step")))
        write_stl(print_dir/(name+".stl"),print_orientation(name,shape),
                  scale if name in COMPENSATED else np.ones(3))
    for name, shape in hw.items():
        assert shape.isValid() and len(shape.Solids()) == 1, name
        shape.exportStep(str(step_dir/"hardware"/(name+".step")))
    for position, t in (("open",0.0),("clamped",1.0)):
        assy = assembly(models,hw,t,MAX_STROKE)
        assy.export(str(step_dir/f"assembly_{position}_3mm.step"),"STEP")

    metadata = {
        "open_gap_mm":GAP,
        "adjustable_stroke_mm":[0,MAX_STROKE],
        "throat_mm":THROAT,
        "rail_vertical_clearance_mm":round(FLANGE_LOW-RAIL_LOW,2),
        "guide_clearance_per_side_mm":GUIDE_PLAY,
        "shrink_assumption":{"x":shrink_xy,"y":shrink_xy,"z":shrink_z},
        "pre_scale_print_axes":dict(zip("xyz",scale.tolist())),
        "coupon_scaled":False,
        "step_files_scaled":False,
    }
    (root/"dimensions.json").write_text(json.dumps(metadata,indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--shrink-xy",type=float,default=0.006)
    parser.add_argument("--shrink-z",type=float,default=0.002)
    args = parser.parse_args()
    if not all(0 <= value < 0.03 for value in (args.shrink_xy,args.shrink_z)):
        parser.error("enter closure fractions from 0 up to 0.03")
    emit(args.out,args.shrink_xy,args.shrink_z)

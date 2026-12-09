"""Check the exported STEP and STL files, the mechanism sweep and section stresses."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import struct

import cadquery as cq
import numpy as np

import generate as g


def mesh_info(path):
    payload = path.read_bytes()
    count, = struct.unpack_from("<I",payload,80)
    assert len(payload) == 84+count*50 and count > 0, path
    edges = Counter()
    vertices = set()
    steep = 0.0
    for row in struct.iter_unpack("<12fH",payload[84:]):
        triangle = [tuple(row[i:i+3]) for i in (3,6,9)]
        assert len(set(triangle)) == 3, path
        edges.update(tuple(sorted((a,b))) for a,b in zip(triangle,triangle[1:]+triangle[:1]))
        vertices.update(triangle)
        if row[2] < -0.74 and max(p[2] for p in triangle) > 0.005:
            a,b,c = np.asarray(triangle)
            steep += np.linalg.norm(np.cross(b-a,c-a))/2
    assert all(val==2 for val in edges.values()), path
    xyz = np.array(list(vertices))
    assert abs(xyz[:,2].min()) < 0.0001 and xyz.min() >= -0.0001, path
    return {"triangles":count,"extent_mm":np.ptp(xyz,axis=0).round(3).tolist(),
            "steep_downward_area_above_bed_mm2":round(steep,2)}


def overlap(a,b):
    p,q = a.BoundingBox(),b.BoundingBox()
    if any(lo >= hi-1e-6 for lo,hi in [
        (max(p.xmin,q.xmin),min(p.xmax,q.xmax)),
        (max(p.ymin,q.ymin),min(p.ymax,q.ymax)),
        (max(p.zmin,q.zmin),min(p.zmax,q.zmax)),
    ]):
        return 0.0
    return a.intersect(b).Volume()


def clear(a,b,label):
    v = overlap(a,b)
    assert v < 0.003, (label,round(v,5))


def sweep(models,hw):
    always = g.PRINTED[:5]
    results = []
    for i,stroke in enumerate(np.linspace(0,3,7)):
        for j,t in enumerate(np.linspace(0,1,25)):
            parts = g.mounted_prints(models,t,stroke)
            for a,b in combinations(parts,2):
                if a in always and b in always and (i!=0 or j!=0):
                    continue
                if i>0 and a in always and b in g.PRINTED[-2:]:
                    continue
                clear(parts[a],parts[b],(stroke,t,a,b))

            e = g.offset_for(stroke)
            steel = g.mounted_rotor(
                hw["M5_6x12_ISO7379_shoulder_screw"].translate((e,0,0)),t
            )
            push = g.mounted_rotor(
                hw["M3x12_set_screw"].translate((e-8/g.sqrt(3)-12,0,g.PUSH_Z)),t
            )
            for name in (*always,"06_captured_jaw","07_eccentric_rotor"):
                clear(parts[name],steel,(stroke,t,name,"follower"))
            clear(parts["01_drive_plate"],push,(stroke,t,"push screw past peg"))

        close = g.GAP-g.jaw_drop(1,stroke)
        assert abs(close-(g.GAP-stroke)) < 1e-7
        results.append({"configured_mm":float(stroke),"open_gap_mm":g.GAP,
                        "clamped_gap_mm":round(close,4),"positions":25})

    # Recheck the complete hardware stack in each of the exported states.
    threaded_pilot = {"01_drive_plate","optional_drag_screw"}
    for t in (0.0,0.5,1.0):
        children = g.assembly(models,hw,t,3.0).children
        for a,b in combinations(children,2):
            if {a.name,b.name} != threaded_pilot:
                clear(a.obj,b.obj,(t,a.name,b.name))

    # At an angular overrun in either direction, the rigid stop must engage.
    for t in (-0.014,1.014):
        beyond = g.mounted_rotor(models["08_thumb_rocker"],t)
        assert overlap(beyond,models["01_drive_plate"]) > 0.2
    for _,model,y,w in (
        ("fixed",models["03_fixed_pad"],0,1),
        ("moving",models["06_captured_jaw"],g.GAP,-1),
    ):
        pads = [f for f in model.Faces() if abs(f.Center().y-y)<1e-6 and
                f.normalAt().y*w>0.99 and f.geomType()=="PLANE"]
        assert len(pads)==1 and abs(pads[0].Area()-225)<1e-6
    return results


def load_screen():
    force = 100.0
    # The drive plate is checked for the full load, without assuming equal sharing.
    spine = abs(g.FRAME_BACK)
    moment = force*(g.THROAT+spine/2)
    bending = 1.5*moment/(g.PLATE*spine**2/6)
    bearing = force/(2*g.JOURNAL_R*g.PLATE)
    pin_bending = 1.5*force*5.0/(np.pi*6.0**3/32)
    return {
        "centered_short_duration_design_force_N":force,
        "one_plate_bending_with_1p5_multiplier_MPa":round(bending,2),
        "journal_mean_projected_pressure_MPa":round(bearing,2),
        "shoulder_pin_cantilever_with_1p5_multiplier_MPa":round(pin_bending,2),
        "preliminary_ASA_allowable_MPa":12.0,
        "scope":"Elastic section estimates with solid infill and centered pad loading. "
                "Journal contact, print quality, friction, strength and wear have not been physically tested.",
    }


def main(root):
    steps,mesh = {},{}
    for p in (root/"step").rglob("*.step"):
        shape = cq.importers.importStep(str(p)).val()
        expected = 27 if p.name.startswith("assembly_") else 1
        assert shape.isValid() and len(shape.Solids()) == expected, p
        if expected > 1:
            b = shape.BoundingBox()
            steps[p.name] = {"solids":expected,"extent_mm":[round(n,3) for n in (b.xlen,b.ylen,b.zlen)]}
    for p in sorted((root/"print").glob("*.stl")):
        mesh[p.name] = mesh_info(p)
    assert len(steps)==2 and len(mesh)==9
    models,hw = g.parts(),g.hardware()
    report = {
        "step_assemblies":steps,
        "print_meshes":mesh,
        "motion":sweep(models,hw),
        "load_screen":load_screen(),
    }
    (root/"validation.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    main(Path(__file__).resolve().parent)

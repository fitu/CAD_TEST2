"""Check emitted geometry and screen the frame load path. No material test is implied."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import struct

import cadquery as cq
import numpy as np

import generate as g


def mesh_info(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    assert len(data) == 84+count*50 and count > 0, path
    edges = Counter()
    vertices = set()
    steep_downward_area = 0.0
    for record in struct.iter_unpack("<12fH", data[84:]):
        tri = [tuple(record[i:i+3]) for i in (3,6,9)]
        assert len(set(tri)) == 3, path
        vertices.update(tri)
        # Ignore the bed face and allowance for 45-degree roofs after scaling.
        if record[2] < -0.74 and max(p[2] for p in tri) > 0.005:
            a,b,c = np.asarray(tri)
            steep_downward_area += np.linalg.norm(np.cross(b-a,c-a))/2
        edges.update(tuple(sorted((a,b))) for a,b in zip(tri,tri[1:]+tri[:1]))
    assert all(val == 2 for val in edges.values()), path
    xyz = np.array(list(vertices))
    assert abs(xyz[:,2].min()) < 0.0001 and xyz.min() >= -0.0001, path
    return {"triangles":count,"size_mm":xyz.max(axis=0).round(3).tolist(),
            "steep_downward_area_above_bed_mm2":round(steep_downward_area,2)}


def loaded_clearance(a,b):
    p,q = a.BoundingBox(),b.BoundingBox()
    overlap = all(lo < hi-1e-5 for lo,hi in [
        (max(p.xmin,q.xmin),min(p.xmax,q.xmax)),
        (max(p.ymin,q.ymin),min(p.ymax,q.ymax)),
        (max(p.zmin,q.zmin),min(p.zmax,q.zmax)),
    ])
    return a.intersect(b).Volume() if overlap else 0.0


def verify_stroke(parts,hw):
    results = []
    always = ("01_frame_countersunk","02_frame_detent","03_fixed_pad","04_jaw_guide",
              "05_spine_spacer")
    for stroke in np.linspace(0,g.MAX_STROKE,7):
        throws = []
        for t in np.linspace(0,1,13):
            drop, head_y, washer_y, spring_length = g.steel_location(t,stroke)
            throws.append(drop)
            s = g.mounted_prints(parts,t,stroke)
            # Side plates are assembled around the slide. Steel ball retracts during motion.
            for a,b in combinations(s,2):
                if a in always and b in always and (stroke != 0 or t != 0):
                    continue
                overlap = loaded_clearance(s[a],s[b])
                assert overlap < 0.002, (stroke,t,a,b,overlap)

            adjuster = hw["M4x16_low_head_adjuster"].translate((g.THROAT,head_y,0))
            washer = hw["M4_plain_washer"].translate((g.THROAT,washer_y,0))
            for name in ("07_thumb_slide","04_jaw_guide","06_moving_jaw"):
                assert loaded_clearance(adjuster,s[name]) < 0.002, (stroke,t,name,"adjuster")
                assert loaded_clearance(washer,s[name]) < 0.002, (stroke,t,name,"washer")
            assert 3.0 < spring_length < 9.5, (stroke,t,spring_length)

        assert abs(throws[0]) < 1e-6 and abs(throws[-1]-stroke) < 1e-6
        assert np.all(np.diff(throws) >= -1e-6), (stroke,throws)
        results.append({"configured_mm":float(stroke),"open_gap_mm":g.GAP,
                        "closed_gap_mm":round(g.GAP-throws[-1],4),"positions":len(throws)})
    return results


def check_step_tree(root):
    assemblies = {}
    for file in (root/"step").rglob("*.step"):
        shape = cq.importers.importStep(str(file)).val()
        assert shape.isValid(), file
        count = len(shape.Solids())
        expected = 28 if file.name.startswith("assembly_") else 1
        assert count == expected, (file,count,expected)
        if expected == 28:
            b = shape.BoundingBox()
            assemblies[file.name] = {"solids":count, "size_mm":[round(d,3) for d in
                                                               (b.xlen,b.ylen,b.zlen)]}
    assert len(assemblies) == 2
    return assemblies


def load_screen():
    force = 100.0
    # Assume the more-loaded side plate carries 60 percent of the total force.
    side = 0.60*force
    spine_x = abs(g.FRAME_BACK)
    eccentricity = g.THROAT+spine_x/2
    modulus = g.PLATE*spine_x**2/6
    stress_factor = 1.5
    spine_stress = stress_factor*side*eccentricity/modulus
    rail_len = 8.0
    lip = g.FRAME_ROOF-g.RAIL_TOP
    rail_overlap = g.FLANGE_Z-g.INNER_Z-(g.INNER_Z-g.SLIDE_Z)
    rail_bearing = side/(rail_len*rail_overlap)
    rail_stress = stress_factor*side*g.RAIL_DEPTH/(rail_len*lip**2/6)
    aspect = g.GAP + 8
    elastic_e = 1500.0
    inertia = (2*g.PLATE)*spine_x**3/12
    spine_opening = force*eccentricity**2*aspect/(elastic_e*inertia)
    cap_area = np.pi*((g.FOLLOWER_RADIUS-0.22)**2-1.46**2)
    return {
        "centered_short_duration_screen_N":force,
        "load_on_more_loaded_side_N":side,
        "spine_bending_with_1p5_multiplier_MPa":round(spine_stress,2),
        "rail_bending_with_1p5_multiplier_MPa":round(rail_stress,2),
        "rail_average_bearing_MPa":round(rail_bearing,2),
        "closed_follower_flat_mean_pressure_MPa":round(force/cap_area,2),
        "spine_only_opening_at_E1500_MPa_mm":round(spine_opening,2),
        "assumed_printed_ASA_screening_allowable_MPa":12.0,
        "scope":"Elastic section estimates with solid fills, centered pads, and short-duration load. "
                "The frame opening estimate excludes head, screw, rail, jaw and fixture compliance. "
                "Material strength, ramps, layer adhesion, cyclic life and creep require a physical test.",
    }


def main(root):
    assembled = check_step_tree(root)
    meshes = {p.name:mesh_info(p) for p in sorted((root/"print").glob("*.stl"))}
    assert len(meshes) == 8
    assert [name for name, m in meshes.items() if m["steep_downward_area_above_bed_mm2"] > 0.02] == [
        "06_moving_jaw.stl"
    ], meshes
    models, hw = g.parts(),g.hardware()
    stroke = verify_stroke(models,hw)
    minimum_thread = g.NUT_BOTTOM-(g.FOLLOWER_ZERO+g.MAX_STROKE-g.FOLLOWER_HEAD-g.FOLLOWER_THREAD)
    assert minimum_thread >= 0.7
    report = {
        "assemblies":assembled,
        "meshes_watertight_bed_aligned":meshes,
        "nominal_stroke_sweep":stroke,
        "minimum_adjuster_protrusion_past_locknut_mm":round(minimum_thread,2),
        "strength_screen":load_screen(),
    }
    (root/"validation.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    main(parser.parse_args().root)

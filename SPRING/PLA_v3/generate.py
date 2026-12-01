"""Build the 30% thicker version of the PLA v2 spring."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from struct import iter_unpack, unpack_from

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
THICKNESS_FACTOR = 1.30
BASENAME = "lock_flat_spring_pla_v3"


def build_model():
    # Use a private instance of the v2 generator so the original recipe and
    # its output files retain their original dimensions.
    spec = spec_from_file_location("pla_v2_geometry", HERE.parent / "PLA_v2" / "generate.py")
    v2 = module_from_spec(spec)
    spec.loader.exec_module(v2)

    lock = v2.original.remove_holder(v2.original.import_lock())
    bounds = lock.BoundingBox()
    x, width = bounds.xmin, bounds.xlen
    positions = np.linspace(0, 1, 101)

    # Reconstruct the previous free centerline first. The v3 thickness is
    # a direct scale of the v2 profile, with no force-based sizing of v3.
    old_root, angle = v2.size_spring(width)
    state = v2.response(0, width, old_root, angle, positions)
    previous = v2.thickness(positions, old_root)

    v2.MIN_THICKNESS *= THICKNESS_FACTOR
    v2.PROFILE_BLEND *= THICKNESS_FACTOR
    root = old_root * THICKNESS_FACTOR
    current = v2.thickness(positions, root)
    if not np.allclose(current, previous * THICKNESS_FACTOR, rtol=0, atol=1e-9):
        raise ValueError("The active profile did not scale uniformly")

    _, lower, upper = v2.profiles(state, root, positions)
    heel = v2.heel_geometry(lower, upper)
    leaf = v2.blade_solid(state, root, positions, heel, x, width)
    heel_overlap = v2.validate_pose(lock, leaf)
    model = lock.fuse(leaf).clean()
    v2.original.assert_solid(model, "lock with thicker PLA leaf")
    height = v2.DATUM - leaf.BoundingBox().zmin
    if abs(height - v2.contact_height(state)) > 0.01:
        raise ValueError("The tip no longer sets the nominal free height")

    return model, {
        "status": "passed",
        "material": "PLA",
        "source_variant": "../PLA_v2",
        "active_thickness_scale": THICKNESS_FACTOR,
        "active_thickness_mm": {
            "min": round(float(current.min()), 3),
            "max": round(float(current.max()), 3),
        },
        "active_length_mm": v2.LENGTH,
        "beam_width_mm": round(width, 3),
        "free_contact_height_mm": round(height, 3),
        "contact_nose_r_mm": v2.TIP_RADIUS,
        "heel": {
            "footprint_y_by_x_mm": [round(v2.RIGHT_HEEL - v2.LEFT_HEEL, 3), round(width, 3)],
            "outer_fillet_r_mm": round(heel[2], 3),
            "inner_fillet_r_mm": round(heel[3], 3),
            "bonded_volume_mm3": round(heel_overlap, 3),
        },
        "verification": "Unloaded CAD geometry and printable STL mesh. No force sizing or load validation for v3.",
    }


def export_stl(model):
    printable = model.rotate((0, 0, 0), (0, 1, 0), 90)
    box = printable.BoundingBox()
    printable = printable.translate((-box.xmin, -box.ymin, -box.zmin))
    path = HERE / "print" / f"{BASENAME}.stl"
    path.parent.mkdir(exist_ok=True)
    cq.exporters.export(printable, str(path), tolerance=0.02, angularTolerance=0.07)

    data = path.read_bytes()
    face_count = unpack_from("<I", data, 80)[0]
    if face_count == 0 or len(data) != 84 + 50 * face_count:
        raise ValueError("STL export has an invalid facet count")
    edges = Counter()
    for facet in iter_unpack("<12fH", data[84:]):
        points = [tuple(round(value, 5) for value in facet[i:i+3]) for i in (3, 6, 9)]
        if len(set(points)) != 3:
            raise ValueError("STL contains a degenerate facet")
        edges.update(tuple(sorted(pair)) for pair in zip(points, points[1:] + points[:1]))
    if set(edges.values()) != {2}:
        raise ValueError("STL mesh is not closed")
    return [round(value, 3) for value in (box.xlen, box.ylen, box.zlen)]


def main():
    model, report = build_model()
    report["stl_dimensions_mm"] = export_stl(model)
    cq.exporters.export(model, str(HERE / f"{BASENAME}.step"))
    (HERE / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

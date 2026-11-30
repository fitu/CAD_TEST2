"""Replace the centre spring holder in v2_lock with a tapered leaf spring."""
import json
from pathlib import Path
from struct import iter_unpack
from collections import Counter

import cadquery as cq
import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.StlAPI import StlAPI_Reader
from OCP.TopoDS import TopoDS_Shape
from scipy.integrate import solve_bvp
from scipy.optimize import root

HERE = Path(__file__).resolve().parent
DATUM_Z = 17.5
ROOT_Y = -25.7
ROOT_HEIGHT = 1.10
LEAF_LENGTH = 26.0
TAPER = 0.5
TIP_RADIUS = 1.15
PETG_E = 1600.0  # N/mm², model assumption for the printed blade.
REFERENCE_FORCE_HEIGHT = ((0.5, 14.5), (3.5, 9.0))
HOLDER_Y = (-6.0, 3.5)
X_AXIS = cq.Vector(1, 0, 0)


def import_lock():
    path = HERE / "source" / "v2_lock.stl"
    mesh = TopoDS_Shape()
    if not StlAPI_Reader().Read(mesh, str(path)):
        raise ValueError(f"Could not read {path}")
    sewer = BRepBuilderAPI_Sewing(0.0001)
    sewer.Add(mesh)
    sewer.Perform()
    lock = cq.Solid.makeSolid(cq.Shape.cast(sewer.SewedShape())).clean()
    assert_solid(lock, "source lock")
    return lock


def assert_solid(shape, name):
    if not shape.isValid() or len(shape.Solids()) != 1 or shape.Volume() <= 0:
        raise ValueError(f"{name} must be one valid, positive-volume solid")


def box(x, y, z, size_x, size_y, size_z):
    return cq.Solid.makeBox(size_x, size_y, size_z, cq.Vector(x, y, z))


def remove_holder(original):
    bounds = original.BoundingBox()
    ymin, ymax = HOLDER_Y
    floor = bounds.zmin - 1
    cutter = box(bounds.xmin - 1, ymin, floor, bounds.xlen + 2, ymax - ymin, DATUM_Z - floor)
    lock = original.cut(cutter).clean()
    if not original.Volume() > lock.Volume():
        raise ValueError("The spring holder cut did not remove any material")
    assert_solid(lock, "lock without holder")
    return lock


def response(force, width, root_thickness, angle, locations):
    """Planar elastica, with a sliding vertical load and moment-free rounded tip."""
    u = np.linspace(0, 1, 81)
    rigidity = PETG_E * width * root_thickness ** 3 / 12
    load = force * LEAF_LENGTH ** 2 / rigidity

    def equation(position, state):
        direction = state[0]
        return np.vstack((
            state[1] / (1 - TAPER * position) ** 3,
            load * np.cos(direction),
            LEAF_LENGTH * np.cos(direction),
            LEAF_LENGTH * np.sin(direction),
        ))

    def boundaries(fixed, free):
        return [fixed[0] - angle, free[1], fixed[2], fixed[3]]

    guess = np.vstack((np.full_like(u, angle), np.zeros_like(u),
                       u * LEAF_LENGTH * np.cos(angle), u * LEAF_LENGTH * np.sin(angle)))
    result = solve_bvp(equation, boundaries, u, guess, tol=2e-8, max_nodes=2400)
    if not result.success:
        raise ValueError(result.message)
    return result.sol(locations)


def contact_height(state):
    return float(ROOT_HEIGHT + state[3, -1] + TIP_RADIUS)


def size_leaf(width):
    def residual(values):
        thickness, angle = values
        return [contact_height(response(force, width, thickness, angle, np.array([1.0]))) - height
                for force, height in REFERENCE_FORCE_HEIGHT]

    sizing = root(residual, (1.94, np.deg2rad(30)))
    if not sizing.success or np.linalg.norm(residual(sizing.x)) > 0.001:
        raise ValueError("The leaf could not be sized at the requested forces")
    return sizing.x


def beam_points(state, thickness, locations):
    center = np.array([ROOT_Y + state[2], ROOT_HEIGHT + state[3]]).T
    normal = np.array([-np.sin(state[0]), np.cos(state[0])]).T
    half_depth = 0.5 * thickness * (1 - TAPER * locations)
    return center, center + normal * half_depth[:, None], center - normal * half_depth[:, None]


def blade_solid(state, thickness, locations, x_origin, width):
    center, lower, upper = beam_points(state, thickness, locations)

    def point(yh):
        return cq.Vector(x_origin, float(yh[0]), DATUM_Z - float(yh[1]))

    def line(first, second):
        return cq.Edge.makeLine(point(first), point(second))

    def bezier(controls):
        return cq.Edge.makeBezier([point(control) for control in controls])

    # Wide root transition blended into the underside at both ends. The
    # clamped section used by the beam model follows this solid transition.
    left = np.array([-26.82, 0.0])
    left_inside = left + [0, -1.0]
    right = upper[0] + [0.60, -upper[0, 1]]
    right_inside = right + [0, -1.0]
    lower_direction = (lower[1] - lower[0]) / np.linalg.norm(lower[1] - lower[0])
    upper_direction = (upper[1] - upper[0]) / np.linalg.norm(upper[1] - upper[0])
    edges = [
        line(left_inside, left),
        bezier([left, left + [0.33, 0], lower[0] - lower_direction * 0.38, lower[0]]),
    ]
    edges.extend(line(first, second) for first, second in zip(lower[:-1], lower[1:]))
    edges.append(line(lower[-1], upper[-1]))
    edges.extend(line(first, second) for first, second in zip(upper[:0:-1], upper[-2::-1]))
    edges.extend([
        bezier([upper[0], upper[0] - upper_direction * 0.31, right - [0.28, 0], right]),
        line(right, right_inside),
        line(right_inside, left_inside),
    ])
    wire = cq.Wire.assembleEdges(edges)
    strip = cq.Solid.extrudeLinear(wire, [], X_AXIS * width)
    nose = cq.Solid.makeCylinder(TIP_RADIUS, width, point(center[-1]), X_AXIS)
    leaf = strip.fuse(nose).clean()
    assert_solid(leaf, "leaf and contact nose")
    return leaf


def check_clearance(lock, leaf, width, x_origin):
    bottom = lock.BoundingBox().zmin - 25
    below = box(x_origin - 1, -40, bottom, width + 2, 70, DATUM_Z - bottom - 0.0001)
    material_below = leaf.intersect(below)
    if material_below.intersect(lock).Volume() > 0.002:
        raise ValueError("The leaf intersects one of the retained lower features")
    active = leaf.intersect(box(x_origin - 1, ROOT_Y + 2.4, bottom,
                                width + 2, 45, DATUM_Z - bottom + 10))
    if active.intersect(lock).Volume() > 0.002:
        raise ValueError("The active span intersects the lock during compression")


def export_stl(design):
    oriented = design.rotate((0, 0, 0), (0, 1, 0), 90)
    bounds = oriented.BoundingBox()
    oriented = oriented.translate((-bounds.xmin, -bounds.ymin, -bounds.zmin))
    filename = HERE / "print" / "lock_flat_spring.stl"
    filename.parent.mkdir(exist_ok=True)
    cq.exporters.export(oriented, str(filename), tolerance=0.02, angularTolerance=0.07)
    payload = filename.read_bytes()
    edges = Counter()
    for triangle in iter_unpack("<12fH", payload[84:]):
        vertices = [tuple(round(v, 5) for v in triangle[i:i + 3]) for i in (3, 6, 9)]
        if len(set(vertices)) != 3:
            raise ValueError("A degenerate triangle was found in the STL")
        edges.update(tuple(sorted((vertices[i], vertices[(i + 1) % 3]))) for i in range(3))
    if not edges or set(edges.values()) != {2}:
        raise ValueError(f"Non-watertight STL: {Counter(edges.values())}")
    return [round(value, 3) for value in (bounds.xlen, bounds.ylen, bounds.zlen)]


def render(lock, leaf, results, width, thickness, angle):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Circle

    fig, (diagram, graph) = plt.subplots(1, 2, figsize=(12, 5.4), facecolor="#f7f9fb",
                                         gridspec_kw={"width_ratios": (1.2, 1)})
    for shape, color in ((lock, "#365b77"), (leaf, "#df8738")):
        vertices, triangles = shape.tessellate(0.035)
        points = np.array([(p.y, DATUM_Z - p.z) for p in vertices])
        diagram.add_collection(PolyCollection(points[triangles], facecolors=color,
                                              edgecolors="none", antialiaseds=False))
    for entry, color in zip(results, ("#548675", "#a44856")):
        force = entry["load_n"]
        u = np.linspace(0, 1, 80)
        solution = response(force, width, thickness, angle, u)
        center, lower, upper = beam_points(solution, thickness, u)
        diagram.plot(*lower.T, "--", color=color, lw=1.1)
        diagram.plot(*upper.T, "--", color=color, lw=1.1)
        diagram.add_patch(Circle(center[-1], TIP_RADIUS, fill=False, color=color,
                                 linestyle="--", linewidth=1.1))
        diagram.text(20.8, entry["contact_height_mm"], f"{entry['contact_height_mm']:g} mm",
                     color=color, va="center", fontsize=9)
    diagram.axhline(0, color="#8895a2", lw=0.8, linestyle=":")
    diagram.set(xlabel="Original Y (mm)", ylabel="Distance below base (mm)",
                xlim=(-34, 29), ylim=(17.8, -33))
    diagram.set_aspect("equal")
    diagram.set_title("Lock and leaf positions", loc="left", color="#243b50", weight="bold")

    loads = np.linspace(0, 3.65, 38)
    heights = [contact_height(response(force, width, thickness, angle, np.array([1.0])))
               for force in loads]
    graph.plot(heights, loads, color="#365b77", lw=2)
    for entry, color in zip(results, ("#548675", "#a44856")):
        h, force = entry["contact_height_mm"], entry["load_n"]
        graph.scatter(h, force, color=color, s=45, zorder=3)
        graph.annotate(f"{force:g} N at {h:g} mm", (h, force),
                       xytext=(10, 9) if force > 1 else (-96, 14),
                       textcoords="offset points", color=color)
    graph.set(xlabel="Distance from base to contact (mm)", ylabel="Force (N)",
              xlim=(8.1, 16.1), ylim=(0, 4.2))
    graph.grid(alpha=0.2)
    graph.set_title("Modeled force · PETG, E = 1.6 GPa", loc="left", color="#243b50", weight="bold")
    fig.tight_layout(pad=2)
    fig.savefig(HERE / "spring_preview.png", dpi=155)
    plt.close(fig)


def main():
    original = import_lock()
    lock = remove_holder(original)
    bounds = original.BoundingBox()
    width, x_origin = bounds.xlen, bounds.xmin
    thickness, angle = size_leaf(width)
    ends = np.array([0.0, 1.0])
    rest_state = response(0, width, thickness, angle, ends)
    spring = blade_solid(rest_state, thickness, ends, x_origin, width)
    design = lock.fuse(spring).clean()
    assert_solid(design, "lock with integrated leaf")

    free_height = DATUM_Z - spring.BoundingBox().zmin
    if abs(free_height - contact_height(rest_state)) > 0.005:
        raise ValueError("The round nose is not the lowest point of the free spring")
    check_clearance(lock, spring, width, x_origin)
    clamp_overlap = spring.intersect(lock).Volume()
    if clamp_overlap < 3:
        raise ValueError("The root blend is not bonded to the original crossbar")

    lengths = np.linspace(0, 1, 41)
    tests = []
    for force, target in REFERENCE_FORCE_HEIGHT:
        state = response(force, width, thickness, angle, lengths)
        deflected = blade_solid(state, thickness, lengths, x_origin, width)
        check_clearance(lock, deflected, width, x_origin)
        measured_height = DATUM_Z - deflected.BoundingBox().zmin
        if abs(measured_height - target) > 0.005:
            raise ValueError("Modeled contact is outside the target height")
        strain = np.max(abs(state[1]) / (1 - TAPER * lengths) ** 2) * thickness / (2 * LEAF_LENGTH)
        tests.append({
            "load_n": force,
            "contact_height_mm": round(measured_height, 3),
            "tip_center_source_y_mm": round(ROOT_Y + float(state[2, -1]), 3),
            "peak_modeled_bending_strain_percent": round(100 * float(strain), 3),
        })

    # Check additional intermediate configurations for collisions.
    for force in (1, 1.5, 2, 2.5, 3):
        state = response(force, width, thickness, angle, lengths)
        check_clearance(lock, blade_solid(state, thickness, lengths, x_origin, width), width, x_origin)

    size = export_stl(design)
    cq.exporters.export(design, str(HERE / "lock_flat_spring.step"))
    render(lock, spring, tests, width, thickness, angle)
    report = {
        "status": "passed",
        "source_file": "source/v2_lock.stl",
        "reference": "Height increases downward from the original base underside at source Z=17.5 mm.",
        "removed_holder_y_limits_mm": HOLDER_Y,
        "removed_holder_volume_mm3": round(original.Volume() - lock.Volume(), 3),
        "leaf": {
            "active_length_mm": LEAF_LENGTH,
            "width_mm": round(width, 3),
            "root_thickness_mm": round(float(thickness), 3),
            "tip_thickness_mm": round(float(thickness) * (1 - TAPER), 3),
            "contact_radius_mm": TIP_RADIUS,
            "free_contact_height_mm": round(free_height, 3),
            "assumed_PETG_modulus_mpa": PETG_E,
        },
        "predicted_contact_states": tests,
        "clearance_configurations_checked": 8,
        "retained_rigid_features_depth_below_base_mm": round(DATUM_Z - bounds.zmin, 3),
        "printed_stl_dimensions_mm": size,
        "limits": ["Nonlinear beam model with a rigid clamp and freely sliding, moment-free contact.",
                   "Effective modulus, creep, fatigue, print error and housing contact need physical validation."],
    }
    (HERE / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

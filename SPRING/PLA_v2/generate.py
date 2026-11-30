"""Generate the PLA leaf-spring revision using the original lock geometry."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from math import acos, atan2, cos, pi, sin
from pathlib import Path
from struct import iter_unpack
import json

import cadquery as cq
import numpy as np
from scipy.integrate import solve_bvp
from scipy.optimize import root

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("original_spring", HERE.parent / "generate.py")
original = module_from_spec(spec)
spec.loader.exec_module(original)

DATUM = original.DATUM_Z
ROOT_Y, ROOT_H = -24.65, 3.55
LENGTH = 26.0
TIP_RADIUS = 1.65
SWEEP = 0.35  # radians of unloaded change in beam tangent over the span
PLA_E = 2400.0  # N/mm², assumed effective modulus for a printed test part
MIN_THICKNESS = 1.35
PROFILE_BLEND = 0.06
LEFT_HEEL, RIGHT_HEEL = -26.72, -19.90
HEEL_DROP, HEEL_EMBED = 0.30, 2.0


def thickness(u, root_thickness):
    """Smooth transition from stress-shaped thickness to the nozzle limit."""
    taper = root_thickness * np.sqrt(np.maximum(0, 1 - u))
    transition = np.maximum(0, PROFILE_BLEND - np.abs(taper - MIN_THICKNESS))
    return np.maximum(taper, MIN_THICKNESS) + transition ** 2 / (4 * PROFILE_BLEND)


def response(force, width, root_thickness, root_angle, positions):
    points = np.linspace(0, 1, 81)
    inertia_root = width * root_thickness ** 3 / 12
    normalized_force = force * LENGTH ** 2 / (PLA_E * inertia_root)

    def equation(u, values):
        angle, moment = values[:2]
        relative_inertia = (thickness(u, root_thickness) / root_thickness) ** 3
        return np.vstack((-SWEEP + moment / relative_inertia,
                          normalized_force * np.cos(angle),
                          LENGTH * np.cos(angle), LENGTH * np.sin(angle)))

    def restraints(fixed, free):
        return [fixed[0] - root_angle, free[1], fixed[2], fixed[3]]

    average = root_angle - SWEEP / 2
    guess = np.vstack((root_angle - SWEEP * points, np.zeros_like(points),
                       points * LENGTH * cos(average), points * LENGTH * sin(average)))
    result = solve_bvp(equation, restraints, points, guess, tol=5e-8, max_nodes=2600)
    if not result.success:
        raise ValueError(result.message)
    return result.sol(positions)


def contact_height(state):
    return float(ROOT_H + state[3, -1] + TIP_RADIUS)


def size_spring(width):
    def residual(parameters):
        return [contact_height(response(f, width, *parameters, np.array([1.0]))) - height
                for f, height in original.REFERENCE_FORCE_HEIGHT]

    fit = root(residual, (1.65, 0.58))
    if not fit.success or np.linalg.norm(residual(fit.x)) > 0.0001:
        raise ValueError("PLA spring sizing did not converge")
    return fit.x


def profiles(state, root_thickness, u):
    center = np.array((ROOT_Y + state[2], ROOT_H + state[3])).T
    normal = np.array((-np.sin(state[0]), np.cos(state[0]))).T
    offset = normal * thickness(u, root_thickness)[:, None] / 2
    return center, center + offset, center - offset


def direction(first, second):
    delta = np.asarray(second) - np.asarray(first)
    return delta / np.linalg.norm(delta)


def heel_geometry(lower, upper):
    """Circular load-bearing fillets tangent to the free blade and its heel."""
    dy, dh = direction(lower[0], lower[1])
    lower_angle = atan2(dh, dy)
    outer_radius = (lower[0, 0] - LEFT_HEEL) / (1 - sin(lower_angle))
    outer_start = np.array([LEFT_HEEL, lower[0, 1] - outer_radius * cos(lower_angle)])
    dy, dh = direction(upper[0], upper[1])
    upper_angle = atan2(dh, dy)
    inner_radius = (upper[0, 1] - HEEL_DROP) / (1 + cos(upper_angle))

    def arc_points(start, radius, begin, end):
        sign = 1 if end > begin else -1
        return [start + sign * radius * np.array([sin(a) - sin(begin), cos(begin) - cos(a)])
                for a in (begin, (begin + end) / 2, end)]

    outer = arc_points(outer_start, outer_radius, pi / 2, lower_angle)
    inner = arc_points(upper[0], inner_radius, pi + upper_angle, 2 * pi)
    if inner[-1][0] >= RIGHT_HEEL - 1.2:
        raise ValueError("The inner fillet does not fit the heel")

    # Inspect the load path between the pad and the active blade.
    ligaments = []
    for height in np.linspace(HEEL_DROP, upper[0, 1], 200):
        outer_y = LEFT_HEEL
        if height > outer_start[1]:
            alpha = acos((height - outer_start[1]) / outer_radius)
            outer_y += outer_radius * (1 - sin(alpha))
        alpha = 2 * pi - acos(min(1, max(-1, (upper[0, 1] - height) / inner_radius - cos(upper_angle))))
        inner_y = upper[0, 0] + inner_radius * (sin(alpha) + sin(upper_angle))
        ligaments.append(inner_y - outer_y)
    if min(ligaments) < 1.65:
        raise ValueError("The root transition loses too much load-bearing section")
    tangents = ((cos(lower_angle), sin(lower_angle)), (-cos(upper_angle), -sin(upper_angle)))
    return outer, inner, outer_radius, inner_radius, min(ligaments), tangents


def blade_solid(state, root_thickness, u, heel, x, width):
    center, lower, upper = profiles(state, root_thickness, u)
    outer, inner = heel[:2]
    lower_tangent, upper_tangent = heel[5]
    after_heel = np.array([RIGHT_HEEL, 0.0])
    plateau_end = np.array([RIGHT_HEEL - 1.1, HEEL_DROP])
    left_inside = np.array([LEFT_HEEL, -HEEL_EMBED])
    right_inside = np.array([RIGHT_HEEL, -HEEL_EMBED])

    def point(yh):
        return cq.Vector(x, float(yh[0]), DATUM - float(yh[1]))

    def line(a, b):
        return cq.Edge.makeLine(point(a), point(b))

    def arc(points):
        return cq.Edge.makeThreePointArc(*map(point, points))

    def spline(points, start, end):
        def vector(yh):
            return cq.Vector(0, float(yh[0]), -float(yh[1]))
        return cq.Edge.makeSpline(list(map(point, points)), tangents=(vector(start), vector(end)))

    foot_exit = cq.Edge.makeBezier(list(map(point, (plateau_end, plateau_end + [0.4, 0],
                                                  after_heel - [0.4, 0], after_heel))))
    edges = [
        line(left_inside, outer[0]), arc(outer),
        spline(lower, lower_tangent, direction(lower[-2], lower[-1])),
        line(lower[-1], upper[-1]),
        spline(upper[::-1], direction(upper[-1], upper[-2]), upper_tangent),
        arc(inner), line(inner[-1], plateau_end), foot_exit,
        line(after_heel, right_inside), line(right_inside, left_inside),
    ]
    strip = cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges), [], cq.Vector(width, 0, 0))
    nose = cq.Solid.makeCylinder(TIP_RADIUS, width, point(center[-1]), original.X_AXIS)
    leaf = strip.fuse(nose).clean()
    original.assert_solid(leaf, "PLA leaf")
    return leaf


def validate_pose(lock, leaf):
    contact = leaf.intersect(lock)
    bound = contact.BoundingBox()
    if (contact.Volume() < 50 or bound.zmin < DATUM - 0.002
            or bound.ymin < LEFT_HEEL - 0.002 or bound.ymax > RIGHT_HEEL + 0.002):
        raise ValueError("The leaf leaves its bonded heel or intersects retained geometry")
    return contact.Volume()


def export_print(model):
    printable = model.rotate((0, 0, 0), (0, 1, 0), 90)
    bounds = printable.BoundingBox()
    printable = printable.translate((-bounds.xmin, -bounds.ymin, -bounds.zmin))
    path = HERE / "print" / "lock_flat_spring_pla_v2.stl"
    path.parent.mkdir(exist_ok=True)
    cq.exporters.export(printable, str(path), tolerance=0.02, angularTolerance=0.07)
    edges = Counter()
    for facet in iter_unpack("<12fH", path.read_bytes()[84:]):
        vertices = [tuple(round(v, 5) for v in facet[i:i + 3]) for i in (3, 6, 9)]
        if len(set(vertices)) != 3:
            raise ValueError("Degenerate facet in exported STL")
        edges.update(tuple(sorted((vertices[i], vertices[(i+1) % 3]))) for i in range(3))
    if not edges or set(edges.values()) != {2}:
        raise ValueError(f"STL is not closed: {Counter(edges.values())}")
    return [round(value, 3) for value in (bounds.xlen, bounds.ylen, bounds.zlen)]


def preview(lock, leaf, width, model):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Circle

    fig, (drawing, graph) = plt.subplots(1, 2, figsize=(12, 5.2), facecolor="#f6f8fb",
                                         gridspec_kw={"width_ratios": (1.2, 1)})
    for part, color in ((lock, "#345f7e"), (leaf, "#d38743")):
        vertices, faces = part.tessellate(.035)
        projected = np.asarray([(v.y, DATUM - v.z) for v in vertices])[faces]
        drawing.add_collection(PolyCollection(projected, facecolors=color,
                                             edgecolors="none", antialiaseds=False))
    u = np.linspace(0, 1, 90)
    for (force, h), color in zip(original.REFERENCE_FORCE_HEIGHT, ("#418772", "#a44856")):
        state = response(force, width, *model, u)
        center, lower, upper = profiles(state, model[0], u)
        drawing.plot(*lower.T, "--", color=color, lw=1)
        drawing.plot(*upper.T, "--", color=color, lw=1)
        drawing.add_patch(Circle(center[-1], TIP_RADIUS, fill=False, color=color, linestyle="--"))
        graph.scatter(h, force, s=43, color=color, zorder=4)
        graph.annotate(f"{force:g} N at {h:g} mm", (h, force), color=color, textcoords="offset points",
                       xytext=(8, 9) if force > 1 else (-89, 11))
    drawing.axhline(0, color="#83909c", linestyle=":", lw=.8)
    drawing.annotate("Wide, filleted heel", xy=(-24, 2.2), xytext=(-18.2, 2.4),
                     arrowprops={"arrowstyle": "->", "color": "#5b6875"}, fontsize=9)
    drawing.set(xlim=(-34, 24), ylim=(17.8, -33), xlabel="Original Y (mm)",
                ylabel="Distance below base (mm)")
    drawing.set_aspect("equal")
    drawing.set_title("PLA leaf and working positions", loc="left", weight="bold", color="#23405a")
    loads = np.linspace(0, 3.65, 38)
    heights = [contact_height(response(force, width, *model, np.array([1.0]))) for force in loads]
    graph.plot(heights, loads, color="#345f7e", lw=2)
    graph.set(xlim=(8.3, 16), ylim=(0, 4.2), xlabel="Distance from base (mm)", ylabel="Force (N)")
    graph.grid(alpha=.22)
    graph.set_title("Modeled force · PLA, E = 2.4 GPa", loc="left", weight="bold", color="#23405a")
    fig.tight_layout(pad=2.1)
    fig.savefig(HERE / "spring_preview.png", dpi=155)
    plt.close(fig)


def main():
    lock = original.remove_holder(original.import_lock())
    bounds = lock.BoundingBox()
    width, x = bounds.xlen, bounds.xmin
    model = size_spring(width)
    u = np.linspace(0, 1, 101)
    state = response(0, width, *model, u)
    _, lower, upper = profiles(state, model[0], u)
    heel = heel_geometry(lower, upper)
    leaf = blade_solid(state, model[0], u, heel, x, width)
    heel_overlap = validate_pose(lock, leaf)
    design = lock.fuse(leaf).clean()
    original.assert_solid(design, "lock with PLA leaf")
    free_height = DATUM - leaf.BoundingBox().zmin
    if abs(free_height - contact_height(state)) > 0.01:
        raise ValueError("The blade touches ahead of its contact nose")

    test_heights = dict(original.REFERENCE_FORCE_HEIGHT)
    states = []
    for force in (0.5, 1, 1.5, 2, 2.5, 3, 3.5):
        state = response(force, width, *model, u)
        deformed = blade_solid(state, model[0], u, heel, x, width)
        validate_pose(lock, deformed)
        actual_height = DATUM - deformed.BoundingBox().zmin
        if abs(actual_height - contact_height(state)) > 0.01:
            raise ValueError("The sliding nose is not the lowest part of the deformed beam")
        if force in test_heights:
            if abs(actual_height - test_heights[force]) > 0.01:
                raise ValueError("A requested force does not match the modeled height")
            relative_depth = thickness(u, model[0]) / model[0]
            peak = 100 * np.max(abs(state[1]) / relative_depth ** 2) * model[0] / (2 * LENGTH)
            states.append({"modeled_force_n": force, "height_mm": round(actual_height, 3),
                           "tip_y_mm": round(ROOT_Y + float(state[2, -1]), 3),
                           "peak_modeled_bending_strain_percent": round(float(peak), 3)})
    dimensions = export_print(design)
    cq.exporters.export(design, str(HERE / "lock_flat_spring_pla_v2.step"))
    preview(lock, leaf, width, model)
    report = {
        "status": "passed",
        "material": "PLA",
        "assumed_effective_modulus_gpa": PLA_E / 1000,
        "source_lock": "../source/v2_lock.stl",
        "reference": "Distance downward from the original bridge underside at source Z=17.5 mm.",
        "nozzle_mm": 0.4,
        "leaf": {"active_length_mm": LENGTH, "width_mm": round(width, 3),
                 "minimum_active_thickness_mm": MIN_THICKNESS,
                 "maximum_active_thickness_mm": round(float(model[0]), 3),
                 "tip_radius_mm": TIP_RADIUS,
                 "free_contact_height_mm": round(free_height, 3)},
        "heel": {"footprint_y_by_x_mm": [round(RIGHT_HEEL - LEFT_HEEL, 3), round(width, 3)],
                 "embedment_mm": HEEL_EMBED, "outer_fillet_r_mm": round(heel[2], 3),
                 "inner_fillet_r_mm": round(heel[3], 3),
                 "minimum_ligament_y_mm": round(heel[4], 3),
                 "bonded_volume_mm3": round(heel_overlap, 3)},
        "modeled_contact_states": states,
        "clearance_configurations_checked": 8,
        "stl_dimensions_mm": dimensions,
        "limits": ["Nonlinear beam model with a rigid heel and freely sliding tip.",
                   "Force, material creep, fatigue and slicer toolpaths require physical confirmation."],
    }
    (HERE / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

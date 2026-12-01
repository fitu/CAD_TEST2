"""Generate a two-wave PLA leaf spring in the original lock."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import cadquery as cq
import numpy as np
from scipy.integrate import cumulative_trapezoid, solve_bvp
from scipy.optimize import root

HERE = Path(__file__).resolve().parent
BASENAME = "lock_flat_spring_pla_v4_zigzag"
WAVE_ANGLE = 0.74  # radians
SPAN_SWEEP = 0.35  # radians
TIP_RADIUS = 1.80
TARGETS = ((0.50, 14.5), (3.50, 9.0))


def load_generator(version):
    path = HERE.parent / version / "generate.py"
    spec = spec_from_file_location(version, path)
    generator = module_from_spec(spec)
    spec.loader.exec_module(generator)
    return generator


# Private imports keep the CAD routines and exports of the earlier versions intact.
geometry = load_generator("PLA_v2")
geometry.TIP_RADIUS = TIP_RADIUS
exporter = load_generator("PLA_v3")
exporter.HERE, exporter.BASENAME = HERE, BASENAME


def rest_angle(u, root_angle):
    return root_angle - SPAN_SWEEP * u - WAVE_ANGLE * np.sin(4 * np.pi * u)


def rest_angle_gradient(u):
    return -SPAN_SWEEP - 4 * np.pi * WAVE_ANGLE * np.cos(4 * np.pi * u)


def response(force, width, model, positions):
    """Curved planar elastica with an inextensible, freely sliding tip."""
    root_thickness, root_angle, length = model
    stations = np.linspace(0, 1, 101)
    inertia = width * root_thickness ** 3 / 12
    normalized_force = force * length ** 2 / (geometry.PLA_E * inertia)

    def equations(u, values):
        theta, moment = values[:2]
        relative_thickness = geometry.thickness(u, root_thickness) / root_thickness
        return np.vstack((rest_angle_gradient(u) + moment / relative_thickness ** 3,
                          normalized_force * np.cos(theta),
                          length * np.cos(theta), length * np.sin(theta)))

    def boundaries(fixed, free):
        return [fixed[0] - root_angle, free[1], fixed[2], fixed[3]]

    theta = rest_angle(stations, root_angle)
    guess = np.vstack((theta, np.zeros_like(theta),
                       length * cumulative_trapezoid(np.cos(theta), stations, initial=0),
                       length * cumulative_trapezoid(np.sin(theta), stations, initial=0)))
    result = solve_bvp(equations, boundaries, stations, guess, tol=5e-8, max_nodes=3000)
    if not result.success:
        raise ValueError(result.message)
    return result.sol(positions)


def height(state):
    return float(geometry.ROOT_H + state[3, -1] + TIP_RADIUS)


def design_spring(width, target_y):
    def residual(model):
        light, working = (response(force, width, model, np.array([1.0])) for force, _ in TARGETS)
        return (height(light) - TARGETS[0][1], height(working) - TARGETS[1][1],
                geometry.ROOT_Y + working[2, -1] - target_y)

    sizing = root(residual, (1.66, 0.59, 28.5))
    if not sizing.success or np.linalg.norm(residual(sizing.x)) > 0.001:
        raise ValueError("The zigzag could not be sized to both forces and the contact location")
    return sizing.x


def validate_profile(state, model, stations):
    center, lower, upper = geometry.profiles(state, model[0], stations)
    if min(np.diff(lower[:, 0]).min(), np.diff(upper[:, 0]).min()) <= 0:
        raise ValueError("A zigzag boundary turns back on itself")
    shared = np.linspace(max(lower[0, 0], upper[0, 0]), min(lower[-1, 0], upper[-1, 0]), 300)
    separation = np.interp(shared, lower[:, 0], lower[:, 1]) - np.interp(shared, upper[:, 0], upper[:, 1])
    if separation.min() < 0.8:
        raise ValueError("The active blade boundaries intersect or form a thin section")
    deep = float(lower[:, 1].max())
    if height(state) - deep < 0.15:
        raise ValueError("A zigzag bend approaches the contact plane")
    early = stations <= 0.85
    pad_gap = (np.linalg.norm(center[early] - center[-1], axis=1)
               - geometry.thickness(stations[early], model[0]) / 2 - TIP_RADIUS)
    if pad_gap.min() < 0.1:
        raise ValueError("The pad overlaps an upstream part of the blade")
    return float(height(state) - deep)


def render(lock, leaf, width, model):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Circle

    fig, (section, curve) = plt.subplots(1, 2, figsize=(12, 5.3), facecolor="#f6f8fb",
                                          gridspec_kw={"width_ratios": (1.2, 1)})
    for part, color in ((lock, "#355e79"), (leaf, "#d88438")):
        vertices, faces = part.tessellate(.035)
        xy = np.asarray([(p.y, geometry.DATUM - p.z) for p in vertices])
        section.add_collection(PolyCollection(xy[faces], color=color, linewidth=0))
    u = np.linspace(0, 1, 130)
    for (force, target), color, offset in zip(TARGETS, ("#33846e", "#a24353"), ((-88, 12), (10, 10))):
        state = response(force, width, model, u)
        center, lower, upper = geometry.profiles(state, model[0], u)
        section.plot(*lower.T, "--", color=color, lw=1)
        section.plot(*upper.T, "--", color=color, lw=1)
        section.add_patch(Circle(center[-1], TIP_RADIUS, fill=False, color=color, linestyle="--"))
        curve.scatter(target, force, s=45, color=color, zorder=4)
        curve.annotate(f"{force:g} N at {target:g} mm", (target, force),
                       xytext=offset, textcoords="offset points", color=color)
    section.axhline(0, color="#8494a1", linestyle=":", lw=.8)
    section.set(xlabel="Original Y (mm)", ylabel="Distance below base (mm)",
                xlim=(-34, 23), ylim=(18, -33))
    section.set_aspect("equal")
    section.set_title("Rounded zigzag and sliding pad", loc="left", color="#25435c", weight="bold")
    forces = np.linspace(0, 3.6, 37)
    heights = [height(response(force, width, model, np.array([1.0]))) for force in forces]
    curve.plot(heights, forces, color="#355e79", lw=2)
    curve.set(xlabel="Distance from base (mm)", ylabel="Force (N)", xlim=(8.2, 16.4), ylim=(0, 4.05))
    curve.grid(alpha=.24)
    curve.set_title("Modeled force · PLA, E = 2.4 GPa", loc="left", color="#25435c", weight="bold")
    fig.tight_layout(pad=2)
    fig.savefig(HERE / "spring_preview.png", dpi=155)
    plt.close(fig)


def main():
    source = json.loads((HERE.parent / "PLA_v2" / "validation.json").read_text())
    target_y = next(state["tip_y_mm"] for state in source["modeled_contact_states"] if state["height_mm"] == 9)
    lock = geometry.original.remove_holder(geometry.original.import_lock())
    bounds = lock.BoundingBox()
    x, width = bounds.xmin, bounds.xlen
    model = design_spring(width, target_y)
    stations = np.linspace(0, 1, 161)

    rest = response(0, width, model, stations)
    _, lower, upper = geometry.profiles(rest, model[0], stations)
    # The two waves in the free blade each reverse the slope at the bend.
    for wave in (rest[0, :81], rest[0, 80:]):
        if wave.min() >= -0.05 or wave.max() <= 0.05:
            raise ValueError("The uncompressed blade does not have two zigzag waves")
    heel = geometry.heel_geometry(lower, upper)

    contact_states, nose_margins = [], []
    loads = np.linspace(0, 3.5, 15)
    target_heights = dict(TARGETS)
    for force in loads:
        state = response(force, width, model, stations)
        nose_margins.append(validate_profile(state, model, stations))
        blade = geometry.blade_solid(state, model[0], stations, heel, x, width)
        geometry.validate_pose(lock, blade)
        measured_height = geometry.DATUM - blade.BoundingBox().zmin
        # OCC's spline bounding box is slightly conservative compared to the
        # exact circular contact. It must not put the beam ahead of the pad.
        if abs(measured_height - height(state)) > 0.012:
            raise ValueError(f"The rounded pad is not the deepest contact at {force:g} N")
        if force == 0:
            leaf = blade
        if force in target_heights:
            if abs(measured_height - target_heights[force]) > 0.012:
                raise ValueError(f"The CAD pose misses the requested height at {force:g} N")
            ratio = geometry.thickness(stations, model[0]) / model[0]
            strain = 100 * np.max(abs(state[1]) / ratio ** 2) * model[0] / (2 * model[2])
            contact_states.append({"modeled_force_n": float(force), "height_mm": round(measured_height, 3),
                                   "tip_y_mm": round(geometry.ROOT_Y + float(state[2, -1]), 3),
                                   "peak_modeled_bending_strain_percent": round(float(strain), 3)})

    design = lock.fuse(leaf).clean()
    geometry.original.assert_solid(design, "lock with zigzag")
    dimensions = exporter.export_stl(design)
    cq.exporters.export(design, str(HERE / f"{BASENAME}.step"))
    render(lock, leaf, width, model)
    report = {
        "status": "passed",
        "material": "PLA",
        "assumed_effective_modulus_gpa": geometry.PLA_E / 1000,
        "source_lock": "../source/v2_lock.stl",
        "reference": "Distance below the original bridge underside at source Z=17.5 mm.",
        "leaf": {"zigzag_waves": 2, "active_length_mm": round(float(model[2]), 3), "width_mm": round(width, 3),
                 "minimum_active_thickness_mm": geometry.MIN_THICKNESS,
                 "maximum_active_thickness_mm": round(float(model[0]), 3),
                 "free_contact_height_mm": round(height(rest), 3), "contact_pad_radius_mm": TIP_RADIUS},
        "heel": {"footprint_y_by_x_mm": [round(geometry.RIGHT_HEEL - geometry.LEFT_HEEL, 3), round(width, 3)],
                 "outer_fillet_r_mm": round(heel[2], 3), "inner_fillet_r_mm": round(heel[3], 3)},
        "modeled_contact_states": contact_states,
        "load_configurations_checked": len(loads),
        "minimum_modeled_pad_to_blade_contact_plane_margin_mm": round(min(nose_margins), 3),
        "stl_dimensions_mm": dimensions,
        "limitations": ["Curved beam model with a rigid heel and moment-free, frictionless contact.",
                        "Loads, creep and fatigue of printed PLA require physical measurement."],
    }
    (HERE / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

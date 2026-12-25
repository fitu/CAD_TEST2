"""Dimensioned CAD-derived drawings for the DR FTIR roller jig."""
from pathlib import Path

import cadquery as cq
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

from geometry import (
    BENCH_Z, BLOCK_TOP_Z, COLORS, GUIDE_X, LIMIT_N, PRESS_BEAM_Z, PRESS_X, RAIL_LENGTH,
    RAIL_X, ROLLERS, SUPPORT_BEAM_TOP, fixed_parts, press_parts, support_station,
)

ROOT = Path(__file__).resolve().parent
INK = "#1c2b36"
BLUE = "#1c6588"
PALE = "#d6e0e8"
MUTED = "#435867"
PLANE = {"top": ((0, 0, 1), (1, 0, 0)),
         "front": ((0, -1, 0), (1, 0, 0)),
         "side": ((1, 0, 0), (0, 1, 0))}


def page(title, page_number, subheading):
    fig = plt.figure(figsize=(11.69, 8.27), facecolor="white")
    fig.text(.052, .935, title, color=INK, size=19, weight="bold")
    fig.text(.053, .899, subheading, color=MUTED, size=10)
    fig.add_artist(plt.Line2D([.052, .948], [.877, .877], transform=fig.transFigure,
                             color=BLUE, linewidth=1.5))
    fig.add_artist(plt.Line2D([.052, .948], [.063, .063], transform=fig.transFigure,
                             color=PALE, linewidth=.8))
    fig.text(.052, .037, "DR FTIR JIG  /  REV A", color=INK, weight="bold", size=8)
    fig.text(.500, .037, "DIMENSIONS IN mm    •    DO NOT SCALE",
             ha="center", color=MUTED, size=8)
    fig.text(.948, .037, f"SHEET {page_number:02d}", ha="right", color=INK, size=8)
    return fig


def assembly_solids(node, location=None):
    location = node.loc if location is None else location * node.loc
    obj = node.obj
    if obj is not None:
        shape = obj.val() if isinstance(obj, cq.Workplane) else obj
        color = node.color.toTuple()[:3] if node.color else (.65, .68, .72)
        yield node.name, shape.moved(location), color
    for child in node.children:
        yield from assembly_solids(child, location)


def iso(ax, assembly):
    """Rasterize a shaded parallel projection with per-pixel occlusion."""
    azimuth, elevation = np.deg2rad((-46, 28))
    toward = np.array([np.cos(elevation) * np.cos(azimuth),
                       np.cos(elevation) * np.sin(azimuth), np.sin(elevation)])
    right = np.array([-np.sin(azimuth), np.cos(azimuth), 0])
    up = np.cross(toward, right)
    light = np.array([.41, -.52, .75])
    mesh, shades = [], []
    for _, shape, color in assembly_solids(assembly):
        pts, indices = shape.tessellate(.6)
        coords = np.asarray([point.toTuple() for point in pts])
        tris = coords[np.asarray(indices)]
        normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        size = np.linalg.norm(normals, axis=1)
        visible = (size > 1e-9) & (normals @ toward > 0)
        tris, normals = tris[visible], normals[visible] / size[visible, None]
        tint = .64 + .36 * np.maximum(0, normals @ light)
        mesh.extend(tris @ np.column_stack((right, up, toward)))
        shades.extend(tint[:, None] * np.asarray(color))
    mesh = np.asarray(mesh)
    low = mesh[:, :, :2].min(axis=(0, 1))
    high = mesh[:, :, :2].max(axis=(0, 1))
    margin = (high - low) * .035
    low -= margin
    high += margin
    scale = 1100 / max(high - low)
    width, height = (np.ceil((high - low) * scale)).astype(int)
    screen = mesh.copy()
    screen[:, :, :2] = (screen[:, :, :2] - low) * scale
    image = np.full((height, width, 3), 255, dtype=np.uint8)
    depth = np.full((height, width), -np.inf)
    for tri, color in zip(screen, shades):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
        xl, yl = np.maximum(0, np.floor(tri[:, :2].min(axis=0)).astype(int))
        xr, yr = np.minimum((width, height), np.ceil(tri[:, :2].max(axis=0)).astype(int))
        if xl >= xr or yl >= yr:
            continue
        yy, xx = np.ogrid[yl:yr, xl:xr]
        px, py = xx + .5 - x0, yy + .5 - y0
        det = (x1-x0)*(y2-y0) - (x2-x0)*(y1-y0)
        if abs(det) < 1e-10:
            continue
        u = (px*(y2-y0) - py*(x2-x0)) / det
        v = (py*(x1-x0) - px*(y1-y0)) / det
        z = z0 + u*(z1-z0) + v*(z2-z0)
        weights_inside = (u >= -1e-7) & (v >= -1e-7) & (u+v <= 1 + 1e-7)
        tile_depth = depth[yl:yr, xl:xr]
        closest = weights_inside & (z > tile_depth)
        tile_depth[closest] = z[closest]
        image[yl:yr, xl:xr][closest] = color * 255
    ax.imshow(image, origin="lower", interpolation="antialiased")
    ax.set_aspect("equal")
    ax.set_axis_off()


def projected_edges(shape, direction, right):
    """Compute visible lines in drawing coordinates using OCCT HLR."""
    algorithm = HLRBRep_Algo()
    algorithm.Add(shape.wrapped)
    axis = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*direction), gp_Dir(*right))
    algorithm.Projector(HLRAlgo_Projector(axis))
    algorithm.Update()
    algorithm.Hide()
    result = HLRBRep_HLRToShape(algorithm)
    lines = []
    for projected in (result.VCompound(), result.OutLineVCompound()):
        if not projected.IsNull():
            for edge in cq.Shape.cast(projected).Edges():
                sampled, _ = edge.sample(.025)
                points = [(p.x, p.y) for p in sampled]
                end = edge.positionAt(1)
                points.append((end.x, end.y))
                lines.append(points)
    return lines


def part_view(ax, shape, view):
    lines = projected_edges(shape, *PLANE[view])
    ax.add_collection(LineCollection(lines, colors=INK, linewidths=.65))
    ax.autoscale()
    ax.set_aspect("equal", adjustable="datalim")
    ax.margins(.24)
    ax.set_title(view.upper(), color=MUTED, fontsize=8, loc="left")
    ax.set_axis_off()


def dimension(ax, start, end, text, shift=(0, 0), extension=True, size=8):
    """Draw a two-arrow dimension parallel to its reference points."""
    a = np.asarray(start)
    b = np.asarray(end)
    offset = np.asarray(shift)
    if extension and np.linalg.norm(offset):
        for point in (a, b):
            ax.plot([point[0], point[0] + offset[0]],
                    [point[1], point[1] + offset[1]], color=MUTED, lw=.55)
    a = a + offset
    b = b + offset
    ax.annotate("", xy=b, xytext=a,
                arrowprops={"arrowstyle": "<->", "lw": .65, "color": BLUE,
                            "shrinkA": 0, "shrinkB": 0})
    mid = (a + b) / 2
    theta = np.rad2deg(np.arctan2(*(b - a)[::-1]))
    ax.annotate(text, xy=mid, xytext=(0, 3), textcoords="offset points", ha="center",
                va="bottom", color=BLUE, size=size, rotation=theta, rotation_mode="anchor",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})


def section_geometry(assembly, origin, direction, prefixes):
    """Return actual section faces at the named assembly station."""
    plane = cq.Face.makePlane(basePnt=origin, dir=direction)
    for name, shape, color in assembly_solids(assembly):
        if not name.startswith(prefixes):
            continue
        for face in shape.intersect(plane).Faces():
            yield name, face, color


def fill_sections(ax, sections, transverse_axis, vertical_axis=2):
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch

    for name, face, color in sections:
        loops = []
        for wire in face.Wires():
            points, _ = wire.sample(.04)
            outline = [(p.toTuple()[transverse_axis], p.toTuple()[vertical_axis]) for p in points]
            if outline[0] != outline[-1]:
                outline.append(outline[0])
            loops.append(outline)
        if not loops:
            continue

        def signed_area(poly):
            return sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(poly, poly[1:]))

        loops.sort(key=lambda poly: abs(signed_area(poly)), reverse=True)
        vertices, codes = [], []
        for index, poly in enumerate(loops):
            if (signed_area(poly) > 0) != (index == 0):
                poly.reverse()
            vertices.extend(poly)
            codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(poly) - 2) + [MplPath.CLOSEPOLY])
        color = tuple(.34 + .66*c for c in color)
        ax.add_patch(PathPatch(MplPath(vertices, codes), fc=color, ec=INK, lw=.60))
    ax.autoscale_view()


def section_axes(ax, title, xlim, ylim):
    ax.set_title(title, loc="left", color=MUTED, fontsize=9, pad=13)
    ax.set_aspect("equal")
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_axis_off()


CAD = ROOT / "CAD"


def load_assembly(name):
    return cq.Assembly.importStep(str(CAD / f"{name}.step"))


def assembly_from(parts, name):
    assembly = cq.Assembly(name=name)
    for label, part, role in parts:
        assembly.add(part, name=label, color=COLORS[role])
    return assembly


def rail_plan(ax, spec, delta, label):
    """Plot fixture axes and moving envelope with Y running left to right."""
    for x in (-RAIL_X, RAIL_X):
        ax.add_patch(Rectangle((-860, x - 20), 1720, 40, fc="#dce7ee", ec=BLUE, lw=.7))
        ax.plot([-860, 860], [x, x], ls="--", color=MUTED, lw=.6)
    ax.add_patch(Rectangle((-167.5, -132.5), 335, 265, fc="#edf1f4", ec=MUTED, lw=.75))
    ax.add_patch(Circle((0, 0), 30.95, fc="white", ec=INK, lw=.8))
    ax.add_patch(Rectangle((-47, -305), 94, 610, ec="#50816f", fc="none", lw=.8))
    ax.add_patch(Rectangle((delta-spec.length/2, -spec.radius), spec.length, 2*spec.radius,
                           ec=MUTED, fc="#c3cfd7", lw=.85))
    for sign in (-1, 1):
        y = delta + sign * spec.station
        ax.add_patch(Rectangle((y-47, -210), 94, 420, ec=BLUE, fc="none", lw=.85))
        ax.plot(y, 0, marker="+", color=BLUE, ms=6)
        ystop = sign*(spec.station + spec.travel + 39)
        for x in (-RAIL_X, RAIL_X):
            ax.plot(ystop, x, "|", color="#bf693b", ms=9, mew=1.4)
    ax.plot(0, 0, "+", color=INK, ms=7)
    ax.axvline(0, ls=(0, (5, 4)), color=MUTED, lw=.55)
    ax.axhline(0, ls=(0, (5, 4)), color=MUTED, lw=.55)
    ax.set_xlim(-910, 910)
    ax.set_ylim(-325, 380)
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.set_title(label, color=MUTED, fontsize=8.5, loc="left", pad=8)


def overview(pdf, name, sheet):
    spec = ROLLERS[name]
    fig = page(f"Ø{2*spec.radius:g} roller  /  {name.capitalize()} configuration", sheet,
               f"{spec.length:g} mm roller body   •   Fixed press   •   Axially moving end gantries")
    views = (("CENTER TEST POSITION", f"{name}_test"),
             (f"END TEST POSITION   /   +{spec.travel:g} mm CARRIAGE MOVE", f"{name}_end_test"))
    for i, (label, file) in enumerate(views):
        ax = fig.add_axes([.050 + .457*i, .490, .441, .337])
        iso(ax, load_assembly(file))
        ax.set_title(label, color=MUTED, fontsize=8.5, loc="left", pad=7)
    ax = fig.add_axes([.051, .118, .615, .331])
    rail_plan(ax, spec, spec.travel, "PLAN   /   END TEST POSITION")
    fig.text(.699, .420, "SET-OUT", color=BLUE, size=9, weight="bold")
    notes = (
        f"Journal stations at center  Y = ±{spec.station:g}\n\n"
        f"Carriage travel  ±{spec.travel:g}\n\n"
        f"Testable axial span  {2*spec.travel:g}\n\n"
        "Body end margin  40\n\n"
        f"Rail stop faces  Y = ±{spec.station+spec.travel+39:g}\n\n"
        "Machine and press centerline  X = 0"
    )
    fig.text(.699, .390, notes, color=INK, fontsize=9.2, va="top")
    pdf.savefig(fig)
    plt.close(fig)


def process_sheet(pdf, sheet):
    fig = page("Lift, index, contact", sheet,
               "CAD sections at the measuring center   •   Large roller shown")
    # Both views use the same scale so the visible indexing gap is meaningful.
    for i, (label, name) in enumerate((
            ("INDEX   /   3 mm ABOVE FACE", "large_index"),
            ("TEST   /   PRESSURE ON THE CENTERLINE", "large_test"))):
        ax = fig.add_axes([.052 + .454*i, .406, .429, .405])
        installed = load_assembly(name)
        fill_sections(ax, section_geometry(installed, (0, 0, 0), (0, -1, 0),
                                            ("machine", "roller", "pressure_shoe")), 0)
        ax.axvline(0, color=MUTED, lw=.65, ls=(0, (4, 3)))
        ax.axhline(0, color="#80939f", lw=.55, ls=(0, (4, 3)))
        section_axes(ax, label, (-65, 65), (-18, 112))
        if i == 0:
            ax.annotate("3.0 index lift", xy=(0, 2), xytext=(39, 16), color=BLUE,
                        fontsize=8.5, arrowprops={"arrowstyle": "->", "color": BLUE, "lw": .7})
        else:
            ax.annotate("", xy=(0, 97), xytext=(0, 113),
                        arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 1.0})
    fig.text(.058, .334, "SET THE CONTACT", color=BLUE, size=9, weight="bold")
    fig.text(.058, .301,
             "Lock the carriage at the test position. Set and verify a positive gap around 0.20 mm with the press clear.\n"
             "Record both unloaded-face support readings. Press slowly until contact, then use the measured face force.",
             color=INK, fontsize=9.25, va="top", linespacing=1.44)
    fig.text(.058, .210, "FACE FORCE   =   P − (L − L₀) − (R − R₀)", color=BLUE, size=13, weight="bold")
    fig.text(.058, .156,
             f"P is the top force. L and R are the journal reactions. The face limit is {LIMIT_N:.1f} N including roller weight.\n"
             "Leave room below the limit for measurement uncertainty. Retract the shoe and raise the roller before sliding.",
             color=INK, fontsize=9.25, va="top", linespacing=1.44)
    pdf.savefig(fig)
    plt.close(fig)


def hanger_sheet(pdf, sheet):
    spec = ROLLERS["small"]
    fig = page("Spring-supported journal station", sheet,
               "One of two moving gantries   •   Small roller insert shown")
    station = assembly_from(support_station(spec, 0), "journal_station")
    ix = fig.add_axes([.049, .230, .35, .597])
    iso(ix, station)
    ix.set_title("ASSEMBLED STATION", color=MUTED, fontsize=8.5, loc="left", pad=7)
    ax = fig.add_axes([.390, .242, .282, .588])
    section = section_geometry(station, (0, 0, 0), (0, -1, 0),
        ("spring_anchor", "hanger_", "hanger", "journal_insert", "lower_cell_eye",
         "end_reaction", "hanging_drawbar", "bottom_spring", "end_compression",
         "top_spring", "drawbar_adjuster"))
    fill_sections(ax, section, 0)
    ax.axvline(0, color=MUTED, lw=.55, ls=(0, (4, 3)))
    section_axes(ax, "A–A   HANGER AND SPRING", (-60, 60), (-7, 372))
    for z, text, xy in ((268, "Fine height nut", (18, 292)),
                        (243, "Load-support spring", (24, 244)),
                        (98, "End force gauge", (27, 114)),
                        (70, "Guide rod", (23, 72)),
                        (20, "Journal pocket", (21, 9))):
        ax.annotate(text, xy=(0 if z != 70 else -43, z), xytext=xy,
                    color=BLUE, fontsize=7.1,
                    arrowprops={"arrowstyle": "->", "lw": .6, "color": BLUE})
    fig.text(.702, .775, "LOAD PATH", color=BLUE, fontsize=9, weight="bold")
    fig.text(.702, .743, "Spring seat → roof → rail base.\n"
             "Drawbar → tension gauge → yoke → journal.\n"
             "The guide rods locate the yoke sideways.",
             color=INK, fontsize=8.9, va="top", linespacing=1.43)
    fig.text(.702, .550, "EXCHANGEABLE INSERTS", color=BLUE, fontsize=9, weight="bold")
    fig.text(.702, .518, "Ø15 and Ø8 journals use the same metal yoke.\n"
             "Install the liner against the metal floor.\n"
             "Set the nylon axial tip to 0.80 clearance.",
             color=INK, fontsize=8.9, va="top", linespacing=1.43)
    fig.text(.057, .145, "Change both height nuts alternately. Verify a level roller and an open face gap before applying pressure.",
             color=INK, size=9.2)
    pdf.savefig(fig)
    plt.close(fig)


def press_sheet(pdf, sheet):
    spec = ROLLERS["large"]
    fig = page("Fixed pressure head", sheet,
               "Fine spindle with a captive return and inline compression gauge")
    assembly = assembly_from(press_parts(spec, 0, True), "pressure_head")
    ax = fig.add_axes([.110, .205, .34, .613])
    iso(ax, assembly)
    ax.set_title("PRESS STACK", loc="left", color=MUTED, fontsize=8.5, pad=7)
    ax = fig.add_axes([.454, .207, .299, .613])
    cut = section_geometry(assembly, (0, 0, 0), (0, -1, 0),
                           ("press_", "pressure_"))
    fill_sections(ax, cut, 0)
    ax.axvline(0, color=MUTED, lw=.55, ls=(0, (4, 3)))
    section_axes(ax, "B–B   CENTERLINE SECTION", (-61, 72), (48, 430))
    for position, label, target in ((332, "Fine spindle", (25, 350)),
                                    (208, "Return cap", (32, 236)),
                                    (192, "Compliance spring", (28, 209)),
                                    (140, "Top force gauge", (25, 154)),
                                    (92, "Common V shoe", (23, 72))):
        ax.annotate(label, xy=(0, position), xytext=target, color=BLUE, fontsize=7.6,
                    arrowprops={"arrowstyle": "->", "linewidth": .65, "color": BLUE})
    fig.text(.758, .746, "SHOE AND ALIGNMENT", color=BLUE, fontsize=9, weight="bold")
    fig.text(.758, .710, "90° V works with both rollers.\n"
             "Center both V faces over the optical\n"
             "face. Use smooth contact surfaces.",
             color=INK, size=8.8, va="top", linespacing=1.45)
    fig.text(.758, .529, "FORCE CONTROL", color=BLUE, fontsize=9, weight="bold")
    fig.text(.758, .493, "Select a gauge near the 0–50 N class.\n"
             "Read the actual face force using\n"
             "both end reactions and the top gauge.",
             color=INK, size=8.8, va="top", linespacing=1.45)
    fig.text(.053, .112, "The top gauge measures the applied force. The face limit is 24.5 N total.",
             color=INK, size=9.2)
    pdf.savefig(fig)
    plt.close(fig)


def frame_sheet(pdf, sheet):
    fig = page("Bench frame and carriage set-out", sheet,
               "Dimensions to the machine center   •   Profile cuts before fitting end connectors")
    ax = fig.add_axes([.051, .408, .898, .412])
    rail_plan(ax, ROLLERS["large"], 0, "PLAN   /   LARGE CENTER POSITION")
    dimension(ax, (-860, -210), (860, -210), "1720", (0, -95))
    dimension(ax, (-851, -RAIL_X), (-851, RAIL_X), "380 rail pitch", (-48, 0))
    ax.set_xlim(-940, 920)
    ax.set_ylim(-335, 376)
    titles = ("PROFILE AND CUT LENGTH", "COUNT", "PLACEMENT")
    rows = [
        ("4080  ×  1720", "2", "Rail base runners, 80 high"),
        ("4040  ×  340", "2", "Base crossmembers at Y = ±820"),
        ("4080  ×  298.5", "4", "Moving posts, 80 along Y"),
        ("4040  ×  420", "4", "Moving gantry beams, local Y = ±27"),
        ("4040  ×  920", "2", "Moving longitudinal ties"),
        ("4080  ×  449.5", "2", "Press posts, X = ±285"),
        ("4040  ×  610", "2", "Press beams, Y = ±27"),
    ]
    tab = fig.add_axes([.055, .126, .627, .246])
    tab.axis("off")
    t = tab.table(cellText=rows, colLabels=titles, cellLoc="left", colLoc="left",
                  colWidths=[.34, .11, .55], bbox=(0, 0, 1, 1))
    t.auto_set_font_size(False)
    t.set_fontsize(8.3)
    for (row, _), cell in t.get_celld().items():
        cell.set_edgecolor(PALE)
        cell.set_linewidth(.55)
        cell.set_facecolor("#e9f0f4" if row == 0 else "white")
        if row == 0:
            cell.set_text_props(color=BLUE, weight="bold")
    fig.text(.711, .349, "MOUNTING", color=BLUE, size=9.0, weight="bold")
    fig.text(.711, .318,
             "HGR20 rails 1720, centered on X = ±190.\n"
             "Clamp the four base tabs to the bench.\n"
             "Set the stops to ±803 or ±358 as applicable.\n"
             "Square the rails to the optical center.\n"
             f"Bench datum Z = {BENCH_Z:g}.",
             color=INK, va="top", size=8.7, linespacing=1.47)
    pdf.savefig(fig)
    plt.close(fig)


NOTES = {
    "block_adapter_plate": "64 × 78 × 10. Bearing holes 32 × 36 pitch.\nØ5.5 with Ø9 × 6 counterbores. Ø8.5 center.\nTwo blind M6 brake taps at X = +26, Y = ±10.",
    "spring_anchor_plate": "118 × 94 × 8. Four Ø6.6 at X = ±38, Y = ±27.\nØ12.5 drawbar clearance. Guide tip holes Ø10.2\nat X = ±43.",
    "journal_hanger_plate": "60 × 10 × 50. Window 24.4 × 30.\nWindow floor 8 above outside bottom. Two M5\nedge taps at X = ±19 and M4 insert keeper.",
    "hanger_crosshead": "110 × 24 × 16. Guides Ø12.7 at X = ±43.\nTwo Ø5.5 at ±19 with Ø9 × 6 recesses. M8\ncentral tap and two M5 on the outboard face.",
    "axial_stop_angle": "M6 axial stop tap. Two Ø5.5 mounting holes\nat 14 pitch. Set the nylon tip gap at 0.80.",
    "press_spindle_plate": "122 × 94 × 10. M10 × 1 center tap.\nGuide tip holes Ø10.2 at X = ±43.\nØ6.6 fixings at X = ±51 and Y = ±27.",
    "press_slider": "108 × 38 × 12. Ø12.5 guides at X = ±43.\nØ8.5 center. Two M6 keeper taps at X = ±20.",
    "carriage_brake_angle": "6 thick. M8 slide slot 8.6 × 15. Two Ø6.6 on\n20 pitch. Match spacer to the extrusion side.",
    "bench_hold_down_tab": "44 × 55 foot, 8 thick. Profile flange 38 high.\nTwo Ø8.6 side holes at Y = ±16, Z = 20.",
    "travel_stop": "14 wide along Y. Align square stop face to the\nblock adapter. Two Ø5.5 holes in the base flange.",
    "large_journal_insert": "Acetal preferred. 24 × 9.8 × 25 envelope.\nØ15 journal, nominal side clearance 0.35 per side.",
    "small_journal_insert": "Acetal preferred. 24 × 9.8 × 25 envelope.\nØ8 journal, nominal side clearance 0.35 per side.",
    "common_pressure_shoe": "70 × 32 × 45. 90° V. Tap M8 at top center.\nKeep the contact faces smooth and symmetric.",
}


def detail_pages(pdf, paths, first_sheet, title):
    for pair in range(0, len(paths), 2):
        fig = page(title, first_sheet + pair // 2,
                   "Visible-line CAD views   •   Critical interfaces below")
        for i, path in enumerate(paths[pair:pair+2]):
            shape = cq.importers.importStep(str(path)).val()
            base = .503 - .389 * i
            for j, view in enumerate(("top", "front", "side")):
                ax = fig.add_axes([.053+j*.193, base+.016, .173, .266])
                part_view(ax, shape, view)
            bounds = shape.BoundingBox()
            fig.text(.053, base+.313, path.stem.replace('_', ' ').capitalize(),
                     color=BLUE, size=11, weight="bold")
            fig.text(.651, base+.252,
                     f"Envelope  {bounds.xlen:.2f} × {bounds.ylen:.2f} × {bounds.zlen:.2f}\n\n"
                     + NOTES[path.stem], color=INK, size=8.5, va="top", linespacing=1.45)
        pdf.savefig(fig)
        plt.close(fig)


def main():
    with PdfPages(ROOT / "Manufacturing drawings.pdf", metadata={
        "Title": "DR FTIR jig - Rev A mechanical drawings",
        "Subject": "Axial positioning, journal suspension, and controlled FTIR contact force",
    }) as pdf:
        overview(pdf, "large", 1)
        overview(pdf, "small", 2)
        process_sheet(pdf, 3)
        hanger_sheet(pdf, 4)
        press_sheet(pdf, 5)
        frame_sheet(pdf, 6)
        machined_names = [name for name in NOTES if 'insert' not in name and 'shoe' not in name]
        print_names = [name for name in NOTES if name not in machined_names]
        machined = [CAD / "machined" / f"{name}.step" for name in machined_names]
        inserts = [CAD / "print" / f"{name}.step" for name in print_names]
        detail_pages(pdf, machined, 7, "Machined parts")
        detail_pages(pdf, inserts, 12, "Journal inserts and pressure shoe")



if __name__ == "__main__":
    main()

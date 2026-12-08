"""Generate Rev B engineering drawings from the fixture CAD."""
from pathlib import Path
import math

import cadquery as cq
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Rectangle
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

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
    fig.text(.052, .037, "WEIGHT TEST  /  REV B", color=INK, weight="bold", size=8)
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
    """Plot a shaded parallel projection with all triangles depth-sorted."""
    azimuth, elevation = np.deg2rad((-57, 27))
    toward = np.array([np.cos(elevation) * np.cos(azimuth),
                       np.cos(elevation) * np.sin(azimuth), np.sin(elevation)])
    right = np.array([-np.sin(azimuth), np.cos(azimuth), 0])
    up = np.cross(toward, right)
    light = np.array([.41, -.52, .75])
    triangles = []
    for name, shape, color in assembly_solids(assembly):
        pts, indices = shape.tessellate(.6)
        coords = np.asarray([point.toTuple() for point in pts])
        for tri in coords[np.asarray(indices)]:
            normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            magnitude = np.linalg.norm(normal)
            if magnitude < 1e-9:
                continue
            normal /= magnitude
            if normal @ toward < 0:
                continue
            tint = .64 + .36 * max(0, normal @ light)
            if name.startswith("reference_weight"):
                color = (.76, .64, .34)
            triangles.append((float(np.mean(tri @ toward)),
                              np.column_stack((tri @ right, tri @ up)),
                              np.asarray(color) * tint))
    triangles.sort(key=lambda t: t[0])
    polygons = [polygon for _, polygon, _ in triangles]
    colors = [color for _, _, color in triangles]
    ax.add_collection(PolyCollection(polygons, facecolors=colors, edgecolors=colors,
                                     linewidths=.14))
    ax.autoscale_view()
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
                if edge.Closed():
                    points.append(points[0])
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


def bench_plan(ax, cfg):
    """View from above, with roller axis plotted along the page."""
    post_y = cfg["body"] / 2 + cfg["inner_l"] + cfg["outer_l"] + 25
    for y, x in ((-post_y, 0), (post_y, 0), (0, -180), (0, 180)):
        ax.add_patch(Rectangle((y - 34, x - 45), 68, 90, ec=BLUE, fc="#e9f4f8", lw=.9))
        ax.add_patch(Rectangle((y - 20, x - 20), 40, 40, ec=MUTED, fc="none", lw=.8))
        for dy in (-23, 23):
            for dx in (-34, 34):
                ax.plot(y + dy, x + dx, "+", color=INK, ms=4, mew=.55)
    ax.add_patch(Rectangle((-167.5, -132.5), 335, 265, ec=MUTED, fc="#f3f5f7", lw=.75))
    ax.add_patch(plt.Circle((0, 0), 30.95, ec=MUTED, fc="white", lw=.75))
    ax.axhline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.axvline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.plot(0, 0, marker="+", color=INK, mew=1)
    dimension(ax, (0, 0), (post_y, 0), f"{post_y:g}", (0, 92))
    dimension(ax, (-post_y, 0), (0, 0), f"{post_y:g}", (0, 92))
    dimension(ax, (0, -180), (0, 180), "360", (post_y + 65, 0))
    ax.set_aspect("equal")
    ax.set_xlim(-post_y - 65, post_y + 105)
    ax.set_ylim(-239, 239)
    ax.set_axis_off()
    ax.set_title("BENCH SET-OUT  •  PLAN VIEW", loc="left", color=MUTED, fontsize=9)


def assembly_sheet(pdf, name, cfg, installed, exploded, sheet):
    dia = cfg["radius"] * 2
    length = cfg["body"]
    fig = page(f"{name.capitalize()} roller assembly",
               sheet, f"Ø{dia} × {length} body  •  Sensor center at X = Y = 0  •  Z = 0 on measuring face")
    for pos, label, assy in (
        ([.048, .481, .44, .349], "INSTALLED", installed),
        ([.51, .481, .44, .349], "EXPLODED", exploded),
    ):
        ax = fig.add_axes(pos)
        iso(ax, assy)
        ax.set_title(label, color=MUTED, fontsize=9, loc="left", pad=12)
    ax = fig.add_axes([.053, .124, .61, .300])
    bench_plan(ax, cfg)
    text = (
        f"Roller center height   {cfg['radius']} above face\n\n"
        f"Journal guide plane   Y = ±{cfg['station']}\n\n"
        "Bearing tower center   X = ±180, Y = 0\n\n"
        "Bench plane   Z = −243.5\n\n"
        "Foot slot pattern   68 X × 46 Y nominal\n\n"
        f"Fixture footprint   450 X × {cfg['body'] + 2*(cfg['inner_l'] + cfg['outer_l'] + 59):g} Y"
    )
    fig.text(.708, .403, "INSTALLATION DATUMS", color=BLUE, fontsize=9, weight="bold")
    fig.text(.708, .374, text, color=INK, fontsize=9, va="top")
    pdf.savefig(fig)
    plt.close(fig)


def section_geometry(assembly, y, prefixes, omit=()):
    """Return CAD intersections with the specified XZ section plane."""
    plane = cq.Face.makePlane(basePnt=(0, y, 0), dir=(0, -1, 0))
    for name, shape, color in assembly_solids(assembly):
        if not name.startswith(prefixes) or name.startswith(omit):
            continue
        sliced = shape.intersect(plane)
        for face in sliced.Faces():
            yield name, face, color


def fill_sections(ax, sections):
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch
    for name, face, color in sections:
        loops = []
        for wire in face.Wires():
            points, _ = wire.sample(.04)
            outline = [(p.x, p.z) for p in points]
            if outline[0] != outline[-1]:
                outline.append(outline[0])
            loops.append(outline)
        if not loops:
            continue
        loops.sort(key=lambda poly: abs(sum(a[0]*b[1] - a[1]*b[0]
                                            for a, b in zip(poly, poly[1:]))), reverse=True)
        vertices, codes = [], []
        for index, poly in enumerate(loops):
            signed_area = sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(poly, poly[1:]))
            if (signed_area > 0) != (index == 0):
                poly.reverse()
            vertices.extend(poly)
            codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(poly) - 2) + [MplPath.CLOSEPOLY])
        color = tuple(.34 + .66*c for c in color)
        if name.startswith("reference_weight"):
            color = (.95, .87, .62)
        ax.add_patch(PathPatch(MplPath(vertices, codes), fc=color, ec=INK, lw=.60))
    ax.autoscale_view()


def detail_sheet(pdf, name, cfg, installed, sheet):
    fig = page(f"{name.capitalize()} roller section details", sheet,
               "Sections taken through the nominal installed CAD")
    r = cfg["radius"]
    apex = r * (1 + math.sqrt(2))
    ax = fig.add_axes([.050, .225, .56, .611])
    prefixes = ("saddle", "stack_keeper", "bearing_", "guide_strip_", "emergency_catch_",
                "antiroll_post_", "machine", "roller", "reference_weight_stack")
    fill_sections(ax, section_geometry(installed, 0, prefixes))
    ax.axvline(0, color=MUTED, lw=.6, ls="--")
    ax.set_title("A–A   SADDLE AT ROLLER MIDPOINT", color=MUTED, loc="left", size=9)
    ax.set_xlim(-205, 205)
    ax.set_ylim(-19, apex + 107)
    ax.set_aspect("equal")
    ax.set_axis_off()
    dimension(ax, (-36, apex + 29), (36, apex + 29), "Ø72")
    dimension(ax, (63.3, apex + 38), (63.3, apex + 88), "50", (63, 0))
    ax.annotate("2.50 catcher gap", xy=(-59, apex + 2.75), xytext=(-155, apex - 25),
                color=BLUE, fontsize=8,
                arrowprops={"arrowstyle": "->", "color": BLUE, "lw": .65})
    guide = fig.add_axes([.615, .484, .336, .35])
    slices = section_geometry(installed, cfg["station"], ("roller", "guide_", "bridge_"))
    fill_sections(guide, (item for item in slices if not item[0].startswith(("guide_neg", "bridge_neg"))))
    width = cfg["outer_d"] + .6
    journal_d = cfg["outer_d"]
    bottom = r - journal_d/2
    floor = bottom - 2.5
    top = r + journal_d/2
    guide.axvline(0, color=MUTED, lw=.55, ls="--")
    dimension(guide, (-width/2, top+4.5), (width/2, top+4.5), f"{width:.2f}")
    dimension(guide, (0, floor), (0, bottom), "2.50", (30, 0))
    dimension(guide, (0, top), (0, top + 6), "6.00", (30, 0))
    guide.set_aspect("equal")
    guide.set_xlim(-27, 35)
    guide.set_ylim(floor-7, top+15)
    guide.set_axis_off()
    guide.set_title("B–B   JOURNAL GUIDE AT STATION", loc="left", color=MUTED, size=9)
    zoom = fig.add_axes([.642, .225, .27, .220])
    fill_sections(zoom, section_geometry(installed, 0, ("bearing_", "guide_strip_"),
                                        omit=("bearing_arm",)))
    z = apex + 88
    zoom.set_xlim(49, 67)
    zoom.set_ylim(z - 6, z + 9)
    zoom.set_aspect("equal")
    zoom.set_axis_off()
    zoom.plot([55, 55], [z, z + 5], color=BLUE, linewidth=.55)
    zoom.plot([55.3, 55.3], [z, z + 5], color=BLUE, linewidth=.55)
    zoom.annotate("0.30", xy=(55.15, z + 4.5), xytext=(60.7, z + 6.4),
                  color=BLUE, fontsize=8, va="center",
                  arrowprops={"arrowstyle": "->", "color": BLUE, "lw": .65})
    zoom.set_title("C   UPPER FOLLOWER / TRACK", loc="left", color=MUTED, size=9)
    fig.text(.058, .136, "A   Ø16 followers, axes parallel to Y.    B   0.30 radial slot clearance per side.",
             size=9, color=INK)
    fig.text(.058, .104, "C   Establish each follower gap before loading. Check the 2.50 catcher gap separately.",
             size=9, color=INK)
    pdf.savefig(fig)
    plt.close(fig)


PART_NOTES = {
    "bench_foot": [
        "40.6 square post pocket, 2.5 deep",
        "Ø8.5 central through-hole and Ø15 × 5 underside recess",
        "Four slots, 6.8 wide, on 68 × 46 nominal pattern",
        "11.8 overall slot span along X",
    ],
    "large_journal_guide": [
        "15.60 slot width, 12 axial guide thickness",
        "46 overall width; bridge holes at 35 X pitch",
        "Set M5 axial screw to 0.80 clearance",
    ],
    "small_journal_guide": [
        "8.60 slot width, 12 axial guide thickness",
        "46 overall width; bridge holes at 35 X pitch",
        "Set M5 axial screw to 0.80 clearance",
    ],
    "journal_bridge": ["Two Ø4.5 through-holes at 35 pitch"],
    "saddle": [
        "90° V, 68 transverse width × 62 axial length",
        "88 × 110 base plate, 128 across tabs",
        "Ø72 pocket, 15 deep",
        "Stack rod centers at X = 0, Y = ±48",
        "Steel guide strip outer faces at X = ±55",
    ],
    "stack_keeper": [
        "Ø54 boss, 9 thick",
        "Slot arms raised 4 above weight-contact face",
        "Two Ø5.5 holes on 96 Y pitch",
    ],
    "bearing_arm": ["Ø16 × 5 follower with Ø5 bore", "Two M6 screws at 32 Z pitch to 4040 inner T-slot"],
    "emergency_catch": ["Set top 2.50 below live saddle tab", "Two M6 screws at 32 Z pitch to 4040 inner T-slot"],
}


def ordered_parts(folder):
    files = list(folder.glob("*.step"))
    order = {name: index for index, name in enumerate(PART_NOTES)}
    return sorted(files, key=lambda path: (order.get(path.stem, len(order)), path.stem))


def part_sheets(pdf, folder, first_sheet):
    files = ordered_parts(folder)
    for index in range(0, len(files), 2):
        fig = page("Printed parts", first_sheet + index // 2,
                   "Visible-line CAD views  •  X × Y × Z envelopes are in the component STEP orientation")
        for row, path in enumerate(files[index:index+2]):
            start = .505 - .388 * row
            shape = cq.importers.importStep(str(path)).val()
            bbox = shape.BoundingBox()
            notes = PART_NOTES.get(path.stem, [])
            for col, view in enumerate(("top", "front", "side")):
                ax = fig.add_axes([.052 + col * .200, start + .012, .179, .269])
                part_view(ax, shape, view)
            part_name = path.stem.replace("_", " ").title()
            fig.text(.052, start + .316, part_name, color=BLUE, fontsize=11, weight="bold")
            fig.text(.662, start + .252, "CRITICAL FEATURES", color=MUTED, fontsize=8, weight="bold")
            envelope = f"Envelope  {bbox.xlen:.2f} × {bbox.ylen:.2f} × {bbox.zlen:.2f}"
            content = "\n\n".join([envelope] + notes)
            fig.text(.662, start + .222, content, color=INK, fontsize=8.3, va="top")
        pdf.savefig(fig)
        plt.close(fig)


def main():
    from build import OUT, PRINT, configs

    with PdfPages(ROOT / "Manufacturing drawings.pdf", metadata={
        "Title": "Weight test fixture Rev B engineering drawings",
        "Subject": "Machine interface, assembly and printed part geometry",
    }) as pdf:
        sheet = 1
        for name, cfg in configs.items():
            installed = cq.Assembly.importStep(str(OUT / f"{name}_installed.step"))
            exploded = cq.Assembly.importStep(str(OUT / f"{name}_exploded.step"))
            assembly_sheet(pdf, name, cfg, installed, exploded, sheet)
            detail_sheet(pdf, name, cfg, installed, sheet + 1)
            sheet += 2
        part_sheets(pdf, PRINT, sheet)


if __name__ == "__main__":
    main()

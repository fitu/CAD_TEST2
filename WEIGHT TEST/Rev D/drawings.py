"""Generate Rev D engineering drawings from the fixture CAD."""
from pathlib import Path

import cadquery as cq
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import FancyBboxPatch, Rectangle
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
    fig.text(.052, .037, "WEIGHT TEST  /  REV D", color=INK, weight="bold", size=8)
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
    azimuth, elevation = np.deg2rad((-46, 28))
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
            depth = float(np.mean(tri @ toward))
            # At this elevation the underslung pads are always behind their
            # plate. Draw them first to avoid large-triangle sorting artifacts.
            if name.startswith("pad_"):
                depth -= 1e4
            triangles.append((depth, np.column_stack((tri @ right, tri @ up)),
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


def base_center(name, station):
    return station - 90 if name == "large" else station + 90


def bench_plan(ax, name, cfg):
    """Draw the two isolated base footprints and their mast-center datums."""
    station = cfg["station"]
    center = base_center(name, station)
    extent = center + 110
    for sign in (-1, 1):
        y = sign * center
        ax.add_patch(FancyBboxPatch((y - 110, -150), 220, 300,
                                    boxstyle="round,pad=0,rounding_size=8",
                                    ec=BLUE, fc="#e6eef4", lw=1.05))
        for dy in (-82.5, 82.5):
            for x in (-122.5, 122.5):
                ax.add_patch(Rectangle((y+dy-22.5, x-22.5), 45, 45, ec=MUTED, fc="none",
                                       linestyle=(0, (3, 2)), lw=.5))
        ax.plot(y, 0, marker="+", color=MUTED, ms=5)
    ax.add_patch(Rectangle((-167.5, -132.5), 335, 265, ec=MUTED, fc="#f3f5f7", lw=.85))
    ax.add_patch(plt.Circle((0, 0), 30.95, ec=MUTED, fc="white", lw=.75))
    for y in (-station, station):
        ax.add_patch(Rectangle((y - 20, -20), 40, 40, ec=INK, fc="#82aac2", lw=.75))
        ax.plot(y, 0, marker="+", color=INK, ms=6)
    ax.axhline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.axvline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.plot(0, 0, marker="+", color=INK, mew=1)
    dimension(ax, (0, 0), (station, 0), f"{station:g}", (0, 173))
    dimension(ax, (-station, 0), (0, 0), f"{station:g}", (0, 173))
    dimension(ax, (-extent, -140), (extent, -140), f"{2*extent:g}", (0, -53))
    dimension(ax, (extent-8, -150), (extent-8, 150), "300", (42, 0))
    ax.set_aspect("equal")
    ax.set_xlim(-extent - 22, extent + 53)
    ax.set_ylim(-206, 190)
    ax.set_axis_off()
    ax.set_title("STAND SET-OUT  •  PLAN VIEW", loc="left", color=MUTED, fontsize=9)


def assembly_sheet(pdf, name, cfg, installed, exploded, sheet):
    dia = cfg["radius"] * 2
    fig = page(f"{name.capitalize()} roller assembly", sheet,
               f"Ø{dia} × {cfg['body']} body  •  X transverse  •  Y along roller  •  Z up")
    for pos, label, assembly in (
        ([.048, .481, .44, .349], "INSTALLED", installed),
        ([.51, .481, .44, .349], "EXPLODED", exploded),
    ):
        ax = fig.add_axes(pos)
        iso(ax, assembly)
        ax.set_title(label, color=MUTED, fontsize=9, loc="left", pad=12)
    ax = fig.add_axes([.052, .115, .62, .31])
    bench_plan(ax, name, cfg)
    envelope = installed.toCompound().BoundingBox()
    center = base_center(name, cfg["station"])
    orientation = "toward machine" if name == "large" else "away from machine"
    text = (
        "X = Y = 0 at measuring face center\n\n"
        "Active surface  Z = 0   •   Bench  Z = −243.5\n\n"
        f"Guide centerlines  X = 0, Y = ±{cfg['station']}\n\n"
        f"Base centers  X = 0, Y = ±{center}\n\n"
        f"Base extends {orientation}\n\n"
        f"Base-to-housing plan gap  {center-110-167.5:.1f}\n\n"
        f"Assembly envelope  {envelope.xlen:.1f} × {envelope.ylen:.1f} × {envelope.zlen:.1f}"
    )
    fig.text(.706, .403, "INSTALLATION DATUMS", color=BLUE, fontsize=9, weight="bold")
    fig.text(.706, .374, text, color=INK, fontsize=9, va="top")
    pdf.savefig(fig)
    plt.close(fig)


def base_sheet(pdf, plate_path, pad_path, sheet):
    fig = page("Freestanding base fabrication", sheet,
               "Two identical steel plates  •  Four bonded pads per plate")
    plate = cq.importers.importStep(str(plate_path)).val()
    pad = cq.importers.importStep(str(pad_path)).val()
    ax = fig.add_axes([.064, .278, .50, .515])
    ax.add_collection(LineCollection(projected_edges(plate, *PLANE["top"]),
                                     colors=INK, linewidths=1.05))
    for x in (-122.5, 122.5):
        for y in (-82.5, 82.5):
            ax.add_patch(Rectangle((x-22.5, y-22.5), 45, 45, ec=MUTED, fc="#f5f8fb",
                                   lw=.55, linestyle=(0, (3, 2))))
            ax.plot(x, y, marker="+", color=MUTED, ms=5, mew=.6)
    ax.axhline(0, color=MUTED, lw=.55, linestyle=(0, (6, 3, 1, 3)))
    ax.axvline(0, color=MUTED, lw=.55, linestyle=(0, (6, 3, 1, 3)))
    for x in (-38, 38):
        ax.plot(x, 90, marker="+", color=BLUE, ms=8, mew=.65)
    dimension(ax, (-38, 90), (38, 90), "76", (0, 36))
    dimension(ax, (38, 0), (38, 90), "90", (36, 0))
    dimension(ax, (-150, -102), (150, -102), "300", (0, -32))
    dimension(ax, (142, -110), (142, 110), "220", (30, 0))
    ax.annotate("R8 × 4", xy=(-148, 106), xytext=(-171, 125), color=BLUE, fontsize=8,
                arrowprops={"arrowstyle": "->", "color": BLUE, "lw": .65})
    section_axes(ax, "STEEL BASE   •   TOP (PADS SHOWN DASHED)", (-177, 184), (-143, 143))

    fig.text(.614, .777, "PLATE  × 2", color=BLUE, weight="bold", fontsize=10)
    fig.text(.614, .738, "300 × 220 × 12 steel. Round four corners R8.\n"
             "Tap 2 × M6 × 1 through at X = ±38, Y = +90.\n"
             "Datum is the plate center. Deburr all edges.",
             color=INK, fontsize=10, va="top", linespacing=1.5)
    fig.text(.614, .572, "RUBBER PAD  × 8", color=BLUE, weight="bold", fontsize=10)
    pb = pad.BoundingBox()
    fig.text(.614, .533, f"{pb.xlen:g} × {pb.ylen:g} × {pb.zlen:g} non-marking NBR.\n"
             "Bond four beneath each plate at X = ±122.5,\n"
             "Y = ±82.5, centered at each corner.",
             color=INK, fontsize=10, va="top", linespacing=1.5)
    fig.text(.614, .373, "MAST  × 2", color=BLUE, weight="bold", fontsize=10)
    fig.text(.614, .334, "4040 extrusion, length 222. Tap bottom M8.\n"
             "Shoe seat Z = −218 and mast top Z = +4.",
             color=INK, fontsize=10, va="top", linespacing=1.5)
    fig.text(.068, .169, "Orient the plate’s mast offset toward the end of the roller for the large roller.",
             color=INK, fontsize=10)
    fig.text(.068, .126, "Turn the plate 180° for the small roller, so most of the base projects away from the machine.",
             color=INK, fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)


def section_geometry(assembly, origin, direction, prefixes):
    """Return actual section faces at the named assembly station."""
    plane = cq.Face.makePlane(basePnt=origin, dir=direction)
    for name, shape, color in assembly_solids(assembly):
        if not name.startswith(prefixes):
            continue
        for face in shape.intersect(plane).Faces():
            yield name, face, color


def fill_sections(ax, sections, transverse_axis):
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch

    for name, face, color in sections:
        loops = []
        for wire in face.Wires():
            points, _ = wire.sample(.04)
            outline = [(p.toTuple()[transverse_axis], p.z) for p in points]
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
        if name.startswith("axial_stop"):
            color = (.95, .80, .42)
        ax.add_patch(PathPatch(MplPath(vertices, codes), fc=color, ec=INK, lw=.60))
    ax.autoscale_view()


def section_axes(ax, title, xlim, ylim):
    ax.set_title(title, loc="left", color=MUTED, fontsize=9, pad=13)
    ax.set_aspect("equal")
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_axis_off()


def detail_sheet(pdf, name, cfg, installed, sheet):
    fig = page(f"{name.capitalize()} journal interface", sheet,
               "CAD sections at nominal settled position  •  Guide gaps measured before use")
    axis = cfg["radius"]
    diameter = cfg["outer_d"]
    width = diameter + .6
    station = cfg["station"]
    tip = cfg["body"] / 2 + cfg["inner_l"] + cfg["outer_l"]
    bottom = axis - diameter/2
    top = axis + diameter/2
    floor = bottom - 2.5
    ceiling = top + 6
    geometry = ("roller", "guide_", "bridge_", "axial_stop_", "journal_mast_")

    cross = fig.add_axes([.060, .237, .402, .561])
    fill_sections(cross, section_geometry(installed, (0, station, 0), (0, -1, 0), geometry), 0)
    cross.axvline(0, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    dimension(cross, (-width/2, ceiling - 1.7), (width/2, ceiling - 1.7), f"{width:.2f}")
    dimension(cross, (0, floor), (0, bottom), "2.50", (27, 0))
    dimension(cross, (0, top), (0, ceiling), "6.00", (27, 0))
    section_axes(cross, "A–A   TRANSVERSE THROUGH GUIDE CENTER", (-31, 37), (floor-13, ceiling+12))

    axial = fig.add_axes([.510, .237, .432, .561])
    fill_sections(axial, section_geometry(installed, (0, 0, 0), (1, 0, 0), geometry), 1)
    axial.axhline(axis, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    axial.axvline(station, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    axial.annotate("0.80 nominal end gap", xy=(tip + .4, axis), xytext=(tip - 17, ceiling + 10),
                   ha="left", fontsize=8.5, color=BLUE,
                   arrowprops={"arrowstyle": "->", "lw": .65, "color": BLUE})
    section_axes(axial, "B–B   ALONG ROLLER AND STOP AXIS", (station-29, tip+29), (floor-13, ceiling+15))

    fig.text(.060, .154, "A–A   Leave 0.30 side clearance on each side of the centered journal.",
             color=INK, fontsize=10)
    fig.text(.060, .114, "B–B   Back the end stop away after centering. Confirm both ends are clear.",
             color=INK, fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)


PART_NOTES = {
    "large_journal_guide": [
        "15.60 slot width, 10 axial guide thickness",
        "40.6 square mast pocket, 6 deep",
        "Two opposed Ø5.5 skirt bores along X",
        "Skirt-bore center Z = −10 when installed",
        "Ø6.4 × 6 insert pocket for M5 end stop",
    ],
    "small_journal_guide": [
        "8.60 slot width, 10 axial guide thickness",
        "40.6 square mast pocket, 6 deep",
        "Two opposed Ø5.5 skirt bores along X",
        "Skirt-bore center Z = −10 when installed",
        "Ø6.4 × 6 insert pocket for M5 end stop",
    ],
    "journal_bridge": [
        "Common removable anti-lift bridge",
        "Two Ø4.5 through-holes on 35 X pitch",
    ],
    "mast_shoe": [
        "40.6 square mast seat, 2.5 deep",
        "Ø8.5 through, Ø15 × 5 underside recess",
        "Two Ø6.6 through-holes on 76 X pitch",
    ],
}


def stand_sheet(pdf, folder, sheet):
    fig = page("Common stand and orientation", sheet,
               "Positive-Y stand shown for each roller  •  Machined base and mast are common")
    for left, name, caption in ((.052, "large", "LARGE ROLLER  •  BASE INBOARD"),
                                (.348, "small", "SMALL ROLLER  •  BASE OUTBOARD")):
        ax = fig.add_axes([left, .244, .272, .554])
        stand = cq.Assembly.importStep(str(folder / f"{name}_stand.step"))
        iso(ax, stand)
        ax.set_title(caption, loc="left", color=MUTED, fontsize=9, pad=12)
    fig.text(.652, .772, "STAND INTERFACES", color=BLUE, weight="bold", fontsize=10)
    details = (
        "Base to bench\nFour 4 mm NBR pads. All four support the stand.\n\n"
        "Mast shoe to plate\nTwo M6 × 25 screws and 3 mm washers.\n\n"
        "Mast to shoe\nOne recessed M8 screw from underneath.\n\n"
        "Guide head to mast\nTwo opposed M5 screws and T-nuts.\n\n"
        "Bridge to guide head\nTwo M4 screws. Remove before lifting the roller."
    )
    fig.text(.652, .730, details, color=INK, fontsize=9, va="top", linespacing=1.45)
    fig.text(.057, .178, "Rotate the bare base 180° in plan to change the orientation. Keep each axial stop outside its roller tip.",
             color=INK, fontsize=10)
    fig.text(.057, .131, "The two stands sit independently beside the machine. Set the journal clearances after positioning.",
             color=INK, fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)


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
    from build import OUT, PLATE, PRINT, configs

    with PdfPages(ROOT / "Manufacturing drawings.pdf", metadata={
        "Title": "Weight test fixture Rev D engineering drawings",
        "Subject": "Machine interface, assembly and printed part geometry",
    }) as pdf:
        sheet = 1
        for name, cfg in configs.items():
            installed = cq.Assembly.importStep(str(OUT / f"{name}_installed.step"))
            exploded = cq.Assembly.importStep(str(OUT / f"{name}_exploded.step"))
            assembly_sheet(pdf, name, cfg, installed, exploded, sheet)
            detail_sheet(pdf, name, cfg, installed, sheet + 1)
            sheet += 2
        base_sheet(pdf, PLATE / "steel_base.step", PLATE / "rubber_pad.step", sheet)
        stand_sheet(pdf, OUT, sheet + 1)
        part_sheets(pdf, PRINT, sheet + 2)


if __name__ == "__main__":
    main()

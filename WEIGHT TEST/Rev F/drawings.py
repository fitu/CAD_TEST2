"""Generate Rev F engineering drawings from the fixture CAD."""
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

from vacuum import (
    BENCH_Z, CUP_DIAMETER, CUP_HEIGHT_REFERENCE, CUP_Y, MOUNT_HEIGHT, MOUNT_PITCH,
    PAD_X, PAD_Y,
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
    fig.text(.052, .037, "WEIGHT TEST  /  REV F", color=INK, weight="bold", size=8)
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


def bench_plan(ax, cfg):
    """Plot the actual guide, stand-base and cup setup datums in plan."""
    station, datum, adapted = cfg["station"], cfg["stand_y"], cfg["adapted"]
    orientation = -1 if adapted else 1
    extent = datum + (209 if adapted else 29)
    for sign in (-1, 1):
        extents = sorted(sign * (datum + orientation * y) for y in (-209, 29))
        for x in (-98, 68):
            ax.add_patch(Rectangle((extents[0], x), 238, 30,
                                   ec=BLUE, fc="#e6eef4", lw=.8))
        for limits in ((-209, -200), (-108, -88), (5, 29)):
            ends = sorted(sign * (datum + orientation * y) for y in limits)
            ax.add_patch(Rectangle((ends[0], -68), ends[1] - ends[0], 136,
                                   ec=BLUE, fc="#e6eef4", lw=.8))
        for anchor in CUP_Y:
            y = sign * (datum + orientation * anchor)
            ax.add_patch(Circle((y, 0), CUP_DIAMETER/2, ec="#657882",
                                fc="#cdd8df", lw=.85))
            ax.plot(y, 0, "+", color=MUTED, ms=4)
        if adapted:
            ax.plot((sign * station, sign * datum), (0, 0), color="#b15e35", linewidth=3)
        ax.plot(sign * station, 0, marker="+", color=INK, ms=6)
    ax.add_patch(Rectangle((-167.5, -132.5), 335, 265, ec=MUTED, fc="#f3f5f7", lw=.85))
    ax.add_patch(Circle((0, 0), 30.95, ec=MUTED, fc="white", lw=.75))
    ax.axhline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.axvline(0, color=BLUE, linewidth=.65, linestyle=(0, (6, 3, 1, 3)))
    ax.plot(0, 0, marker="+", color=INK, mew=1)
    dimension(ax, (0, 0), (station, 0), f"{station:g}", (0, 153))
    dimension(ax, (-station, 0), (0, 0), f"{station:g}", (0, 153))
    dimension(ax, (-extent, -98), (extent, -98), f"{2*extent:g}", (0, -66))
    dimension(ax, (extent-8, -98), (extent-8, 98), "196", (42, 0))
    ax.set_aspect("equal")
    ax.set_xlim(-extent - 24, extent + 54)
    ax.set_ylim(-182, 175)
    ax.set_axis_off()
    ax.set_title("STAND SET-OUT  •  PLAN VIEW", loc="left", color=MUTED, fontsize=9)


def assembly_sheet(pdf, name, cfg, installed, exploded, sheet):
    dia = cfg["radius"] * 2
    station, datum = cfg["station"], cfg["stand_y"]
    orientation = -1 if cfg["adapted"] else 1
    cup_centers = [datum + orientation * y for y in CUP_Y]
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
    bench_plan(ax, cfg)
    envelope = installed.toCompound().BoundingBox()
    text = (
        "X = Y = 0 at measuring face center\n\n"
        "Active surface  Z = 0   •   Bench  Z = −243.5\n\n"
        f"Journal pocket centers  Y = ±{station}\n\n"
        f"Stand guide-block datums  Y = ±{datum}\n\n"
        f"Cup centers  Y = ±{cup_centers[0]:g} and ±{cup_centers[1]:g}\n\n"
        f"Roller axis  Z = {cfg['radius']}\n\n"
        f"Assembly envelope  {envelope.xlen:.1f} × {envelope.ylen:.1f} × {envelope.zlen:.1f}"
    )
    fig.text(.706, .403, "INSTALLATION DATUMS", color=BLUE, fontsize=9, weight="bold")
    fig.text(.706, .374, text, color=INK, fontsize=9, va="top")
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


def detail_sheet(pdf, name, cfg, installed, sheet):
    fig = page(f"{name.capitalize()} journal interface", sheet,
               "CAD sections at nominal settled position  •  Closed guide pocket with axial entry")
    axis = cfg["radius"]
    diameter = cfg["outer_d"]
    width = diameter + .6
    station = cfg["station"]
    tip = cfg["body"] / 2 + cfg["inner_l"] + cfg["outer_l"]
    bottom = axis - diameter/2
    top = axis + diameter/2
    floor = bottom - 2.5
    ceiling = top + 6
    geometry = ("roller", "support_", "adapter_")

    cross = fig.add_axes([.060, .237, .402, .561])
    fill_sections(cross, section_geometry(installed, (0, station, 0), (0, -1, 0), geometry), 0)
    cross.axvline(0, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    dim_level = ceiling - 1.75
    dimension(cross, (-width/2, dim_level), (width/2, dim_level), f"{width:.2f}")
    dimension(cross, (0, floor), (0, bottom), "2.50", (30, 0))
    dimension(cross, (0, top), (0, ceiling), "6.00", (30, 0))
    section_axes(cross, "A–A   TRANSVERSE THROUGH POCKET CENTER", (-33, 40), (floor-13, ceiling+12))

    axial = fig.add_axes([.510, .237, .432, .561])
    fill_sections(axial, section_geometry(installed, (0, 0, 0), (1, 0, 0), geometry), 1)
    axial.axhline(axis, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    axial.axvline(station, color=MUTED, lw=.55, linestyle=(0, (5, 3)))
    axial.annotate("0.80 nominal tip gap", xy=(tip + .4, axis), xytext=(tip - 30, ceiling + 10),
                   ha="left", fontsize=8.5, color=BLUE,
                   arrowprops={"arrowstyle": "->", "lw": .65, "color": BLUE})
    section_axes(axial, "B–B   ALONG ROLLER AXIS", (station-33, tip+30), (floor-13, ceiling+16))

    fig.text(.060, .154, "A–A   The nominal side gap is 0.30 on each side of the centered journal.",
             color=INK, fontsize=10)
    fig.text(.060, .114, "B–B   Use the roof witness opening to check the tip gap. The roller rests on the measuring face.",
             color=INK, fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)


def vacuum_sheet(pdf, part_path, stand, sheet):
    fig = page("Vacuum-foot mounting interface", sheet,
               "One printed body per stand  •  Two off-the-shelf twist-lock cups")
    shape = cq.importers.importStep(str(part_path)).val()
    plan = fig.add_axes([.045, .406, .52, .411])
    plan.add_collection(LineCollection(projected_edges(shape, *PLANE["top"]),
                                       colors=INK, linewidths=.8))
    for center in CUP_Y:
        plan.add_patch(Circle((0, center), CUP_DIAMETER / 2, ec=BLUE, fill=False,
                              linestyle="--", lw=.65))
        plan.axhline(center, color=MUTED, lw=.5, linestyle=(0, (4, 3)))
    for x in (-PAD_X, PAD_X):
        for y in PAD_Y:
            plan.add_patch(Rectangle((x - 12, y - 12), 24, 24, ec=MUTED, fill=False,
                                     linestyle=":", lw=.7))
    dimension(plan, (-MOUNT_PITCH/2, CUP_Y[1]), (MOUNT_PITCH/2, CUP_Y[1]), "48.56", (0, 29))
    dimension(plan, (98, CUP_Y[0]), (98, CUP_Y[1]), "112", (26, 0))
    section_axes(plan, "TOP   •   CUP AND MOUNTING-HOLE SET-OUT", (-130, 143), (-219, 35))

    cut = fig.add_axes([.051, .135, .51, .241])
    fill_sections(cut, section_geometry(stand, (0, CUP_Y[1], 0), (0, -1, 0),
                                        ("support", "vacuum_front", "spacer_front_")), 0)
    cut.axhline(0, lw=.7, color=MUTED)
    dimension(cut, (0, 0), (0, MOUNT_HEIGHT), f"{MOUNT_HEIGHT:.2f}", (110, 0))
    section_axes(cut, "C–C   THROUGH FRONT CUP AT LOCAL Y = −42", (-108, 123), (-4, 75))

    fig.text(.592, .786, "BENCH CONTACT", color=BLUE, size=10, weight="bold")
    fig.text(.592, .747, "Smooth sealed surface. Four 24 × 24 × 4 pads\n"
             "at X = ±83 and Y = −195, +15. Seat all pads.",
             color=INK, size=10, va="top", linespacing=1.45)
    fig.text(.592, .624, "CUP SET-OUT", color=BLUE, size=10, weight="bold")
    fig.text(.592, .585, "RAM RAP-224-1U, Ø83.8, two per stand.\n"
             "Cup centers X = 0, Y = −154 and −42.\n"
             "Two Ø5.5 holes per cup, Ø11 × 6 head recess.\n"
             "Leave the twist grips and seal tabs accessible.",
             color=INK, size=10, va="top", linespacing=1.45)
    fig.text(.592, .393, "SET THE SPACER HEIGHT", color=BLUE, size=10, weight="bold")
    fig.text(.592, .354, "Measure the locked cup height H on your bench.\n"
             "Set starting spacer length to 55 − H.\n"
             "The 38 mm cup in C–C is a layout envelope.\n"
             "Match screw engagement to the supplied hardware.\n"
             "Verify pad seating and the 15 N pull after locking.",
             color=INK, size=10, va="top", linespacing=1.45)
    pdf.savefig(fig)
    plt.close(fig)


def sleeve_diagram(ax):
    ax.set_title("AXIAL SLEEVING   •   PLAN SEQUENCE", loc="left", color=MUTED, fontsize=9)
    ax.add_patch(Rectangle((-1.37, -.23), 2.74, .46, ec=MUTED, fc="#dfe6eb", lw=.95))
    for sign in (-1, 1):
        x = 1.37 * sign
        ax.add_patch(Rectangle((min(x, x+.35*sign), -.10), .35, .20,
                               ec=MUTED, fc="#dfe6eb", lw=.95))
        x = 1.99 * sign
        ax.add_patch(Rectangle((x-.19, -.29), .38, .58, ec=BLUE, fc="#e4f0f5", lw=.9))
        ax.annotate("", xy=(x-.32*sign, 0), xytext=(x+.47*sign, 0),
                    arrowprops={"arrowstyle": "->", "lw": 1.25, "color": BLUE})
    ax.axvline(0, color=MUTED, linestyle="--", linewidth=.7)
    ax.text(0, .38, "MEASURING FACE CENTER", color=MUTED, fontsize=7.2, ha="center")
    ax.text(0, -.35, "ROLLER SETTLED ON THE ACTIVE FACE", color=MUTED, fontsize=7.2,
            ha="center", va="top")
    ax.set_xlim(-2.57, 2.57)
    ax.set_ylim(-.57, .55)
    ax.set_axis_off()


def installation_sheet(pdf, folder, small, sheet):
    fig = page("Stand installation and small adapter", sheet,
               "Release the vacuum feet before moving either stand")
    for left, name, caption in ((.052, "large", "LARGE ROLLER  •  DIRECT POCKET"),
                                (.352, "small", "SMALL ROLLER  •  ADAPTER FITTED")):
        ax = fig.add_axes([left, .453, .269, .350])
        stand = cq.Assembly.importStep(str(folder / f"{name}_stand.step"))
        iso(ax, stand)
        ax.set_title(caption, loc="left", color=MUTED, fontsize=8.5, pad=12)
    ax = fig.add_axes([.056, .185, .55, .211])
    sleeve_diagram(ax)
    section = fig.add_axes([.667, .525, .268, .253])
    fill_sections(section, section_geometry(small, (0, 0, 18), (0, 0, 1),
                                             ("support_pos", "adapter_pos")), 0, 1)
    section.axvline(0, color=MUTED, lw=.55, linestyle=(0, (4, 3)))
    dimension(section, (-13, 218), (13, 218), "26", (0, 8))
    dimension(section, (-15.5, 213), (15.5, 213), "31", (0, -8))
    section_axes(section, "D–D   POSITIVE STAND, DOVETAIL PLAN", (-35, 35), (197, 240))
    fig.text(.660, .454, "CHANGE TO SMALL ROLLER", color=BLUE, size=9, weight="bold")
    fig.text(.660, .417, "Turn each stand 180° in plan. Slide the adapter\n"
             "down over the support key until it seats.\n"
             "The small pocket is 42 inboard of the stand datum.\n"
             "Clearance 0.34 per flank along X, 0.40 at depth.",
             color=INK, size=9, va="top", linespacing=1.42)
    fig.text(.057, .129, "Set the roller on the active face first. Move each unlocked stand inward along Y.", color=INK, size=10)
    fig.text(.057, .099, "Lock both cups on each stand, then verify all journal gaps.", color=INK, size=10)
    pdf.savefig(fig)
    plt.close(fig)


PART_NOTES = {
    "support_body": [
        "Integral large pocket, 15.60 wide",
        "Floor Z = 26, ceiling Z = 49.5 installed",
        "Pocket depth 17.80, entry Y = −5",
        "6 × 2.8 roof witness opening",
        "Open base with 2 cup stations on sheet 5",
    ],
    "small_adapter": [
        "Small pocket width 8.60, depth 20.80",
        "Floor Z = 13.5, ceiling Z = 30 installed",
        "Dovetail 26 to 31 wide over 5 depth",
        "4.6 × 2.8 roof witness opening",
        "Lower to seated position from above",
    ],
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
        "Title": "Weight test fixture Rev F engineering drawings",
        "Subject": "Machine interface, assembly and printed part geometry",
    }) as pdf:
        sheet = 1
        for name, cfg in configs.items():
            installed = cq.Assembly.importStep(str(OUT / f"{name}_installed.step"))
            exploded = cq.Assembly.importStep(str(OUT / f"{name}_exploded.step"))
            assembly_sheet(pdf, name, cfg, installed, exploded, sheet)
            detail_sheet(pdf, name, cfg, installed, sheet + 1)
            sheet += 2
        small = cq.Assembly.importStep(str(OUT / "small_installed.step"))
        large_stand = cq.Assembly.importStep(str(OUT / "large_stand.step"))
        vacuum_sheet(pdf, PRINT / "support_body.step", large_stand, sheet)
        installation_sheet(pdf, OUT, small, sheet + 1)
        part_sheets(pdf, PRINT, sheet + 2)


if __name__ == "__main__":
    main()

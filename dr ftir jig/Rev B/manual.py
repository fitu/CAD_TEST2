"""Create the setup drawings and the three-picture operator card."""

from pathlib import Path

import cadquery as cq
from matplotlib import image as mpimg
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle

from build import assembly
from fixture import (
    BENCH_Z, INDEX_GAP, INDEX_POINTS, LIMIT_N, RAIL_X,
    SHOE_LIFT, SIZES, STRIP_Z, SWING_X, head_parts, station_parts,
)
from drawings import (
    BLUE, INK, MUTED, PALE, dimension, fill_sections, iso, page as base_page,
    part_view, section_axes, section_geometry,
)

ROOT = Path(__file__).resolve().parent
CAD = ROOT / 'CAD'


def page(title, sheet, subtitle):
    fig = base_page(title, sheet, subtitle)
    for text in fig.texts:
        if text.get_text().startswith('DR FTIR JIG'):
            text.set_text('DR FTIR JIG  /  REV B')
    return fig


def plan(ax):
    for x in (-RAIL_X, RAIL_X):
        ax.add_patch(Rectangle((-860, x - 20), 1720, 40, facecolor='#dbe6ee',
                               edgecolor=BLUE, lw=.8))
    ax.add_patch(Rectangle((-167.5, -132.5), 335, 265, facecolor='#eef2f5',
                           edgecolor=MUTED, lw=.8))
    ax.add_patch(Circle((0, 0), 30.95, facecolor='white', edgecolor=MUTED, lw=.8))
    ax.add_patch(Rectangle((-375, -270), 750, 8, facecolor='#e9b286', edgecolor=INK, lw=.6))
    ax.add_patch(Circle((0, SWING_X), 33, facecolor='#5b898e', edgecolor=INK, lw=.7))
    ax.plot((0, 0), (0, SWING_X), color='#5b898e', linewidth=4)
    ax.plot((0, 285), (SWING_X, SWING_X), color='#5b898e', linewidth=1.6, linestyle='--')
    for sign in (-1, 1):
        for position, color in ((419, BLUE), (194, '#577d68')):
            ax.plot(sign*position, 0, marker='o', markersize=4.5, color=color)
        ax.axvline(sign*419, ymin=.20, ymax=.75, ls=(0, (3, 4)), color=BLUE, lw=.6)
    ax.axhline(0, color=MUTED, lw=.55, linestyle='--')
    ax.axvline(0, color=MUTED, lw=.55, linestyle='--')
    dimension(ax, (-860, -210), (860, -210), '1720', (0, -105))
    dimension(ax, (-862, -RAIL_X), (-862, RAIL_X), '380 rail pitch', (-55, 0))
    ax.annotate('Arm parked', xy=(250, SWING_X), xytext=(316, 327), color=INK, fontsize=8,
                arrowprops={'arrowstyle': '->', 'linewidth': .65, 'color': MUTED})
    ax.set_aspect('equal')
    ax.set_xlim(-955, 965)
    ax.set_ylim(-341, 360)
    ax.set_axis_off()
    ax.set_title('BENCH PLAN   •   SOLID ARM AT TEST   •   DASHED ARM PARKED',
                 fontsize=8.6, loc='left', color=MUTED)


def overview(pdf):
    fig = page('Drop-in axial roller jig', 1, 'Bench frame and test set-out   •   Spring-supported roller')
    ax = fig.add_axes([.049, .360, .89, .467])
    plan(ax)
    headings = ['Setup', 'Cradles from center', 'Carriage travel', 'Stop faces', 'Preset scan holes']
    rows = [
        ['Ø72 roller', '±419', '±345', '±803', '25 pitch + endpoints'],
        ['Ø40 roller', '±194', '±125', '±358', '25 pitch'],
    ]
    tab = fig.add_axes([.055, .160, .886, .155])
    tab.axis('off')
    t = tab.table(cellText=rows, colLabels=headings, cellLoc='left', colLoc='left',
                  colWidths=[.19, .22, .19, .16, .24], bbox=(0, 0, 1, 1))
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    for (row, _), cell in t.get_celld().items():
        cell.set_edgecolor(PALE)
        cell.set_linewidth(.55)
        cell.set_facecolor('#e9f0f4' if row == 0 else 'white')
        if row == 0:
            cell.set_text_props(color=BLUE, weight='bold')
    fig.text(.055, .105, f'Face center X = Y = Z = 0. Bench Z = {BENCH_Z:g}. Rollers index with a nominal {INDEX_GAP:g} mm face gap.',
             color=INK, fontsize=9.2)
    pdf.savefig(fig)
    plt.close(fig)


def cradle(pdf):
    fig = page('Open journal cradle', 2,
               'Twin spring support in the journal plane   •   Two compression gauges per end')
    for column, size in enumerate(('large', 'small')):
        station = SIZES[size]
        model = assembly(station_parts(station, INDEX_GAP), 'cradle')
        ax = fig.add_axes([.053 + .453*column, .228, .420, .581])
        prefixes = ('transfer_bridge', 'open_cradle', 'open_journal', 'end_load_cell',
                    'adjustable_spring', 'spring_', 'vertical_guide', 'guide_retainer')
        section = section_geometry(model, (0, 0, 0), (0, -1, 0), prefixes)
        fill_sections(ax, section, 0)
        radius = station.spec.journal_d / 2
        center = station.spec.radius + INDEX_GAP
        ax.add_patch(Circle((0, center), radius, facecolor='#c4d0d9', edgecolor=INK, lw=.8))
        ax.axvline(0, lw=.55, color=MUTED, linestyle='--')
        ax.annotate('Drop in', xy=(0, center + radius + 1), xytext=(0, center + 24),
                    fontsize=8.3, ha='center', color=BLUE,
                    arrowprops={'arrowstyle': '->', 'color': BLUE, 'linewidth': .75})
        dimension(ax, (-47, 28), (47, 28), '94 spring pitch', (0, -32))
        section_axes(ax, f'{size.upper()}   /   Ø{2*radius:g} JOURNAL', (-89, 89), (-10, 166))
    fig.text(.053, .162, 'Ø12 guide rods at X = ±72. The central bridge relief gives the saddle vertical travel.',
             color=INK, size=9.4)
    fig.text(.053, .116, 'On size change, set the spring perches for the actual roller weight and verify a positive indexing gap.',
             color=INK, size=9.4)
    pdf.savefig(fig)
    plt.close(fig)


def head(pdf):
    fig = page('Swing arm and lift lever', 3,
               'Swing aside for loading   •   Run with the arm positively pinned over the face')
    station = SIZES['large']
    for j, (test, text) in enumerate(((False, 'INDEX   /   FORK SUPPORTS COLLAR'),
                                      (True, 'TEST   /   FORK CLEARS COLLAR'))):
        ax = fig.add_axes([.046 + .456*j, .236, .426, .580])
        head_model = assembly(head_parts(station, test=test), 'head')
        fill_sections(ax, section_geometry(head_model, (0, 12.5, 0), (0, -1, 0),
                                          ('v_contact', 'gravity', 'floating', 'lift_', 'test_index',
                                           'swing_arm', 'lever_', 'upper_shaft', 'lower_shaft')), 0)
        ax.axvline(0, color=MUTED, lw=.5, linestyle='--')
        section_axes(ax, text, (-50, 210), (40, 361))
    fig.text(.053, .164, 'Lever down raises the shoe 28 mm. Lift the arm pin and park the arm 90° to open the loading path.',
             color=INK, size=9.4)
    fig.text(.053, .118, 'Lever up lowers the shoe through a one-way oil dashpot. The fork clears the collar at the TEST latch.',
             color=INK, size=9.4)
    pdf.savefig(fig)
    plt.close(fig)


def index_sheet(pdf):
    fig = page('Index strip and carriage lock', 4,
               'Replaceable station pattern   •   Pull the pin, slide and release into a hole')
    plan_ax = fig.add_axes([.059, .503, .877, .291])
    plan_ax.add_patch(Rectangle((-375, -14), 750, 28, ec=INK, fc='#edf2f6', lw=.85))
    for y in INDEX_POINTS:
        plan_ax.add_patch(Circle((y, 0), 4.25, ec=BLUE, fc='white', lw=.8))
    plan_ax.axvline(0, color=MUTED, lw=.55, linestyle='--')
    dimension(plan_ax, (-375, -14), (375, -14), '750', (0, -38))
    dimension(plan_ax, (-75, 0), (-50, 0), '25', (0, 38))
    plan_ax.annotate('+345 end hole', xy=(345, 0), xytext=(230, 42),
                     arrowprops={'arrowstyle': '->', 'color': MUTED, 'linewidth': .6},
                     color=MUTED, fontsize=8.4)
    section_axes(plan_ax, 'OUTER FACE   /   6 mm THICK   /   Ø8.5 THROUGH',
                 (-395, 395), (-60, 61))

    fig.text(.055, .410, 'STATION PATTERN', color=BLUE, size=9, weight='bold')
    fig.text(.055, .371, 'Centered hole at roller midpoint. Holes every 25 from −325 to +325.\n'
             'Two large-roller limit holes at ±345. Small roller uses the ±125 range.\n'
             'Set hard rail stops for the installed roller before positioning it.',
             color=INK, size=9.3, va='top', linespacing=1.55)
    fig.text(.540, .410, 'SET THE PLUNGER', color=BLUE, size=9, weight='bold')
    fig.text(.540, .371, f'Ø8 spring pin. Strip center Z = {STRIP_Z:g}.\n'
             'Use the knurled pull knob to unlock and move the carriage.\n'
             'Release the knob at the index hole and check full engagement.',
             color=INK, size=9.3, va='top', linespacing=1.55)
    fig.text(.055, .127, 'The scan coordinate changes sign relative to carriage displacement. Put the point list beside the strip.',
             color=INK, size=9.3)
    pdf.savefig(fig)
    plt.close(fig)


NOTES = (
    ('transfer_bridge', '420 × 72 × 10 steel. Relief 56 × 27.\nFasten to both upright tops. Verify underside clears the machine.'),
    ('large_cradle_weldment', 'Large-size drop height set by its CAD weldment.\nBolt the matching liner to the saddle. Guides Ø12.7 at X = ±72.'),
    ('small_cradle_weldment', 'Small-size drop height set by its CAD weldment.\nBolt the matching liner to the saddle. Guides Ø12.7 at X = ±72.'),
    ('lever_fork', 'Pivot Ø10.4. Fit the two Ø8 lift noses.\nAdjust the INDEX collar so both noses lift it evenly.'),
    ('lever_latch_sector', 'Ø6.5 holes register the two lever attitudes.\nUse a spring-return positive latch pin.'),
    ('gravity_core', 'Ø80 × 38 steel core, Ø12.5 bore.\nWeigh the complete free head. Limit its mass to 2.5 kg.'),
)


def details(pdf):
    for first in range(0, len(NOTES), 2):
        fig = page('Fabricated parts', 5 + first // 2,
                   'Visible-line CAD views   •   Cut and bore from the matching STEP')
        for i, (part, note) in enumerate(NOTES[first:first+2]):
            shape = cq.importers.importStep(str(CAD / 'machined' / f'{part}.step')).val()
            bottom = .505 - .387*i
            for j, view in enumerate(('top', 'front', 'side')):
                axis = fig.add_axes([.052+.195*j, bottom+.013, .178, .270])
                part_view(axis, shape, view)
            bbox = shape.BoundingBox()
            fig.text(.054, bottom+.316, part.replace('_', ' ').capitalize(),
                     color=BLUE, fontsize=11, weight='bold')
            fig.text(.651, bottom+.252, f'{bbox.xlen:.1f} × {bbox.ylen:.1f} × {bbox.zlen:.1f}\n\n' + note,
                     va='top', color=INK, fontsize=8.5, linespacing=1.43)
        pdf.savefig(fig)
        plt.close(fig)


def operator_card():
    fig = page('DR FTIR operator guide', 1,
               'Load once, then index and test   •   Illustrated with CAD-based renders')
    steps = [
        ('01-load', 'LOAD THE ROLLER',
         'Latch the lever in INDEX.\nPark and pin the swing arm.\nUse a lifting aid to lower both journals into\nthe open cradles. Swing back and pin the arm.'),
        ('02-index', 'SLIDE TO THE NEXT POINT',
         'With the lever in INDEX, pull the index knob.\nSlide to the required hole.\nRelease the knob and check it has clicked in.'),
        ('03-test', 'LOWER AND READ',
         'Latch the lever in TEST.\nWait for the shoe to settle and take the reading.\nReturn to INDEX before moving the roller.'),
    ]
    pointers = [
        ('OPEN CRADLE', (.686, .367), (.78, .27)),
        ('INDEX KNOB', (.398, .452), (.26, .31)),
        ('TEST SHOE', (.522, .490), (.67, .52)),
    ]
    for i, (image, title, instructions) in enumerate(steps):
        left = .052 + .304*i
        axis = fig.add_axes([left, .365, .287, .422])
        axis.imshow(mpimg.imread(ROOT / 'views' / f'{image}.jpg'))
        axis.axis('off')
        label, point, caption = pointers[i]
        axis.annotate(label, xy=point, xytext=caption, xycoords='axes fraction',
                      textcoords='axes fraction', color='white', fontsize=6.3,
                      weight='bold', ha='center',
                      bbox={'boxstyle': 'round,pad=.3', 'facecolor': INK, 'edgecolor': 'none'},
                      arrowprops={'arrowstyle': '->', 'color': INK, 'linewidth': .9})
        fig.text(left, .335, f'{i+1:02d}   {title}', color=BLUE, fontsize=9.5, weight='bold')
        fig.text(left, .291, instructions, color=INK, fontsize=8.8, va='top', linespacing=1.48)
    fig.text(.052, .129, f'FACE LIMIT  {LIMIT_N:.1f} N TOTAL   •   Check the approved preset and the indexing gap at setup.',
             color=INK, size=9.6, weight='bold')
    fig.savefig(ROOT / 'Operator guide.pdf')
    plt.close(fig)


if __name__ == '__main__':
    with PdfPages(ROOT / 'Manufacturing drawings.pdf', metadata={
        'Title': 'DR FTIR jig Rev B mechanical drawings',
    }) as pdf:
        overview(pdf)
        cradle(pdf)
        head(pdf)
        index_sheet(pdf)
        details(pdf)
    operator_card()

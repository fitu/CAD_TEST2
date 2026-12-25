"""Create the rotary shop sheets and the bench-side operator guide."""

from math import cos, radians, sin
import sys

from matplotlib import image as mpimg
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
from matplotlib.transforms import Affine2D

from indexing import (
    ANGLES, BEARING_RADIUS, DIAL_RADIUS, DIAL_STANDOFF, DIAL_THICKNESS, MARK_RADIUS,
    PITCH_RADIUS, ROOT, SLOT_LENGTH, SLOT_WIDTH, TRACK_END, TRACK_RADIUS, TRACK_START,
    bearing_offset, dial_face, index_hub, keyed_transfer_bridge,
)
from fixture import INDEX_GAP, LIMIT_N, SIZES  # noqa: E402
from drawings import BLUE, INK, MUTED, PALE, dimension, page as base_page, part_view  # noqa: E402


def page(title, number, subtitle):
    fig = base_page(title, number, subtitle)
    for text in fig.texts:
        if text.get_text().startswith('DR FTIR JIG'):
            text.set_text('DR FTIR JIG  /  REV C')
    return fig


def panel(ax, title, xlim, ylim):
    ax.set_title(title, color=MUTED, fontsize=9, loc='left')
    ax.set(xlim=xlim, ylim=ylim, aspect='equal')
    ax.set_axis_off()


def leader(ax, label, start, end, size=9):
    ax.annotate(label, xy=start, xytext=end, va='center', fontsize=size, color=INK,
                arrowprops={'arrowstyle': '->', 'color': MUTED, 'linewidth': .8})


def dial_sheet(pdf):
    fig = page('Eight-position rotary index', 1,
               'Keyed-end view at 0°   •   Positive rotation is clockwise')
    ax = fig.add_axes([.064, .175, .54, .671])
    ax.add_patch(Circle((0, 0), DIAL_RADIUS, ec=INK, fc='#eef4f7', lw=1))
    ax.add_patch(Circle((0, 0), PITCH_RADIUS, ec=MUTED, fill=False, ls='--', lw=.7))
    for angle in ANGLES:
        slot_box = FancyBboxPatch((-SLOT_WIDTH/2, PITCH_RADIUS-SLOT_LENGTH/2), SLOT_WIDTH,
                                  SLOT_LENGTH, boxstyle=f'round,pad=0,rounding_size={SLOT_WIDTH/2}',
                                  ec=BLUE, fc='white', lw=.9)
        slot_box.set_transform(Affine2D().rotate_deg(angle) + ax.transData)
        ax.add_patch(slot_box)
        a = radians(angle)
        ax.text(MARK_RADIUS*cos(a), MARK_RADIUS*sin(a), str(angle), color=INK, fontsize=8,
                weight='bold', ha='center', va='center', rotation=angle)
    ax.axhline(0, xmin=.16, xmax=.77, color=MUTED, lw=.5, ls=':')
    ax.plot((0, 0), (-20, 21), color=MUTED, lw=.5, ls=':')
    ax.plot(17, 0, marker='<', ms=8, color='#d77630')
    leader(ax, 'KEYWAY UP AT 0°', (0, 20), (-30, 25), 8.5)
    leader(ax, 'FIXED PIN', (0, PITCH_RADIUS), (19, 22), 8.5)
    leader(ax, 'READ POINTER', (18, 0), (22, -3), 8.5)
    leader(ax, '8 RADIAL SLOTS\n8.2 DEEP', (-PITCH_RADIUS, 0), (-32, -13), 8.5)
    dimension(ax, (-DIAL_RADIUS, 0), (DIAL_RADIUS, 0), 'Ø38', (0, -23))
    panel(ax, 'CLOCKED AT 0°   /   LOOKING INTO THE KEYED END', (-34, 39), (-26, 31))

    fig.text(.631, .746, 'DIAL AND SCALE', color=BLUE, size=10.5, weight='bold')
    fig.text(.631, .710, 'Eight 5.05 × 5.65 radial slots on Ø27 PCD.\n'
             'Engrave the angles on Ø17.6 in the order shown.\n'
             'Place the 0° mark at the pointer with the key up.\n'
             'Clockwise rotation brings the next mark to the pointer.',
             va='top', color=INK, size=9.2, linespacing=1.6)
    fig.text(.631, .489, 'ANGULAR PIN', color=BLUE, size=10.5, weight='bold')
    fig.text(.631, .452, 'Ø5 straight nose, spring return and pull-turn hold-out.\n'
             '6 mm nominal engagement and 9 mm usable stroke.\n'
             'Check engagement at both ends of the axial gap.',
             va='top', color=INK, size=9.2, linespacing=1.6)
    fig.text(.631, .283, 'TEST ANGLE', color=BLUE, size=10.5, weight='bold')
    fig.text(.631, .247, 'At 0° the instrument reads the roller underside\n'
             'opposite the keyway. Use the clockwise index values\n'
             '45°, 90°, 135°, 180°, 225°, 270° and 315°.',
             va='top', color=INK, size=9.2, linespacing=1.6)
    pdf.savefig(fig)
    plt.close(fig)


def bearing_section(ax, station, keyed):
    radius = TRACK_RADIUS if keyed else station.spec.journal_d/2
    offset = bearing_offset(station, keyed)
    ax.add_patch(Circle((0, 0), radius, fc='#ebf3f7', ec=BLUE, lw=1.1))
    if keyed:
        inner = station.spec.journal_d/2
        ax.add_patch(Circle((0, 0), inner, fc='#c9d5dd', ec=INK, lw=.68))
        ax.add_patch(Rectangle((-2, inner-1.87), 4, 3.27, fc='#e2a056', ec=INK, lw=.6))
    for x in (-offset, offset):
        ax.plot((0, x), (0, -offset), lw=.8, color=MUTED, ls='--')
        ax.add_patch(Circle((x, -offset), BEARING_RADIUS, fc='#dbe3e8', ec=INK, lw=.8))
        ax.add_patch(Circle((x, -offset), 2, fc='white', ec=INK, lw=.6))
    ax.axhline(0, color=MUTED, lw=.5, ls=':')
    ax.plot((0, 0), (-28, 14), color=MUTED, lw=.5, ls=':')
    dimension(ax, (-offset, -offset), (offset, -offset), f'{2*offset:.2f} axle pitch', (0, -14))
    title = 'KEYED END / Ø24 RUNNER' if keyed else 'PLAIN END / DIRECT JOURNAL SUPPORT'
    panel(ax, title, (-49, 49), (-32, 20))


def bearing_sheet(pdf):
    fig = page('Free-rolling journal supports', 2, 'Two 624-ZZ bearings at each end   •   Open top loading')
    small = SIZES['small']
    for index, keyed in enumerate((True, False)):
        ax = fig.add_axes([.047+.446*index, .449, .452, .380])
        bearing_section(ax, small, keyed)
    rows = [[f'Ø{size.spec.journal_d:g} journal', f'{size.spec.radius:g}',
             f'{bearing_offset(size, True):.3f}', f'{bearing_offset(size, False):.3f}']
            for size in SIZES.values()]
    table_ax = fig.add_axes([.054, .236, .887, .149])
    table_ax.axis('off')
    table = table_ax.table(cellText=rows, colLabels=['Setup', 'Axis Z in TEST', 'Keyed axle offset',
                                                     'Plain axle offset'], cellLoc='left',
                           colLoc='left', bbox=(0, 0, 1, 1))
    table.auto_set_font_size(False)
    table.set_fontsize(9.3)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor(PALE)
        cell.set_linewidth(.6)
        if row == 0:
            cell.set_facecolor('#e7eff4')
            cell.set_text_props(color=BLUE, weight='bold')
    fig.text(.054, .184, 'Offsets apply on either side of the journal and downward from its axis. Bearing orientation is 45°.',
             color=INK, size=9.2)
    fig.text(.054, .142, 'Use shoulder axles with spacers on the inner races. Keep the outer races free. Assemble the keyed bridge reliefs outboard.',
             color=INK, size=9.2)
    fig.text(.054, .111, f'Set the nominal indexing gap to {INDEX_GAP:g} mm. Check real runout through 360° and verify contact in TEST.',
             color=INK, size=9.2)
    pdf.savefig(fig)
    plt.close(fig)


def hardware_sheet(pdf):
    fig = page('Keyed handwheel and bridge', 3, 'Use the size-specific STEP   •   Cut the example key to suit the actual roller')
    for index, (name, station) in enumerate(SIZES.items()):
        left = .056+.458*index
        plot = fig.add_axes([left, .510, .402, .267])
        part_view(plot, index_hub(station).val(), 'side')
        fig.text(left, .805, f'{name.upper()}   /   Ø{station.spec.journal_d:g} JOURNAL',
                 color=BLUE, weight='bold', size=10)
        fig.text(left, .476, f'Ø{station.spec.journal_d+.07:.2f} example socket, '
                 f'{dial_face(station)-DIAL_STANDOFF-DIAL_THICKNESS-TRACK_START:.2f} deep from entry.\n'
                 f'Ø24 × {TRACK_END-TRACK_START:g} continuous track. Ø34 neck.\n'
                 'M3 key retainer and opposing M3 brass-tipped screw.',
                 color=INK, size=9.1, va='top', linespacing=1.48)
    ax = fig.add_axes([.053, .150, .515, .215])
    part_view(ax, keyed_transfer_bridge().val(), 'top')
    fig.text(.055, .358, 'KEYED BRIDGE', color=BLUE, size=10, weight='bold')
    fig.text(.585, .333, '420 × 80 × 10 steel. Retain the outboard web.\n'
             'Use the existing post and guide interfaces.\n\n'
             'Key example: 4 wide × 2 radial × 12 usable.\n'
             'Fit the 10 mm insert to the actual keyway flanks.\n'
             'Face the two thrust pads at 0.8 clearance each.',
             va='top', color=INK, size=9.2, linespacing=1.48)
    pdf.savefig(fig)
    plt.close(fig)


def operator_card():
    fig = page('DR FTIR operator guide', 1, 'Take all eight readings before moving to the next axial station   •   CAD-based views')
    cards = [
        ('01-load', 'LOAD AT THE +125 mm DETENT',
         'In INDEX, slide to LOAD, then park and pin the arm. Lower the roller\n'
         'with a lifting aid and the wheel toward the pin. Swing back and pin.'),
        ('02-axial', 'SET THE AXIAL STATION',
         'With the shoe up, pull the carriage knob, slide to the station,\n'
         'and release the knob into the hole.'),
        ('03-angle', 'TURN TO THE ANGLE',
             'Pull the angle knob, turn the wheel, and release at the marked detent.\n'
         'Check that the pin has clicked in before lowering the shoe.'),
        ('04-test', 'LOWER AND READ',
         'Latch the lever in TEST and let the shoe settle. Take the reading.\n'
         'Return to INDEX before turning or sliding the roller.'),
    ]
    for index, (path, title, instructions) in enumerate(cards):
        x = .052 if index % 2 == 0 else .519
        bottom = .588 if index < 2 else .254
        ax = fig.add_axes([x, bottom, .419, .257])
        ax.imshow(mpimg.imread(ROOT / 'views' / f'{path}.jpg'))
        ax.set_anchor('W')
        ax.axis('off')
        if path == '03-angle':
            for label, point, caption in (
                    ('PULL PIN', (.375, .43), (.21, .72)),
                    ('TURN WHEEL', (.465, .26), (.78, .17))):
                ax.annotate(label, xy=point, xytext=caption, xycoords='axes fraction',
                            textcoords='axes fraction', ha='center', va='center',
                            color='white', fontsize=6.4, weight='bold',
                            bbox={'boxstyle': 'round,pad=.3', 'facecolor': INK, 'edgecolor': 'none'},
                            arrowprops={'arrowstyle': '->', 'linewidth': .8, 'color': INK})
        fig.text(x, bottom-.021, title, color=BLUE, fontsize=10, weight='bold')
        fig.text(x, bottom-.037, instructions, va='top', color=INK, fontsize=8.5, linespacing=1.4)
    fig.text(.052, .103, f'0° = KEYWAY UP   •   CLOCKWISE FROM KEYED END   •   {LIMIT_N:.1f} N TOTAL FACE LIMIT',
             color=INK, size=9.3, weight='bold')
    fig.savefig(ROOT / 'Operator guide.pdf')
    plt.close(fig)


def main():
    with PdfPages(ROOT / 'Rotary index drawings.pdf', metadata={'Title': 'DR FTIR jig Rev C rotary index'}) as pdf:
        dial_sheet(pdf)
        bearing_sheet(pdf)
        hardware_sheet(pdf)
    if '--drawings-only' not in sys.argv:
        operator_card()


if __name__ == '__main__':
    main()

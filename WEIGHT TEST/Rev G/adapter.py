"""One-piece, bottom-open dovetail adapter for the Ø8 outer journal.

Coordinates are relative to the common support, with local +Y pointing
toward the journal after the small-roller support is turned end for end.
"""
import cadquery as cq


TONGUE_PROFILE = (
    (-13.25, 17.5), (13.25, 17.5), (13.0, 18.0),
    (15.5, 23.0), (-15.5, 23.0), (-13.0, 18.0),
)
TONGUE_BOTTOM = -2.0
SEAT_Z = 38.0
RECEIVER_BACK_Y = 18.3
RECEIVER_DEPTH_Y = 23.40
FLANK_GAP_X = 0.34
POCKET_START_Y = 26.2
POCKET_END_Y = 47.0
POCKET_WIDTH = 8.6
POCKET_FLOOR_Z = 13.5
POCKET_CEILING_Z = 30.0


def tongue():
    """Male slide, including its 0.5 mm root overlap with the upright."""
    return (
        cq.Workplane("XY", origin=(0, 0, TONGUE_BOTTOM))
        .polyline(TONGUE_PROFILE)
        .close()
        .extrude(SEAT_Z - TONGUE_BOTTOM)
    )


def _channel_profile(entry_relief=0.0):
    # Extend past the back face so the narrow throat remains open.
    back = 16.5
    front = RECEIVER_DEPTH_Y + entry_relief

    def half_width(y):
        return 13 + (y - 18) / 2 + FLANK_GAP_X + entry_relief

    return (
        (-half_width(back), back), (half_width(back), back),
        (half_width(front), front), (-half_width(front), front),
    )


def _dovetail_void():
    regular = (
        cq.Workplane("XY", origin=(0, 0, -4.2))
        .polyline(_channel_profile())
        .close()
        .extrude(SEAT_Z + 4.2)
    )
    lead = (
        cq.Workplane("XY", origin=(0, 0, -4.2))
        .polyline(_channel_profile(0.5))
        .close()
        .workplane(offset=1.5)
        .polyline(_channel_profile())
        .close()
        .loft()
    )
    return regular.union(lead)


def _journal_void():
    floor = POCKET_FLOOR_Z
    roof = POCKET_CEILING_Z
    center_z = (floor + roof) / 2
    mouth_chamfer = 0.8
    length = POCKET_END_Y - POCKET_START_Y
    pocket = cq.Workplane("XY").box(
        POCKET_WIDTH, length + 0.2, roof - floor
    ).translate((0, POCKET_START_Y + (length + 0.2) / 2, center_z))
    lead = (
        cq.Workplane("XZ", origin=(0, POCKET_END_Y - mouth_chamfer, center_z))
        .rect(POCKET_WIDTH, roof - floor)
        .workplane(offset=-1.0)
        .rect(POCKET_WIDTH + 1.0, roof - floor + 1.0)
        .loft()
    )
    return pocket.union(lead)


def make_adapter():
    """The finished slide-on adapter as one printable solid."""
    receiver_end_y = 27.4
    receiver = cq.Workplane("XY").box(
        42, receiver_end_y - RECEIVER_BACK_Y, 48
    ).translate((0, (RECEIVER_BACK_Y + receiver_end_y) / 2, 20))
    head = cq.Workplane("XY").box(
        24, POCKET_END_Y - 24.7, 24
    ).translate((0, (POCKET_END_Y + 24.7) / 2, 22))
    witness = cq.Workplane("XY").box(4.6, 2.8, 14.3).translate((0, 27.6, 37.05))
    return receiver.union(head).cut(_dovetail_void()).cut(_journal_void()).cut(witness)

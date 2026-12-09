"""One-piece bench tripod, with local positive Y toward the large journal stop."""

from math import hypot

import cadquery as cq

from adapter import tongue

BENCH_Z = -243.5
# Ordered counterclockwise for signed distances to the support triangle.
FEET = ((0, -158), (96, 46), (-96, 46))
FOOT_RADII = ((22, 18), (21, 16), (21, 16))
FOOT_HEIGHT = 6
JUNCTION_Z = -67
FRONT_EDGE = max(y + ry for (_, y), (_, ry) in zip(FEET, FOOT_RADII))
REAR_EDGE = min(y - ry for (_, y), (_, ry) in zip(FEET, FOOT_RADII))
WIDTH = 2 * max(abs(x) + rx for (x, _), (rx, _) in zip(FEET, FOOT_RADII))


def box(x, y, z, center=(0, 0, 0)):
    return cq.Workplane('XY').box(x, y, z).translate(center)


def ellipse(x, y, z, rx, ry):
    return cq.Workplane('XY', origin=(x, y, z)).ellipse(rx, ry)


def foot_margin(x, y):
    """Shortest signed distance to the edges through the three pad centers."""
    distances = []
    for (ax, ay), (bx, by) in zip(FEET, (*FEET[1:], FEET[0])):
        dx, dy = bx - ax, by - ay
        distances.append((dx * (y - ay) - dy * (x - ax)) / hypot(dx, dy))
    return min(distances)


def support_body():
    feet_and_legs = []
    for (x, y), (rx, ry) in zip(FEET, FOOT_RADII):
        pad = ellipse(x, y, BENCH_Z, rx, ry).extrude(FOOT_HEIGHT)
        lower = ellipse(x, y, BENCH_Z + 4, rx - 1.5, ry - 1.5).val()
        upper = ellipse(0, 2, JUNCTION_Z, 29, 16).val()
        leg = cq.Workplane(obj=cq.Solid.makeLoft([lower, upper], ruled=True))
        feet_and_legs.append(pad.union(leg))

    # All three continuous legs merge into the same section below the head.
    neck = ellipse(0, 2, JUNCTION_Z - 5, 29, 16).extrude(22 - (JUNCTION_Z - 5))
    body = neck
    for part in feet_and_legs:
        body = body.union(part)

    head = box(58, 23, 36.5, (0, 6.5, 37.25))
    journal = box(15.6, 18, 23.5, (0, 3.8, 37.75))
    witness = box(6, 2.8, 6.2, (0, 11.4, 52.5))
    return body.union(head).union(tongue()).cut(journal).cut(witness)

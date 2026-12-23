"""
Measuring helpers for the emblem's lock, all in the tile frame (CAD/emblem_lock.py): the REAL Lower
(STLs/Part_B_Lower.stl) round the window, where a part lands, where the ring goes tight, how much of it bears.
`ep` moves the Lower's printed faces by that much, as the parts' own `e` does.
"""

import os

import manifold3d as m3
import numpy as np
import trimesh
from chin_spec import EMBLEM_CX, EMBLEM_CY
from emblem_lock import box
from monitor_spec import LEDGE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS = 1e-4  # mm3: a real first touch, above boolean noise


def _lower():
    t = trimesh.load(os.path.join(ROOT, "STLs", "Part_B_Lower.stl"))
    m = m3.Manifold(
        m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32))
    )
    return m.translate((EMBLEM_CX, -EMBLEM_CY, 0)) ^ box(-50, 20, -25, 16, -1, 30)


LOWER = _lower()
PLATE = LOWER ^ box(-40, 20, -25, 16, 1.5, 30)  # what the ring stands on, and the bay round it
MONITOR = box(-60, 60, -EMBLEM_CY - 0.3, 60, LEDGE, LEDGE + 14.0)  # the monitor's bottom edge, over the bay


def vol(a, b):
    return (a ^ b).volume()


def bisect(hit, a, b, n=26):
    """Smallest x in (a, b] where hit(x). a must miss and b must hit, else nan: unmeasured, never 0."""
    if hit(a) or not hit(b):
        return float("nan")
    for _ in range(n):
        m = (a + b) / 2
        a, b = (a, m) if hit(m) else (m, b)
    return b


def seat_tile(t, ep=0.0):
    """How far the tile goes in past w = 0 before it lands (negative: its face stays proud)."""
    lower = LOWER.translate((0, 0, -ep * 2**0.5))
    return bisect(lambda d: vol(t.translate((0, 0, d)), lower) > EPS, -2.0, 2.0)


def seat_ring(c, ep=0.0):
    plate = PLATE.translate((0, 0, ep))
    return 2.0 - bisect(lambda d: vol(c.translate((0, 0, 2.0 - d)), plate) > EPS, 0.0, 4.0)


def turned(c, deg, dz=0.0):
    return c.rotate((0, 0, deg)).translate((0, 0, dz))


def tight(t, c):
    """Turn (degrees from lever-left) at which the ring's wedge meets the hooks."""
    return bisect(lambda a: vol(t, turned(c, a)) > 5 * EPS, 0, 150, 20)


def hook_area(t, c, d=0.03):
    """Contact area of the wedge faces across w, from how the overlap grows with travel."""
    return (vol(t.translate((0, 0, -2 * d)), c) - vol(t.translate((0, 0, -d)), c)) / d


def foot_area(c, ep=0.0, d=0.02):
    return vol(c.translate((0, 0, -d)), PLATE.translate((0, 0, ep))) / d


def drop(t, c, deg, let=0.0, top=8.0, dz=0.1, tol=2e-3):
    """The ring pressed straight on at an angle: what is left to go when it lands (0: it is home). `let` is how far it
    may slide round in each 0.1 mm of travel when it meets a slope: 0 is a stiff hand, 1 degree a loose one."""
    z = top
    while z > 1e-6:
        z2 = max(0.0, z - dz)
        ways = [0.0, *(s * d for d in np.arange(0.25, let + 1e-6, 0.25) for s in (1, -1))]
        turn = next((d for d in ways if vol(t, turned(c, deg + d, z2)) <= tol), None)
        if turn is None:
            return z
        deg, z = deg + turn, z2
    return 0.0


def to_lower(m):
    """Tile frame -> the Lower's print frame, where the assembly checks and the pictures live."""
    return m.translate((-EMBLEM_CX, EMBLEM_CY, 0))

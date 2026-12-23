"""
The chin emblem's back and the ring that locks it from behind (v21.8), as solids in the tile frame: no screw, no snap.

The tile seats by its 45-degree shoulder on the window's seat (CAD/chin_spec.py). Behind the plate its post carries two
45-degree hooks; the ring drops over the post and a quarter turn wedges it between the hooks and the plate. Every wedge
face is a 45-degree cone whose radius is a spiral in the LAYER plane, so turning slides along the layer lines and not
over their steps. The hooks grow backwards into two roofed guide ribs, one 12 degrees wider than the other, and the ring
has gaps to match: it goes on in one way only, lever to the left, and ends lever down.

Tile frame (u, v, w), right-handed: w runs from the face (w = 0) into the part, v is up, a viewer of the face sees +u to
their LEFT. Angles are seen from behind (+u right), anticlockwise. The solids are drawn in the other hand and turned by
`hand()`: that is the generator's own choice of thread, never the placement of a part (CAD/chin_spec.py EMBLEM_PLACE).

`e` grows every printed face outward by e mm (the fit band of the gates); `seat`, `wb`, `hole` are open for the gates'
planted cases. Settled by the owner's print of 2026-12-22 (`cthulhu_support.3mf`): change nothing without a new print.
"""

import math

import manifold3d as m3
import numpy as np
from chin_spec import TILE_DEPTH

CAP = 8.9  # cap half-width: 0.3 mm per side in the 18.4 mm pocket
SEAT = 10.05  # shoulder line u + w = SEAT: 0.05 outside the window's seat line, so the shoulder lands first
RN = 5.0  # post radius
WB, TB = 9.3, 0.7  # where the hooks' cone line starts, and the hooks' thickness behind it
K0, S = 7.62, 1.331  # the hooks' spiral: radius at its middle, mm per radian
LUG, GAP = 25.0, 28.0  # half angle of a hook, and of the ring's gap for it
TH0, SMAX = 83.5, 152.0  # turn at which the ring is tight as drawn, and where its ramp ends
RO, BORE, TOP, FOOT = 10.0, 8.5, 10.6, 3.0  # ring: outer radius, bore, its back and the plate it stands on
FC, CLR, RI = 11.0, 1.0, 5.4  # the hidden corners' cone, the ring's clearance from it, the ring's least radius
BLEND = 9.0  # degrees over which a ramp grows in and out: a lead-in, and no sharp corner
KEY = 12.0  # how much wider one guide rib is: the ring fits one way
FREE = 10.9  # the wide rib starts here, behind the ring's back
RIB, SLOPE, OVER = 7.8, 1.0, 1.5  # guide ribs: radius, roof slope, overhang past the hook (degrees)
HOLE = 0.05  # the six centring ribs reach this far past the hole's edge and are crushed
LEV0, LEVC, LEVR, MARK = 180.0, 13.5, 3.5, 0.6  # lever: start angle, reach, half width; its raised marks
HOOKS = (45.0, 225.0)
DEEP = TILE_DEPTH


def box(a, b, c, d, e, f):
    return m3.Manifold.cube((b - a, d - c, f - e)).translate((a, c, e))


def cyl(r, a, b, r2=None):
    return m3.Manifold.cylinder(b - a, r, r if r2 is None else r2, 192).translate((0, 0, a))


def frustum(h0, h1, a, b):
    """A square cone: half-width h0 at w = a, h1 at w = b."""
    return m3.Manifold.cylinder(b - a, h0 * 2**0.5, h1 * 2**0.5, 4).rotate((0, 0, 45)).translate((0, 0, a))


def prism(poly, w0, w1):
    return m3.Manifold.extrude(m3.CrossSection([poly]), w1 - w0).translate((0, 0, w0))


def hull(pts):
    return m3.Manifold.hull_points(np.array(pts, np.float32))


def solid(verts, tris):
    m = m3.Manifold(m3.Mesh(vert_properties=np.array(verts, np.float32), tri_verts=np.array(tris, np.uint32)))
    if m.volume() < 0:
        flipped = np.array(tris, np.uint32)[:, ::-1]
        m = m3.Manifold(m3.Mesh(vert_properties=np.array(verts, np.float32), tri_verts=flipped))
    assert m.status() == m3.Error.NoError and m.volume() > 0, (m.status(), m.volume())
    return m


def flat(m):
    """Evaluate now: manifold3d is lazy, and a deep tree with a mirror in it can crash."""
    q = m.to_mesh()
    r = m3.Manifold(
        m3.Mesh(vert_properties=np.array(q.vert_properties)[:, :3].copy(), tri_verts=np.array(q.tri_verts).copy())
    )
    assert r.status() == m3.Error.NoError and r.volume() > 0, r.status()
    return r


def hand(m):
    return flat(flat(m).mirror((1, 0, 0)))


def sweep(section, a0, a1, n):
    """Solid swept about w from angle a0 to a1: section(degrees) is a counter-clockwise (r, w) polygon whose number of
    points never changes."""
    verts, tris, k = [], [], len(section(a0))
    for a in np.linspace(a0, a1, n + 1):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        verts += [(r * c, r * s, w) for r, w in section(a)]
    for i in range(n):
        for j in range(k):
            p, q = i * k + j, i * k + (j + 1) % k
            tris += [(p, p + k, q), (q, p + k, q + k)]
    tris += [tuple(t) for t in m3.triangulate([np.array(section(a0), float)])]
    tris += [tuple(n * k + x for x in t[::-1]) for t in m3.triangulate([np.array(section(a1), float)])]
    return solid(verts, tris)


def hook_radius(chi):
    """The hooks' spiral, chi degrees from a hook's middle."""
    return K0 + S * np.radians(chi)


def hook(c0, e, wb):
    e2, back = e * 2**0.5, wb + TB + e

    def section(a):
        r = hook_radius(c0 - a)
        r1, w1 = r + e, wb + e - e2  # the cone line r = R + e2 + (w - wb), at the hook's edge
        return [(3.5, w1 - (r1 - 3.5)), (r1, w1), (r1, back - 0.3), (r1 - 0.3, back), (3.5, back)]

    return sweep(section, c0 - LUG, c0 + LUG, 32)


def cap_and_post(e=0.0, seat=SEAT, wb=WB):
    """Cap, 45-degree shoulder, post and hooks, before the hand is chosen."""
    e2 = e * 2**0.5
    cap, line = CAP + e, seat + e2
    w_cap = line - cap
    t = box(-cap, cap, -cap, cap, -e, w_cap + 0.001) + frustum(cap, line - 6.5, w_cap, 6.5)
    fc = FC + e2  # the four hidden corners are cut back at 62 degrees, then at 45
    t = t ^ (cyl(20, -1, 0.6) + cyl(fc - 3 + 1.85 * 2.4, 0.6, 3, fc - 3) + cyl(fc - 3, 3, 6.5, fc - 6.5))
    t += cyl(RN + e, 2.4, wb + TB + e)
    for c0 in HOOKS:
        t += hook(c0, e, wb)
    return t


def guide_ribs():
    """The hooks carried on backwards under 45-degree roofs, to the post's end."""
    m, k = m3.Manifold(), SLOPE * RIB
    for c0, key in zip(HOOKS, (KEY, 0.0), strict=True):

        def roof(a, c0=c0, key=key):
            d = a - c0
            other = (FREE if key else 10.0) + k * math.radians(LUG + (key or OVER) - d)
            return min(DEEP, 10.0 + k * math.radians(d + LUG + OVER), other)

        def narrow(a, c0=c0, roof=roof):
            w0 = 9.6 if abs(a - c0) <= LUG else 9.98
            r, w1 = hook_radius(c0 - a) - 0.3, max(roof(a), 9.62)
            return [(3.5, w0), (r, w0), (r, w1), (3.5, w1)]

        def wide(a, roof=roof):
            w1 = max(roof(a), FREE + 0.02)
            return [(3.5, FREE), (RIB, FREE), (RIB, w1), (3.5, w1)]

        m += sweep(narrow, c0 - LUG - OVER, c0 + LUG + OVER, 108)
        m += sweep(wide, c0 - LUG + math.degrees((FREE - 10) / k), c0 + LUG + key, 124)
    return hand(m + cyl(RN, 9.0, DEEP))


def centring_ribs(reach):
    """Six low ribs behind the shoulder that guide the tile into the middle of the 16.4 mm hole."""
    b, a, w0, w1, at, tip = 7.85, 3.7, 1.95, 2.45, 3.0, 8.2 + reach
    m, h = m3.Manifold(), tip - b
    pad = [(q, s * a, w) for s in (-1, 1) for q, w in ((4.6, 1.9), (b, 1.9), (b, 3.0), (4.6, 3.0 + b - 4.6))]
    for k, offs in enumerate(((-at, at), (0,), (-at, at), (0,))):
        side = hull(pad)
        for o in offs:
            lo, hi = o - h - 0.3, o + h + 0.3
            foot = [(b - 0.3, y, w) for w in (w0, w1) for y in (lo, hi)]
            side += hull([*foot, (tip, o, w0), (tip, o, w1), (b - 0.3, o, w1 + h + 0.3)])
        m += side.rotate((0, 0, 90 * k))
    return m ^ (cyl(12, 0, 2.2) + cyl(9.4, 2.2, 6.5, 5.1))


def groove(x0, y0, x1, y1):
    """A V groove in the post's end (no flat ceiling to bridge)."""
    around = [(math.cos(q), math.sin(q)) for q in (0, math.pi, math.pi / 2, -math.pi / 2)]
    around += [(0.7 * i, 0.7 * j) for i, j in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
    ends = ((1.05, DEEP + 0.05), (0.05, DEEP - 0.95))
    return hull([(x + r * i, y + r * j, w) for x, y in ((x0, y0), (x1, y1)) for r, w in ends for i, j in around])


def tile_back(e=0.0, seat=SEAT, wb=WB, hole=HOLE):
    """The blank tile: every emblem is this plus its art. An arrow on the post's end points to the lever's start."""
    t = hand(cap_and_post(e, seat, wb)) + guide_ribs() + centring_ribs(hole)
    return flat(flat(t - (groove(-3.5, 0, 3.5, 0) + groove(-3.5, 0, -0.9, 2.6) + groove(-3.5, 0, -0.9, -2.6))))


def lever(e, foot, top):
    r = LEVR + e
    m = box(6, LEVC, -r, r, foot, top) + cyl(r, foot, top).translate((LEVC, 0, 0)) - cyl(9.4, foot - 1, top + 1)
    z0, z1 = top - 0.1, top + MARK
    # an arrow the way it turns, and a padlock that stands upright once the lever is down
    m += prism([(8.75, 0.3), (11.35, 0.3), (10.05, 3.1)], z0, z1) + box(9.6, 10.5, -3.0, 0.5, z0, z1)
    shackle = (cyl(1.6, z0, z1) - cyl(0.75, z0 - 1, z1 + 1)) ^ box(-3, 0.01, -3, 3, 0, 20)
    lock = box(13.5, 16.0, -1.9, 1.9, z0, z1) + shackle.translate((13.2, 0, 0))
    lock += box(13.15, 13.6, -1.6, -0.75, z0, z1) + box(13.15, 13.6, 0.75, 1.6, z0, z1)
    return (m + lock).rotate((0, 0, LEV0))


def ring(e=0.0, with_lever=True, key=KEY):
    """The locking ring as it goes on (lever to the left); turned about w it tightens at about TH0 degrees."""
    e2 = e * 2**0.5
    ro, bore, top, foot = RO + e, BORE - e, TOP + e, FOOT - e
    fc, ri = FC + CLR - e2, RI - e
    outer = [(ro - 0.3, foot), (ro, foot + 0.3), (ro, top)]
    m = m3.Manifold()
    for c0, start in zip(HOOKS, (GAP + key, GAP), strict=True):

        def ramp(a, c0=c0, start=start):
            s = a - c0
            k = K0 - S * math.radians(s - TH0) - e2
            z = min(s - start, SMAX - s) / BLEND
            if z < 1:
                k += (14.2 - k) * (1 - max(z, 0.0)) ** 2
            b = k - WB
            wt = min(top - 0.01, bore - b)  # where the wedge face meets the bore, or the back
            rt, ws = wt + b, (fc - b) / 2
            rs = fc - ws
            a1, a2 = ((ri, ri - b), (ri, fc - ri)) if rs < ri else ((rs, ws + 0.005), (rs, ws - 0.005))
            edge = max(rt, min(bore, rt)) if wt < top - 0.011 else rt
            return [*outer, (edge, top), (rt, wt), a1, a2, (fc - foot, foot)]

        def gap(_a):
            return [*outer, (bore, top), (bore, max(fc - bore, foot + 0.002)), (fc - foot, foot)]

        m += sweep(gap, c0 - GAP - 0.05, c0 + start + 0.05, 24)
        m += sweep(ramp, c0 + start, c0 + SMAX + 0.02, 64)
    m = hand(m)
    return flat(m + lever(e, foot, top)) if with_lever else flat(m)

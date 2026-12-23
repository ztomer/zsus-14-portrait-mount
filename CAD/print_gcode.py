"""
What a plate's G-code says it will do: its lines per layer, its speeds, and whether each part stays on the bed.

`hold` is PrusaSlicer's stability model (SupportSpotsGenerator, since 2.6; Bambu Studio forked before it and has none)
with its numbers, and one change: a brim counts only where its lines really touch the part, and only as far out as its
thickness can carry (10 x thickness past the stiff body). It answers in grams-force: the sideways push at the nozzle
that would lift the part. Measured 2026-12-22: 8.5 for the two emblems that came off the bed, 101 for the one that held;
Prusa's model asks for 75. It knows nothing of warping or of a greasy plate.
"""

import collections
import math
import re

from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

G = 9806.65
BED_YIELD = 0.02e6  # PLA on textured PEI, g/(mm s2)
SHAKE = 3000.0  # mm/s2 the moving bed puts on the part
DENSITY = 1.25e-3  # g/mm3
REACH = 10.0  # a flat collar carries load this many thicknesses out from the stiff body
JOINT = 0.25  # mm: anything thinner joins nothing
NEED = 75  # g: Prusa's push of the nozzle plus the sag of a curled edge


def _arc(x, y, nx, ny, i, j, clockwise):
    cx, cy, r = x + i, y + j, math.hypot(i, j)
    a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
    if clockwise and a1 >= a0:
        a1 -= 2 * math.pi
    if not clockwise and a1 <= a0:
        a1 += 2 * math.pi
    n = max(4, int(abs(a1 - a0) / 0.15))
    turn = [a0 + (a1 - a0) * k / n for k in range(1, n)]
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in turn]


def layers(text):
    """{z: [(feature, line width, layer height, points)]} of every line laid."""
    out = collections.OrderedDict()
    x = y = z = 0.0
    feature, w, lh = "", 0.45, 0.2
    for ln in text.splitlines():
        if ln.startswith("; Z_HEIGHT:"):
            z = round(float(ln.split(":")[1]), 3)
        elif ln.startswith("; LAYER_HEIGHT:"):
            lh = float(ln.split(":")[1])
        elif ln.startswith("; FEATURE:"):
            feature = ln.split(":")[1].strip()
        elif ln.startswith("; LINE_WIDTH:"):
            w = float(ln.split(":")[1])
        elif re.match(r"G[0-3] ", ln):
            d = {k: float(v) for k, v in re.findall(r"([XYEIJ])(-?[\d.]+)", ln.split(";")[0])}
            nx, ny = d.get("X", x), d.get("Y", y)
            if d.get("E", 0) > 0 and ("X" in d or "Y" in d) and z > 0 and feature not in ("", "Custom", "Skirt"):
                curve = ln[1] in "23" and "I" in d
                mid = _arc(x, y, nx, ny, d["I"], d["J"], ln[1] == "2") if curve else []
                out.setdefault(z, []).append((feature, w, lh, [(x, y), *mid, (nx, ny)]))
            x, y = nx, ny
    return out


def speeds(text):
    """{(first layer?, feature): Counter{mm/s: mm laid}}, the plate's own feed-rate factor (M220) counted in."""
    out = collections.defaultdict(collections.Counter)
    x = y = f = 0.0
    n, feature, factor = 0, "", 1.0
    for ln in text.splitlines():
        if ln.startswith("; FEATURE:"):
            feature = ln.split(":")[1].strip()
        elif ln.startswith("; CHANGE_LAYER"):
            n += 1
        elif ln.startswith("M220 S"):
            factor = float(ln.split("S")[1].split()[0]) / 100
        elif re.match(r"G[0-3] ", ln):
            d = {k: float(v) for k, v in re.findall(r"([XYEF])(-?[\d.]+)", ln.split(";")[0])}
            f, nx, ny = d.get("F", f), d.get("X", x), d.get("Y", y)
            go = math.hypot(nx - x, ny - y)
            x, y = nx, ny
            if n and go > 0.05 and d.get("E", 0) > 0:
                out[(n == 1, feature)][round(f / 60 * factor)] += go
    return out


def wall_widths(text):
    """How many different line widths the walls use: 2 or 3 with classic walls, hundreds with arachne."""
    seen, feature = set(), ""
    for ln in text.splitlines():
        if ln.startswith("; FEATURE:"):
            feature = ln.split(":")[1].strip()
        elif ln.startswith("; LINE_WIDTH:") and feature in ("Outer wall", "Inner wall"):
            seen.add(ln.split(":")[1].strip()[:5])
    return len(seen)


def pieces(lines, support=False):
    lines = [(w, LineString(p)) for f, w, _, p in lines if f.startswith("Support") == support]
    laid = [q.buffer(w / 2 - 0.005, quad_segs=3) for w, q in lines if q.length > 1e-4]
    u = unary_union(laid).buffer(-JOINT / 2).buffer(JOINT / 2)
    return [q for q in getattr(u, "geoms", [u]) if q.area > 0.05]


def _modulus(poly):
    """Least elastic section modulus of the footprint over all the ways it can fall."""
    c, best, n = poly.centroid, math.inf, 80
    for a in range(0, 180, 10):
        r = affinity.rotate(poly, a, origin=c)
        x0, y0, x1, y1 = r.bounds
        h = (y1 - y0) / n
        rows = [y0 + (i + 0.5) * h for i in range(n)]
        inertia = sum(r.intersection(LineString([(x0 - 1, y), (x1 + 1, y)])).length * h * (y - c.y) ** 2 for y in rows)
        best = min(best, inertia / max(y1 - c.y, c.y - y0))
    return best


def _parts(by_layer):
    """The islands of every layer, joined to those they rest on: {part: [(z, thickness, island)]}, islands on air."""
    root, air, prev, items = {}, [], [], []

    def find(a):
        while root[a] != a:
            a = root[a]
        return a

    zs = list(by_layer)
    for z in zs:
        h = by_layer[z][0][2]
        near = [(j, p) for zz, hh, cur in prev if zz >= z - max(h, hh) - 0.011 for j, p in cur]
        cur = [((z, k), q) for k, q in enumerate(pieces(by_layer[z]))]
        for i, q in cur:
            root[i] = i
            under = [j for j, p in near if p.intersection(q).buffer(-JOINT / 2).area > 0.02]
            for j in under:
                root[find(i)] = find(j)
            if z > zs[0] and not under:
                air.append((z, round(q.area, 2), tuple(round(v, 1) for v in q.centroid.coords[0])))
            items.append((i, z, h, q))
        prev = [t for t in prev if t[0] > z - 0.45] + [(z, h, cur)]
    parts = collections.defaultdict(list)
    for i, z, h, q in items:
        parts[find(i)].append((z, h, q))
    return parts, air


def hold(by_layer, brim=True):
    """([{at, top, footprint mm2, push g}] per part on the plate, islands that start on air). brim=False takes the brim
    away: the same part as if nothing but its own foot stood on the bed."""
    parts, air = _parts(by_layer)
    first = next(iter(by_layer))
    out = []
    for items in parts.values():
        base = [q for z, _, q in items if z == first]
        if not base:
            continue
        foot, top = unary_union(base), max(z for z, _, _ in items)
        body = unary_union([q for z, _, q in items if 0.9 <= z <= 1.2])
        counts = foot
        if not body.is_empty:
            wide = [
                z
                for z in sorted({z for z, _, _ in items if z <= 1.0})
                if unary_union([q for zz, _, q in items if zz == z]).difference(body.buffer(0.5)).area > 5
            ]
            counts = foot.intersection(body.buffer(REACH * max(wide or [first]) if brim else 0.2))
        torque, mass, moment, push = _modulus(counts) * BED_YIELD, 0.0, 0.0, math.inf
        for z in sorted({z for z, _, _ in items}):
            for zz, h, q in items:
                if zz == z:
                    mass += q.area * h * DENSITY
                    moment += q.area * h * DENSITY * z
            if z > 1:
                push = min(push, (torque - SHAKE * moment) / z / G)
        at = tuple(round(v) for v in foot.centroid.coords[0])
        out.append({"at": at, "top": top, "footprint": round(counts.area), "push": round(push, 1), "outline": foot})
    return out, air

"""
One face recipe (CAD/emblems/<name>.json, curves and numbers only) -> one relief solid -> put on the tile's back.

Frame: the tile's (CAD/emblem_lock.py): w = 0 is the face, w < 0 stands proud toward the viewer, v is up, and the viewer
sees +u on their LEFT. Recipes are drawn as the viewer sees them (x right, y up, mm); `art_uv()` is the one place that
says u = -x. A relief is closed and in one piece: every raised part goes down into a thin web INSIDE the cap (w WEB),
which the union with the back swallows, so it can never touch the shoulder, a hook or an edge.

Recipe: {"parts": [part..], "onlay": true if it leaves the tile}. A part: {"add": [shape..], "cut": [..], "keep": [..],
"at": [dx, dy], "round": r, "top": mm, "edge": mm, "shoulder": mm, "profile": "flat|cushion"}, plus for a ribbon that
leaves the tile "onlay": true, "engrave": [shape..] and "floor": mm; or {"solid": path of an STL in the tile frame}.
Shapes: circle [x,y,r] · ellipse [x,y,rx,ry,deg] · poly [[x,y]..] · path [[x,y],[c1x,c1y,c2x,c2y,x,y]..] (+ "mirror":
the right half is given) · lens [x0,y0,x1,y1,bulge_left,bulge_right] · stroke [[x,y]..] + "w" · bars [n, y_top, bar,
gap]; any shape may carry "at": [dx,dy], "less": [shape..], "both": true (mirrored too).
"""

import json
import math
import os

import manifold3d as m3
import numpy as np
import shapely
import trimesh
from emblem_lock import box
from scipy.ndimage import gaussian_filter
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.geometry import box as rect
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = 7.5  # half-width of the art that stays inside the tile
WEB = (0.15, 0.45)  # the web inside the cap that joins the parts
GRID = 0.06  # height-field pitch: finer than the nozzle can draw
MIN = 0.45  # least width of a raised stroke or a gap: one line of the 0.4 mm nozzle
LIFT = 0.30  # what leaves the tile hangs this far off the chin's face, so the shoulder lands first
HOLD = 8.3  # inside this half-width an onlay may reach down to the tile
RELIEF_CAP, RELIEF_D, RIM = 9.0, 1.2, 1.2  # CAD/make_relief.py: its border, height and flush rim
KINDS = ("circle", "ellipse", "poly", "path", "lens", "stroke", "bars")


def bezier(p, c, n=40):
    t = np.linspace(0, 1, n + 1)[1:, None]
    a, b, d, e = np.array(p), np.array(c[:2]), np.array(c[2:4]), np.array(c[4:])
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t**2 * d + t**3 * e


def arc(p, q, bulge, n=48):
    """p to q, leaving the chord by `bulge` mm to the left of the way walked."""
    p, q = np.array(p, float), np.array(q, float)
    c = np.linalg.norm(q - p)
    r = (c * c / 4 + bulge * bulge) / (2 * bulge)
    d = (q - p) / c
    normal = np.array([-d[1], d[0]])
    o = (p + q) / 2 + normal * (bulge - r)
    a = math.asin(min(1, c / 2 / r))
    a = math.pi - a if bulge > r else a
    return [o + r * (np.sin(t) * d + np.cos(t) * normal) for t in np.linspace(-a, a, n)]


def path(v, mirror):
    pts = [np.array(v[0], float)]
    for c in v[1:]:
        pts += [np.array(c, float)] if len(c) == 2 else list(bezier(pts[-1], c))
    if mirror:
        pts += [np.array([-p[0], p[1]]) for p in pts[::-1]]
    return Polygon(pts)


def shape(s):
    kind = next(k for k in s if k in KINDS)
    v = s[kind]
    if kind == "circle":
        g = Point(v[:2]).buffer(v[2], 64)
    elif kind == "ellipse":
        g = affinity.scale(Point(0, 0).buffer(1, 64), v[2], v[3])
        g = affinity.translate(affinity.rotate(g, v[4], origin=(0, 0)), v[0], v[1])
    elif kind == "poly":
        g = Polygon(v)
    elif kind == "lens":
        g = Polygon(arc(v[:2], v[2:4], v[4]) + arc(v[2:4], v[:2], v[5]))
    elif kind == "stroke":
        g = LineString(v).buffer(s["w"] / 2, 24)
    elif kind == "bars":
        n, y, bar, gap = v
        g = MultiPolygon([rect(-20, y - i * (bar + gap) - bar, 20, y - i * (bar + gap)) for i in range(n)])
    else:
        g = path(v, s.get("mirror"))
    if s.get("less"):
        g = g - shapely.union_all([shape(q) for q in s["less"]])
    if s.get("both"):
        g = g.union(affinity.scale(g, -1, 1, origin=(0, 0)))
    g = shapely.make_valid(g)
    return affinity.translate(g, *s["at"]) if "at" in s else g


def outline(p):
    g = shapely.union_all([shape(s) for s in p["add"]])
    if p.get("keep"):
        g = g & shapely.union_all([shape(s) for s in p["keep"]])
    if p.get("cut"):
        g = g - shapely.union_all([shape(s) for s in p["cut"]])
    r = p.get("round", 0)
    if r:  # every corner, out and in, gets radius r; anything thinner than 2 r goes
        g = g.buffer(-r, 24).buffer(2 * r, 24).buffer(-r, 24)
    if p.get("at"):
        g = affinity.translate(g, *p["at"])
    return g.simplify(0.002)


def polygons(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-4]


def art_uv(g):
    """The viewer's right is -u: how the frame is described, never a move of a part."""
    return affinity.scale(g, -1, 1, origin=(0, 0))


def section(g):
    rings = [r for q in map(orient, polygons(g)) for r in (q.exterior, *q.interiors)]
    return m3.CrossSection([np.array(r.coords)[:-1] for r in rings])


def column(g, height, w0):
    """The outline g (viewer's x, y) extruded from w0 toward the part."""
    return m3.Manifold.extrude(section(art_uv(g)), height).translate((0, 0, w0))


def field(g, p):
    """Height over a grid that covers the part and a margin; outside the outline it is the edge height."""
    x0, y0, x1, y1 = g.bounds
    xs, ys = np.arange(x0 - 0.2, x1 + 0.2, GRID), np.arange(y0 - 0.2, y1 + 0.2, GRID)
    pt = shapely.points(*np.meshgrid(xs, ys))
    shapely.prepare(g)
    inside = shapely.contains(g, pt)
    d = np.where(inside, shapely.distance(pt, g.boundary), 0.0)
    top, edge = p["top"], p["edge"]
    if p.get("profile", "cushion") == "flat":  # a 45 deg break of the edge, then flat
        return xs, ys, top - 0.25 + 0.25 * np.clip(d / 0.25, 0, 1)

    def quarter_round(r):
        return np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1))

    r, k = p.get("shoulder", 1.0), 0.14 / GRID  # the blur rounds off the ridges where two slopes meet
    weight = np.maximum(gaussian_filter(inside.astype(float), k), 1e-6)
    f = np.where(inside, gaussian_filter(quarter_round(r) * inside, k) / weight, 0)
    return xs, ys, edge + (top - edge) * np.minimum(f, quarter_round(min(r, 0.6)))


def heightfield(us, vs, top, bottom):
    """Closed solid between the surface w = top[j, i] (at u = us[i], v = vs[j]) and the plane w = bottom."""
    nj, ni = top.shape
    uu, vv = np.meshgrid(us, vs)
    verts = np.vstack(
        [np.c_[uu.ravel(), vv.ravel(), top.ravel()], np.c_[uu.ravel(), vv.ravel(), np.full(top.size, bottom)]]
    )
    idx = np.arange(top.size).reshape(nj, ni)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    n = top.size
    tris = [np.c_[a, c, b], np.c_[a, d, c], np.c_[a + n, b + n, c + n], np.c_[a + n, c + n, d + n]]
    for e in (idx[0, :], idx[:, -1], idx[-1, ::-1], idx[::-1, 0]):  # the four walls, walked around the rim
        p, q = e[:-1], e[1:]
        tris += [np.c_[p, q, p + n], np.c_[q, q + n, p + n]]
    tris = np.vstack(tris)
    man = m3.Manifold(m3.Mesh(vert_properties=verts.astype(np.float32), tri_verts=tris.astype(np.uint32)))
    if man.status() != m3.Error.NoError or man.volume() <= 0:
        tris = tris[:, ::-1]
        man = m3.Manifold(m3.Mesh(vert_properties=verts.astype(np.float32), tri_verts=tris.astype(np.uint32)))
    assert man.status() == m3.Error.NoError and man.volume() > 0, man.status()
    return man


def recipe(name):
    with open(f"{HERE}/emblems/{name}.json", encoding="utf-8") as f:
        return json.load(f)


def load_solid(file):
    t = trimesh.load(file if os.path.isabs(file) else os.path.join(ROOT, file))
    return m3.Manifold(
        m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32))
    )


def letters(p):
    """A ribbon's engraved letters; a wall between two cuts thinner than 0.48 is cut away too."""
    return shapely.union_all([shape(x) for x in p["engrave"]]).buffer(0.24, 24).buffer(-0.24, 24)


def raised(q, lift):
    """What lies outside HOLD keeps `lift` off the chin's face."""
    return q - (box(-60, 60, -60, 60, -lift, 5) - box(-HOLD, HOLD, -HOLD, HOLD, -9, 9))


def relief(rec, lift=LIFT, head=None, behind=True):
    """The recipe's solid. `head` replaces its "solid" part; behind=False lets the head up through the ribbons (both
    for the gates' planted cases)."""
    m = box(-ART, ART, -ART, ART, *WEB)
    ribbons = [p for p in rec["parts"] if p.get("onlay")]
    for p in rec["parts"]:
        if "solid" in p:  # a relief made elsewhere (CAD/emblem_head.py), already in this frame
            q = (head or load_solid(p["solid"])) ^ box(-60, 60, -60, 60, -5, WEB[1])
            if ribbons and behind:
                q = q - column(shapely.union_all([outline(x) for x in ribbons]).buffer(-0.3), 9, -5)
            m += raised(q, lift)
            continue
        g = outline(p)
        xs, ys, h = field(art_uv(g), p)
        q = column(g, 9, -5) ^ heightfield(xs, ys, -h, WEB[1])
        if p.get("onlay"):
            q = raised(q, lift)
        if p.get("engrave"):
            q = q - column(letters(p), 5, -5 - p["floor"])
        m += q
    for p in ribbons:  # the letters go through what lies behind the ribbon too: its own tails filled 0.36 mm3
        if p.get("engrave"):
            m = m - column(letters(p), 5, -5 - p["floor"])
    return m.simplify(0.002)


def put(back, rel, onlay=False):
    """Any relief on the back whose face is w = 0. Refuses one that could touch more than the cap's middle, or (onlay)
    one that hangs lower than LIFT off the chin's face outside it."""
    b = rel.bounding_box()
    assert b[5] <= WEB[1] + 1e-3, f"the relief goes {b[5]:.2f} into the cap"
    if onlay:
        k = HOLD + 1e-4
        low = box(-60, 60, -60, 60, -LIFT + 1e-4, 5) - box(-k, k, -k, k, -9, 9)
        assert (rel ^ low).volume() < 1e-3, "an onlay hangs too low"
    else:
        assert max(-b[0], -b[1], b[3], b[4]) <= ART + 1e-5, "the art leaves the middle of the cap"
    assert abs(back.bounding_box()[2]) < 1e-5, "the back's face is w = 0"
    assert (box(-ART, ART, -ART, ART, *WEB) - back).volume() < 1e-3, "the back has no solid cap behind the art"
    return back + rel


def tail_raised(rel, lift=LIFT, v1=-8.85, v0=-5.85):
    """The Cthulhu relief (CAD/make_relief.py) with its tail raised where it leaves the window, on a ramp v0..v1."""
    if not lift:
        return rel

    def band(a, b):
        return rel ^ box(-20, 20, a, b, -5, 5)

    ramp = band(v1 - 0.02, v0).warp(lambda p: (p[0], p[1], p[2] - lift * min(1, max(0, (v0 - p[1]) / (v0 - v1)))))
    return band(v1, 20) + ramp + band(-20, v1).translate((0, 0, -lift))


def _lost(g, w):
    r = w / 2
    q = g - g.buffer(-r, 24).buffer(r * 1.002, 24)
    return max([p.area for p in polygons(q)] or [0]) > 1.3 * r * r


def narrowest(g):
    """Width of the narrowest stroke of g, up to 3: a disc of width w opens the shape, and what is lost is a stroke
    thinner than w when it is more than a 45-degree corner would lose. Reads 0.4 for anything under MIN."""
    widths = np.arange(MIN, 3.01, 0.05)
    return next((round(float(w) - 0.05, 2) for w in widths if _lost(g, w)), 3.0)

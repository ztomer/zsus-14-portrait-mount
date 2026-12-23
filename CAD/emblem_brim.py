"""
The emblem's tear-off brim, part of the mesh: a flat collar 0.52 mm thick and 8 mm wide round the foot of the post,
joined to it all the way round by a neck only two layers (0.28 mm) thick. It holds like a brim and tears off like one.

Why not the slicer's own: that one is a single layer, so it carries load only about 2 mm out, and with this repo's
filament it was laid 0.29 mm clear of the part and held nothing (two failed prints, 2026-12-22).
Print frame: z = 0 is the bed. `openings` are boxes [x0, x1, y0, y1] left free for the feet of the tree supports.
"""

import numpy as np
import shapely
import trimesh
from emblem_lock import box
from manifold3d import CrossSection, Manifold
from shapely.geometry import Polygon
from shapely.geometry import box as rect
from shapely.geometry.polygon import orient

OUT, NECK, NECK_T, T = 8.0, 0.45, 0.28, 0.52  # reach, width of the neck, its thickness, the collar's
CLEAR, BITE = 0.3, 0.3  # clearance under a hook, and how far the neck goes into the post


def to_trimesh(m):
    q = m.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=True)


def slice_at(tm, z):
    s = tm.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    q, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1.0]]))
    return shapely.unary_union(q.polygons_full)


def _ring(coords, h):
    return Manifold.extrude(CrossSection([list(coords)[:-1]]), h)


def extrude(poly, h):
    m = Manifold()
    for g in getattr(poly, "geoms", [poly]):
        x = _ring(orient(Polygon(g.exterior)).exterior.coords, h)
        for r in g.interiors:
            x -= _ring(orient(Polygon(r)).exterior.coords, h + 2).translate((0, 0, -1))
        m += x
    return m


def grown(m, g):
    """The part moved every way by g: what the collar must stay out of."""
    o = m + m.translate((0, 0, -g))
    for k in range(16):
        c, s = np.cos(k * np.pi / 8), np.sin(k * np.pi / 8)
        for r, d in ((g * 1.02, 0), (g / 2, 0), (g * 0.75, -g * 0.75), (g / 2, -g * 0.9)):
            o += m.translate((r * c, r * s, d))
    return o


def foot(part):
    """The part's outline on the bed, holes filled."""
    s = slice_at(to_trimesh(part), 0.1)
    return shapely.unary_union([Polygon(g.exterior) for g in getattr(s, "geoms", [s])])


def brim(part, openings=(), out=OUT):
    s = foot(part)
    free = [rect(x0, y0, x1, y1) for x0, x1, y0, y1 in openings]
    keep = shapely.union_all(free) if free else Polygon()
    neck = extrude(s.buffer(NECK + 0.1).difference(s.buffer(-BITE)).difference(keep), NECK_T)
    collar = extrude(s.buffer(out).difference(s.buffer(NECK)).difference(keep), T)
    return neck + (collar - grown(part ^ box(-40, 40, -40, 40, 0.3, 4), CLEAR))

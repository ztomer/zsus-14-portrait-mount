"""
A statue's scan -> the head between the Newton emblem's ribbons: cast the depth from one side, cut the head out, press
the depth to a relief of about 1.2 mm. CAD/make_relief.py does the same for the Cthulhu.

    python3 CAD/emblem_head.py CAD/emblems/newton_head.json
        -> CAD/assets/newton/head_newton.stl, the relief in the tile frame, and head_newton.json, its outline

Only needed to change the head: the relief is kept in the repo, the 70 MB scan is not (CAD/assets/newton/ATTRIBUTION.md
says where it comes from, whose it is and that nothing made from it may be sold).

Recipe: "source" mesh, y up, front at +z · "crop" [x0,x1,y0,y1,z0,z1] in the mesh · "yaw" 0 the front, 90 the side at +x
(the head then faces the viewer's left) · "pitch", "roll" degrees · "scale" tile mm per mesh unit · "at" [mesh x,y,z,
tile x,y] that point lands there · "keep" polygon on the tile (viewer mm) · "gamma", "whole": depth^gamma times whole ·
"forms" [[size mm, gain, limit mm]..] small forms added back · "top", "edge", "low": mm proud · "smooth": mm · "out".
"""

import json
import math
import os
import sys

import manifold3d as m3
import numpy as np
import shapely
import trimesh
from scipy import ndimage as ndi
from shapely.geometry import Polygon
from skimage.measure import find_contours

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emblem_face import GRID, ROOT, WEB, art_uv, heightfield, polygons, section
from stl_io import write_stl


def read_mesh(file):
    """An OBJ is read for its v and f lines only: no material, no texture, nothing in it is followed."""
    file = file if os.path.isabs(file) else os.path.join(ROOT, file)
    if not file.endswith(".obj"):
        return trimesh.load(file, force="mesh", process=False)
    verts, faces = [], []
    with open(file, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("v "):
                verts.append([float(x) for x in line.split()[1:4]])
            elif line.startswith("f "):
                q = [int(t.split("/")[0]) for t in line.split()[1:]]
                faces += [[q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)]
    f = np.array(faces)
    return trimesh.Trimesh(np.array(verts), np.where(f > 0, f - 1, f + len(verts)), process=False)


def cast(r, half=13.0):
    """Depth map seen from +z with y up (the viewer's right is +x), on the tile's own scale."""
    m = read_mesh(r["source"])
    c = m.triangles_center
    b = np.array(r.get("crop", [-1e9, 1e9] * 3)).reshape(3, 2)
    m = trimesh.Trimesh(m.vertices, m.faces[np.all((c > b[:, 0]) & (c < b[:, 1]), 1)], process=False)
    m.remove_unreferenced_vertices()

    def turn(deg, axis):
        return trimesh.transformations.rotation_matrix(math.radians(deg), axis)

    rot = turn(r.get("roll", 0), [0, 0, 1]) @ turn(r.get("pitch", 0), [1, 0, 0]) @ turn(-r["yaw"], [0, 1, 0])
    assert np.linalg.det(rot[:3, :3]) > 0.999, "turned, never mirrored"
    at = r["at"]
    m.apply_translation([-v for v in at[:3]])
    m.apply_transform(rot)
    m.apply_scale(r["scale"])
    m.apply_translation([at[3], at[4], 0])
    g = np.arange(-half, half, GRID)
    xx, yy = np.meshgrid(g, g)
    o = np.c_[xx.ravel(), yy.ravel(), np.full(xx.size, m.bounds[1][2] + 10)]
    p, i, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (xx.size, 1)), multiple_hits=False)
    d = np.full(xx.size, -np.inf)
    d[i] = p[:, 2]
    return g, xx, yy, d.reshape(xx.shape)


def head(r):
    """(the relief solid in the tile frame, its outline as the viewer sees it)."""
    g, xx, yy, d = cast(r)
    mask = np.isfinite(d)
    pts = shapely.points(xx, yy)
    keep = Polygon(r["keep"]) if "keep" in r else None
    if keep:
        shapely.prepare(keep)
        mask &= shapely.contains(keep, pts)
    lab, n = ndi.label(mask)
    mask = ndi.binary_fill_holes(lab == 1 + np.argmax(ndi.sum(mask, lab, range(1, n + 1))))
    mask = ndi.binary_opening(ndi.binary_closing(mask, iterations=4), iterations=5)
    mask[[0, -1]] = mask[:, [0, -1]] = False
    near = ndi.distance_transform_edt(~(mask & np.isfinite(d)), return_distances=False, return_indices=True)
    weight = mask.astype(float)

    def blur(z, s):
        return ndi.gaussian_filter(np.where(mask, z, 0), s) / np.maximum(ndi.gaussian_filter(weight, s), 1e-6)

    depth = blur(d[tuple(near)], r.get("smooth", 0.10) / GRID)
    top, edge = r.get("top", 1.3), r.get("edge", 0.45)
    # the whole form pressed hard, small form kept at each size, limited so a deep step does not eat the height
    lo, hi = np.percentile(depth[mask], (1, 99.8))
    f = np.clip((depth - lo) / (hi - lo), 0, 1) ** r.get("gamma", 0.8) * (top - edge) * r.get("whole", 1.0)
    for size, gain, limit in r["forms"]:
        f = f + gain * limit * np.tanh((depth - blur(depth, size / GRID)) / limit)
    lo, hi = np.percentile(f[mask], (r.get("floor", 2), 99.8))
    h = np.where(mask, edge + (top - edge) * (f - lo) / (hi - lo), edge)
    if keep:  # a cut edge turns away like hair does, no cliff
        e = np.clip(shapely.distance(pts, keep.buffer(0).exterior) / r.get("turn", 1.6), 0, 1)
        h = edge + (h - edge) * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1))
    h = np.clip(h, r.get("low", 0.3), top)
    c = max(find_contours(ndi.gaussian_filter(weight, 1.5), 0.5), key=len)
    o = Polygon(np.c_[g[0] + c[:, 1] * GRID, g[0] + c[:, 0] * GRID]).buffer(0).simplify(0.004)
    o = max(polygons(o), key=lambda a: a.area)
    if keep:
        o = max(polygons(o & keep), key=lambda a: a.area)
    walls = m3.Manifold.extrude(section(art_uv(o)), 9).translate((0, 0, -5))
    return heightfield(-g[::-1], g, -h[:, ::-1], WEB[1]) ^ walls, o


def main(argv):
    with open(argv[0], encoding="utf-8") as fh:
        r = json.load(fh)
    m, o = head(r)
    m = max(m.decompose(), key=lambda q: q.volume())
    out = os.path.join(ROOT, r["out"])
    write_stl(m, out + ".stl", header="Newton head: scan H. Wraunek, NHM Vienna, CC BY-NC, not for sale")
    with open(out + ".json", "w", encoding="utf-8") as fh:
        json.dump([[round(x, 3), round(y, 3)] for x, y in o.exterior.coords], fh)
    print(f"wrote {r['out']}.stl/.json, {m.volume():.1f} mm3")


if __name__ == "__main__":
    main(sys.argv[1:])

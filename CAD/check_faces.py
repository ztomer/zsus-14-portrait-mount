"""
Can the emblems' faces be printed, and are they the right way round? Judged on the recipes' outlines (CAD/emblems) and
on the STL files as they lie on the bed. How they sit in the bezel is CAD/build_emblem.py's and CAD/check_lock.py's.

Run (a venv with manifold3d, trimesh, scipy, shapely, networkx, rtree):   python3 CAD/check_faces.py

Each limit is shown red on a planted case in the same run.
"""

import json
import os
import sys

import manifold3d as m3
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.geometry import box as rect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_emblem import EMBLEMS, face, stl
from chin_spec import TILE_DEPTH
from emblem_brim import slice_at, to_trimesh
from emblem_face import (
    HOLD,
    LIFT,
    MIN,
    ROOT,
    column,
    letters,
    load_solid,
    narrowest,
    outline,
    polygons,
    put,
    recipe,
    relief,
)
from emblem_head import head
from emblem_lock import box, tile_back
from emblem_probe import vol
from gate_log import Gates

gate = Gates("face check")
CAP_ART = rect(-8.7, -8.7, 8.7, 8.7)
SQUARE = rect(-HOLD, -HOLD, HOLD, HOLD)
FREE = 1.0  # mm of hair that may stand past the tile with nothing beside it


def drawn(rec):
    return [p for p in rec["parts"] if "add" in p]


def strokes(name, rec):
    parts = drawn(rec)
    low = min(narrowest(outline(p)) for p in parts)
    ground = CAP_ART - shapely.union_all([outline(p) for p in parts])
    gap = narrowest(ground)
    gate(min(low, gap) >= MIN, f"{name}: narrowest stroke {low}, narrowest gap {gap} mm (at least {MIN})")
    for p in parts:
        if p.get("engrave"):
            cut = letters(p)
            a, b = narrowest(cut), narrowest(outline(p) - cut)
            gate(min(a, b) >= MIN, f"{name}: a ribbon's letters are cut {a} wide, walls between them {b} mm")


def seen(name):
    """The art as the viewer sees it, a little above the face (Newton: above the floor of its letters), read from the
    STL file as it lies on the bed. The emblem prints face up with its top toward -y, so its viewer has -x on the
    right."""
    z = TILE_DEPTH + (1.3 if name == "Newton" else 0.3)
    g = slice_at(to_trimesh(load_solid(stl(name))), z)
    return affinity.scale(g, -1, -1, origin=(0, 0))


def upright(name, g):
    """Each face has one thing on a side that everybody knows."""
    if name in ("Apple", "Pear"):  # the leaf is right of the middle, at the top
        x0, _, x1, _ = g.bounds
        return (g & rect(-9, 4.6, 9, 9)).centroid.x > (x0 + x1) / 2 + 0.3
    if name == "K":  # the straight back is at the left
        x0, y0, x1, y1 = g.bounds
        return (g & rect(x0, y0, x0 + 4, y1)).area > (g & rect(x1 - 4, y0, x1, y1)).area
    # the ribbons' drawn outline less the letters: NEWTON and 1687 read
    want = shapely.union_all([outline(p) - letters(p) for p in drawn(recipe("newton_b")) if p.get("engrave")])
    return (g & want).area > 0.9 * want.area


def handed():
    for name in ("Apple", "Pear", "K", "Newton"):
        g = seen(name)
        gate(upright(name, g), f"{name}: the right way round in the STL file")
        gate(upright(name, affinity.scale(g, -1, 1, origin=(0, 0))), f"{name} mirrored", planted=True)
    # the head's own path from a scan: a bust with a bump at the viewer's right of its nose
    import tempfile

    import trimesh

    def block(size, at):
        return trimesh.creation.box(size, trimesh.transformations.translation_matrix(at))

    bust = [block((8, 12, 6), (0, 0, 0)), block((2, 3, 5), (2.5, 3, 3)), block((1, 2, 7), (0, -2, 3))]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "bust.stl")
        trimesh.util.concatenate(bust).export(path)
        m, _ = head({"source": path, "yaw": 0, "scale": 1, "at": [0, 0, 0, 0, 0], "forms": [], "gamma": 1, "floor": 0})
    band = m ^ box(-9, 9, 1.8, 4.2, -9, 9)
    peak = (band ^ box(-9, 9, -9, 9, -9, band.bounding_box()[2] + 0.1)).bounding_box()
    x = -(peak[0] + peak[3]) / 2
    gate(x > 1.5, f"a scan's bump at the viewer's right lands at {x:+.1f}")
    gate(-x > 1.5, "the same scan mirrored", planted=True)


def refused(what, rel, onlay=False):
    try:
        put(tile_back(), rel, onlay)
    except AssertionError as e:
        gate(False, f"{what}: {e}", planted=True)
    else:
        gate(True, what, planted=True)


def newton():
    rec = recipe("newton_b")
    ribbons = [p for p in drawn(rec) if p.get("onlay")]
    behind = shapely.union_all([outline(p) for p in ribbons])
    with open(os.path.join(ROOT, "CAD", "assets", "newton", "head_newton.json"), encoding="utf-8") as fh:
        o = Polygon(json.load(fh))
    cut = [(column(letters(p), 5, -5 - p["floor"] - 0.02)) for p in ribbons if p.get("engrave")]

    def stands_in_letters(m):
        return sum(vol(m, c) for c in cut)

    v = stands_in_letters(face("Newton")[0])
    gate(v < 0.01, f"Newton: nothing stands in the letters ({v:.4f} mm3)")
    tall = m3.Manifold.extrude(m3.CrossSection([np.array(o.exterior.coords)[:-1] * (-1, 1)]), 2.05).translate(
        (0, 0, -1.6)
    )
    v = stands_in_letters(face("Newton")[0] + tall)
    gate(v < 0.01, f"a head 1.6 mm tall that is not cut off behind the ribbons: {v:.2f} mm3 in them", planted=True)

    def free(beside):
        out = o - SQUARE - beside
        return max([shapely.distance(Point(c), SQUARE) for q in polygons(out) for c in q.exterior.coords] or [0])

    gate(free(behind) < FREE, f"Newton: hair past the tile stands free by {free(behind):.2f} mm at most")
    gate(free(Polygon()) < FREE, f"the same hair without the ribbons: {free(Polygon()):.2f} mm", planted=True)
    shown = (o & SQUARE) - behind.buffer(-0.3)
    gate(narrowest(shown) >= MIN, f"Newton: narrowest part of the head's outline {narrowest(shown)} mm")
    gate(narrowest(shown | rect(6.5, 2, 8, 2.3)) >= MIN, "the head with a 0.3 mm lock of hair", planted=True)
    refused("ribbons that lie on the chin", relief(rec, lift=0), onlay=True)


def main():
    for name, (stem, _) in EMBLEMS.items():
        if name != "Cthulhu":
            strokes(name, recipe(stem))
    thin = Polygon([(0, 0), (5, 0), (5, 0.4), (0, 0.4)]) | rect(0, 0, 2, 5)
    gate(narrowest(thin) >= MIN, "a stroke 0.4 mm wide", planted=True)
    refused("art past the middle of the cap", box(-8, 8, -2, 2, -1, 0.4))
    refused("art deeper than the web", box(-2, 2, -2, 2, -1, 1.5))
    refused("a relief hanging lower than the lift", box(-12, 12, -2, 2, -1, 0.1 - LIFT), onlay=True)
    newton()
    handed()
    return gate.done()


if __name__ == "__main__":
    sys.exit(main())

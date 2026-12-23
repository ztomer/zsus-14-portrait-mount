"""
The chin's emblem tiles and the ring that locks them (v21.8) -- headless generator (Python + manifold3d).

The tile goes into the stepped window from the front (CAD/chin_spec.py), its 45-degree shoulder lands on the window's
45-degree seat, and a ring turned a quarter from behind, by hand through the open control bay, wedges it there
(CAD/emblem_lock.py). Swap emblems without taking the bezel off. Every tile is the same back plus its face, and prints
face up on its post with a tear-off brim that is part of the mesh (CAD/emblem_brim.py).

  python3 CAD/build_emblem.py                 the ring, the blank tile and the six emblems -> STLs/Part_B_Emblem*.stl
  python3 CAD/build_emblem.py Apple Ring      only these
  python3 CAD/build_emblem.py --seated        every emblem and the locked ring as they sit in the Lower, no brim ->
                                              CAD/build/seated_*.stl, for the figures and pictures
  python3 CAD/build_emblem.py --relief R.stl  your own relief, already in the tile frame, on the same back ->
                                              Part_B_Emblem_<R>.stl next to R (CAD/build_emblem_art.sh makes one)

Faces: the Cthulhu is depth-cast from a statue (CAD/make_relief.py), the head of the Newton from a scan
(CAD/emblem_head.py), the rest is our own drawing (CAD/emblems/*.json, CAD/emblem_face.py). CAD/check_lock.py gates
the mechanism, CAD/check_faces.py the faces, CAD/check_prints.py what the slicer makes of them.
"""

import os
import sys
from functools import cache

import manifold3d as m3
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_relief
from chin_spec import CHIN_PLATE, EMBLEM_WIN, TILE_DEPTH
from emblem_brim import brim
from emblem_face import LIFT, RELIEF_CAP, RELIEF_D, RIM, ROOT, load_solid, put, recipe, relief, tail_raised
from emblem_lock import CAP, box, flat, ring, tile_back
from emblem_probe import LOWER, seat_tile, tight, to_lower, turned, vol
from stl_io import write_stl

CTHULHU = os.path.join(ROOT, "CAD", "emblems", "cthulhu.json")
CTHULHU_RELIEF = os.path.join(ROOT, "CAD", "build", "cthulhu_relief.stl")
TAIL_FOOT = [(-5.2, 5.2, 7.6, 40.0)]  # the brim is left open where the tree under the tail stands (print frame)
EMBLEMS = {  # name -> (recipe in CAD/emblems, boxes the brim leaves open)
    "Cthulhu": ("cthulhu", TAIL_FOOT),
    "Apple": ("apple", ()),
    "Pear": ("pear", ()),
    "EyeBee": ("eyebee_a", ()),
    "K": ("k_a", ()),
    "Newton": ("newton_b", [(-40.0, 40.0, 8.4, 40.0), (-40.0, 40.0, -40.0, -8.4)]),
}
PRINTED = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, TILE_DEPTH]], float)  # face up, the post on the bed
SKIN = 0.40  # an onlay clears the chin's face by LIFT plus the shoulder's 0.05: probed this deep


@cache
def face(name):
    """The emblem's relief in the tile frame, and whether it leaves the tile."""
    stem = EMBLEMS[name][0]
    if stem == "cthulhu":
        if not os.path.exists(CTHULHU_RELIEF):
            make_relief.main([CTHULHU])
        return flat(tail_raised(flat(load_solid(CTHULHU_RELIEF)))), True
    rec = recipe(stem)
    return relief(rec), bool(rec.get("onlay"))


def tile(name="", **back):
    """An emblem without its brim, in the tile frame; "" is the blank."""
    t = tile_back(**back)
    if not name:
        return t
    rel, onlay = face(name)
    return joined(t, rel) if name == "Cthulhu" else put(t, rel, onlay)


def joined(t, rel):
    """A relief whose back lies ON the face (CAD/make_relief.py) joined to the tile. The two flat faces would leave flat
    shells of no volume, so inside the cap the relief first gets a copy of itself 0.05 mm deeper."""
    k = CAP - 0.1
    u = t + (rel + (rel ^ box(-k, k, -k, k, -LIFT, 1)).translate((0, 0, 0.05)))
    whole = max(u.decompose(), key=lambda p: p.volume())
    assert abs(u.volume() - whole.volume()) < 1e-3, "the relief is not joined to the tile"
    return whole


def with_brim(t, openings=()):
    p = flat(t.transform(PRINTED))
    return p + brim(p, openings)


def inlaid(relief):
    """A relief made as an inlay (CAD/make_relief.py) lies in a panel recessed behind the tile's rim."""
    p = RELIEF_CAP - RIM
    panel = box(-p, p, -p, p, -0.1, RELIEF_D)
    return (tile_back() - panel) + (relief ^ box(-p, p, -p, p, 0.0, RELIEF_D + 1.0))


def seat_gates(name, t, rel):
    """Against the real bezel (STLs/Part_B_Lower.stl), the centring ribs left out: they are made to be crushed."""
    fails = []

    def gate(ok, msg):
        print(f"{'OK  ' if ok else 'FAIL'} {name}: {msg}")
        fails.extend([] if ok else [msg])

    gate(abs(t.volume() - max(p.volume() for p in t.decompose())) < 1e-3, "one solid")
    crush = 8.15
    bare = t - (box(-9, 9, -9, 9, 1.9, 6.5) - box(-crush, crush, -crush, crush, 0, 9))
    s = bare.translate((0, 0, seat_tile(bare)))
    v = vol(s, LOWER)
    gate(v <= 0.01, f"seated in the Lower: overlap {v:.4f} mm3")
    v = vol(s.translate((0, 0, 0.1)), LOWER)
    gate(v > 0.01, f"pushed back 0.1 mm it meets a stop (overlap {v:.3f} mm3)")
    if rel is not None and rel.bounding_box()[2] < -0.01:
        win = EMBLEM_WIN / 2 + 0.3  # pocket + front chamfer
        window = m3.CrossSection.square((2 * win, 2 * win)).translate((-win, -win))
        foot = rel.project().offset(0.5, m3.JoinType.Round) - window
        if foot.area() > 0.5:
            got = vol(m3.Manifold.extrude(foot, 0.05), LOWER) / (foot.area() * 0.05)
            gate(got >= 0.98, f"flat chin face behind all that leaves the tile, and 0.5 mm round it: {got * 100:.1f} %")
            out = rel - box(-win, win, -win, win, -9, 9)
            hit = vol(out.translate((0, 0, SKIN)), LOWER)
            gate(hit > 0 and vol(out.translate((0, 0, 0.2)), LOWER) == 0, "it hangs 0.2 to 0.4 mm off the chin's face")
    return fails


def stl(what):
    return os.path.join(ROOT, "STLs", f"Part_B_Emblem{'' if what == 'Blank' else '_' + what}.stl")


def write(name, solid, out, credit=""):
    write_stl(solid, out, header=f"ZSUS v21 Part_B_Emblem {name}{credit}")
    b = solid.bounding_box()
    size = " x ".join(f"{b[k + 3] - b[k]:.1f}" for k in range(3))
    print(f"wrote {os.path.relpath(out, ROOT)}  {size} mm, {solid.volume() / 1000:.2f} cm3")


def seated():
    """For the figures (CAD/render_sections.py) and the pictures (CAD/render_views.py): in the Lower's own frame."""
    bare = tile_back(hole=-0.12)
    s = seat_tile(bare)
    parts = {name or "Blank": tile(name).translate((0, 0, s)) for name in ("", *EMBLEMS)}
    parts["Ring"] = turned(ring(), tight(bare.translate((0, 0, s)), ring()) - 0.05)
    for what, m in parts.items():
        write(what, to_lower(m), os.path.join(ROOT, "CAD", "build", f"seated_{what}.stl"), ", seated")


def main(argv):
    if argv == ["--seated"]:
        return seated()
    fails = []
    if "--relief" in argv:
        src = argv[argv.index("--relief") + 1]
        rel, stem = load_solid(os.path.abspath(src)), os.path.splitext(os.path.basename(src))[0]
        proud = rel.bounding_box()[2] < -0.01
        rel = flat(tail_raised(rel)) if proud else rel
        t = joined(tile_back(), rel) if proud else inlaid(rel)
        fails += seat_gates(stem, t, rel)
        if not fails:
            out = os.path.join(os.path.dirname(os.path.abspath(src)), f"Part_B_Emblem_{stem}.stl")
            write(stem, with_brim(t, TAIL_FOOT if proud else ()), out)
        sys.exit(f"emblem gate failed: {fails}" if fails else 0)
    for what in argv or ["Ring", "Blank", *EMBLEMS]:
        out = stl(what)
        if what == "Ring":  # it stands on its foot, wedge up
            write(what, ring().translate((0, 0, -CHIN_PLATE)), out)
            continue
        name = "" if what == "Blank" else what
        t = tile(name)
        bad = seat_gates(what, t, face(name)[0] if name else None)
        fails += bad
        if not bad:
            credit = "; head: scan H. Wraunek, NHM Vienna, CC BY-NC" if name == "Newton" else ""
            write(what, with_brim(t, EMBLEMS[name][1] if name else ()), out, credit)
    if fails:
        sys.exit(f"emblem gate failed: {fails}")


if __name__ == "__main__":
    main(sys.argv[1:])

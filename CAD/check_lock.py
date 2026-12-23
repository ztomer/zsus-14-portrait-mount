"""
Does the ring lock the emblem? Every step of the quarter turn, measured on the solids in the REAL Lower
(STLs/Part_B_Lower.stl), with the monitor behind it and with every printed face up to 0.1 mm off either way.

Run (a venv with manifold3d, trimesh, scipy, shapely):   python3 CAD/check_lock.py

Each limit is shown red on a planted case in the same run. Angles are degrees of turn from "lever to the left".
"""

import hashlib
import os
import sys

import manifold3d as m3
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_emblem import EMBLEMS, face, stl, tile, with_brim
from chin_spec import CHIN_PLATE
from emblem_lock import SEAT, WB, box, cap_and_post, flat, hand, ring, tile_back
from emblem_probe import (
    EPS,
    LOWER,
    MONITOR,
    ROOT,
    bisect,
    drop,
    foot_area,
    hook_area,
    seat_ring,
    seat_tile,
    tight,
    turned,
    vol,
)
from gate_log import Gates

LOWER_SHA = (
    "224fc40088554664e624d51ed73997fcc9aff1cc0595237f6ff2d5273c4f2705"  # printed and on the monitor: never rebuilt
)
CRUSH = -0.12  # the six centring ribs are made to be crushed: read the seat without them
DONE_UP = 19  # degrees a firm hand turns past first contact, measured on the owner's coupon
BAND = [(e, p) for e in (-0.1, 0.0, 0.1) for p in (-0.1, 0.0, 0.1)]  # the emblem's faces and the Lower's, mm off
BAY_WALL = LOWER ^ box(12, 20, -25, 16, 3.4, 30)
gate = Gates("lock check")


def seated(e=0.0, p=0.0, **back):
    """The blank tile as deep as it goes, and that depth."""
    s = seat_tile(tile_back(e, hole=CRUSH, **back), p)
    return tile_back(e, hole=CRUSH, **back).translate((0, 0, s)), s


def wall(c, start=0.0, span=170.0):
    """Turn at which the lever meets the bay's wall."""
    return bisect(lambda a: vol(BAY_WALL, turned(c, a)) > EPS, start, start + span)


def worst(solids, poses):
    return max(vol(s, c) for c in poses for s in solids)


def old_barbs():
    """The snap arms this lock replaced: two barbs 0.35 mm deep, 3.4 wide, behind the plate."""
    return box(-1.7, 1.7, 7.9, 8.55, CHIN_PLATE + 0.1, 4) + box(-1.7, 1.7, -8.55, -7.9, CHIN_PLATE + 0.1, 4)


def the_turn(t, c):
    th = tight(t, c)
    gate(50 < th < 110, f"the ring is tight after {th:.1f} deg; {th + DONE_UP:.0f} when done up by hand")
    loose = tight(seated(wb=WB + 0.1)[0], c)
    gate(abs(loose - th) < 1, f"hooks 0.1 mm further back: {loose - th:+.1f} deg", planted=True)
    held, stands = hook_area(t, turned(c, th)), foot_area(c)
    gate(held >= 20 and stands >= 20, f"it bears on {held:.0f} mm2 of hook and {stands:.0f} mm2 of plate")
    gate(vol(old_barbs().translate((0, 0, -0.35)), LOWER) / 0.35 >= 20, "the old snap arms' hold", planted=True)
    on = [turned(c, 0, z) for z in np.arange(0, 14, 0.25)]
    v = worst((t, LOWER, MONITOR), on)
    gate(v < 0.002, f"straight on, lever to the left: most overlap {v:.4f} mm3")
    way = [turned(c, a) for a in np.arange(0, th - 0.5, 1)]
    v = worst((t, LOWER, MONITOR), way)
    gate(v < 0.002, f"turned until tight: most overlap with emblem, Lower and monitor {v:.4f} mm3")
    gate(worst((MONITOR.translate((0, -0.4, 0)),), way) < 0.002, "the monitor 0.4 mm lower", planted=True)
    gate(vol(t, turned(c, th + 20)) < 0.002, "20 deg past tight", planted=True)
    w = wall(c)
    gate(w > th + DONE_UP + 15, f"the lever meets the bay's wall {w - th - DONE_UP:.0f} deg past done up")
    ends = bisect(lambda a: vol(t.translate((0, 0, -0.2)), turned(c, a)) < EPS, th + 30, 200)
    gate(ends - w >= 20, f"turned that far the hooks still hold: they let go {ends - w:.0f} deg later")
    gate(ends - wall(ring(with_lever=False)) >= 20, "a ring with no lever to meet the wall", planted=True)
    gate(vol(t, turned(c, -8)) > 0.05, "turned the wrong way it stops at the hooks")
    return th


def the_band():
    for p in (-0.1, 0.1):
        for e in (-0.1, 0.1):
            t, _ = seated(e, p)
            c = ring(e)
            c = c.translate((0, 0, seat_ring(c, p)))
            a, w = tight(t, c), wall(c)
            v = max(vol(t, c), vol(MONITOR, turned(c, a)))
            gate(
                v < 0.002 and a + DONE_UP < min(w, 160),
                f"faces {e:+.1f}, Lower {p:+.1f}: tight at {a:.0f}, wall at {w:.0f}",
            )
    for e in (-0.15, 0.15):
        t, _ = seated(e)
        a = tight(t, ring(e).translate((0, 0, seat_ring(ring(e)))))
        gate(a < 140, f"faces {e:+.2f}: tight at {a:.0f}")


def one_way_only(t, c):
    """Where the ring goes on when pressed on with a loose hand at each angle, right way up and upside down."""
    bare = ring(with_lever=False)
    flipped = bare.rotate((180, 0, 0)).translate((0, 0, 13.6))
    plain = flat(hand(cap_and_post(0.0, SEAT, WB)))  # the first coupon: hooks, and no ribs to guide the ring

    def places(tile, r, step=4):
        return [a for a in range(-180, 180, step) if drop(tile, r, a, let=1.0) == 0]

    def width(found, step=4):
        near = [a for a in found if abs(a) <= 60]
        return max(near) - min(near) + step if near else 0

    good = places(t, bare)
    gate(good and max(map(abs, good)) <= 60, "it goes on near lever-left and nowhere else")
    gate(width(good) >= 40, f"it finds its place from anywhere in {width(good)} deg ({min(good)} to {max(good)})")
    gate(not places(t, flipped), "upside down it goes on nowhere")
    twin = places(plain, ring(with_lever=False, key=0))
    gate(width(twin) >= 40, f"without the ribs, from anywhere in {width(twin)} deg", planted=True)
    gate(max(map(abs, twin)) <= 60, "without the ribs, only near lever-left", planted=True)
    th = tight(t, c)
    for q in (90, 180, 270):
        hit = worst((LOWER, MONITOR), [turned(c, q, z) for z in np.arange(0, 14, 0.5)])
        room = wall(c, q, 90.0) - q if hit < 0.01 else 0.0
        gate(room < th, f"emblem put in turned by {q}: it cannot be locked ({room:.0f} of {th:.0f} deg)")
    gate(wall(c) < th, "the emblem the right way up: it can", planted=True)


def shoulder_first():
    """What hangs over the chin must never land before the shoulder does, or the seat is not the seat."""

    def lands(name, lift=None):
        rel = face(name)[0] if lift is None else face(name)[0].translate((0, 0, lift))
        out = rel - box(-9.2, 9.2, -9.2, 9.2, -5, 5)
        return bisect(lambda d: vol(out.translate((0, 0, d)), LOWER) > EPS, -1.0, 1.5)

    for name in ("Cthulhu", "Newton"):
        g = lands(name)
        left = {(e, p): g - seated(e, p)[1] for e, p in BAND}
        gate(
            min(left.values()) > 0.02,
            f"{name}: the shoulder lands first by {min(left.values()):.2f} mm at the worst fit",
        )
        g = lands(name, 0.30)
        flat = min(g - seated(e, p, seat=9.95)[1] for e, p in BAND)
        gate(flat > 0.02, f"{name} lying on the chin, shoulder at 9.95: {flat:+.2f} mm", planted=True)
    sinks = [seated(e, p)[1] for e, p in BAND]
    gate(max(map(abs, sinks)) < 0.35, f"the face ends {min(sinks):+.2f} to {max(sinks):+.2f} mm from flush")


def the_files():
    """The STL files are what the generators make, and the bezel is the one that was printed."""

    def off(what, solid):
        got = read(stl(what))
        return (got - solid).volume() + (solid - got).volume()

    made = {"Ring": ring().translate((0, 0, -CHIN_PLATE)), "Blank": with_brim(tile())}
    made |= {name: with_brim(tile(name), openings) for name, (_, openings) in EMBLEMS.items()}
    for what, solid in made.items():
        d = off(what, solid)
        gate(d < 0.3, f"{os.path.basename(stl(what))} is what CAD/build_emblem.py makes ({d:.3f} mm3 apart)")
    gate(off("Blank", tile_back()) < 0.3, "the blank without its brim", planted=True)
    with open(os.path.join(ROOT, "STLs", "Part_B_Lower.stl"), "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    gate(sha == LOWER_SHA, "STLs/Part_B_Lower.stl is the bezel that was printed")


def read(path):
    t = trimesh.load(path)
    return m3.Manifold(
        m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32))
    )


def main():
    t, s = seated()
    c = ring()
    v = vol(t, LOWER) + vol(t, MONITOR)
    gate(v < 0.01, f"the emblem seated: {v:.4f} mm3 in the Lower or the monitor, {s:+.3f} mm from flush")
    gate(vol(t.translate((0, 0, 0.1)), LOWER) > 0.01, "0.1 mm deeper it meets the seat")
    v = max(vol(t.translate((0, 0, -z)), LOWER) for z in np.arange(0, 16, 0.5))
    gate(v < 0.01, f"it goes in from the front: most overlap on the way {v:.4f} mm3")
    gate(c.bounding_box()[5] < 18.6 and t.bounding_box()[5] < 18.6, "emblem and ring stay inside the bay")
    the_turn(t, c)
    the_band()
    one_way_only(t, c)
    shoulder_first()
    the_files()
    return gate.done()


if __name__ == "__main__":
    sys.exit(main())

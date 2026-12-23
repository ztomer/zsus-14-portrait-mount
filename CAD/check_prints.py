"""
The main print file judged from the G-code its slice makes: does every small part stay on the bed, does support stand
only where a part asks for it, and do the slow speeds and thin layers stay on the emblems.

Run (a venv with shapely, and Bambu Studio; $GOH_DIR for gates_of_heck's CAD layer):
      python3 CAD/check_prints.py [--keep DIR]     DIR keeps each plate's G-code, for CAD/draw_prints.py

Every limit is shown red on a planted case in the same run, or the run fails: an emblem without its brim must read as
fallen, a bezel plate must fail the emblems' speeds, an emblem plate the bezel's, a plate with trees the "no support".
"""

import collections
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GOH = os.environ.get("GOH_DIR", os.path.expanduser("~/Projects/gates_of_heck"))
sys.path[:0] = [HERE, os.path.join(GOH, "checks")]
import cad_bambu  # noqa: E402  (gates_of_heck's CAD layer)
from print_gcode import NEED, hold, layers, speeds, wall_widths  # noqa: E402

EMBLEMS, BEZEL = (5, 6, 7), (3, 4)
APART = 2.0  # mm between two parts' first layers
STOCK = {
    "first": 105,
    "Outer wall": 159,
    "Inner wall": 147,
    "Sparse infill": 147,
}  # as v21.7.1; the filament's flow caps it
SLOW = {"Outer wall": 60, "Inner wall": 80, "Sparse infill": 80, "Internal solid infill": 80, "Top surface": 60}
AIR = 1.0  # mm2: an island larger than this that starts on nothing

fails = []


def gate(ok, msg, planted=False):
    """A planted case must be refused: it is right when `ok` is false."""
    good = ok != planted
    print(f"{'OK  ' if good else 'FAIL'} {'planted, refused: ' if planted else ''}{msg}", flush=True)
    if not good:
        fails.append(msg)


def slow(sp):
    """The emblems' speeds: every feature at or under the owner's print, its first layer at or under 30 mm/s."""
    first = max(v for (one, _), c in sp.items() if one for v in c)
    return first <= 30 and all(max(sp.get((False, f), {0: 0})) <= v for f, v in SLOW.items())


def stock(sp):
    """The bezel's speeds: what the system process and the filament's flow limit give, nothing slower asked for."""
    first = max(v for (one, _), c in sp.items() if one for v in c)
    return first == STOCK["first"] and all(max(sp[(False, f)]) >= STOCK[f] for f in list(STOCK)[1:])


def heights(by_layer):
    """The layer heights that carry at least a twentieth of a part's lines (support has heights of its own)."""
    c = collections.Counter(round(h, 2) for v in by_layer.values() for f, _, h, _ in v if not f.startswith("Support"))
    return {h for h, n in c.items() if n > sum(c.values()) / 20}


def finer(presets):
    """The tile's layers against the ring's: thinner on the tile, the wedge faces cannot catch step on step."""
    return float(presets["TILE"]["layer_height"]) <= 0.16 < float(presets["RING"]["layer_height"])


def nearest(parts):
    d = [a["outline"].distance(b["outline"]) for i, a in enumerate(parts) for b in parts[:i]]
    return min(d, default=99.0)


def main(argv):
    with open(os.path.join(HERE, "layout.json")) as fh:
        lay = json.load(fh)
    with tempfile.TemporaryDirectory() as tmp:
        z, _, _ = cad_bambu._slice(lay, os.path.join(ROOT, lay["out_3mf"]), tmp)
        text = {int(n): z.read(f"Metadata/plate_{n}.gcode").decode(errors="ignore") for n in lay["plates"]}
    if "--keep" in argv:
        out = argv[argv.index("--keep") + 1]
        os.makedirs(out, exist_ok=True)
        for n, t in text.items():
            with open(os.path.join(out, f"plate_{n}.gcode"), "w") as fh:
                fh.write(t)
    on = {n: [o for o in lay["objects"] if o["plate"] == n] for n in text}
    laid = {n: layers(text[n]) for n in (2, *BEZEL, *EMBLEMS)}
    parts = {}
    for n in (2, *EMBLEMS):
        parts[n], air = hold(laid[n])
        for p in parts[n]:
            o = min(on[n], key=lambda q, at=p["at"]: abs(q["centre"][0] - at[0]) + abs(q["centre"][1] - at[1]))
            p["name"] = o["name"]
        names = sorted(p["name"] for p in parts[n])
        gate(names == sorted(o["name"] for o in on[n]), f"plate {n}: {len(names)} separate parts stand on the bed")
        apart = nearest(parts[n])
        gate(apart >= APART, f"plate {n}: no brim meets a neighbour's (nearest {apart:.1f} mm)")
        for p in parts[n]:
            if p["name"].startswith("Part_B_Emblem") and not p["name"].endswith("Ring"):
                gate(p["push"] >= NEED, f"{p['name']}: a push of {p['push']} g lifts it (at least {NEED})")
        big = [a for a in air if a[1] > AIR]
        gate(not big, f"plate {n}: nothing larger than {AIR} mm2 starts on air ({len(air)} smaller) {big}")
    bare, _ = hold(laid[5], brim=False)
    gate(bare[0]["push"] >= NEED, f"Cthulhu without its brim: {bare[0]['push']} g", planted=True)
    wide = [{"outline": p["outline"].buffer(4.0)} for p in parts[6]]
    gate(nearest(wide) >= APART, "plate 6 with brims 4 mm wider", planted=True)

    for n, t in text.items():
        asks = any(o.get("support_regions") or o.get("support_regions_json") for o in on[n])
        k = len(re.findall(r"^; FEATURE: Support", t, re.MULTILINE))
        gate(bool(k) == asks, f"plate {n}: {'support as asked' if asks else 'no support, none asked'} ({k} runs)")
        gate("; enable_support = 1\n" in t, f"plate {n}: the project's support switch reads on")
        gate(changed(t) >= set(lay["process_overrides"]), f"plate {n}: named as changed from the system's process")
    gate(not re.search(r"^; FEATURE: Support", text[5], re.MULTILINE), "plate 5 as a plate without support", True)

    sp = {n: speeds(text[n]) for n in (*BEZEL, *EMBLEMS)}
    for n in EMBLEMS:
        gate(slow(sp[n]), f"plate {n}: the emblem's slow speeds and first layer")
        gate(heights(laid[n]) == {0.08}, f"plate {n}: layers {sorted(heights(laid[n]))}")
        gate("\nM201 X3000 Y3000" in text[n], f"plate {n}: acceleration held to 3000")
    for n in BEZEL:
        gate(stock(sp[n]), f"plate {n}: the bezel's own speeds")
        gate(heights(laid[n]) == {0.2}, f"plate {n}: layers {sorted(heights(laid[n]))}")
        gate(not re.search(r"^M220 S(?!100\b)|^M201 X3000", text[n], re.MULTILINE), f"plate {n}: no slow start")
    gate(slow(sp[3]), "the bezel's speeds as an emblem's", planted=True)
    gate(stock(sp[5]), "an emblem's speeds as the bezel's", planted=True)
    for n, many in ((5, False), (6, True), (7, True)):
        w = wall_widths(text[n])
        gate((w > 50) == many, f"plate {n}: {'arachne' if many else 'classic'} walls ({w} widths)")
    gate(finer(lay["presets"]), "the blank tile's layers are thinner than the ring's")
    same = dict(lay["presets"], TILE=lay["presets"]["RING"])
    gate(finer(same), "tile and ring both in 0.20 layers", planted=True)
    print("print check " + ("passed" if not fails else f"failed: {fails}"))
    return bool(fails)


def changed(text):
    """The keys the project itself lists as changed: Bambu Studio's window ignores a key it does not name."""
    row = re.search(r"^; different_settings_to_system = (.*)$", text, re.MULTILINE)
    return set(row.group(1).split(";")) if row else set()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

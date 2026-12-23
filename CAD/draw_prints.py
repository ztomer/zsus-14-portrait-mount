"""
Pictures of what the emblem plates print, drawn from their G-code, so that the brims and the supports are in them.

Run (a venv with shapely, matplotlib and pillow):
      python3 CAD/check_prints.py --keep DIR         the plates' G-code
      python3 CAD/draw_prints.py DIR OUT_DIR         plate_5.png, plate_6.png, plate_7.png, emblems_overview.png
"""

import json
import os
import sys

import matplotlib as mpl
import numpy as np
from PIL import Image, ImageDraw

mpl.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from print_gcode import layers  # noqa: E402

PLATES = (5, 6, 7)
SUPPORT, BRIM, PART = (0.12, 0.62, 0.33), (0.60, 0.65, 0.71), (0.88, 0.44, 0.25)
HALF, PX = 20.0, 26  # mm shown each way from the part's middle; pixels per mm
TITLE = {"Cthulhu": "Cthulhu", "Apple": "apple", "Pear": "pear", "EyeBee": "eye and bee", "K": "K", "Newton": "Newton"}


def near(by_layer, centre, r=HALF):
    """The lines of one part, moved to its own middle."""
    out = []
    for z, lines in by_layer.items():
        for f, w, _, p in lines:
            q = np.array(p) - centre
            if np.abs(q).max() < r:
                out.append((z, f.startswith("Support"), f, w, q))
    return out


def from_above(lines):
    """Every line where it lies, higher ones brighter: the face as printed, turned half round to stand upright."""
    n = int(2 * HALF * PX)
    img = Image.new("RGB", (n, n), "white")
    pen = ImageDraw.Draw(img)
    top = max(z for z, *_ in lines)
    for z, sup, _, w, q in lines:
        t = max(0.0, min(1.0, (z - (top - 2.6)) / 2.6)) if z > 1 else 0.0
        colour = SUPPORT if sup else (BRIM if z < 0.6 else tuple(c * (0.35 + 0.65 * t) for c in (0.98, 0.95, 0.90)))
        points = [((HALF - x) * PX, (HALF + y) * PX) for x, y in q]
        pen.line(points, fill=tuple(int(255 * c) for c in colour), width=max(1, round(w * PX * 1.05)), joint="curve")
    return img


def from_side(ax, lines, el, az):
    walls = ("Outer wall", "Overhang wall")
    kept = [(z, sup, q) for z, sup, f, _, q in lines if sup or f in walls or z < 0.6]
    seg = [np.column_stack([q, np.full(len(q), z)]) for z, _, q in kept]
    colour = [SUPPORT if sup else BRIM if z < 0.6 else PART for z, sup, _ in kept]
    ax.add_collection3d(Line3DCollection(seg, colors=colour, linewidths=0.7))
    ax.view_init(el, az)
    ax.set(xlim=(-18, 18), ylim=(-18, 18), zlim=(0, 16))
    ax.set_box_aspect((36, 36, 16), zoom=1.45)
    ax.set_axis_off()


def main(argv):
    src, dst = argv
    os.makedirs(dst, exist_ok=True)
    with open(os.path.join(HERE, "layout.json")) as fh:
        lay = json.load(fh)
    faces = []
    for n in PLATES:
        with open(os.path.join(src, f"plate_{n}.gcode")) as fh:
            by_layer = layers(fh.read())
        objects = [o for o in lay["objects"] if o["plate"] == n]
        many = len(objects) > 1
        fig = plt.figure(figsize=(15, 5.2 * len(objects)))
        for k, o in enumerate(objects):
            name = TITLE[o["name"].rsplit("_", 1)[1]]
            lines = near(by_layer, np.array(o["centre"]), 17.9 if many else HALF)
            face = from_above(lines)
            faces.append((name, face))
            ax = fig.add_subplot(len(objects), 3, 3 * k + 1)
            ax.imshow(face)
            ax.set_axis_off()
            ax.set_title(f"{name}, from above", fontsize=15)
            for j, (what, el, az) in enumerate((("from the side", 14, 205), ("from below", -14, 240))):
                ax = fig.add_subplot(len(objects), 3, 3 * k + 2 + j, projection="3d")
                from_side(ax, lines, el, az)
                ax.set_title(f"{name}, {what}", fontsize=15)
        trees = any(o.get("support_regions") for o in objects)
        note = "green: support, pulled out after printing" if trees else "no support"
        fig.suptitle(f"Plate {n}. Grey: the tear-off brim; {note}", fontsize=17)
        fig.tight_layout(rect=(0, 0, 1, 0.97))
        fig.savefig(os.path.join(dst, f"plate_{n}.png"), dpi=80)
        plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(15, 10.8))
    for ax, (name, face) in zip(axes.flat, faces, strict=True):
        ax.imshow(face)
        ax.set_axis_off()
        ax.set_title(name, fontsize=17)
    fig.suptitle("The six emblems as they print (grey: tear-off brim, green: support)", fontsize=18)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(dst, "emblems_overview.png"), dpi=80)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

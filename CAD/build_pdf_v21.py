"""
Build ZSUS_v21_Assembly_Instructions.pdf from the README, so there is one set of instructions: everything from its title
to "For designers and developers", then a page of part sizes and settings for people who use another slicer. The sizes
are read from STLs/. The build stops if the README's print times and weights are not those of the last slice
(CAD/renders/slice_report.json). Needs pymupdf and markdown.

    build_pdf_v21.py            build the guide
    build_pdf_v21.py --check    refuse a guide built from another README, or README times that are not the slice's
"""

import hashlib
import json
import os
import re
import struct
import sys

import markdown
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ZSUS_v21_Assembly_Instructions.pdf")
WEB = "https://github.com/ztomer/zsus-14-portrait-mount/blob/main/"
END = "## For designers and developers"
IMAGE_SCALE = 0.56  # README pixels to PDF points: step 4 with its picture stays on one page
NEW_PAGE = (
    "Tools",
    "2. Print the rest",
    "3. Tape on the mount",
    "4. Assemble the bezel",
    "Bolts",
    "If something does not fit",
)

SLOW = "0.08 mm layers, 3 walls, 100%, slow"
BEZEL = "0.20 mm layers, 3 walls, 15% gyroid"
PARTS = [
    (1, "Part_A_Test", "0.16 mm layers, 5 walls, 40% gyroid, brim"),
    (1, "Part_B_FitGauge", BEZEL),
    (1, "Part_B_SeamTest_Upper", BEZEL),
    (1, "Part_B_SeamTest_Lower", BEZEL),
    (2, "Part_A_Mount", "0.16 mm layers, 5 walls, 40% gyroid"),
    (2, "Part_B_Emblem", "0.16 mm layers, 3 walls, 100%"),
    (2, "Part_B_Emblem_Ring", "0.20 mm layers, 4 walls"),
    (2, "Part_B_LED", "0.16 mm layers, 3 walls, 100%"),
    (3, "Part_B_Lower", BEZEL + ", no brim, supports"),
    (4, "Part_B_Upper", BEZEL + ", no brim, supports"),
    (5, "Part_B_Emblem_Cthulhu", SLOW + ", support under the tail"),
    (6, "Part_B_Emblem_Apple", SLOW),
    (6, "Part_B_Emblem_Pear", SLOW),
    (6, "Part_B_Emblem_EyeBee", SLOW),
    (6, "Part_B_Emblem_K", SLOW),
    (7, "Part_B_Emblem_Newton", SLOW + ", support under the ribbons"),
]


def stl_size(name):
    with open(os.path.join(ROOT, "STLs", name + ".stl"), "rb") as fh:
        d = fh.read()
    n = struct.unpack("<I", d[80:84])[0]
    pts = [struct.unpack_from("<3f", d, 96 + 50 * i + 12 * k) for i in range(n) for k in range(3)]
    return " x ".join(f"{max(c) - min(c):.1f}" for c in zip(*pts, strict=True)) + " mm"


def builder_text():
    """The README's part for the person who builds it, and the hash the guide carries."""
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    if END not in text:
        raise SystemExit(f"x README.md has no {END!r}: the guide ends there")
    text = text[: text.index(END)]
    return text, hashlib.sha256(text.encode()).hexdigest()


def wrong_times(text):
    """The README's plate rows that are not what the slicer measured; an empty list is a pass."""
    with open(os.path.join(ROOT, "CAD", "renders", "slice_report.json"), encoding="utf-8") as fh:
        plates = json.load(fh)["plates"]
    said = {int(p): (h, g) for p, h, g in re.findall(r"^\| (\d) \|.*\| ([\d.]+) h \| (\d+) g \|$", text, re.MULTILINE)}
    wrong = []
    for p in plates:
        want = (f"{p['hours']:.1f}", f"{p['grams']:.0f}")
        if p["plate"] <= 4 and said.get(p["plate"]) != want:
            wrong.append(f"plate {p['plate']}: README {said.get(p['plate'])}, slice {want}")
    emblem = [p for p in plates if p["plate"] > 4]
    hours, grams = [p["hours"] for p in emblem], [p["grams"] for p in emblem]
    row = f"{min(hours):.1f} to {max(hours):.1f} h | {min(grams):.0f} to {max(grams):.0f} g"
    if row not in text:
        wrong.append(f"emblem plates: the README does not say {row!r}")
    return wrong


def to_html(text):
    text = re.sub(r"\*\*Contents:\*\*.*?\n\n", "", text, flags=re.DOTALL)
    html = markdown.markdown(text, extensions=["tables", "sane_lists"])
    for title in NEW_PAGE:
        html, n = re.subn(rf"<(h[23])>{re.escape(title)}<", rf'<\1 class="page">{title}<', html)
        if n != 1:
            raise SystemExit(f"x README.md has {n} headings {title!r}: the guide starts a page there")
    html = re.sub(r"</?picture>|<source [^>]*>", "", html)
    html = re.sub(r'width="(\d+)"', lambda m: f'width="{int(m[1]) * IMAGE_SCALE:.0f}"', html)
    html = re.sub(r'<a href="#[^"]*">(.*?)</a>', r"\1", html)
    html = re.sub(r'href="(?!https?:)([^"]+)"', rf'href="{WEB}\1"', html)
    rows = "".join(f"<tr><td>{p}</td><td>{n}</td><td>{stl_size(n)}</td><td>{s}</td></tr>" for p, n, s in PARTS)
    return (
        html
        + '<h2 class="page">Part sizes and settings</h2><p>Only needed if you do not use the Bambu Studio project. '
        + "The size of an emblem includes the brim that tears off.</p><table><tr><th>Plate</th><th>File in STLs/</th>"
        + f"<th>Size</th><th>Settings</th></tr>{rows}</table>"
    )


CSS = """
* { font-family: sans-serif; }
body { font-size: 10pt; color: #222; line-height: 1.35; }
h1 { font-size: 19pt; margin: 0 0 4pt 0; }
h2 { font-size: 14pt; margin: 14pt 0 4pt 0; border-bottom: 1px solid #999; page-break-after: avoid; }
.page { page-break-before: always; }
h3 { font-size: 11pt; margin: 9pt 0 2pt 0; page-break-after: avoid; }
p { margin: 4pt 0; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0; }
tr { page-break-inside: avoid; }
th { text-align: left; background-color: #eceae4; }
th, td { border: 1px solid #bbb; padding: 3pt 5pt; font-size: 9pt; }
code { font-family: monospace; font-size: 8.5pt; }
ul, ol { margin: 3pt 0 3pt 16pt; }
li { margin: 2pt 0; }
"""


def build(text, digest):
    archive = pymupdf.Archive(ROOT)
    story = pymupdf.Story(html=to_html(text), user_css=CSS, archive=archive)
    page = pymupdf.paper_rect("letter")
    where = pymupdf.Rect(page.x0 + 40, page.y0 + 40, page.x1 - 40, page.y1 - 50)
    tmp = OUT + ".tmp"
    writer = pymupdf.DocumentWriter(tmp)
    more = 1
    while more:
        dev = writer.begin_page(page)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
    writer.close()
    with pymupdf.open(tmp) as doc:
        for i, p in enumerate(doc, 1):
            p.insert_text((page.x1 - 90, page.y1 - 26), f"page {i} of {len(doc)}", fontsize=8, color=(0.4, 0.4, 0.4))
        title = text.splitlines()[0].lstrip("# ")
        doc.set_metadata({"title": title, "keywords": f"readme-sha256:{digest}"})
        doc.save(OUT, garbage=4, deflate=True)
        pages = len(doc)
    os.remove(tmp)
    print(f"wrote {OUT} ({pages} pages)")


def check(text, digest):
    """Prove the two readings on a changed README, then judge the real one."""
    if not wrong_times(text.replace(" h | ", "9 h | ")):
        raise SystemExit("x the check of the print times passes a README with wrong ones")
    with pymupdf.open(OUT) as doc:
        kept = doc.metadata["keywords"].removeprefix("readme-sha256:")
    if kept != digest:
        raise SystemExit(
            "x the PDF guide was built from another README: run CAD/build_pdf_v21.py (see CAD/build_all.sh)"
        )
    print("ok: the PDF guide is this README's, and its print times are the last slice's")


if __name__ == "__main__":
    TEXT, DIGEST = builder_text()
    if WRONG := wrong_times(TEXT):
        raise SystemExit("x the README's print times are not the last slice's:\n  " + "\n  ".join(WRONG))
    if "--check" in sys.argv[1:]:
        check(TEXT, DIGEST)
    else:
        build(TEXT, DIGEST)

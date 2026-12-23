"""
Build ZSUS_v21_Complete_P1S_PLA.3mf (Bambu Studio project) from STLs/ and CAD/layout.json, and prove it by slicing
every plate.

Run:  python3 CAD/build_3mf_v21.py                  (needs Bambu Studio and gates_of_heck: $GOH_DIR, default
                                                     ~/Projects/gates_of_heck)
      python3 CAD/build_3mf_v21.py --emblem X.stl   one-plate project for an emblem tile with its brim
                                                     (CAD/build_emblem.py --relief), written next to X.stl

The plates, per-object settings, support regions and what the slice must show are data, in CAD/layout.json. The build,
the slice and its gates are gates_of_heck's CAD layer (checks/cad_bambu.py), the same code the push gate runs
(gates/cad_gate.sh): any slicing warning, a support request the G-code does not honour, support missing under a region
the generator named (STLs/Part_B_supports.json) or far from all of them, the wrong nozzle or bed, open-air travel over
its cap.

  plate 1  Fit tests (print first)   Part_A_Test (collar + ball), Part_B_FitGauge (monitor side channels), seam test
  plate 2  Part A mount + accents     Part_A_Mount, Part_B_Emblem (blank tile), Part_B_Emblem_Ring (locks any tile), LED
  plate 3  Part B lower bezel         tree supports under the thick-side back boss
  plate 4  Part B upper bezel         the same, and in the left lap corner
  plate 5  Cthulhu emblem             CC BY; tree support under the tail
  plate 6  apple, pear, eye and bee, K emblems   no supports
  plate 7  Newton emblem              CC BY-NC, not for sale; tree supports under the ribbons

The emblems print slowly, as the owner's Cthulhu did. Bambu Studio takes their layer height, walls and speeds per
object, but not the first layer's speed, the acceleration or the travel speed: those are the plate's, so `slow_start`
writes them as the plate's own layer G-code (what the preview slider's "add custom G-code" makes). The other plates are
untouched. CAD/check_prints.py reads all of it back from the sliced G-code.
"""

import json
import os
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GOH = os.environ.get("GOH_DIR", os.path.expanduser("~/Projects/gates_of_heck"))
sys.path.insert(0, os.path.join(GOH, "checks"))
from cad_bambu import build, verify  # noqa: E402  (gates_of_heck's CAD layer)
from cad_project import LayoutError  # noqa: E402

LAYOUT = os.path.join(HERE, "layout.json")


def slow_start(path, slow):
    """Layer G-code for the plates in `slow` ({"plates", "first_layer": [..], "then": [..]}, top_z in mm)."""

    def layer(top_z, lines):
        code = "&#10;".join(lines)
        return f'<layer top_z="{top_z}" type="4" extruder="1" color="" extra="{code}" gcode="{code}"/>'

    rows = [layer(slow["top_z"][0], slow["first_layer"]), layer(slow["top_z"][1], slow["then"])]
    plates = [
        "\n".join(["<plate>", f'<plate_info id="{n}"/>', *rows, '<mode value="SingleExtruder"/>', "</plate>"])
        for n in slow["plates"]
    ]
    body = ["<custom_gcodes_per_layer>", *plates, "</custom_gcodes_per_layer>", ""]
    entry = zipfile.ZipInfo("Metadata/custom_gcode_per_layer.xml", (1980, 1, 1, 0, 0, 0))
    with zipfile.ZipFile(path, "a", zipfile.ZIP_DEFLATED) as z:
        z.writestr(entry, "\n".join(['<?xml version="1.0" encoding="utf-8"?>', *body]), zipfile.ZIP_DEFLATED)


def emblem_layout(lay, stl):
    """One plate, one tile with its brim. What leaves the 17.8 mm cap (an onlay) gets the slicer's own tree supports."""
    name = os.path.splitext(os.path.basename(stl))[0]
    with open(stl, "rb") as fh:
        (n,) = struct.unpack("<I", fh.read(84)[80:])
        points = [struct.unpack("<12f", fh.read(50)[:48])[3:] for _ in range(n)]
    above = [q[k : k + 3] for q in points for k in (0, 3, 6) if q[k + 2] > 1.0]  # clear of the brim
    onlay = max(max(v[a] for v in above) - min(v[a] for v in above) for a in (0, 1)) > 18.05
    settings = dict(lay["presets"]["FACE"])
    if onlay:
        settings.update(enable_support="1", support_type="tree(auto)", support_on_build_plate_only="1")
    obj = {"name": name, "stl": os.path.basename(stl), "plate": 1, "centre": [128.0, 128.0], "preset": "FACE"}
    return dict(
        lay,
        plates={"1": f"1 {name} (0.08 mm)"},
        presets={"FACE": settings},
        objects=[obj],
        air_travel={},
        slow_start=dict(lay["slow_start"], plates=[1]),
        out_3mf=name + "_P1S_PLA.3mf",
        report=name + "_slice_report.json",
    )


def main(argv):
    with open(LAYOUT) as fh:
        lay = json.load(fh)
    root = out_dir = ROOT
    if argv[:1] == ["--emblem"]:
        stl = os.path.abspath(argv[1])
        lay, root = emblem_layout(lay, stl), os.path.dirname(stl)
        out_dir = root
    try:
        path, tmp, names, placed = build(lay, root, out_dir)
        slow_start(path, lay["slow_start"])
        rep, fails = verify(lay, path, tmp, names, placed)
    except (OSError, LayoutError) as e:
        print(f"x {e}")
        return 2
    report = os.path.join(out_dir, lay["report"])
    with open(report, "w") as fh:
        json.dump(rep, fh, indent=1)
    for f in fails:
        print(f"x {f}")
    if fails:
        return 1
    print(f"all {len(rep['plates'])} plates sliced; report in {os.path.relpath(report, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env bash
# Rebuild every deliverable from source, gating each step:
#   STLs/*.stl, ZSUS_v21_Complete_P1S_PLA.3mf (sliced to verify), CAD/renders/*, ZSUS_v21_Assembly_Instructions.pdf,
#   docs/images/* (README pictures)
# Needs: uv (Python deps are fetched per run), Blender >= 4.5 (MANIFOLD boolean solver), Bambu Studio, and
# gates_of_heck at $GOH_DIR (its CAD layer: checks/cad_mesh.py, cad_strain.py, cad_bambu.py).
set -euo pipefail
cd "$(dirname "$0")/.."

PY=(uv run --quiet --no-project --python 3.14 --with manifold3d --with trimesh --with numpy --with scipy
    --with rtree --with shapely --with networkx --with matplotlib --with pymupdf --with markdown --with embreex --with pillow --with lxml
    --with mapbox_earcut --with scikit-image python -I)
BLENDER=${BLENDER:-blender}
GOH=${GOH_DIR:-$HOME/Projects/gates_of_heck}  # the CAD layer: mesh, strain and slicer checks
export GOH_DIR="$GOH"

echo "-> Part A (ball socket): CAD/build_part_a_v21.py"
"${PY[@]}" CAD/build_part_a_v21.py

echo "-> Part B (bezel): CAD/build_part_b_blender_v21.py"
log=$(mktemp)
"$BLENDER" -b --factory-startup --python-exit-code 1 -P CAD/build_part_b_blender_v21.py >"$log" 2>&1 || { cat "$log"; exit 1; }
grep '^GATE' "$log"
grep -q '^GATE all Part B meshes' "$log" || { echo "x Part B gate did not pass"; exit 1; }

echo "-> Emblem relief handedness: CAD/make_relief.py --self-test"
"${PY[@]}" CAD/make_relief.py --self-test

echo "-> Chin emblems and their locking ring: CAD/build_emblem.py (Cthulhu CC BY, Newton's head CC BY-NC: CAD/assets/*/ATTRIBUTION.md)"
"${PY[@]}" CAD/make_relief.py CAD/emblems/cthulhu.json
"${PY[@]}" CAD/build_emblem.py
"${PY[@]}" CAD/build_emblem.py --seated  # where they sit in the Lower, for the figures and pictures

echo "-> The lock and the emblems' faces: CAD/check_lock.py, CAD/check_faces.py"
"${PY[@]}" CAD/check_lock.py
"${PY[@]}" CAD/check_faces.py

echo "-> Part B assembly fit: CAD/check_part_b_fit.py"
"${PY[@]}" CAD/check_part_b_fit.py

echo "-> Every STL as a slicer reads it: gates_of_heck checks/cad_mesh.py"
"${PY[@]}" "$GOH/checks/cad_mesh.py" --layout CAD/layout.json --root .

echo "-> Bambu project + slice check: CAD/build_3mf_v21.py"
"${PY[@]}" CAD/build_3mf_v21.py

echo "-> What the slicer made of the emblems: CAD/check_prints.py, CAD/draw_prints.py"
gcode=$(mktemp -d)
"${PY[@]}" CAD/check_prints.py --keep "$gcode"
"${PY[@]}" CAD/draw_prints.py "$gcode" docs/images
rm -rf "$gcode"

echo "-> Section figures"
"${PY[@]}" CAD/render_sections.py
echo "-> README pictures: CAD/render_views.py (Blender), CAD/pack_images.py"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P CAD/render_views.py >"$log" 2>&1 || { cat "$log"; exit 1; }
"${PY[@]}" CAD/pack_images.py
echo "-> PDF guide, from the README and its pictures"
"${PY[@]}" CAD/build_pdf_v21.py
echo "ok all deliverables rebuilt and verified"

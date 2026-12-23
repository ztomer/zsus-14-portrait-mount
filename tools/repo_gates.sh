#!/usr/bin/env bash
# The checks only this repo has: the bezel's fit, the emblem lock, the emblems' faces, what the slicer makes of the
# main print file, and that the PDF guide is the README's. Each proves itself on parts broken on purpose in the same run. Run by tools/gate.sh --full.
set -euo pipefail
cd "${BASH_SOURCE[0]%/*}/.."
command -v uv >/dev/null || { echo "x uv is missing: the CAD checks need it for their Python packages" >&2; exit 1; }
PY=(uv run --quiet --no-project --python 3.14 --with manifold3d --with trimesh --with numpy --with scipy --with rtree
    --with embreex --with shapely --with networkx --with mapbox_earcut --with scikit-image python -I)
# the Cthulhu's relief is built, not kept: the lock and face checks compare the STL files with their generator
[[ -f CAD/build/cthulhu_relief.stl ]] || "${PY[@]}" CAD/make_relief.py CAD/emblems/cthulhu.json
for check in check_part_b_fit check_lock check_faces check_prints; do
  echo "-> CAD/$check.py"
  out=$("${PY[@]}" "CAD/$check.py") || { echo "$out"; echo "x CAD/$check.py failed" >&2; exit 1; }
  echo "${out##*$'\n'}"
done
echo "-> CAD/build_pdf_v21.py --check"
uv run --quiet --no-project --python 3.14 --with pymupdf --with markdown python -I CAD/build_pdf_v21.py --check

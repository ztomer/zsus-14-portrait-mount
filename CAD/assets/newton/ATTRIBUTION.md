# Isaac Newton (statue, Natural History Museum Vienna), scan by Harald Wraunek

- Source: "Isaac Newton", the statue in the stairwell of the Natural History Museum Vienna (NHMW-DOC-00005), scanned
  by **Harald Wraunek** for NHM Vienna, Sketchfab model 97ed0a7ee6e5420d9a4ef1b286285be1
  (https://sketchfab.com/3d-models/none-97ed0a7ee6e5420d9a4ef1b286285be1).
- Licence: **Creative Commons Attribution-NonCommercial** (CC BY-NC), as stated on the model page. The downloaded files
  state no licence themselves, and the version number was not recorded here: read it on the page.
- **Not for sale.** This repository's own CC BY licence does not cover anything made from the scan: `head_newton.stl` and
  `head_newton.json` here, `STLs/Part_B_Emblem_Newton.stl`, `ZSUS_v21_Complete_P1S_PLA.3mf` as long as it holds plate 7,
  a print of the tile, and a picture of it. Share them with this credit, and do not sell them. The main file without
  plate 7 is under the repository's licence.
- The scan itself is not in the repository. To rebuild the head, download the model from its page and put its mesh at
  `CAD/third_party/03_Newton_C.obj` (ignored by git); only its points and faces are read, not its textures.
- Changes made here: `CAD/emblem_head.py` (recipe `CAD/emblems/newton_head.json`) cuts the head out of the figure, seen
  from 20 degrees to one side and tipped by 6, and presses it to a relief of 1.6 mm at most: `head_newton.stl`, with its
  outline in `head_newton.json`. Not reshaped by hand. `CAD/emblems/newton_b.json` puts it on the tile with two ribbons
  of our own drawing.

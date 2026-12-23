# ZSUS 14" Portrait Mount & Apple "Snow White" Open-Back Bezel (v21)

A 3D-printed bezel, held by two M3 bolts and nuts, that turns the ZSUS 14" 2K portable monitor into a portrait display in the spirit of
Apple's 1980s "Snow White" design language and the Apple IIc monitor, plus a glue-on ball socket that hangs it on an
articulated arm. Every part is generated from source and gated (fits, strains, styling), then sliced to verify.

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/three_quarter_dark.png"><img src="docs/images/three_quarter_light.png" alt="The bezel on the monitor, three-quarter view" width="360"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/front_dark.png"><img src="docs/images/front_light.png" alt="The bezel from the front" width="360"></picture>
</p>

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/chin_dark.png"><img src="docs/images/chin_light.png" alt="The chin: soft 4 mm rim, Snow White side lines, the Cthulhu emblem" width="360"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/emblem_dark.png"><img src="docs/images/emblem_light.png" alt="The emblem in its window, the Cthulhu head breaking out of its frame" width="360"></picture>
</p>

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/socket_dark.png"><img src="docs/images/socket_light.png" alt="Part A: the glue-on ball socket with eight leaves and the M22 collar thread" width="300"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/tile_dark.png"><img src="docs/images/tile_light.png" alt="The Cthulhu emblem as printed, face up on its post, with the brim that tears off" width="240"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/back_dark.png"><img src="docs/images/back_light.png" alt="The open back: channels, rear lips, the seam bolts' bosses and the ring that locks the emblem" width="220"></picture>
</p>

Target printer: Bambu Lab P1S (256 x 256 x 256 mm), **0.4 mm nozzle**, Textured PEI plate.
Material: Generic PLA / PLA+ / Matte PLA. Monitor: ZSUS 14" 2K (PM14A-2K), see `Monitor_Dimensions_and_Ports.md`.
What changed between releases is in `CHANGELOG.md`; open work in `ROADMAP.md`.

## Files
| File | What it is |
| :--- | :--- |
| `ZSUS_v21_Complete_P1S_PLA.3mf` | Bambu Studio project: 7 plates, per-object settings, supports on where a part needs them, slices with no warnings. Plate 7 (Newton) is not for sale: see Licence |
| `ZSUS_v21_Assembly_Instructions.pdf` | Print order, fit tests, assembly, disassembly, printing notes |
| `STLs/Part_A_Test.stl` | 26.0 x 26.0 x 18.4 mm socket coupon: the mount's exact socket and collar relief, for the collar + ball test |
| `STLs/Part_A_Mount.stl` | 85.0 x 100.0 x 21.3 mm VHB glue-on ball socket |
| `STLs/Part_B_FitGauge.stl` | 52.2 x 55.0 x 18.6 mm: 15 mm of the thick-side channel plus three thin-side channels with 7.0 / 7.4 / 7.8 mm slots (1 / 2 / 3 notches) |
| `STLs/Part_B_SeamTest_Upper.stl`, `STLs/Part_B_SeamTest_Lower.stl` | 22.3 x 16.0 / 30.2 x 18.6 mm: the thin-side corner of each half round the parting line, cut from the real parts: the Lower's bolt-head slot, the Upper's nut pocket, the channel between |
| `STLs/Part_B_Lower.stl` | 242.2 x 211.0 x 25.2 mm lower bezel: chin, emblem window + slit light, side channels, lap tongue, a bolt-head slot each side (the thick side's in a back boss) |
| `STLs/Part_B_Upper.stl` | 242.2 x 149.9 x 25.2 mm upper bezel: USB-C bay, an M3 nut pocket each side (the thick side's in a back boss), top-right detent tab |
| `STLs/Part_B_Emblem.stl` | 27.3 x 28.6 x 13.5 mm chin emblem with a blank face, on the brim that tears off (the emblem alone is 17.8 x 17.8 mm) |
| `STLs/Part_B_Emblem_Ring.stl` | 27.0 x 20.0 x 8.2 mm ring that locks any of the emblems from behind; print one per bezel |
| `STLs/Part_B_Emblem_Cthulhu.stl` | The Cthulhu head (CC BY, see below) |
| `STLs/Part_B_Emblem_Apple.stl`, `_Pear.stl`, `_EyeBee.stl`, `_K.stl` | An apple, a pear, an eye over a bee, and a K: our own drawings |
| `STLs/Part_B_Emblem_Newton.stl` | Newton's head between two ribbons (CC BY-NC, **not for sale**, see below) |
| `STLs/Part_B_LED.stl` | 4.0 x 9.4 x 3.8 mm press-fit plug for the vertical slit power light |
| `CAD/` | Generators and checks (below); `CAD/layout.json` is the project (plates, settings, support regions, limits); `CAD/renders/` holds the guide figures and the last slice report |
| `CAD/assets/cthulhu/` | The Cthulhu statue mesh by ChurchOfShrike (CC BY) and its `ATTRIBUTION.md` |
| `CAD/assets/newton/` | Newton's head as a relief, from a scan by Harald Wraunek for NHM Vienna (CC BY-NC, not for sale), and its `ATTRIBUTION.md` |
| `CAD/emblems/` | The emblems' recipes: outlines, heights, where each part sits |
| `docs/images/` | The pictures above, rendered from `STLs/` by `CAD/render_views.py`; the emblem plates as they print, drawn from the G-code by `CAD/draw_prints.py` |
| `v20_archive/` | The v20 release as received, untouched |

## Plates (from the last slice, `CAD/renders/slice_report.json`)
| Plate | Contents | Settings | Time | PLA |
| :--- | :--- | :--- | :--- | :--- |
| 1 Fit tests (print first) | Part_A_Test, Part_B_FitGauge, Part_B_SeamTest_Upper + _Lower | A: 0.16 mm, 5 walls, 40% gyroid, brim; gauge and seam test: 0.20 mm, 3 walls, 15% | 1.1 h | 25 g |
| 2 Part A mount + accents | Part_A_Mount, Part_B_Emblem (blank), Part_B_Emblem_Ring, Part_B_LED | 0.16 mm; mount 5 walls 40% gyroid; accents 3 walls 100%; ring 0.20 mm, 4 walls | 1.4 h | 34 g |
| 3 Part B lower bezel | Part_B_Lower | 0.20 mm, 3 walls, 15% gyroid, no brim; tree supports from the plate under the thick-side back boss | 3.2 h | 100 g |
| 4 Part B upper bezel | Part_B_Upper | 0.20 mm, 3 walls, 15% gyroid, no brim; tree supports from the plate under the thick-side back boss and in the left lap corner | 2.4 h | 72 g |
| 5 Cthulhu emblem | Part_B_Emblem_Cthulhu | 0.08 mm, 3 walls, 100%, slow; tree support under the tail | 0.6 h | 3 g |
| 6 Four emblems | Part_B_Emblem_Apple, _Pear, _EyeBee, _K | 0.08 mm, 3 walls (arachne), 100%, slow; no support needed | 1.5 h | 11 g |
| 7 Newton emblem (CC BY-NC, **not for sale**) | Part_B_Emblem_Newton | as plate 6, with tree supports under the ribbons | 0.9 h | 5 g |

Plates 5 to 7 are optional: print the emblem you want, and the ring on plate 2 fits them all. Print one of these plates on
its own; the brim is part of each emblem, so leave the slicer's own brim off.

Supports are on in the project and in every part that needs them, so there is nothing to switch: the bezel halves (as
enforcer volumes named in `STLs/Part_B_supports.json`) and plates 5 and 7. The other parts have them off or ask for none. The
emblems' first layer runs at about 14 mm/s on the walls and 29 inside, and their accelerations are held down; Bambu Studio
has no per-object setting for those, so they are layer G-code on plates 5 to 7 (`slow_start` in `CAD/layout.json`). Aux fan 10%, avoid
crossing walls on (keeps travel off the screen opening), Generic PLA. Part B prints face-down (front on the plate).
The project tints the filament warm light grey (`#D3CFC6`, near Apple "Platinum"; Snow White products were never
bright white): load a matte warm-grey PLA for the bezel to match, and dry it first (about 55 C for 8 h): wet PLA
strings. Snap the supports off both bezel halves before assembly (they stand in the screen opening at the seam and
reach in under the thick-side back boss).

**Print plate 1 first.** Part_A_Test must take the Polbecky collar smoothly, snap the 17 mm ball in, and lock it when
the collar is hand-tight without the ball popping out, and without the collar bottoming on the coupon first. The thick
gauge piece must slide onto the monitor's thick edge with light friction. For the thin edge, the first of the three
notched pieces (1, 2, 3 notches = 7.0, 7.4, 7.8 mm slot) that slides on without rocking sets the panel thickness:
1 notch keeps `MON_THIN = 6.5`; 2 or 3 means raise `MON_THIN` in `CAD/monitor_spec.py` by 0.4 or 0.8 mm and rebuild
before printing plates 3 and 4. Thick edge off: adjust `MON_THICK` (same file) / `FIT_X` the same way. The two seam
test pieces are pulled shut by an M3 bolt and nut: push them together, drop the nut into the Upper piece's pocket, lay
the bolt in the channel and turn it with a 2.5 mm L key; pulled apart, they must not move (step 3 of the guide).

## Rebuild everything
```bash
CAD/build_all.sh
```
Needs `uv`, Blender >= 4.5 (MANIFOLD boolean solver; tested on 5.3.0), Bambu Studio (tested on 02.09.01.70) and
[gates_of_heck](https://github.com/ztomer/gates_of_heck) at `$GOH_DIR` (default `~/Projects/gates_of_heck`): its CAD
layer judges the STLs, the socket's leaf strain and the sliced project, for this build and for the push gate, from
`CAD/layout.json`. The fit, lock, face and print checks
run in the push gate too (`tools/repo_gates.sh`). Each step refuses to continue on failure, and every gate below has been seen to fail on a known-bad
part (`CHANGELOG.md` names each):

| Step | Script | Gate |
| :--- | :--- | :--- |
| Part A | `CAD/build_part_a_v21.py` (manifold3d) | watertight single shell; a rigid 17 mm ball fits at the design centre AND is captured above its equator; the collar keeps >= 1.5 mm travel after it meets the crown for 19.2..19.95 mm apertures; leaf bending strain snapping the ball in <= 1.5 % (gates_of_heck `checks/cad_strain.py` over the spec the generator writes, `STLs/Part_A_socket.strain.json`; 0.99 % now) |
| Relief | `CAD/make_relief.py --self-test` | handedness end to end: a feature on the source's right seats on the viewer's right |
| Emblems and ring | `CAD/build_emblem.py` (manifold3d) | each emblem one solid; seated in the real Lower with no overlap and a stop when pushed back; flat chin face behind all that leaves the frame, plus 0.5 mm, and 0.2 to 0.4 mm clear of it |
| Lock | `CAD/check_lock.py` | the ring turned on the solids, in the real Lower with the monitor behind: tight between 50 and 110 degrees, nothing touched on the way, at least 20 mm2 of hook and of plate to bear on, the lever stopped by the bay's wall long after it is firm and 20 degrees before the hooks let go; also with every face up to 0.1 mm off; it goes on one way only, and an emblem put in turned round cannot be locked; the shoulder lands before the art does; the STL files are what the generator makes, and the Lower is the one that was printed |
| Faces | `CAD/check_faces.py` | no stroke or gap under 0.45 mm; every face the right way round, read from the STL file; Newton's letters clear and no lock of hair standing free by 1 mm |
| Part B | `CAD/build_part_b_blender_v21.py` (Blender, headless) | every boolean result manifold; each part one shell (gauge two), outward-facing; nothing written unless all pass |
| Fit | `CAD/check_part_b_fit.py` | Upper / Lower / monitor overlap 0 for the measured 220 x 311 mm monitor with a 13.6 mm (measured) and 14.0 mm (spec) hump; lips over the monitor back; gauge thin slots measured as the Lower's slot + 0 / 0.4 / 0.8 mm; the seam bolts, modelled in place each side: they clear both halves, pulled apart the halves meet head and nut within 0.2 mm, the nut cannot turn, bolt and nut lift out the back, an L key turns 60 degrees in its slot; the front face is solid under the thin side's; and pulled open about the thin-side corner the thick side opens <= 0.5 mm with the lap detent left out (0.13 mm; 1.0 mm with only the monitor to stop it); styling: equal visible left / right / top borders, equal groove depth both sides, only the parting-line groove reaches the front edge, the front parting line sits in a groove (borders measured on the screen opening's own run, since the rim round's flanks also lie behind the glass plane); the reveal round the photographed image 0.8 mm on all four sides; emblem (seated by `chin_spec.EMBLEM_PLACE`, asserted a rotation, never a mirror): no overlap seated, face flush, pushed back 0.15 mm it lands on the seat, pulled forward 0.15 mm the locked ring holds it (and does not with its lever still to the left) |
| Emblem art | `CAD/make_relief.py`, `CAD/build_emblem_art.sh` | the Cthulhu head's top inside the frame; an emblem of your own passes the same seat checks |
| STL files | `CAD/stl_io.py` (every manifold3d writer), gates_of_heck `checks/cad_mesh.py` | every shipped STL read back as a slicer reads it (vertices joined by exact float32 equality): each edge shared by exactly two faces, consistent winding, positive volume, no zero-area triangle, no zero stored normal (Bambu Studio refuses such a file), the body count `CAD/layout.json` declares (the gauge four) |
| Project | `CAD/build_3mf_v21.py` over `CAD/layout.json`, by gates_of_heck `checks/cad_bambu.py` | P1S 0.4 nozzle profile, every part inside its plate and clear of the exclusion corner; all 7 plates slice with exit 0 and no slicing warnings (read from the CLI's `result.json` and log, where Bambu Studio puts the warnings it shows over the plate); a plate whose part asks for supports has them in its G-code, and an enforced part has support under every region and none more than 15 mm from one; travel over open air (goh `checks/cad_travel.py`, more than 2 mm from that layer's extrusion) at most 400 hops on each bezel plate (about 80 of them on each are the short trips out to the thick-side boss's tree supports at the seam, and Bambu Studio orders those trips differently from one slice to the next: plate 4 reads 271 or 378, plate 3 308 to 315) |
| Emblem prints | `CAD/check_prints.py` | read from the G-code: on plates 5 to 7 the brim joined to the part all round, supports where the art overhangs and nowhere else, the slow speeds and the 0.08 mm layers on the emblems only, the bezel plates' speeds as before, and at least 75 g of sideways push at the top before an emblem lifts off the plate (it was 8.5 g on two prints that failed) |
| Guide | `CAD/render_sections.py`, `CAD/build_pdf_v21.py` | figures cut from the shipped STLs; sizes and times read from the STLs and the slice report |
| Pictures | `CAD/render_views.py` (Blender), `CAD/draw_prints.py`, `CAD/pack_images.py` | the README pictures, light and dark, placed by the same rigid matrices as the fit checks; the emblem plates drawn from their G-code |

## Fit allowances
Sliding channels 0.5 mm per side in X and 0.5 mm glass-to-lip in Z, 0.3 mm at the Y ends. The thick channel is
14.1 mm, so the ZSUS spec thickness (14.0 mm) still slides. The frame is 18.6 mm, which keeps the thick-side lip
1.5 mm thick.

## Bezel styling
After the Snow White rules (2 mm lines on 10 mm centres set back from the front and back, zero-draft walls, 2 mm front
/ 3 mm rear edges, inlaid badge, Fog or Platinum colour) and the 1989 Macintosh Portrait Display:
- Visible frame 22.3 mm on the left, right and top, 36.0 mm chin. The bezel's edge stops 0.8 mm short of the lit image
  on every side (`REVEAL`), measured against the image as the monitor shows it (`IMAGE` in `CAD/monitor_spec.py`),
  which sits 1.2..2.4 mm left of where the spec sheet puts it.
- Lines 2.0 mm wide, 1.5 mm deep, 10 mm pitch on both long sides (35 each, from the parting line), the top (clear of
  the USB-C bay) and the bottom (clear of the control bay), from 5.0 mm behind the face (past the front round) to the
  start of the rear round.
- The Upper / Lower parting line runs through one full-depth side line and a 0.6 mm front-face groove, so it reads as
  a deliberate line.
- 4 mm front round, after the Apple IIc monitor's soft rim (Snow White's own rule is 2 mm). Face-down, the part of a
  round flatter than 45 degrees would droop, so below its 45-degree point it continues as a 45-degree chamfer (a
  teardrop round). 3 mm rear round.
- Taste calls: the 36 mm chin (the Portrait Display's borders are nearly even; this chin is closer to a compact Mac,
  and it houses the control bay) and the shallow 1.65 mm bevel to the glass (the Portrait Display has a deep dark
  surround; open as STYLE.SURROUND in `ROADMAP.md`).

## Chin
The 36 mm chin houses the control bay and takes the Apple IIc monitor's details: the soft front rim above, a vertical
slit power light lower-right (1.6 x 7 mm, `Part_B_LED` pressed in from the back; it is a styling plug, the monitor's
own status LED is in the control bay), and an 18 mm emblem lower-left. The window numbers live in `CAD/chin_spec.py`,
which both the bezel and the emblem generator read.

The emblem can be changed without taking the bezel off. The window is stepped: an 18.4 mm pocket 0.8 mm deep, a
45-degree seat, then a 16.4 mm hole through the 3 mm plate. The emblem's cap fills the pocket flush with the face and
its shoulder lands on the seat. Behind it stands a post with two hooks, and a printed ring turned a quarter by hand
wedges between the hooks and the back of the plate, so there are no screws and nothing that bends. The ring fits with
every printed face up to 0.1 mm off either way; it is then tight earlier or later in the turn.

### Printing an emblem
<img src="docs/images/emblems_overview.png" alt="The six emblems from above as they print: Cthulhu, apple, pear, eye and bee, K, and Newton between two ribbons. A grey brim lies round each post; green supports stand under the Cthulhu's tail and under Newton's ribbons" width="720">

Each emblem prints face up on its post, with a thin brim round the foot that is part of the model. When it is done:
1. **Tear the brim off** and trim its edge flush with the post, or the ring will not go on.
2. **Pull the support out** from under the tail (Cthulhu) or the ribbons (Newton). The other emblems have none.

The pictures of plates [5](docs/images/plate_5.png), [6](docs/images/plate_6.png) and [7](docs/images/plate_7.png) are drawn
from the G-code, with the brims and the supports in them.

### Fitting the emblem with the locking ring
<img src="docs/images/emblem_ring_steps.png" alt="Four pictures. Top left, from behind: the emblem in its window, the arrow on its post pointing left, and the ring beside it. Top right: the ring on the post with its lever pointing left. Bottom left: the lever turned down, the lock symbol upright. Bottom right, from the front: the emblem upright in its frame with an even gap" width="720">

1. Push the emblem in from the front, the right way up. From behind, the arrow on its post points left (top left).
2. Hold the ring loosely, lever to the left, and drop it over the post. The ribs turn it into place, and it goes on only
   one way (top right).
3. Turn the lever down until it is firm. The lock symbol then stands upright (bottom left).
4. From the front, the emblem is upright with an even gap on all four sides (bottom right).

To take it out, turn the lever back to the left, lift the ring off and push the emblem out from behind.

### Emblem art: the Cthulhu head
The first emblem is the head of **"Chtulhu Statue" by ChurchOfShrike** (MakerWorld model 1705652,
https://makerworld.com/en/models/1705652-chtulhu-statue), used under **Creative Commons Attribution (CC BY)**. The
statue mesh is in `CAD/assets/cthulhu/` with its `ATTRIBUTION.md`; the changes are ours: `CAD/make_relief.py`
(recipe `CAD/emblems/cthulhu.json`) depth-casts the statue from the front, cuts the head and its tentacle beard out of
the shoulders, hands and wings behind it, and compresses it into a 1.2 mm relief on the tile.

It is an **onlay**, 11.1 x 21.7 mm: its dome stays inside the emblem's frame and its tentacle beard spills out of the
frame over the chin's face, ending above the bezel's rounded rim. What leaves the frame hangs 0.3 mm clear of the face,
so the emblem always lands on its seat and never on its tail.

### Emblem art: Newton
Newton's head is a relief made from a scan of the statue in the Natural History Museum Vienna: **"Isaac Newton", scan by
Harald Wraunek for NHM Vienna** (https://sketchfab.com/3d-models/none-97ed0a7ee6e5420d9a4ef1b286285be1), used under
**Creative Commons Attribution-NonCommercial (CC BY-NC)**. `CAD/emblem_head.py` cuts out the head, turns it a little and
presses it flat; the ribbons (NEWTON, 1687) are ours. **The tile, and any file that holds it, may not be sold**: see
Licence, and `CAD/assets/newton/ATTRIBUTION.md`. The scan itself is not in this repository.

### Emblem art: apple, pear, eye and bee, K
All four are our own drawings. The K and the eye and bee are not made or approved by the companies they recall. Each is a short list of outlines and heights in `CAD/emblems/`, built by `CAD/emblem_face.py`.

### Your own emblem
Put a model's recipe in `CAD/emblems/<name>.json` (`"mode": "onlay"`, or `"inlay"` for art inside the frame's recessed
panel, which needs no supports) and run `CAD/build_emblem_art.sh CAD/emblems/<name>.json`: it builds the relief, the
emblem on the same back, and a one-plate project next to the model. Art under a personal-use licence goes in the
gitignored `CAD/third_party/`, so all of it stays out of git.

## Known limits
- The Polbecky collar has no inner lip: its top aperture, about 19.6 mm (+/-0.4, scaled from photos against the 1-inch
  mat grid and the 33.0 mm barrel), squeezes the leaf crown (a 22-degree cone from 19.95 mm down to 17.9 mm). The
  socket stands in a 3 mm relief (r 21.5 mm) so the 9.8 mm collar meets that cone with 2.5 to 3.4 mm of travel left.
  Part_A_Test is how you check it.
- The thin panel is 6.5 mm, set by the fit gauge (only its 7.0 mm slot slides on); the monitor's measurements live in
  `CAD/monitor_spec.py`.
- PLA shrinks about 0.6 % as it cools (one tape reading of the closed bezel); the slicer scales every part by
  1 / 0.994 to compensate (`filament_shrink` 99.4 %, `CAD/layout.json`). Another filament may shrink differently:
  measure the closed bezel (the model is 355.8 mm) and set it from that.
- The monitor is 311.0 mm long by tape (310.5..311); the pocket is 311.6 mm.
- The halves are held by two M3 socket-head bolts (10 to 16 mm) and two M3 nuts, no heat-set inserts: one on each
  side, lying along the monitor across the seam and dropped in from the back, head in the Lower, nut in the Upper,
  turned with a 2.5 mm L key; tightening pulls the seam shut. The thin side's lies inside the frame; the thick side's
  4.5 mm wall has no room, so its bolt sits in a boss 6.6 mm proud of the back, set in off the outer edge (from 4.5 mm
  in) over the monitor's back, so it is not seen edge-on; it prints on tree supports. The lap tongue and its detent only
  align the halves.
- Part_A_Mount's base (VHB pad, step index, scribe ring, pedestal) has no parametric source: the v20 Fusion script held
  only the boss. The socket is grafted onto that base, read from `CAD/assets/Part_A_Mount_base_v20.stl`.
- The 16.4 mm leaf mouth limits ball tilt at the socket to about +/-25 degrees; the articulated arm supplies the rest.
- Plain PLA only: the leaves stand vertical in the print, so snapping the ball in bends them across the layer lines,
  PLA's weakest direction. Eight leaves, a 0.3 mm snap per leaf and deep slots keep the modelled peak strain at 1.0 %
  (gate: <= 1.5 %). Push the ball in straight and firmly; the collar, not the snap, is what locks it. PETG would add a
  large margin.

## Licence
[Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE): print, remix and share it, commercially too, as
long as you credit this project. The Cthulhu emblem is a derivative of "Chtulhu Statue" by ChurchOfShrike (CC BY);
keep that credit too (`CAD/assets/cthulhu/ATTRIBUTION.md`).

**One part is not covered by it.** The Newton emblem is made from Harald Wraunek's scan for NHM Vienna, which is CC BY-NC:
share it with that credit, and do not sell it. That holds for `STLs/Part_B_Emblem_Newton.stl`, `CAD/assets/newton/`, a
print or a picture of the emblem, and `ZSUS_v21_Complete_P1S_PLA.3mf` as long as plate 7 is in it. Delete plate 7 and
the rest of the project file is CC BY 4.0 again.

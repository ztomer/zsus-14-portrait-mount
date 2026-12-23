# Powder: a portrait bezel for the ZSUS 14" monitor

> **powder** (noun): white, fluffy snow.

A 3D-printed frame and arm mount that turn the ZSUS 14" 2K portable monitor into a portrait display. Powder is the name
of its style: warm grey, fine lines along the sides and soft edges, inspired by Apple's computers of the 1980s.

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/three_quarter_dark.png"><img src="docs/images/three_quarter_light.png" alt="The bezel on the monitor, three-quarter view" width="310"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/chin_dark.png"><img src="docs/images/chin_light.png" alt="The bottom of the bezel: soft rim, side lines and the Cthulhu emblem" width="310"></picture>
</p>

You print two things:

- **The bezel**, a frame in two halves. The monitor slides in, and two small bolts hold the halves together.
- **The mount**, a plate with a ball socket. It is taped to the back of the monitor and snaps onto a monitor arm.

**Time and material:** about 9 hours of printing and 240 g of PLA, and half an hour of assembly. The tape
needs 24 hours to set before the monitor can hang on the arm.

**Contents:** [What you need](#what-you-need) | [1. Print and test the fit](#1-print-and-test-the-fit) |
[2. Print the rest](#2-print-the-rest) | [3. Tape on the mount](#3-tape-on-the-mount) |
[4. Assemble the bezel](#4-assemble-the-bezel) | [5. Hang it on the arm](#5-hang-it-on-the-arm) |
[Change the emblem](#change-the-emblem) | [Take it apart](#take-it-apart) | [If something does not fit](#if-something-does-not-fit) |
[Licence](#licence)

## What you need

### To buy
| Quantity | Item | Used for |
| :--- | :--- | :--- |
| 1 | ZSUS 14" 2K portable monitor, model **PM14A-2K** | The bezel is made to its measurements. Other models are not tested |
| 1 | Polbecky PO-CA-001 monitor arm (17 mm ball, M22 x 2.0 winged collar) | Holds the monitor. It is rated for 1.2 kg |
| 2 | M3 socket-head cap screws (round, tall head for a 2.5 mm hex key), any length from 10 to 16 mm | The bolts that join the two halves of the bezel |
| 2 | Standard M3 nuts, not lock nuts | The same |
| 1 piece | 3M VHB 5952 double-sided tape, 1.1 mm thick, at least 82 x 97 mm | Sticks the mount to the monitor. Narrow strips side by side are not tested |
| About 240 g | PLA, matte warm light grey (about `#D3CFC6`) | Everything you print. Powder is a warm grey, not bright white |

### Tools
- A 3D printer with a 0.4 mm nozzle. The largest part is 242 x 211 mm. The print file is set up for a **Bambu Lab P1S**
  (256 x 256 mm) with a Textured PEI plate.
- Bambu Studio, the free slicer that opens the print file.
- A way to dry PLA, such as a filament dryer.
- A 2.5 mm L-shaped hex key.
- A ruler and a sharp knife, to cut the tape and trim the prints.
- Isopropyl alcohol (70% or stronger) and a lint-free cloth for cleaning, and a soft cloth to lay the screen on.

### To download
- [`ZSUS_v21_Complete_P1S_PLA.3mf`](ZSUS_v21_Complete_P1S_PLA.3mf): the Bambu Studio project, ready to print.
- [`ZSUS_v21_Assembly_Instructions.pdf`](ZSUS_v21_Assembly_Instructions.pdf): this guide, to print or keep.
- Using another slicer? The parts are in [`STLs/`](STLs), and their settings are in [the list of parts](docs/DESIGN.md#files).

## 1. Print and test the fit

Dry the PLA first, at about 55 C for 8 hours: damp PLA leaves strings. Then **print plate 1 on its own.** It takes 1.1 hours
and shows whether everything fits before you spend 5 to 6 hours on the bezel. Leave the settings and supports in
the file as they are, for this plate and all the others.

Hold the monitor upright with the screen facing you, turned so that the side that bulges at the back is on your left.
From here on, that side is the **thick edge**, and the side on your right is the **thin edge**.

| Test | What to do | It fits when |
| :--- | :--- | :--- |
| **Ball socket:** the small block with a round thread (`Part_A_Test`) | 1. Peel the thin brim off the bottom of the block. Take the collar, the threaded ring with wings, off the arm, screw it onto the block by hand, then take it off. 2. Slide the collar back onto the arm, behind the ball. 3. Push the ball **straight** into the block until it clicks; at an angle the plastic can crack. 4. Screw the collar down over it by hand | The thread runs smoothly, and with the collar hand-tight you cannot pull the ball out |
| **Thick edge:** the widest of the four short pieces (`Part_B_FitGauge`) | Slide it onto the thick edge of the monitor, with its wide ledge on the screen side | It slides with light friction |
| **Thin edge:** the three narrow pieces, with 1, 2 or 3 notches (`Part_B_FitGauge`) | Try them on the thin edge, 1 notch first | The piece with **1 notch** slides on without wobbling. If only 2 or 3 notches fit, the bezel needs a small change before you print it |
| **Bolts:** the two corner pieces (`Part_B_SeamTest_Upper` and `_Lower`) | Push the two pieces together. Stand a nut on its edge in the six-sided pocket. Lay a bolt in the channel, with its head in the other piece. Put the short end of the hex key into the bolt and tighten it | The gap closes, and you cannot pull the pieces apart |

If a test fails, stop and see [If something does not fit](#if-something-does-not-fit).

## 2. Print the rest

| Plate | What is on it | Time | PLA |
| :--- | :--- | :--- | :--- |
| 1 | Fit tests | 1.1 h | 25 g |
| 2 | The mount, the ring that locks the emblem, the small power light, a blank emblem | 1.4 h | 34 g |
| 3 | Lower half of the bezel | 3.2 h | 100 g |
| 4 | Upper half of the bezel | 2.4 h | 72 g |
| 5, 6 or 7 | **An emblem, your choice** (below) | 0.6 to 1.5 h | 3 to 11 g |

### Choose an emblem
<img src="docs/images/emblems_overview.png" alt="The six emblems from above as they print: Cthulhu, apple, pear, eye and bee, K, and Newton between two ribbons" width="720">

- **Plate 5:** Cthulhu.
- **Plate 6:** an apple, a pear, an eye and a bee, and a K. Delete the ones you do not want before you print.
- **Plate 7:** Newton. This one **may not be sold**, see [Licence](#licence).
- For a plain square, use the blank emblem from plate 2.

### Clean up the prints
- **Bezel halves:** snap off the supports, and pull any loose strings out of the channels and the nut pockets.
- **Emblem:** on its back stands a round post. Tear off the thin sheet of plastic (the brim) round the end of the post and
  trim what is left, or the ring will not go on. On Cthulhu and Newton, also pull out the support under the tail or the ribbons.

## 3. Tape on the mount

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mount_place_dark.png"><img src="docs/images/mount_place_light.png" alt="The back of the monitor, upright: the thick part on the right, and the mount on the flat part with one long edge against the slope, halfway up" width="300"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/socket_dark.png"><img src="docs/images/socket_light.png" alt="The mount: a flat plate with a threaded ball socket, which stands nearer to one long edge" width="400"></picture>
</p>

Left: where the mount goes, seen from behind. Right: the mount.

Do this first, because the tape needs 24 hours to set. You can assemble the bezel meanwhile.

1. Lay the monitor face down on the soft cloth, with its top away from you. The thick part is now on the right. A short
   slope leads down from it to the flat, thin part on the left. The mount goes on the flat part.
2. Clean the flat part and the underside of the mount with alcohol, and let them dry.
3. Cut the tape to 82 x 97 mm. Peel one side and stick it to the underside of the mount, inside the thin outline. Leave
   the backing on the other side for now.
4. Try the position first, because the tape cannot be moved once it touches. The long edge **nearest the socket** goes
   against the bottom of the slope, and the mount sits halfway between the top and the bottom of the monitor, about
   105 mm from each. Mark the place.
5. Peel off the backing, set the mount straight down and press on the whole plate for 30 to 60 seconds.
6. **Wait 24 hours before you hang the monitor.**

## 4. Assemble the bezel

### Power light and emblem
1. Take the lower half of the bezel, the one with the square window. Push the emblem into the window from the front, the
   right way up. (The blank emblem has no picture: from behind, the arrow on its post must point left.)
2. Lay the lower half face down on the soft cloth, with its bottom edge towards you.
3. Press the small power light (`Part_B_LED`) into its slit from behind, until its rim sits flat. Either end can be up. It
   is only a decoration and does not light up.
4. Lock the emblem from behind with the ring, as in the pictures:

<img src="docs/images/emblem_ring_steps.png" alt="Four pictures. Top left, from behind: the emblem in its window, the arrow on its post pointing left, and the ring beside it. Top right: the ring on the post with its lever pointing left. Bottom left: the lever turned down, the lock symbol upright. Bottom right, from the front: the emblem upright in its frame with an even gap" width="720">

| Picture | What to do |
| :--- | :--- |
| Top left | The arrow on the emblem's post points left |
| Top right | Hold the ring with its lever to the left and drop it over the post. It goes on only one way |
| Bottom left | Turn the lever down until it is firm. The lock symbol now stands upright |
| Bottom right | Check the front: the emblem is upright, with an even gap all round |

### Monitor
5. Hold the monitor upright, its thick edge on the left as seen from the front, and slide it down into the lower half until it stops.
6. If you use a right-angle USB-C adapter (not in the parts list), plug it in now, into the USB-C port next to the HDMI
   port. A groove in the upper half makes room for it.
7. Slide the upper half down over the top of the monitor until it clicks at the seam and at the top.

### Bolts
<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/bolts_thin_dark.png"><img src="docs/images/bolts_thin_light.png" alt="The thin side from behind: the nut in its pocket in the upper half, the bolt through it, its head in the lower half" width="360"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/bolts_thick_dark.png"><img src="docs/images/bolts_thick_light.png" alt="The thick side from behind: the same nut and bolt, in the raised block on the back" width="360"></picture>
</p>

Both sides from behind, with the thin edge on the left. The nut is blue and the bolt is orange.

8. Lay the bezel face down on the cloth. Halfway up each side there is a channel across the seam.
9. On each side, stand a nut on its edge in the six-sided pocket in the upper half.
10. Lay a bolt in the channel, with its head in the lower half.
11. Put the short end of the hex key into the bolt and turn it until the seam is closed and the bolt feels firm. Then stop.

## 5. Hang it on the arm

When the tape has set for 24 hours:

1. Slide the collar onto the arm, behind the ball.
2. Push the ball straight into the socket until it clicks. At an angle, the socket can crack.
3. Screw the collar down hand-tight. The collar is what holds the monitor, so check that the ball cannot be pulled out
   before you let go.

The ports along the top left and the controls along the bottom left stay open. The socket tilts about 25 degrees each way.
For more, move the arm.

## Change the emblem
You do not need to take the bezel apart. From behind, turn the lever back to the left, lift the ring off and push the emblem
out to the front. Put the new one in as in [step 4](#power-light-and-emblem).

You can also [make an emblem of your own](docs/DESIGN.md#your-own-emblem).

## Take it apart
1. Unscrew the collar and pull the monitor off the arm. Unplug the cables.
2. Lay the bezel face down, undo both bolts and lift out the bolts and nuts.
3. On the top edge, near the corner of the **thin** edge, a small tab holds the monitor. Bend it gently away from the monitor
   and pull the upper half straight up.
4. Slide the monitor out of the lower half.

## If something does not fit

| What you see | What to do |
| :--- | :--- |
| The thin edge needs the piece with **2 or 3 notches** | Your monitor is thicker than the one this was made for. The bezel has to be rebuilt before you print plates 3 and 4: see [Change the fit](docs/DESIGN.md#change-the-fit) |
| The thick edge is too tight or too loose | The same |
| The ball can be pulled out with the collar hand-tight | Do not print or use the mount: its socket is the same. Check that your arm is the PO-CA-001, with a 17 mm ball and an M22 x 2.0 collar |
| The nut turns, or the bolt does not reach it | Use standard M3 nuts and M3 bolts 10 to 16 mm long, and clear any strings out of the pocket |
| The ring will not go over the emblem's post | Trim the rest of the brim off the end of the post, and hold the lever to the left |
| The ring does not get firm | Take it off and check that the emblem is the right way up |
| The bezel is covered in fine strings | The PLA is damp. Dry it at about 55 C for 8 hours |

## Licence
**You may print, change, share and sell this**, as long as you credit this project:
[Creative Commons Attribution 4.0 (CC BY 4.0)](LICENSE). Two emblems use other people's work:

| Emblem | Made from | Licence |
| :--- | :--- | :--- |
| Cthulhu | ["Chtulhu Statue" by ChurchOfShrike](https://makerworld.com/en/models/1705652-chtulhu-statue) | CC BY. Credit the author too ([details](CAD/assets/cthulhu/ATTRIBUTION.md)) |
| **Newton** | ["Isaac Newton", scan by Harald Wraunek for NHM Vienna](https://sketchfab.com/3d-models/none-97ed0a7ee6e5420d9a4ef1b286285be1) | CC BY-NC. Credit the author, and **do not sell it** ([details](CAD/assets/newton/ATTRIBUTION.md)) |

You may not sell the Newton emblem, a print or a picture of it, its files (`STLs/Part_B_Emblem_Newton.stl` and
`CAD/assets/newton/`), or the project file `ZSUS_v21_Complete_P1S_PLA.3mf` while plate 7 is in it. Delete plate 7, and
the rest of the project file is CC BY 4.0 again.

The K and the eye and bee are our own drawings. The companies they remind you of did not make or approve them.

## For designers and developers
- [`docs/DESIGN.md`](docs/DESIGN.md): every file and setting, how to rebuild the parts from source, the checks they pass,
  the fit allowances and the reasons behind the styling.
- [`Monitor_Dimensions_and_Ports.md`](Monitor_Dimensions_and_Ports.md): the measurements of the monitor and the arm.
- [`CHANGELOG.md`](CHANGELOG.md): what changed in each version. [`ROADMAP.md`](ROADMAP.md): what is still open.

"""
Accessory parts for CAD/build_part_b_blender_v21.py: the fit gauge (cut from the finished Lower), the seam test
(the thin-side screw-joint corner cut from both halves) and the press-fit chin inserts. Imported by that script; runs
only inside Blender.
"""

import bmesh
import bpy
from partb_mesh import apply_bool, bm_rounded_prism, duplicate, make_obj_from_bm


def build_fit_gauge(part_b_lower, H, LEDGE, Z_THIN_LIP, XW1, LIP_T, FX1):
    """Fit gauge: 15 mm of the Lower's thick-side channel plus three thin-side channels with stepped slots
    (taken before mirroring, so it mirrors with the parts). The first thin piece is the Lower's own channel, the
    other two raise its lip by 0.4 / 0.8 mm (the first gauge settled the panel at 6.5 mm: CAD/monitor_spec.py).
    The notches on each piece's back count the step (4.8..9.8 mm in from the frame's outer edge FX1).
    Returns the Part_B_FitGauge object (four shells)."""
    GAUGE_SLOTS = (
        Z_THIN_LIP - LEDGE,
        Z_THIN_LIP - LEDGE + 0.4,
        Z_THIN_LIP - LEDGE + 0.8,
    )  # 7.0 / 7.4 / 7.8 for the 6.5 mm panel
    GAUGE_DX, GAUGE_DY = (
        -190.0,
        20.0,
    )  # thin pieces sit beside the thick one, 20 mm apart in Y
    part_b_gauge = duplicate(part_b_lower, "Part_B_FitGauge")
    apply_bool(
        part_b_gauge,
        bm_rounded_prism(-20.0, 100.0, 100.0, 115.0, -5.0, H + 5.0),
        "INTERSECT",
        "Gauge_Slice_Thick",
    )
    for k, slot in enumerate(GAUGE_SLOTS):
        thin = duplicate(part_b_lower, f"Gauge_Thin_{k}")
        apply_bool(
            thin,
            bm_rounded_prism(100.0, 260.0, 100.0, 115.0, -5.0, H + 5.0),
            "INTERSECT",
            f"Gauge_Slice_Thin_{k}",
        )
        if k:
            apply_bool(
                thin,
                bm_rounded_prism(210.0, XW1, 99.0, 116.0, LEDGE + 0.5, H + 1.0),
                "DIFFERENCE",
                f"Gauge_Lip_Off_{k}",
            )
            apply_bool(
                thin,
                bm_rounded_prism(218.3, XW1 + 0.5, 100.0, 115.0, LEDGE + slot, LEDGE + slot + LIP_T),
                "UNION",
                f"Gauge_Lip_{k}",
            )
        for n in range(k + 1):  # step label: 1, 2, 3 notches, 0.8 mm deep in the back face
            y0 = 107.5 - (k + 1) * 1.2 + n * 2.4 + 0.6
            apply_bool(
                thin,
                bm_rounded_prism(FX1 - 9.8, FX1 - 4.8, y0, y0 + 1.2, H - 0.8, H + 1.0),
                "DIFFERENCE",
                f"Gauge_Notch_{k}_{n}",
            )
        bm = bmesh.new()
        bm.from_mesh(thin.data)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(GAUGE_DX, k * GAUGE_DY, 0.0))
        bpy.data.objects.remove(thin, do_unlink=True)
        apply_bool(part_b_gauge, bm, "UNION", f"Gauge_Add_Thin_{k}")
    print("GAUGE thin-side slots " + " / ".join(f"{s:.1f}" for s in GAUGE_SLOTS) + " mm (1 / 2 / 3 notches)")

    return part_b_gauge


def build_seam_test(part_b_upper, part_b_lower, H, seam_y, fx1):
    """Seam test: the thin-side corner of each half round the seam (front-view X 205 to the outer edge, from 29 mm
    below the parting line to 16 mm above it, so it holds the bolt's head slot), cut before mirroring so it mirrors
    with the parts. It is the real joint (head slot, channel, nut pocket, lip and side channel), so the two pieces bolt
    together as the bezel will, in minutes of print instead of hours.
    Returns the (Part_B_SeamTest_Upper, Part_B_SeamTest_Lower) objects, one shell each."""
    out = []
    for part, tag, y0, y1 in (
        (part_b_upper, "Upper", seam_y - 29.0, seam_y + 16.0),
        (part_b_lower, "Lower", seam_y - 29.0, seam_y + 16.0),
    ):
        piece = duplicate(part, f"Part_B_SeamTest_{tag}")
        apply_bool(piece, bm_rounded_prism(205.0, fx1 + 1.0, y0, y1, -5.0, H + 5.0), "INTERSECT", f"Seam_Cut_{tag}")
        out.append(piece)
    return tuple(out)


def build_chin_inserts():
    """Part_B_LED: the vertical slit power-light plug (Apple IIc monitor) for chin_spec.LED_SLIT, pressed in
    from the back. A 0.8 mm flange seats in the counterbore, the stem fills the 3 mm plate flush with the face,
    and two crush ribs hold it. (The emblem tile is CAD/build_emblem.py's, locked by a ring and removable.)"""
    from chin_spec import LED_SLIT

    sw, sh = LED_SLIT[1] - LED_SLIT[0] - 0.2, LED_SLIT[3] - LED_SLIT[2] - 0.2  # 0.1 mm per side
    fw, fh = sw + 2.6, sh + 2.6
    part_b_led = make_obj_from_bm("Part_B_LED", bm_rounded_prism(0.0, fw, 0.0, fh, 0.0, 0.8, r=0.3, segs=4))
    x0, y0 = (fw - sw) / 2, (fh - sh) / 2
    apply_bool(part_b_led, bm_rounded_prism(x0, x0 + sw, y0, y0 + sh, 0.75, 3.8, r=0.1, segs=4), "UNION", "LED_Stem")
    for side, xr in (("L", (x0 - 0.12, x0 + 0.05)), ("R", (x0 + sw - 0.05, x0 + sw + 0.12))):
        apply_bool(
            part_b_led, bm_rounded_prism(*xr, y0 + 1.5, y0 + sh - 1.5, 0.8, 3.8, r=0.0), "UNION", f"LED_Rib_{side}"
        )
    return part_b_led

"""
Render the cross-section figures used by the assembly guide (CAD/renders/*.png) straight from STLs/,
so the guide always shows the geometry that ships. Needs trimesh, numpy, matplotlib.
"""

import os

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "CAD", "renders")
INK, BALL, MON, UP, LO, RING = "#222222", "#c0392b", "#2e86c1", "#c0392b", "#2e86c1", "#d9822b"
HOOK_DEG = 138  # where the locked ring meets the emblem's two hooks, about the window's middle (print frame)


def stl(name):
    return trimesh.load(os.path.join(ROOT, "STLs", name + ".stl"))


def draw_section(ax, m, origin, normal, hx, hy, color=INK, label=None, xf=lambda a: a):
    s = m.section(plane_origin=origin, plane_normal=normal)
    if s is None:
        return
    for e in s.entities:
        p = s.vertices[e.points]
        ax.plot(xf(p[:, hx]), p[:, hy], "-", color=color, lw=1.1)
    if label:
        ax.plot([], [], "-", color=color, label=label)


def socket():
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_part_a_v21 as pa  # labels come from the generator, so they cannot go stale

    wrap = np.sqrt(pa.CUP_R**2 - pa.MOUTH_R**2)
    m = stl("Part_A_Mount")
    cx, cy, bz = 28.0, 50.0, 9.5
    fig, ax = plt.subplots(figsize=(6.2, 4.4), dpi=150)
    draw_section(
        ax,
        m,
        [cx, cy, 0],
        [0, 1, 0],
        0,
        2,
        label="Part_A_Mount (section through axis)",
        xf=lambda a: a - cx,
    )
    t = np.linspace(0, 2 * np.pi, 200)
    c = bz + 6.2
    ax.plot(
        8.5 * np.cos(t),
        c + 8.5 * np.sin(t),
        "--",
        color=BALL,
        lw=1,
        label="17.0 mm ball, seated",
    )
    ax.axhline(c, color=BALL, lw=0.5, ls=":")
    ax.annotate(
        f"leaves close to a {2 * pa.MOUTH_R:.1f} mm mouth\n{wrap:.1f} mm ABOVE the ball's equator",
        xy=(7.8, c + 3.6),
        xytext=(9.6, c + 7.4),
        fontsize=7,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    ax.annotate(
        "M22 x 2.0 thread",
        xy=(-10.8, bz + 4),
        xytext=(-21, bz + 9),
        fontsize=7,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    ax.annotate(
        "collar cone",
        xy=(-9.4, bz + 10.6),
        xytext=(-21, bz + 14),
        fontsize=7,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    ax.annotate(
        "collar relief: 3 mm below the\nboss base, so the collar reaches\nthe cone with 2.5+ mm to spare",
        xy=(15, bz - 3.0),
        xytext=(10.5, bz + 0.8),
        fontsize=6.5,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    ax.set_xlim(-22, 22)
    ax.set_ylim(bz - 5, bz + 16)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_xlabel("mm from socket axis")
    ax.set_ylabel("Z (mm)")
    ax.legend(loc="lower center", fontsize=7)
    ax.set_title(f"v21 ball socket ({pa.N_SLOTS} leaves, unclipped seat, collar relief)", fontsize=9)
    fig.savefig(os.path.join(OUT, "socket_v21.png"), bbox_inches="tight")
    plt.close(fig)


def channels():
    lo = stl("Part_B_Lower")
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4), dpi=150, gridspec_kw={"width_ratios": [1, 1]})
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from monitor_spec import FIT_Z, HUMP_X1, LEDGE, MON_THICK, MON_THIN, MON_W, STEP_X1

    X = np.array([0, 0, HUMP_X1, STEP_X1, MON_W, MON_W, 0])
    Z = LEDGE + np.array([0, MON_THICK, MON_THICK, MON_THIN, MON_THIN, 0, 0])
    z_thick, z_thin = LEDGE + MON_THICK + FIT_Z, LEDGE + MON_THIN + FIT_Z
    for ax, (x0, x1), title in (
        (axs[0], (-6, 24), f"thick side (bezel left, {MON_THICK} mm hump)"),
        (axs[1], (196, 242), f"thin side ({MON_THIN} mm panel)"),
    ):
        draw_section(
            ax,
            lo,
            [0, 100, 0],
            [0, 1, 0],
            0,
            2,
            label="Part_B_Lower at Y = 100",
            xf=lambda a: -a,
        )
        ax.fill(X, Z, color=MON, alpha=0.25, label="monitor (measured)")
        ax.set_xlim(x0, x1)
        ax.set_ylim(-1, 20)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("X, front view (mm)")
    axs[0].set_ylabel("Z from front face (mm)")
    axs[0].annotate(
        f"lip at Z {z_thick:.1f}: {FIT_Z} mm play\n(ZSUS spec 14.0 still slides)",
        xy=(1, z_thick),
        xytext=(6, 11),
        fontsize=7,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    axs[1].annotate(
        f"lip at Z {z_thin:.1f}: {MON_THIN + FIT_Z:.1f} mm slot\nfor the {MON_THIN} mm panel",
        xy=(219, z_thin),
        xytext=(197, 13.5),
        fontsize=7,
        arrowprops={"arrowstyle": "->", "lw": 0.7},
    )
    axs[1].legend(loc="lower left", fontsize=6)
    fig.savefig(os.path.join(OUT, "channels_v21.png"), bbox_inches="tight")
    plt.close(fig)


def joint():
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from bezel_spec import BOLTS, SEAM_Y, TIP_END, WALL_L, WALL_U  # drawn from the spec, so it cannot go stale

    bx, bz = BOLTS["thin"][:2]
    up, lo = stl("Part_B_Upper"), stl("Part_B_Lower")
    fig, ax = plt.subplots(figsize=(5.2, 2.8), dpi=150)
    for m, col, lab in ((lo, LO, "Part_B_Lower"), (up, UP, "Part_B_Upper")):
        draw_section(ax, m, [-bx, 0, 0], [1, 0, 0], 1, 2, color=col, label=lab)
    hy = SEAM_Y - WALL_L
    ax.add_patch(plt.Rectangle((hy - 3.0, bz - 2.75), 3.0, 5.5, color="0.35", lw=0))
    ax.add_patch(plt.Rectangle((hy, bz - 1.5), SEAM_Y + TIP_END - 1.0 - hy, 3.0, color="0.55", lw=0))
    ax.add_patch(plt.Rectangle((SEAM_Y + WALL_U, bz - 3.17), 2.4, 6.35, color="0.35", lw=0))
    arrow = {"arrowstyle": "->", "lw": 0.7}
    ax.annotate("M3 bolt head", xy=(hy - 1.5, bz + 2.0), xytext=(hy - 22, 23), fontsize=7, arrowprops=arrow)
    ax.annotate("M3 nut in its\nhex pocket", xy=(SEAM_Y + WALL_U + 1.2, bz + 3.0), xytext=(SEAM_Y + 9, 23), fontsize=7,
                arrowprops=arrow)  # fmt: skip
    ax.annotate("slot for the\nL key", xy=(hy - 14, 17.0), xytext=(hy - 26, 5.0), fontsize=7, arrowprops=arrow)
    ax.set_xlim(SEAM_Y - 32, SEAM_Y + 20)
    ax.set_ylim(-1, 27)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_title(f"thin-side seam bolt, section through it (X = {bx:g}, assembled)", fontsize=8)
    ax.set_xlabel("Y (mm): the Lower left, the Upper right; seam at the step")
    ax.set_ylabel("Z (mm): face 0, back 18.6")
    ax.legend(loc="lower right", fontsize=6)
    fig.savefig(os.path.join(OUT, "joint_v21.png"), bbox_inches="tight")
    plt.close(fig)


def emblem():
    """The emblem locked in the chin window: section across the hooks and the ring's wedge."""
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from chin_spec import EMBLEM_CX, EMBLEM_CY

    def seated(name):  # written by CAD/build_emblem.py --seated: no brim, where it sits in the Lower
        return trimesh.load(os.path.join(ROOT, "CAD", "build", f"seated_{name}.stl"))

    centre = np.array([-EMBLEM_CX, EMBLEM_CY, 0])
    solids = (
        (stl("Part_B_Lower"), LO, "Part_B_Lower (chin plate)"),
        (seated("Blank"), UP, "Part_B_Emblem"),
        (seated("Ring"), RING, "Part_B_Emblem_Ring, turned tight"),
    )
    cuts = (
        (
            0,
            "straight across",
            (
                ("sits on the\n45 deg seat", (8.6, 1.4), (-3.5, 1.6)),
                ("the ring stands\non the plate", (9.3, 3.0), (-4.2, 8.5)),
            ),
        ),
        (
            HOOK_DEG,
            "corner to corner, through both hooks",
            (("the ring's wedge\npulls the hooks\nback", (6.6, 8.2), (-4.6, 8.5)),),
        ),
    )
    arrow = {"arrowstyle": "->", "lw": 0.7}
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5), dpi=150)
    for ax, (deg, title, notes) in zip(axes, cuts, strict=True):
        a = np.radians(deg)
        along = np.array([np.cos(a), np.sin(a), 0])
        for m, col, lab in solids:
            s = m.section(plane_origin=centre, plane_normal=np.cross(along, [0, 0, 1]))
            for e in s.entities:
                p = s.vertices[e.points] - centre
                ax.plot(-p @ along, p[:, 2], "-", color=col, lw=1.1)
            ax.plot([], [], "-", color=col, label=lab)
        for text, xy, at in notes:
            ax.annotate(text, xy=xy, xytext=at, fontsize=7, arrowprops=dict(arrow, relpos=(1, 0.5)))
        ax.set_xlim(-17, 17)
        ax.set_ylim(15, -2)  # the face at the top
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.set_title(f"chin emblem locked: {title}", fontsize=8)
        ax.set_xlabel("mm from the window's middle")
    axes[0].set_ylabel("Z from the face (mm)")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center", ncols=3, fontsize=7, bbox_to_anchor=(0.5, -0.04)
    )
    fig.savefig(os.path.join(OUT, "emblem_v21.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    socket()
    channels()
    joint()
    emblem()
    print("wrote", sorted(os.listdir(OUT)))

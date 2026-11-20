"""Overlay the generated values on Fig. 2f (inset) of the article PDF (page 4).

Left: the figure as published. Right: the same crop with
  - every blue dot that replay.py reproduces circled in red,
  - the generated value (level + 0.005 V * rand, MATLAB rng('default'), draws 12149-12249)
    drawn as a black cross at the dot's own x position and the page y position of the generated value,
  - the red dots of the inset (not reproduced) circled in grey,
  - each reproduced level group labelled with its stream positions and constants.

Writes overlays/figure_2_overlay.png (panel f) and overlays/figure_2_zoom_inset.png (the inset,
enlarged). Needs PyMuPDF, NumPy and matplotlib; run replay.py first (it writes compare.csv);
the PDF goes in sources/.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "PMC11695594.1.pdf"
PAGE = 3                         # page 4 (0-based index)
OUT = HERE / "overlays"
ZOOM = 6                         # render scale (pixels per pt) of the panel crop
ZOOM_INSET = 20                  # render scale of the close-up
RED, GREY = "#d62728", "0.5"

# groups of blue dots: (first, last) dot, label (stream positions are 0-based draws, as in replay.py)
GROUPS = [
    (1, 51, "draws 12149-12199\n0.2258838 V + 0.005 V u"),
    (52, 101, "draws 12200-12249\n0.2390406 V + 0.005 V u"),
]
TITLE_GEN = "MATLAB rng('default'); rand()"


def render(page, clip, scale):
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def locate(page, rows, colour):
    """Page position (pt, y down) of each CSV dot, read from the page's vector drawings.

    The CSV stores each circle's translation (its y is the circle's centre, its x the circle's right
    edge); the centre is taken from the drawn circle that sits at the CSV's position.
    """
    H = page.rect.height
    circles = [d["rect"] for d in page.get_drawings()
               if d.get("fill") == colour and len(d["items"]) == 4 and d["rect"].width < 1]
    out = []
    for r in rows:
        x, y = float(r["x_pt"]), H - float(r["y_pt"])
        best = min(circles, key=lambda c: (c.x1 - x) ** 2 + ((c.y0 + c.y1) / 2 - y) ** 2)
        cx, cy = (best.x0 + best.x1) / 2, (best.y0 + best.y1) / 2
        assert abs(cy - y) < 0.01 and abs(best.x1 - x) < 0.01, (r, best)
        out.append((cx, cy))
    return out


def draw_markers(ax, rep, other, ring_s, cross_s, lw):
    ax.scatter([p["x"] for p in other], [p["y"] for p in other], s=ring_s, facecolors="none",
               edgecolors=GREY, linewidths=lw)
    ax.scatter([p["x"] for p in rep], [p["y"] for p in rep], s=ring_s, facecolors="none",
               edgecolors=RED, linewidths=lw)
    ax.scatter([p["x"] for p in rep], [p["y_gen"] for p in rep], s=cross_s, marker="+", color="black",
               linewidths=lw)


def legend_handles():
    return [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec=GREY, label="published dot, not reproduced"),
    ]


def main():
    OUT.mkdir(exist_ok=True)
    doc = fitz.open(PDF)
    page = doc[PAGE]
    H = page.rect.height

    gen = {int(r["point"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    pts = list(csv.DictReader(open(HERE / "dac_inset_points.csv")))
    blue = [r for r in pts if r["series"] == "blue"]
    red = [r for r in pts if r["series"] == "red"]
    bpos, rpos = locate(page, blue, (0.0, 0.0, 1.0)), locate(page, red, (1.0, 0.0, 0.0))

    rep, other = [], []
    for r, (cx, cy) in zip(blue, bpos):
        g = gen[int(r["point"])]
        pub, ygen = float(g["y_pt_published"]), float(g["y_pt_generated"])
        d = {"n": int(r["point"]), "x": cx, "y": cy, "y_gen": H - ygen, "diff": pub - ygen}
        # replay.py's criterion: the generated coordinate rounds to the stored 3 decimals
        if int(np.floor(ygen * 1000 + 0.5)) == int(round(pub * 1000)):
            rep.append(d)
        else:
            other.append(d)
    other += [{"x": cx, "y": cy} for cx, cy in rpos]
    n_all = len(blue) + len(red)
    max_diff = max(abs(p["diff"]) for p in rep)
    title = f"Figure 2f: {len(rep)} of {n_all} dots reproduced by {TITLE_GEN}"
    note = f"max |published - generated| in this figure: {max_diff:.2e} pt (page y)"

    # ---- panel f of Figure 2 ------------------------------------------------------------------
    clip = fitz.Rect(40, 281.2, 223, 408)
    img = render(page, clip, ZOOM)
    w_in = 6.0 * clip.width / clip.height + 0.3
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, 6.0 + 1.1), dpi=130)
    for ax in axes:
        ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 2f as published", fontsize=11)
    axes[1].set_title(title, fontsize=10)
    draw_markers(axes[1], rep, other, ring_s=22, cross_s=12, lw=0.5)
    fig.legend(handles=legend_handles(), loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.045, note, ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_2_overlay.png")
    plt.close(fig)

    # ---- close-up of the inset ------------------------------------------------------------------
    zc = fitz.Rect(84, 285, 162, 342)
    zimg = render(page, zc, ZOOM_INSET)
    pad_top, pad_bot = 13, 16      # white margin for the group labels
    w_in = 6.0 * zc.width / (zc.height + pad_top + pad_bot) + 0.3
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, 6.0 + 1.1), dpi=110)
    for ax in axes:
        ax.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
        ax.set_xlim(zc.x0, zc.x1)
        ax.set_ylim(zc.y1 + pad_bot, zc.y0 - pad_top)
        ax.axis("off")
    axes[0].set_title("Figure 2f inset as published", fontsize=11)
    axes[1].set_title(title + " (inset)", fontsize=9)
    draw_markers(axes[1], rep, other, ring_s=30, cross_s=18, lw=0.6)
    for a, b, label in GROUPS:
        grp = [p for p in rep if a <= p["n"] <= b]
        cx = np.mean([p["x"] for p in grp])
        if a == 1:   # lower group: label below the figure, arrow to the lowest dot
            tgt = max(grp, key=lambda p: p["y"])
            xy_t, y_txt, va = (tgt["x"], tgt["y"] + 0.8), zc.y1 + 4, "top"
        else:        # upper group: label above the figure, arrow to the highest dot
            tgt = min(grp, key=lambda p: p["y"])
            xy_t, y_txt, va = (tgt["x"], tgt["y"] - 0.8), zc.y0 - 3, "bottom"
        axes[1].annotate(label, xy_t, xytext=(cx, y_txt), ha="center", va=va, fontsize=8, color=RED,
                         arrowprops=dict(arrowstyle="-", color=RED, lw=0.6),
                         bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RED, lw=0.6))
    fig.legend(handles=legend_handles(), loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.045, note, ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_2_zoom_inset.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()

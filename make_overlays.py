"""Overlay the generated values on Figure S2 (funnel plot) of the supplementary PDF.

Left: the figure as published. Right: the same figure with
  - a red ring around every dot that replay.py reproduces (both coordinates within tolerance),
  - a black + at the generated (log odds ratio, standard error), placed with the same axis
    calibration as extract_figure_points.py (axes.csv),
  - a grey ring around any dot that is not reproduced (none in this figure),
  - labels with the stream positions and constants.

Writes overlays/figure_S2_overlay.png. Needs PyMuPDF, NumPy and matplotlib.
Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "HUMU-2026-9405486-s025.pdf"
DOTS = HERE / "Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv"
OUT = HERE / "overlays"
ZOOM = 6  # pixels per pt
TOL_PT = 0.005


def calib(axis):
    rows = [r for r in csv.DictReader(open(HERE / "axes.csv")) if r["axis"] == axis]
    lab = np.array([float(r["label"]) for r in rows])
    pos = np.array([float(r["grid_line_pt"]) for r in rows])
    b, a = np.polyfit(pos, lab, 1)       # value = a + b * pt
    return a, b


def main():
    OUT.mkdir(exist_ok=True)
    xa, xb = calib("x")
    ya, yb = calib("y")
    dots = {r["dot"]: r for r in csv.DictReader(open(DOTS))}
    rows = []
    for c in csv.DictReader(open(HERE / "compare.csv")):
        d = dots[c["dot"]]
        se_g, lor_g = float(c["standard_error_generated"]), float(c["log_odds_ratio_generated"])
        ok = (abs(float(c["standard_error_published"]) - se_g) <= TOL_PT * abs(yb)
              and abs(float(c["log_odds_ratio_published"]) - lor_g) <= TOL_PT * abs(xb))
        rows.append({"x": float(d["x_pt"]), "y": float(d["y_pt"]), "red": d["colour"] == "red", "ok": ok,
                     "xg": (lor_g - xa) / xb, "yg": (se_g - ya) / yb,
                     "dpt": max(abs(float(d["x_pt"]) - (lor_g - xa) / xb), abs(float(d["y_pt"]) - (se_g - ya) / yb))})

    page = fitz.open(PDF)[0]
    clip = page.rect
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    rep = [r for r in rows if r["ok"]]
    other = [r for r in rows if not r["ok"]]
    fig, axes = plt.subplots(1, 2, figsize=(16, 7.6), dpi=130)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure S2 as published", fontsize=11)
    axes[1].set_title(f"Figure S2: {len(rep)} of {len(rows)} dots reproduced by NumPy np.random.seed(42)",
                      fontsize=11)
    ax = axes[1]
    ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=110, facecolors="none", edgecolors="0.55",
               linewidths=1.0)
    ax.scatter([r["x"] for r in rep], [r["y"] for r in rep], s=110, facecolors="none", edgecolors="#d62728",
               linewidths=1.0)
    ax.scatter([r["xg"] for r in rep], [r["yg"] for r in rep], s=40, marker="+", color="black", linewidths=0.9)

    # labels in empty parts of the plot
    box = dict(boxstyle="round,pad=0.3", fc="white", ec="#d62728", lw=0.6, alpha=0.95)
    ax.text(62, 395, "all 85 dots, in drawing order:\n"
                     "Standard Error = uniform draws 0-84, 0.02 + 0.10 u\n"
                     "Log Odds Ratio = 3.5 + 0.3 z1 - 2 SE z2\n"
                     "  (normal draws 0-84 and 85-169)",
            fontsize=6.5, color="#d62728", va="top", ha="left", bbox=box)
    ax.text(62, 300, "8 red dots: choice(85, 8, replace=False),\n"
                     "moved left by uniform(0.5, 1.5)\n"
                     "(uniform draws after the choice)",
            fontsize=6.5, color="#d62728", va="top", ha="left", bbox=box)
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label=f"published dot, not reproduced ({len(other)})"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.text(0.5, 0.045, f"max |published - generated| in this figure: {max(r['dpt'] for r in rows):.5f} pt "
                         f"(dots are 7.07 pt wide)", ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.09, wspace=0.03)
    fig.savefig(OUT / "figure_S2_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()

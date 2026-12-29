"""Read the 85 study dots of Figure S2 (the funnel plot) from the supplementary PDF.

Input:  sources/HUMU-2026-9405486-s025.pdf  (Supporting Information 28, Figure S2; one page,
        written by Matplotlib's PDF backend)
Output: Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv
          one row per dot, in the order the PDF draws them: dot number, colour (blue / red),
          the centre in PDF points, and the centre in axis units
        axes.csv
          the tick labels of both axes and the PDF position of their grid lines

Each dot is a filled circle (a closed path of 8 Bezier curves). The 8 red dots also carry an
unfilled red ring of their own, drawn after all dots; those rings are not counted as dots.
Axis calibration: a straight line through the (grid line position, tick label) pairs of each
axis. Needs PyMuPDF and NumPy.
"""
import csv
from pathlib import Path

import fitz
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "HUMU-2026-9405486-s025.pdf"
OUT = HERE / "Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv"
COLOURS = {(0.0, 0.0, 1.0): "blue", (1.0, 0.0, 0.0): "red"}


def main():
    page = fitz.open(PDF)[0]
    drawings = page.get_drawings()

    # tick labels: numbers left of the plot (y axis) and below it (x axis)
    xlab, ylab = [], []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                try:
                    v = float(span["text"])
                except ValueError:
                    continue
                x0, y0, x1, y1 = span["bbox"]
                (xlab if y0 > 450 else ylab).append(((x0 + x1) / 2, (y0 + y1) / 2, v))

    # grid lines: light grey single segments spanning the plot
    vgrid, hgrid = [], []
    for d in drawings:
        if len(d["items"]) == 1 and d["items"][0][0] == "l" and d.get("color") and d["color"][0] > 0.7:
            p, q = d["items"][0][1], d["items"][0][2]
            if abs(p.x - q.x) < 1e-6:
                vgrid.append(p.x)
            elif abs(p.y - q.y) < 1e-6:
                hgrid.append(p.y)

    def calibrate(labels, grid, centre_key):
        rows = []
        for lab in sorted(labels, key=lambda t: t[centre_key]):
            pos = min(grid, key=lambda g: abs(g - lab[centre_key]))   # grid line nearest the label centre
            rows.append((lab[2], pos))
        v = np.array([r[0] for r in rows])
        pos = np.array([r[1] for r in rows])
        b, a = np.polyfit(pos, v, 1)                                  # value = a + b * position
        return rows, a, b, np.abs(a + b * pos - v).max()

    xrows, xa, xb, xres = calibrate(xlab, vgrid, 0)
    yrows, ya, yb, yres = calibrate(ylab, hgrid, 1)

    dots = []
    for d in drawings:
        items = d["items"]
        if d["type"] == "fs" and len(items) == 8 and all(it[0] == "c" for it in items):
            r = d["rect"]
            cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            dots.append({"dot": len(dots) + 1, "colour": COLOURS[tuple(d["fill"])],
                         "x_pt": cx, "y_pt": cy,
                         "log_odds_ratio": float(xa + xb * cx), "standard_error": float(ya + yb * cy)})

    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, ["dot", "colour", "x_pt", "y_pt", "log_odds_ratio", "standard_error"])
        w.writeheader()
        for r in dots:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})
    with open(HERE / "axes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["axis", "label", "grid_line_pt"])
        for v, pos in xrows:
            w.writerow(["x", v, repr(pos)])
        for v, pos in yrows:
            w.writerow(["y", v, repr(pos)])
    n_red = sum(r["colour"] == "red" for r in dots)
    print(f"{len(dots)} dots ({len(dots) - n_red} blue, {n_red} red) written to {OUT.name}")
    print(f"x axis: {len(xrows)} ticks, 1 pt = {xb:.6f} log odds ratio, largest tick residual {xres:.1e}")
    print(f"y axis: {len(yrows)} ticks, 1 pt = {yb:.8f} standard error, largest tick residual {yres:.1e}")


if __name__ == "__main__":
    main()

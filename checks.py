"""Supporting observations for Figure S2 (funnel plot). Needs NumPy and SciPy.

Reads the dots (Human-Mutation-...-funnel-plot.csv, axes.csv, written by extract_figure_points.py),
compare.csv (written by replay.py) and file_S17_raw_data.csv (a transcription of File S17).
Items 1 and 6 also read the PDF itself if sources/HUMU-2026-9405486-s025.pdf is present.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
DOTS = HERE / "Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv"
PDF = HERE / "sources" / "HUMU-2026-9405486-s025.pdf"
TOL_PT = 0.005

dots = list(csv.DictReader(open(DOTS)))
lor = np.array([float(r["log_odds_ratio"]) for r in dots])
se = np.array([float(r["standard_error"]) for r in dots])
red = np.array([r["colour"] == "red" for r in dots])
blue = ~red
n = len(dots)
axes = list(csv.DictReader(open(HERE / "axes.csv")))


def calib(axis):
    rows = [r for r in axes if r["axis"] == axis]
    lab = np.array([float(r["label"]) for r in rows])
    pos = np.array([float(r["grid_line_pt"]) for r in rows])
    b, a = np.polyfit(pos, lab, 1)
    return a, b, np.abs(a + b * pos - lab).max()


xa, xb, xres = calib("x")
ya, yb, yres = calib("y")
tol_se, tol_lor = TOL_PT * abs(yb), TOL_PT * abs(xb)

# 1. reading the PDF
print("1. Reading the PDF.")
print(f"   {n} filled dots: {blue.sum()} blue, {red.sum()} red. Dot numbers of the red dots: "
      f"{', '.join(r['dot'] for r in dots if r['colour'] == 'red')}.")
print(f"   Axis calibration from 6 tick labels per axis: largest tick residual {xres:.1e} (x), {yres:.1e} (y).")
if PDF.exists():
    import fitz
    doc = fitz.open(PDF)
    page = doc[0]
    print(f"   PDF metadata: creator '{doc.metadata['creator']}', producer '{doc.metadata['producer']}', "
          f"created {doc.metadata['creationDate']}.")
    rings = [d for d in page.get_drawings() if d["type"] == "s" and len(d["items"]) == 8 and d["items"][0][0] == "c"]
    rc = np.array([((d["rect"].x0 + d["rect"].x1) / 2, (d["rect"].y0 + d["rect"].y1) / 2) for d in rings])
    rx = np.array([float(r["x_pt"]) for r in dots])[red]
    ry = np.array([float(r["y_pt"]) for r in dots])[red]
    far = max(np.hypot(rc[:, 0] - x, rc[:, 1] - y).min() for x, y in zip(rx, ry))
    print(f"   {len(rings)} unfilled red rings, each centred on a red dot (largest offset {far:.4f} pt).")

# 2. replay residuals
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv")))
d_se = np.array([float(r["standard_error_published"]) - float(r["standard_error_generated"]) for r in cmp_rows])
d_lor = np.array([float(r["log_odds_ratio_published"]) - float(r["log_odds_ratio_generated"]) for r in cmp_rows])
print("2. Size of the residuals (compare.csv).")
print(f"   Largest |published - generated|: {abs(d_se).max():.2e} standard error = {abs(d_se).max() / abs(yb):.5f} pt; "
      f"{abs(d_lor).max():.2e} log odds ratio = {abs(d_lor).max() / abs(xb):.5f} pt. Tolerance {TOL_PT} pt.")

# 3. unconstrained fits
rs = np.random.RandomState(42)
u = rs.random_sample(85)
z1 = rs.standard_normal(85)
z2 = rs.standard_normal(85)
red_idx = rs.choice(85, 8, replace=False)
u2 = rs.random_sample(8)
c_se = np.polyfit(u, se, 1)
M = np.c_[np.ones(blue.sum()), z1[blue], (se * z2)[blue]]
c_lor, *_ = np.linalg.lstsq(M, lor[blue], rcond=None)
base = c_lor[0] + c_lor[1] * z1 + c_lor[2] * se * z2
shift = lor[red_idx] - base[red_idx]
c_sh = np.polyfit(u2, shift, 1)
print("3. Unconstrained least-squares fits to the draws (no constants assumed).")
print(f"   Standard Error = {c_se[1]:.7f} + {c_se[0]:.7f} u   (u = uniform draws 0-84)  -> uniform(0.02, 0.12)")
print(f"   Log Odds Ratio, 77 blue dots = {c_lor[0]:.6f} + {c_lor[1]:.6f} z1 + ({c_lor[2]:.6f}) * SE * z2"
      f"   (z1, z2 = normal draws 0-84 and 85-169)")
print(f"   shift of the 8 red dots = {c_sh[1]:.6f} + ({c_sh[0]:.6f}) u'   (u' = the 8 uniform draws after choice())"
      f" -> minus uniform(0.5, 1.5); shifts range {shift.min():.3f} to {shift.max():.3f}")

# 4. controls
print("4. Controls.")
best_seed = 0
for s in range(10000):
    if s == 42:
        continue
    g = np.random.RandomState(s).uniform(0.02, 0.12, 85)
    best_seed = max(best_seed, int((np.abs(se - g) <= tol_se).sum()))
stream = np.random.RandomState(42).random_sample(3085)
best_off = 0
for k in range(1, 3001):
    g = 0.02 + 0.1 * stream[k:k + 85]
    best_off = max(best_off, int((np.abs(se - g) <= tol_se).sum()))
print(f"   Same recipe, seeds 0-9999 other than 42: at most {best_seed} of 85 Standard Error values within tolerance.")
print(f"   Seed 42, uniform draws starting at positions 1-3000 instead of 0: at most {best_off} of 85.")
print(f"   choice(85, 8, replace=False) after the 85 + 170 draws returns dots {sorted(int(i) + 1 for i in red_idx)}"
      f" (1-based); the red dots are {[int(r['dot']) for r in dots if r['colour'] == 'red']}.")

# 5. dashed line and grey region
print("5. Lines drawn in the figure.")
if PDF.exists():
    vlines = [d for d in page.get_drawings() if len(d["items"]) == 1 and d["items"][0][0] == "l"
              and d.get("color") == (0.0, 0.0, 0.0)]
    xv = xa + xb * vlines[0]["items"][0][1].x
    print(f"   Dashed vertical line at {xv:.5f}; mean of the 85 plotted log odds ratios {lor.mean():.5f}; "
          f"mean of the 77 blue dots {lor[blue].mean():.5f}.")
    poly = [d for d in page.get_drawings() if len(d["items"]) > 50][0]
    P = np.array([(it[1].x, it[1].y) for it in poly["items"]])
    px, py = xa + xb * P[:, 0], ya + yb * P[:, 1]
    dev = np.abs(np.abs(px - lor.mean()) - 1.96 * py)
    print(f"   Grey region: {len(P)} vertices, Standard Error {py.min():.3f} to {py.max():.3f}; every vertex is at "
          f"mean +/- 1.96 x SE (largest deviation {dev.max():.1e}).")
else:
    print("   (needs sources/HUMU-2026-9405486-s025.pdf)")

# 6. the paper's publication-bias statistics, recomputed from the plotted dots
print("6. Publication-bias tests recomputed from the 85 plotted dots.")
eg = stats.linregress(1 / se, lor / se)
t_eg = eg.intercept / eg.intercept_stderr
p_eg = 2 * stats.t.sf(abs(t_eg), n - 2)
w = 1 / se ** 2
pooled = (w * lor).sum() / w.sum()
v_star = se ** 2 - 1 / w.sum()
tau, p_tau = stats.kendalltau((lor - pooled) / np.sqrt(v_star), se ** 2)
print(f"   Egger regression (log OR / SE on 1 / SE): intercept {eg.intercept:.2f}, t = {t_eg:.2f}, p = {p_eg:.3f}."
      f" Printed: t = 2.89, p = 0.005 (Results); intercept 1.42 (Table S12).")
print(f"   Begg rank correlation: Kendall tau = {tau:.2f}, p = {p_tau:.3f}. Printed: tau 0.24, p = 0.08 (Table S12).")
print("   Deeks' test needs each study's effective sample size, which the figure does not show (printed p = 0.03).")

# 7. File S17
print("7. File S17 (TP, FP, TN, FN for the 85 studies) compared with the plotted dots.")
s17 = list(csv.DictReader(open(HERE / "file_S17_raw_data.csv")))
A = np.array([[float(r[k]) for k in ("TP", "FP", "TN", "FN")] for r in s17])
ldor = np.log(A[:, 0] * A[:, 2] / (A[:, 1] * A[:, 3]))
se17 = np.sqrt((1 / A).sum(1))
print(f"   {len(s17)} studies. Log diagnostic odds ratio {ldor.min():.2f} to {ldor.max():.2f} (mean {ldor.mean():.2f});"
      f" its standard error {se17.min():.3f} to {se17.max():.3f}.")
print(f"   Plotted: log odds ratio {lor.min():.2f} to {lor.max():.2f} (mean {lor.mean():.2f}); "
      f"standard error {se.min():.3f} to {se.max():.3f}.")
print(f"   S17 studies with a standard error inside the plotted range: {int((se17 <= se.max()).sum())} of {len(s17)}.")

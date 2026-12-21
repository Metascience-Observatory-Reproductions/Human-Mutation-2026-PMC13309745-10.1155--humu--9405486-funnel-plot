"""Regenerate both coordinates of all 85 dots of Figure S2 (funnel plot) from NumPy's
legacy generator seeded with 42, and compare them with the dots read from the PDF.

Recipe (one program, seeded once, drawing in this order):
  standard_error = uniform(0.02, 0.12, 85)              uniform draws 0-84
  true_effect    = normal(3.5, 0.3, 85)                 normal draws 0-84
  noise          = normal(0, 1, 85)                     normal draws 85-169
  log_odds_ratio = true_effect - 2 * standard_error * noise
  red            = choice(85, 8, replace=False)          the 8 dots drawn in red
  log_odds_ratio[red] -= uniform(0.5, 1.5, 8)

The published values are the dot centres in axis units (extract_figure_points.py). A dot
position has no printed digits, so the tolerance is a distance on the page: 0.005 pt in
either direction (the dots are 7.07 pt wide), converted to axis units with the axis scale
in axes.csv. Writes compare.csv; exits non-zero unless every value is within tolerance.
Needs NumPy only.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DOTS = HERE / "Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv"
TOL_PT = 0.005


def axis_scale(axis):
    """Axis units per PDF point, from the tick labels and grid lines in axes.csv."""
    rows = [r for r in csv.DictReader(open(HERE / "axes.csv")) if r["axis"] == axis]
    lab = np.array([float(r["label"]) for r in rows])
    pos = np.array([float(r["grid_line_pt"]) for r in rows])
    return abs(np.polyfit(pos, lab, 1)[0])


def generate():
    rs = np.random.RandomState(42)                       # np.random.seed(42)
    n = 85
    standard_error = rs.uniform(0.02, 0.12, n)
    true_effect = rs.normal(3.5, 0.3, n)
    noise = rs.normal(0, 1, n)
    log_odds_ratio = true_effect - 2 * standard_error * noise
    red = rs.choice(n, 8, replace=False)
    shift = rs.uniform(0.5, 1.5, 8)
    log_odds_ratio[red] = log_odds_ratio[red] - shift
    return standard_error, log_odds_ratio, red


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    se_gen, lor_gen, red = generate()
    tol_se, tol_lor = TOL_PT * axis_scale("y"), TOL_PT * axis_scale("x")
    dots = list(csv.DictReader(open(DOTS)))
    red_pos = {int(i): k for k, i in enumerate(red)}     # dot index -> position in choice()
    out, ok_se, ok_lor, colour_ok = [], 0, 0, 0
    max_se = max_lor = 0.0
    for r in dots:
        i = int(r["dot"]) - 1
        se_pub, lor_pub = float(r["standard_error"]), float(r["log_odds_ratio"])
        d_se, d_lor = se_pub - se_gen[i], lor_pub - lor_gen[i]
        ok_se += abs(d_se) <= tol_se
        ok_lor += abs(d_lor) <= tol_lor
        max_se, max_lor = max(max_se, abs(d_se)), max(max_lor, abs(d_lor))
        colour_ok += (r["colour"] == "red") == (i in red_pos)
        out.append({
            "dot": r["dot"], "colour": r["colour"],
            "uniform_draw": i, "normal_draws": f"{i} and {85 + i}",
            "red_choice_order": red_pos.get(i, ""),
            "standard_error_published": r["standard_error"],
            "standard_error_generated": repr(float(se_gen[i])),
            "standard_error_diff": fmt_diff(d_se),
            "log_odds_ratio_published": r["log_odds_ratio"],
            "log_odds_ratio_generated": repr(float(lor_gen[i])),
            "log_odds_ratio_diff": fmt_diff(d_lor),
        })
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)

    n = len(dots)
    print(f"Figure S2, {n} dots read from the PDF ({sum(r['colour'] == 'red' for r in dots)} red)")
    print(f"tolerance {TOL_PT} pt = {tol_se:.2e} standard error = {tol_lor:.2e} log odds ratio")
    print(f"Standard Error (y):  {ok_se} of {n} within tolerance, largest |published - generated| {max_se:.2e}")
    print(f"Log Odds Ratio (x):  {ok_lor} of {n} within tolerance, largest |published - generated| {max_lor:.2e}")
    print(f"red dots = choice(85, 8, replace=False): {colour_ok} of {n} dot colours agree")
    total, good = 2 * n, ok_se + ok_lor
    print(f"{good} of {total} Figure S2 dot coordinates reproduced by np.random.seed(42) (within {TOL_PT} pt)")
    sys.exit(0 if good == total and colour_ok == n else 1)


if __name__ == "__main__":
    main()

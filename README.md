# Reproducing data in "AI‐Augmented Hematological Signatures for Equitable Detection of Hereditary Hemolytic Anemia Carriers: A Global Systematic Review and Meta‐Analysis" with a random number generator

**Summary**

- Every dot of the meta-analysis funnel plot, Figure S2 (Supporting Information 28), is reproduced: both coordinates of all 85 study dots (170 values) equal, to within 0.0002 pt on the page, the output of one short NumPy program seeded with `np.random.seed(42)`.
- The recipe: standard errors `uniform(0.02, 0.12, 85)`; log odds ratios `normal(3.5, 0.3, 85) - 2 * SE * normal(0, 1, 85)`; then `choice(85, 8, replace=False)` picks 8 dots, which are drawn in red and moved left by `uniform(0.5, 1.5, 8)`. The choice gives exactly the 8 red dots.
- The paper presents the figure as its publication-bias evidence for 85 included studies: "Visual inspection of the funnel plot (Supporting Information 28: Figure S2) showed slight asymmetry, which was corroborated by Deeks′ funnel plot asymmetry test (p = 0.03), suggesting potential publication bias." (Results). It does not say the plot is simulated or illustrative.
- The dots do not agree with the paper's own study-level counts (File S17): no study's log diagnostic odds ratio standard error from S17 (0.165–0.845) falls in the plotted range (0.021–0.119). Egger's test on the plotted dots gives t = −1.77, p = 0.080; the paper prints t = 2.89, p = 0.005.

## Paper

Naif Taleb Ali, Radfan Saleh Abdullah, Mansour Abdulnabi H. Mehdi, Gamila Saleh Ali, Hana Mohsen Ali, Ali N. M. Gubran, Nazeh Mohammed Al-Abd. "AI‐Augmented Hematological Signatures for Equitable Detection of Hereditary Hemolytic Anemia Carriers: A Global Systematic Review and Meta‐Analysis". *Human Mutation* 2026; 2026: 9405486.
DOI: [10.1155/humu/9405486](https://doi.org/10.1155/humu/9405486) · Europe PMC: [PMC13309745](https://europepmc.org/article/PMC/PMC13309745)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open Supporting Information 28 of the article ("Figure S2: Funnel plot for assessment of publication bias"), the one-page PDF `HUMU-2026-9405486-s025.pdf`, from the article page ([doi.org/10.1155/humu/9405486](https://doi.org/10.1155/humu/9405486)) or the PMC Open Access copy at <https://pmc-oa-opendata.s3.amazonaws.com/PMC13309745.1/HUMU-2026-9405486-s025.pdf>. The values are the positions of its 85 dots: x "Effect Size (Log Odds Ratio)", y "Standard Error". `Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv` in this repository lists them in the order the PDF draws them, with each dot's colour, its centre in PDF points and its value on both axes; `extract_figure_points.py` rebuilds that file from the PDF.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.git
   cd Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` seeds), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Figure S2, 85 dots read from the PDF (8 red)
   tolerance 0.005 pt = 1.39e-06 standard error = 2.99e-05 log odds ratio
   Standard Error (y):  85 of 85 within tolerance, largest |published - generated| 3.58e-08
   Log Odds Ratio (x):  85 of 85 within tolerance, largest |published - generated| 3.48e-07
   red dots = choice(85, 8, replace=False): 85 of 85 dot colours agree
   170 of 170 Figure S2 dot coordinates reproduced by np.random.seed(42) (within 0.005 pt)
   ```
   Success is the last line `170 of 170 ...` and exit status 0. It writes `compare.csv`: published, generated and diff for both coordinates of every dot.
5. **Check it by hand, without this repository's code.** Paste into Python:
   ```python
   import numpy as np
   np.random.seed(42)
   se = np.random.uniform(0.02, 0.12, 85)
   lor = np.random.normal(3.5, 0.3, 85) - 2 * se * np.random.normal(0, 1, 85)
   red = np.random.choice(85, 8, replace=False)
   lor[red] -= np.random.uniform(0.5, 1.5, 8)
   for i in [0, 1, 2, 17]:
       print(i + 1, round(lor[i], 4), round(se[i], 5))
   print(sorted((red + 1).tolist()))
   ```
   Output:
   ```
   1 3.79 0.05745
   2 2.9903 0.11507
   3 3.6523 0.0932
   18 2.783 0.07248
   [18, 24, 27, 38, 48, 59, 75, 79]
   ```
   In Figure S2 (dots numbered in drawing order), dot 1 is at (3.7900, 0.05745), dot 2 at (2.9903, 0.11507), dot 3 at (3.6523, 0.09320) and the red dot 18 at (2.7830, 0.07248). The red dots are numbers 18, 24, 27, 38, 48, 59, 75 and 79.

## Dataset

Figure S2 is a funnel plot: one dot per included study, the study's effect size (log odds ratio) on the x axis and its standard error on the y axis (inverted, 0.02 at the top). A dashed vertical line and a grey triangular region are drawn, and two boxes read "Deeks' test: p = 0.03" and "Egger's test: p = 0.005". 77 dots are blue and 8 are red; the figure has no legend for the colours.

What the paper says:

- Supplementary list: "Supporting Information 28 Figure S2: Funnel plot for assessment of publication bias."
- Methods 2.6: "Publication bias was assessed via Deeks′ funnel plot asymmetry test, with significance defined as p < 0.05."
- Methods 2.3: "Final inclusion: 85 studies were included (77 from the main search and eight studies added post hoc: five for African representation plus three community‐based studies)."
- Results 3.6: "Egger′s test (small‐study effects; t = 2.89, p = 0.005)". Results: "Visual inspection of the funnel plot (Supporting Information 28: Figure S2) showed slight asymmetry, which was corroborated by Deeks′ funnel plot asymmetry test (p = 0.03), suggesting potential publication bias."
- Methods 2.7: "All analyses were conducted using R 4.3.1 (packages: metafor and mada) and Stata 18.0." The PDF of Figure S2 was written by Matplotlib 3.10.9 (its metadata, `checks.py` item 1).
- Data availability: "All datasets, code, and supporting information are available in the Open Science Framework (OSF) repository at https://osf.io/c8fhw/".
- The README inside File S22 (`README S22.txt`) says "Random seeds are set (42 for R, 42 for Python)." Neither the S22 Python script nor the R code of File S5 contains code for this figure; the S5 R code draws its funnel plot with `y = 1/sqrt(ess)`, not the standard error.

Nothing in the article or the supplementary files we read says that Figure S2 shows simulated or illustrative values.

## Finding

```python
import numpy as np

np.random.seed(42)
n_studies = 85

# y axis, "Standard Error": uniform draws 0-84
standard_error = np.random.uniform(0.02, 0.12, n_studies)

# x axis, "Effect Size (Log Odds Ratio)"
true_effect = np.random.normal(3.5, 0.3, n_studies)   # normal draws 0-84
noise = np.random.normal(0, 1, n_studies)             # normal draws 85-169
log_odds_ratio = true_effect - 2 * standard_error * noise

# the 8 dots drawn in red: picked at random and moved to the left
red = np.random.choice(n_studies, 8, replace=False)
shift = np.random.uniform(0.5, 1.5, 8)
log_odds_ratio[red] = log_odds_ratio[red] - shift
```

- **Standard error:** uniform between 0.02 and 0.12, one draw per dot in drawing order.
- **Log odds ratio:** normal with mean 3.5 and SD 0.3, minus 2 × standard error × a second standard normal.
- **Red dots:** the 8 positions returned by `choice` are exactly the 8 red dots. Each is moved left by a uniform amount between 0.5 and 1.5 (shifts of 0.527 to 1.440).
- **Constants not tuned:** an unconstrained least-squares fit to the draws returns 0.0200000 + 0.1000000 u, 3.500000 + 0.300000 z1 − 2.000000 SE z2, and a shift of −0.500000 − 1.000000 u′ (`checks.py` item 3).
- **The lines in the figure follow from the dots:** the dashed line is at the mean of the 85 plotted log odds ratios (3.37990), and the grey region's edges are that mean ± 1.96 × SE for SE 0.01–0.12 (item 5).
- The paper does not say the values were simulated.

**Tolerance.** A dot position has no printed digits. `extract_figure_points.py` reads each dot's centre from the PDF's vector graphics and converts it with the tick labels and grid lines of each axis. `replay.py` accepts a value within 0.005 pt of the generated one (the dots are 7.07 pt wide). The largest difference is 0.00013 pt (item 2). With the same recipe, no other seed from 0 to 9,999 and no other start position from 1 to 3,000 puts more than 1 of the 85 standard errors within the tolerance (item 4).

Run and check it as described under "How to reproduce".

## Published vs generated values

First and last dots and the first red dot (`compare.csv` has all 85). Draw numbers are 0-based.

<table>
<tr><th rowspan="2">dot</th><th rowspan="2">colour</th><th rowspan="2">draws (uniform; normal)</th><th colspan="3">Standard Error</th><th colspan="3">Log Odds Ratio</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>1</td><td>blue</td><td>0; 0 and 85</td><td>0.05745</td><td>0.05745</td><td>8.11e-10</td><td>3.7900</td><td>3.7900</td><td>8.75e-08</td></tr>
<tr><td>2</td><td>blue</td><td>1; 1 and 86</td><td>0.11507</td><td>0.11507</td><td>-2.84e-10</td><td>2.9903</td><td>2.9903</td><td>7.34e-08</td></tr>
<tr><td>3</td><td>blue</td><td>2; 2 and 87</td><td>0.09320</td><td>0.09320</td><td>5.38e-09</td><td>3.6523</td><td>3.6523</td><td>1.39e-07</td></tr>
<tr><td>17</td><td>blue</td><td>16; 16 and 101</td><td>0.05042</td><td>0.05042</td><td>1.09e-08</td><td>3.8938</td><td>3.8938</td><td>-6.93e-08</td></tr>
<tr><td>18</td><td>red</td><td>17; 17 and 102</td><td>0.07248</td><td>0.07248</td><td>9.00e-09</td><td>2.7830</td><td>2.7830</td><td>-4.01e-08</td></tr>
<tr><td>19</td><td>blue</td><td>18; 18 and 103</td><td>0.06319</td><td>0.06319</td><td>8.43e-09</td><td>3.1722</td><td>3.1722</td><td>-5.13e-08</td></tr>
<tr><td>84</td><td>blue</td><td>83; 83 and 168</td><td>0.02636</td><td>0.02636</td><td>3.47e-08</td><td>3.2562</td><td>3.2562</td><td>1.66e-07</td></tr>
<tr><td>85</td><td>blue</td><td>84; 84 and 169</td><td>0.05110</td><td>0.05110</td><td>3.58e-08</td><td>3.3848</td><td>3.3848</td><td>2.31e-07</td></tr>
</table>

## Figure overlays

Red ring: a published dot the generator reproduces. Black `+`: the generated value. Grey ring: a dot that is not reproduced (none here). Made by `python make_overlays.py`.

![Figure S2: 85 of 85 points reproduced](overlays/figure_S2_overlay.png)
Figure S2 of Ali et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 85 filled dots, 77 blue and 8 red (dots 18, 24, 27, 38, 48, 59, 75, 79); each red dot also has an unfilled red ring. Axis calibration from 6 labelled grid lines per axis, largest tick residual 6.3e-08. PDF creator: "Matplotlib v3.10.9".
2. **Residuals.** Largest |published − generated|: 3.58e-08 standard error (0.00013 pt) and 3.48e-07 log odds ratio (0.00006 pt).
3. **Unconstrained fits** recover the round constants 0.02 and 0.10; 3.5, 0.3 and −2; −0.5 and −1 (the shift), each to 6–7 decimals.
4. **Controls.** Same recipe, seeds 0–9,999 except 42: at most 1 of 85 standard errors within tolerance. Seed 42 starting at draw 1–3,000 instead of 0: at most 1 of 85. `choice(85, 8, replace=False)` after the first 255 draws returns exactly the red dots.
5. **Lines in the figure.** Dashed line at 3.37990 = mean of the 85 plotted log odds ratios (the 77 blue dots alone: 3.47341). The 200 vertices of the grey region lie on mean ± 1.96 × SE (largest deviation 2.2e-07).
6. **The paper's publication-bias statistics, recomputed from the plotted dots.** Egger regression (log OR / SE on 1 / SE): intercept −4.09, t = −1.77, p = 0.080; printed t = 2.89, p = 0.005 (Results) and "Intercept: 1.42, t=2.89" (Table S12 in Supporting Information 26). Begg's rank correlation: Kendall tau −0.01, p = 0.885; Table S12 prints "Kendall’s tau: 0.24", p 0.08. Deeks' test needs each study's effective sample size, which the figure does not show.
7. **File S17** ("Complete raw data (TP, FP, TN, and FN for all studies)", transcribed in `file_S17_raw_data.csv`): 85 studies, log diagnostic odds ratio 2.69 to 8.36 (mean 4.59), standard error 0.165 to 0.845. The plotted dots span 1.77 to 4.55 (mean 3.38) and 0.021 to 0.119. None of the 85 S17 studies has a standard error inside the plotted range.

The counts 77 and 8 of blue and red dots equal the paper's "77 from the main search and eight studies added post hoc"; Table S12 also lists "Estimated missing studies: 8" for its trim-and-fill analysis. The figure does not say what the red colour marks.

## Not explained

- Nothing in Figure S2 is left unreproduced: all 85 dots, both coordinates, and the choice of the 8 red dots.
- **Why the plotted values differ from File S17.** The figure's values are not those computed from the study-level counts in S17 (item 7). How the figure relates to the 85 studies is not stated.
- **The printed test results.** The Egger and Begg statistics computed from the plotted dots differ from those printed in the figure, the Results and Table S12 (item 6). Deeks' p = 0.03 could not be checked.

## Open checks

- The OSF repository named in the data availability statement (osf.io/c8fhw) was not downloaded; it may hold the script that drew Figure S2.
- Figures S1 and S3 (Supporting Information 27 and 29) were not checked against this or other seeds.
- No earlier version (preprint or thesis) was found in Europe PMC.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, supplementary PDF figure, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- [PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen): Abdullah RS, Ali NT, Mehdi MAH. "The Healthy Smoker Paradox: Socioeconomic status as a fundamental cause of reversed anemia risk among Yemeni youth". *PLOS One* 2026; e0348146. Shared authors: Naif Taleb Ali (same ORCID 0000-0002-2266-1569 in both articles), Radfan Saleh Abdullah, Mansour Abdulnabi H. Mehdi. There, 1,728 cells of the S1 Data participant file reproduce from one NumPy `RandomState(42)` program; here the funnel plot does, from `np.random.seed(42)`, the same stream.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- NumPy's legacy `normal` uses the polar method and caches the second value of each pair; 170 normals use whole pairs, so `choice` starts on a fresh word. `choice(85, 8, replace=False)` permutes all 85 indices (84 bounded integer draws) and keeps the first 8. The draw numbers above count uniforms and normals separately.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | HUMU-2026-9405486-s025.pdf [page 1], y 'p | `np.random.seed(42)`, then `78.8980815791876 + 360.148726763004 * np.random.random_sample(17)` | `rng(42)`, then `78.8980815791876 + 360.148726763004 * rand(17, 1)` | 0–16 | 0 of 16 |
| F1B2 | HUMU-2026-9405486-s025.pdf [page 1], y 'p | `np.random.seed(42)`, then `78.89811943334854 + 360.14874574687946 * np.random.random_sample(74)` | `rng(42)`, then `78.89811943334854 + 360.14874574687946 * rand(74, 1)` | 59–73 | 0 of 14 |
| F1B3 | HUMU-2026-9405486-s025.pdf [page 1], y 'p | `np.random.seed(42)`, then `78.89806735310178 + 360.1487765233225 * np.random.random_sample(37)` | `rng(42)`, then `78.89806735310178 + 360.1487765233225 * rand(37, 1)` | 27–36 | 0 of 9 |
| F1B4 | HUMU-2026-9405486-s025.pdf [page 1], y 'p | `np.random.seed(42)`, then `78.89811149680881 + 360.1487706964894 * np.random.random_sample(58)` | `rng(42)`, then `78.89811149680881 + 360.1487706964894 * rand(58, 1)` | 48–57 | 0 of 8 |
| F1B5 | HUMU-2026-9405486-s025.pdf [page 1], y 'p | `np.random.seed(42)`, then `78.89808111549439 + 360.1487803802399 * np.random.random_sample(47)` | `rng(42)`, then `78.89808111549439 + 360.1487803802399 * rand(47, 1)` | 38–46 | 0 of 8 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Human-Mutation-2026-PMC13309745-10.1155--humu--9405486-funnel-plot.csv` | the 85 dots of Figure S2: drawing order, colour, PDF x and y (pt), log odds ratio, standard error |
| `axes.csv` | tick labels and grid-line positions used for the axis calibration |
| `extract_figure_points.py` | reads the dots and axes from `sources/HUMU-2026-9405486-s025.pdf` (PyMuPDF) |
| `replay.py` | regenerates both coordinates of every dot (NumPy only); writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff for both coordinates of each dot, with its draw numbers |
| `checks.py` | the supporting observations (needs SciPy) |
| `file_S17_raw_data.csv` | File S17 of the paper (TP, FP, TN, FN per study), transcribed from `HUMU-2026-9405486-s004.xlsx` |
| `make_overlays.py`, `overlays/` | the figure overlay above |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python extract_figure_points.py   # first downloads what it reads into sources/ (fetch_sources.py)
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "No funding was received for this manuscript."

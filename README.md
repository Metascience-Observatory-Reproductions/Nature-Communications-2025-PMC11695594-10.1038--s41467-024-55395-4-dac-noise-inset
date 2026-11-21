# Reproducing data in "2D MoS2-based reconfigurable analog hardware" with a random number generator

**Summary**

- The 101 blue dots in the inset of Fig. 2f (page 4) are reproduced: all 101 plotted vertical positions equal, at the precision stored in the PDF (three decimals of a page point), the output of MATLAB's default random stream (Mersenne Twister, seed 5489).
- The recipe is `level + 0.005 V × rand` on the inset's `|Vout, DAC|` axis: level 0.2258838 V for dots 1–51 and 0.2390406 V for dots 52–101, drawn in order from stream positions 12149–12249.
- The paper presents the inset as measured oscilloscope data ("The analog voltage output values of DAC were measured (Fig. 2f), and the inset magnified the signal and noise curves"). It does not say that any value was simulated.
- At any of 600 neighbouring stream offsets, none of the 101 dots reproduces; the red dots of the same inset (101) are not reproduced (see *Not explained*).
- **The authors' deposited source data for Fig. 2f is also generated:** all 1200 values of the Figshare file "Figure 2 (f).xlsx" equal `level + 0.002 V × rand` from the same stream, draws 345252–346451 (see *Deposited source data*).

**Paper.** Huang X., Tong L., Xu L., et al. (20 authors; last author Ye L.). "2D MoS2-based reconfigurable analog hardware." *Nature Communications* 16 (2025).
[doi:10.1038/s41467-024-55395-4](https://doi.org/10.1038/s41467-024-55395-4) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11695594).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The "values" here are not printed numbers. They are the positions of plotted dots: Fig. 2f of the paper has an inset (time 0.5–1.5 s, left axis |V<sub>out,DAC</sub>| from 0.22 to 0.25 V in blue, right axis V<sub>noise</sub> from −50 to 50 μV in red) with 101 blue and 101 red dots. The figure is a vector drawing, and each dot is a small circle whose page coordinates the plotting software wrote to three decimals. `extract_from_pdf.py` reads them from the PMC Open Access PDF into `dac_inset_points.csv` (202 rows: series, point, x and y in page points, and the stream's text for y).

What the paper says (quotes from the article text):

- Fig. 2 legend: "f |Vout, DAC| of the 8-bit DAC corresponding to the signal input in (d) and the noise level of the circuit. The inset compares the unit quantization voltage (UQV) with noise."
- Results: "The analog voltage output values of DAC were measured (Fig. 2f), and the inset magnified the signal and noise curves within the dashed red box. The unit quantization voltage (UQV) reached 14.15 mV, and the noise level remained at 24 μV."
- Methods: "The output analog signals are then measured using a Keysight Infiniivision oscilloscope to verify the accuracy of the digital-to-analog conversion."
- Data availability: "All data that support the findings of this study are available in the Figshare database at the following 10.6084/m9.figshare.27642318." Code availability: "All codes used in this study are available from the corresponding author (L. Y.) upon request."

## Finding

The blue dots are reproduced by these lines run in a fresh MATLAB session (`replay.m` runs the same recipe in GNU Octave, which has no MATLAB-compatible `rng('default')`):

```matlab
rng('default')                          % MATLAB's startup state: Mersenne Twister, seed 5489
rand(12149, 1);                         % 12149 earlier draws, discarded
u = rand(101, 1);                       % one draw per blue dot of the inset
level = [0.2258838*ones(51, 1); 0.2390406*ones(50, 1)];   % volts: dots 1-51 and dots 52-101
Vout = level + 0.005*u;                 % |Vout, DAC| in volts (inset axis 0.22 V to 0.25 V)
% where the plotting software puts each dot on the PDF page: 0.22 V at y = 462.654997558 pt,
% and 0.03 V spans 37.001 pt; PDF coordinates are written to three decimals
y = round(1000*(462.654997558 + (Vout - 0.22)/0.03*37.001))/1000;
disp(y(1:5)')
```

- **Range and distribution.** Each blue dot is a level plus a uniform draw spread over 5.000 mV (fitted slopes 5.0000 and 4.9999 mV per unit draw). The two levels were found by search, not taken from the paper, and depend on the axis calibration read from the figure (0.22 V and 0.25 V ticks at page y = 462.655 and 499.656 pt), so treat them as the recipe's fit, not as known constants.
- **Stream positions.** One run of 101 consecutive draws, 12149–12249 (0-based). The change of level after dot 51 does not interrupt the stream. 12149 earlier draws were used for something else.
- **Not derived.** Only the vertical positions are drawn; the dots' horizontal spacing is a regular step of about 0.427 pt.
- **What the paper says.** It presents the dots as measured data and does not mention simulation or random numbers for this figure.
- **Run.** `python replay.py` (NumPy only) or `octave --no-gui --quiet replay.m` prints, as its last line:

      101 of 101 published coordinates reproduced at their stored precision (3 decimals).

## Deposited source data (Figshare)

The Data availability statement points to Figshare [10.6084/m9.figshare.27642318](https://doi.org/10.6084/m9.figshare.27642318) (CC BY 4.0). Its `Figure 2 (f).xlsx` (downloaded 2026-11-21, unchanged in `figshare/`) holds the six steps of the main panel: 1200 rows, time 0.005–6.000 s, one voltage column. It has no inset data and no noise series. `figshare/fig2f_source_data.csv` lists the cells as stored (17 significant digits).

Every value is a step level plus 0.002 V times a draw from MATLAB's default stream:

```python
import numpy as np
u = np.random.RandomState(5489).random_sample(346452)[345252:]   # = MATLAB rng('default'); rand, draws 345252-346451
L = [0.253868736715, 0.268475810447, 0.636496175408, 1.887108800616, 1.436350752147, 3.068476925219]   # V
v = np.concatenate([L[k] + 0.002 * u[200*k:200*(k+1)] for k in range(6)])
```

- **One run** of 1200 draws; each step continues where the previous one ended.
- **The levels** are fitted; each is the voltage printed on its step (0.255, 0.269, 0.637, 1.889, 1.437, 3.070 V) minus 0.001 V, so each step is its printed value ± 1 mV of uniform noise.
- **Run** `python replay_figshare.py`; its last line is `1200 of 1200 deposited values reproduced within 1e-14 V.` The largest difference is 7.1e-15 V; 96 values agree to the last bit (the levels are fitted, so the rest agree to rounding). `compare_figshare.csv` lists every value.
- **No sign of a measurement:** each step is flat (kurtosis 1.75–1.92; uniform: 1.8), and shows no digitiser quantisation.
- **Not the inset's numbers.** For 0–2 s the deposit sits at 0.2549 and 0.2695 V with ± 1 mV spread; the inset that the text says magnifies this region shows 0.228 and 0.241 V with 5 mV spread, from draws 12149–12249. Both spreads are far above the stated 24 μV noise.

## Published vs generated values

Fig. 2f inset, blue dots, with page coordinates as stored in the PDF. "Generated" is the output of the script above, rounded to three decimals; `compare.csv` has the unrounded values and the differences (largest 4.79e-04 pt, under half a rounding step). First, middle and last dots shown.

<table>
  <thead>
    <tr><th rowspan="2">point</th><th rowspan="2">x (pt)</th><th colspan="2">y (page points)</th><th rowspan="2">generated |V<sub>out,DAC</sub>| (V)</th></tr>
    <tr><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="right">101.942</td><td align="right">472.726</td><td align="right">472.726</td><td align="right">0.22817</td></tr>
    <tr><td align="center">2</td><td align="right">102.369</td><td align="right">470.7</td><td align="right">470.700</td><td align="right">0.22652</td></tr>
    <tr><td align="center">3</td><td align="right">102.796</td><td align="right">473.858</td><td align="right">473.858</td><td align="right">0.22908</td></tr>
    <tr><td align="center">4</td><td align="right">103.223</td><td align="right">475.44</td><td align="right">475.440</td><td align="right">0.23037</td></tr>
    <tr><td align="center">5</td><td align="right">103.65</td><td align="right">472.548</td><td align="right">472.548</td><td align="right">0.22802</td></tr>
    <tr><td colspan="5" align="center">…</td></tr>
    <tr><td align="center">50</td><td align="right">122.856</td><td align="right">470.243</td><td align="right">470.243</td><td align="right">0.22615</td></tr>
    <tr><td align="center">51</td><td align="right">123.283</td><td align="right">474.317</td><td align="right">474.317</td><td align="right">0.22946</td></tr>
    <tr><td align="center">52</td><td align="right">123.71</td><td align="right">486.89</td><td align="right">486.890</td><td align="right">0.23965</td></tr>
    <tr><td align="center">53</td><td align="right">124.137</td><td align="right">492.207</td><td align="right">492.207</td><td align="right">0.24396</td></tr>
    <tr><td align="center">54</td><td align="right">124.563</td><td align="right">489.797</td><td align="right">489.797</td><td align="right">0.24201</td></tr>
    <tr><td colspan="5" align="center">…</td></tr>
    <tr><td align="center">99</td><td align="right">143.77</td><td align="right">490.538</td><td align="right">490.538</td><td align="right">0.24261</td></tr>
    <tr><td align="center">100</td><td align="right">144.197</td><td align="right">487.697</td><td align="right">487.697</td><td align="right">0.24030</td></tr>
    <tr><td align="center">101</td><td align="right">144.624</td><td align="right">487.804</td><td align="right">487.804</td><td align="right">0.24039</td></tr>
  </tbody>
</table>

## Figure overlays

Red ring: a published dot the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: an extracted dot of the inset that is not reproduced (the red series) (`python make_overlays.py`).

![Figure 2f: 101 of 202 points reproduced](overlays/figure_2_overlay.png)
Figure 2 of Huang et al. 2025 (CC BY-NC-ND 4.0), with markers added.

![Figure 2f inset, close-up: 101 of 202 points reproduced](overlays/figure_2_zoom_inset.png)
Close-up of Figure 2 of Huang et al. 2025 (CC BY-NC-ND 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Stored precision.** All 202 coordinates are three-decimal values written as 32-bit floats (e.g. 472.726 appears as 472.726013183).
2. **Only one stream offset fits.** With the slope fixed at 5 mV and the level refitted per block, offset 12149 reproduces 101 of 101 dots; none of the other 600 offsets from 11849 to 12449 reproduces any.
3. **Fit residuals.** With a free level per block, the least-squares fit leaves a maximum residual of 0.39 μV and 0.42 μV, i.e. within rounding of the stored coordinate (half a step is 0.41 μV).
4. **Correlation.** After removing the two level means, the blue dots correlate with the seed-5489 uniform stream at r = 1.000 at offset 12149. The strongest correlation of the red dots with any 101-draw window of the first 100,000 draws is r = −0.438 (chance level).
5. **Spread versus the paper's numbers.** The blue dots span 4.89 mV (dots 1–51) and 4.92 mV (dots 52–101) around means of 0.22833 V and 0.24144 V, a difference of 13.11 mV, where the text gives "UQV reached 14.15 mV". The red dots span −6.29 to +6.10 μV (SD 2.14 μV), where the text gives "the noise level remained at 24 μV". The text's own 55.4 dB equals 20·log10(14.15 mV / 24 μV).

## Not explained

- **The red dots.** The 101 red dots of the inset (V<sub>noise</sub>) are not reproduced by the stream (check 4), and `rngdetect screen` of their y positions (`screen/red_y.csv`, main index, CPU, without `--deep`) found no hit (`screen/red_y.screen.json`). They may be measured, or come from a generator outside the index.
- **The earlier draws.** What draws 0–12148 and 12250–345251 were used for is unknown; they may belong to other figures made in the same MATLAB session.
- **The levels.** 0.2258838 and 0.2390406 V are not round numbers, and their difference does not equal the quoted 14.15 mV (check 5). The levels may be tied to a different axis offset than the one read from the figure.
- **The rest of the figure.** The line traces of panel g and the bar charts were not examined; the main trace of panel f is covered by the deposited source data (see *Deposited source data*).
- **Software.** The paper names none; the MATLAB form is the stream's, not a claim about what the authors used.

## Open checks

- The Figshare deposit has source data for other panels too (Fig. 1c–d, 2b, 2c, 2g, 3c, 3g, 4c, 4e, 4f); these were not checked.
- Ask the authors how the inset's blue and red traces were produced and what the 12149 earlier draws were.
- Check the rest of Fig. 2 and the supplementary notes (S3, S4, S6) for the same stream.

## Technical notes

- Stream positions are 0-based draws after seeding. NumPy's `RandomState(5489).random_sample()` and MATLAB's default `rand` give identical doubles.
- `dac_inset_points.csv` holds the stored translation of each circle (y_pt), not the bounding-box centre.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-19).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11695594.1/PMC11695594.1.pdf [page 4], y 'p4-fam9' | `np.random.seed(5489)`, then `320.9541110858907 + -6.1668118022787715 * np.random.random_sample(12200)` | `rng('default')`, then `320.9541110858907 + -6.1668118022787715 * rand(12200, 1)` | 12149–12199 | 0 of 50 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11695594.1/PMC11695594.1.pdf [page 4], y 'p4-fam9' | `np.random.seed(5489)`, then `304.72699876378863 + -6.166824140641655 * np.random.random_sample(12250)` | `rng('default')`, then `304.72699876378863 + -6.166824140641655 * rand(12250, 1)` | 12200–12249 | 0 of 50 |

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
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `dac_inset_points.csv` | the 202 plotted dots of the Fig. 2f inset as stored in the article PDF (page coordinates) |
| `extract_from_pdf.py` | optional: reads the dots out of the PDF with PyMuPDF (`pip install pymupdf`; PDF in `sources/`) |
| `replay.py` | regenerates the blue dots with NumPy and compares every coordinate; exits non-zero on any mismatch |
| `make_overlays.py`, `overlays/` | draws the reproduced dots and the generated values on Fig. 2f and its inset (PyMuPDF, matplotlib; PDF in `sources/`) and writes the PNGs shown under Figure overlays |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave, with the state file Octave loads |
| `screen/` | the red series (`red_y.csv`) and the `rngdetect screen` result for it (`red_y.screen.json`) |
| `figshare/` | the authors' deposited `Figure 2 (f).xlsx` (Figshare, CC BY 4.0, unchanged) and `fig2f_source_data.csv`, its 1200 cells as stored |
| `replay_figshare.py` | regenerates the 1200 deposited values with NumPy and compares them; writes `compare_figshare.csv`, exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no PDF |
| `compare.csv` | published, generated (exact output) and diff (published − generated), written by `replay.py` |
| `sources/` | the article PDF for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python replay_figshare.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China (Grants 62222404, T2450054, 52027806, 52435005, 62304084 and 92248304), National Key Research and Development Plan of China (Grants 2021YFB3601200), Research Grants Council of Hong Kong (Grant No. PDFS2223-4S06), Major Program of Hubei Province (Grant No. 2023BAA009), Innovation Fund of the Wuhan National Laboratory for Optoelectronics, and Open Fund of the State Key Laboratory of Infrared Physics."

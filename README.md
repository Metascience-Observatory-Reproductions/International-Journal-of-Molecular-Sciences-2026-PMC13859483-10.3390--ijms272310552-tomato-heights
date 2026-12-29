# Reproducing data in "Control of Bacterial Canker in Tomato Plants (Solanum lycopersicum L.) Using Extracellular DNA of Clavibacter michiganensis" with a random number generator

**Summary**

- 480 per-plant plant-height values in the Supplementary Material workbook (sheet `Biostimulacion`, rows 28-75) equal NumPy output after `np.random.seed(42)`, rounded to one decimal: rows 28-51 of the four healthy-control (Ph) columns are `np.random.normal(mean, sd, 24)` per column, and rows 52-75 of all 16 columns are `np.random.uniform(low, high, 24)` per column. The sheet `Biocontrol` repeats the same Ph columns, so 192 further cells there are the same draws (672 cells in all).
- The paper presents these as measured plant heights: "A total of 72 plants were used per treatment, distributed across three replicates of 24 plants each (n = 72)" (Methods 4.3). It does not say that any values were simulated or generated.
- The rows that no generator reproduces (rows 4-27, the first 24 plants) are what the bar charts show: all 36 bars of Fig. 2a lie within 0.3 cm of the mean of rows 4-27, but only 16 of 36 within 0.3 cm of the 72-row mean. The healthy-control bars are 1.0-1.6 cm above the 72-row means.
- The `Biostimulacion` sheet holds the treatments of the authors' earlier paper (ref. 31, Plants 2026), whose Fig. 1a also matches rows 4-27 (16 of 16 bars) and not the 72 rows (4 of 16).

## Paper

Gabriela Medina-Ramos, Luz María Serrano-Jamaica, Lucía Vazquez, Ramón Gerardo Guevara-González, Ramsés Alfonso Alvarado-González, Ana Josari López-González, Adrián Esteban Ortega-Torres, Ireri Alejandra Carbajal-Valenzuela. "Control of Bacterial Canker in Tomato Plants (Solanum lycopersicum L.) Using Extracellular DNA of Clavibacter michiganensis". *International Journal of Molecular Sciences* 27(23), 10552 (2026). DOI: [10.3390/ijms272310552](https://doi.org/10.3390/ijms272310552). Europe PMC: [PMC13859483](https://europepmc.org/article/PMC/PMC13859483).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Supplementary Material from the article page ([https://www.mdpi.com/article/10.3390/ijms272310552/s1](https://www.mdpi.com/article/10.3390/ijms272310552/s1); in Europe PMC it is `ijms-27-10552-s001.zip`) and open `ijms-4636616-supplementary.xlsx`. In sheet `Biostimulacion`, section "Plant height", columns A-P hold the groups Ph, eDNAFCmm 50, eDNAFCmm 100 and eDNAFCmm 150 at 0, 5, 15 and 30 dpi (row 3), one plant per row in rows 4-75. The reproduced cells are A28:D51 and A52:P75. In sheet `Biocontrol`, cells A28:D75 repeat them. `plant_height_biostimulacion.csv` (A4:P75) and `plant_height_biocontrol.csv` (A4:AJ75) in this repository transcribe both sections, one row per sheet row.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/International-Journal-of-Molecular-Sciences-2026-PMC13859483-10.3390--ijms272310552-tomato-heights.git
   cd International-Journal-of-Molecular-Sciences-2026-PMC13859483-10.3390--ijms272310552-tomato-heights
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose streams have not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Biostimulacion, rows 28-51, Ph columns A-D, np.random.normal after seed 42: 96 of 96 cells reproduced
   Biostimulacion, rows 52-75, columns A-P, np.random.uniform after seed 42: 384 of 384 cells reproduced
   Biocontrol, rows 28-51, Ph columns A-D, np.random.normal after seed 42: 96 of 96 cells reproduced
   Biocontrol, rows 52-75, Ph columns A-D, np.random.uniform after seed 42: 96 of 96 cells reproduced

   672 of 672 cells reproduced (480 distinct generated values; the 192 Biocontrol cells repeat Biostimulacion Ph cells).
   ```
   Success is the last line `672 of 672 cells reproduced` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   print(np.round(np.random.normal(23.5, 3.5, 5), 1))   # Ph 0 dpi, rows 28-32
   np.random.seed(42)
   print(np.round(np.random.uniform(15, 30, 5), 1))     # Ph 0 dpi, rows 52-56
   ```
   It prints:
   ```
   [25.2 23.  25.8 28.8 22.7]
   [20.6 29.3 26.  24.  17.3]
   ```
   These are sheet `Biostimulacion` cells A28-A32 (25.2, 23, 25.8, 28.8, 22.7) and A52-A56 (20.6, 29.3, 26, 24, 17.3).

## Dataset

The workbook has one section per variable; the plant-height section is a 72-row block per treatment and day, which the paper describes as follows:

- Methods 4.3: "A total of 72 plants were used per treatment, distributed across three replicates of 24 plants each (n = 72)."
- Methods 4.10: "For each treatment, 24 plants and three replicates were evaluated (n = 72)."
- Methods 4.4: "Healthy Plant (Ph), without eDNA and without Cm inoculation (this treatment was the same as reported in [31] by our group)". Ref. 31 is Carbajal-Valenzuela, Serrano-Jamaica, Vazquez, Medina-Ramos and Guevara-González, Plants 2026, 15, 1599, which studied the treatments of the `Biostimulacion` sheet (eDNA at 50, 100 and 150 µg mL−1, no inoculation). This paper's own treatments (Table 1) are those of the `Biocontrol` sheet.
- Results 2.2: "Plant height and stem diameter were measured at 0, 5, 15, and 30 days after application of the pathogen Cm (days post-inoculation, dpi)." Figure 2 caption: "Two-way mean ± standard deviation".
- Data Availability Statement: "The original contributions presented in this study are included in the article/Supplementary Material."

The words "simulating" and "simulated" appear only for the mechanical-damage control treatments ("plants simulating the mechanical damage of inoculation without eDNA (PDM)"). The Methods, captions and data statement do not mention random numbers, a seed or generated data.

## Finding

```python
import numpy as np

COLUMNS = ["Ph 0", "Ph 5", "Ph 15", "Ph 30",
           "eDNAFCmm 50 0", "eDNAFCmm 50 5", "eDNAFCmm 50 15", "eDNAFCmm 50 30",
           "eDNAFCmm 100 0", "eDNAFCmm 100 5", "eDNAFCmm 100 15", "eDNAFCmm 100 30",
           "eDNAFCmm 150 0", "eDNAFCmm 150 5", "eDNAFCmm 150 15", "eDNAFCmm 150 30"]
sheet = {name: [] for name in COLUMNS}

# Rows 28-51 (second 24 plants), Ph columns A-D: normal draws, one column after another
np.random.seed(42)
sheet["Ph 0"]  += list(np.round(np.random.normal(23.5, 3.5, 24), 1))   # A28:A51
sheet["Ph 5"]  += list(np.round(np.random.normal(30.0, 4.0, 24), 1))   # B28:B51
sheet["Ph 15"] += list(np.round(np.random.normal(40.5, 4.5, 24), 1))   # C28:C51
sheet["Ph 30"] += list(np.round(np.random.normal(49.5, 6.5, 24), 1))   # D28:D51

# Rows 52-75 (third 24 plants), all 16 columns A-P: uniform draws, one column after another
LIMITS = [(15, 30), (20, 40), (25, 45), (30, 60),     # Ph 0, 5, 15, 30 dpi
          (18, 25), (26, 40), (40, 60), (45, 70),     # eDNAFCmm 50
          (20, 25), (28, 38), (34, 58), (42, 68),     # eDNAFCmm 100
          (20, 25), (28, 36), (37, 48), (40, 56)]     # eDNAFCmm 150
np.random.seed(42)
for name, (low, high) in zip(COLUMNS, LIMITS):
    sheet[name] += list(np.round(np.random.uniform(low, high, 24), 1))   # rows 52-75

# The sheet "Biocontrol" repeats the four Ph columns (rows 4-75) as its columns A-D.
```

- **Distributions.** Rows 28-51 of the Ph columns are normal with round means and SDs (23.5 ± 3.5, 30 ± 4, 40.5 ± 4.5, 49.5 ± 6.5 cm). Rows 52-75 of every column are uniform between whole-number limits; in 8 of the 16 columns the limits are the minimum and maximum of the column's rows 4-27 (check 4).
- **Stream positions.** Each block is seeded with 42 and uses draws 0-95 (normal) or 0-383 (uniform) without a gap, 24 draws per column, columns left to right (checks 6-7).
- **Rows 4-27 and the treatment columns E-P of rows 28-51** are not reproduced (see "Not explained").
- **No derived values.** Every reproduced cell is one draw, rounded to one decimal.
- The paper does not say that any values were simulated.

Run and check it as described under "How to reproduce".

## Published vs generated values

Generated values rounded to one decimal; sheet `Biostimulacion`. All 672 cells are in `compare.csv`.

**Rows 28-51, normal block (Ph, cm)**

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Ph 0 dpi (A)</th><th colspan="2">Ph 5 dpi (B)</th><th colspan="2">Ph 15 dpi (C)</th><th colspan="2">Ph 30 dpi (D)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>28</td><td>25.2</td><td>25.2</td><td>27.8</td><td>27.8</td><td>42</td><td>42.0</td><td>49.3</td><td>49.3</td></tr>
<tr><td>29</td><td>23</td><td>23.0</td><td>30.4</td><td>30.4</td><td>32.6</td><td>32.6</td><td>59.7</td><td>59.7</td></tr>
<tr><td>30</td><td>25.8</td><td>25.8</td><td>25.4</td><td>25.4</td><td>42</td><td>42.0</td><td>32.5</td><td>32.5</td></tr>
<tr><td colspan="9">(rows 31-49 in compare.csv)</td></tr>
<tr><td>50</td><td>23.7</td><td>23.7</td><td>28.2</td><td>28.2</td><td>42.1</td><td>42.1</td><td>47</td><td>47.0</td></tr>
<tr><td>51</td><td>18.5</td><td>18.5</td><td>34.2</td><td>34.2</td><td>47.4</td><td>47.4</td><td>40</td><td>40.0</td></tr>
</table>

**Rows 52-75, uniform block (5 of 16 columns, cm)**

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Ph 0 dpi (A)</th><th colspan="2">eDNAFCmm 50 5 dpi (F)</th><th colspan="2">eDNAFCmm 100 5 dpi (J)</th><th colspan="2">eDNAFCmm 150 15 dpi (O)</th><th colspan="2">eDNAFCmm 150 30 dpi (P)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>52</td><td>20.6</td><td>20.6</td><td>37.3</td><td>37.3</td><td>31.3</td><td>31.3</td><td>46.4</td><td>46.4</td><td>46.2</td><td>46.2</td></tr>
<tr><td>53</td><td>29.3</td><td>29.3</td><td>38.5</td><td>38.5</td><td>35.5</td><td>35.5</td><td>44.7</td><td>44.7</td><td>50.3</td><td>50.3</td></tr>
<tr><td>54</td><td>26</td><td>26.0</td><td>30.5</td><td>30.5</td><td>34.5</td><td>34.5</td><td>42.2</td><td>42.2</td><td>47.3</td><td>47.3</td></tr>
<tr><td colspan="11">(rows 55-73 in compare.csv)</td></tr>
<tr><td>74</td><td>19.4</td><td>19.4</td><td>33</td><td>33.0</td><td>34.5</td><td>34.5</td><td>47.3</td><td>47.3</td><td>50.1</td><td>50.1</td></tr>
<tr><td>75</td><td>20.5</td><td>20.5</td><td>30.2</td><td>30.2</td><td>29.8</td><td>29.8</td><td>43.3</td><td>43.3</td><td>54</td><td>54.0</td></tr>
</table>

## Figure 2a compared with the Supplementary Material

Bar heights are read from the figure images with each panel's own 0 and 80 cm tick marks (`make_overlays.py`; one pixel is 0.24 cm in Fig. 2a and 0.09 cm in the Plants figure) and compared with means recomputed from the workbook (`figure_comparison.csv`).

| panel | bars | within 0.3 cm of the mean of rows 4-27 | within 0.3 cm of the mean of rows 4-75 | columns with reproduced cells |
|---|---|---|---|---|
| Fig. 2a, plant height (`Biocontrol` sheet) | 36 | 36 (largest difference 0.26 cm) | 16 (largest 1.55 cm) | 4 (Ph) |
| Plants 2026 (ref. 31) Fig. 1a, plant height (`Biostimulacion` sheet) | 16 | 16 (largest 0.20 cm) | 4 (largest 1.99 cm) | 16 |

- **Fig. 2a** plots the means of rows 4-27, the 24 plants that no generator reproduces, for all nine treatments. The Ph bars are 23.96, 30.88, 39.58 and 49.24 cm at 0, 5, 15 and 30 dpi; the 72-row means, which include the 48 generated Ph values per day, are 22.83, 29.65, 38.54 and 47.69 cm. The SD caps of rows 4-27 sit on the published error bars (overlay).
- **Plants 2026 Fig. 1a** (the earlier paper) likewise plots the means of rows 4-27 of the `Biostimulacion` sheet for C (= Ph), FCm50, FCm100 and FCm150. Its Methods (section 4.3 of that article, not of this one) say "Twenty-four plants were used per treatment, with three replicates."

## Figure overlays

Black circle and caps: mean ± SD of sheet rows 4-27. Red diamond and caps: mean ± SD of all 72 rows of a column with reproduced cells; blue diamond: the same for a column with no reproduced cell. Each pair is drawn over its published bar.

![Fig. 2a: published, and with the Supplementary Material values drawn on top](overlays/figure_2a_overlay.png)

Fig. 2a of Medina-Ramos et al. 2026 (CC BY 4.0), with the Supplementary Material values drawn on top.

![Fig. 1a of Plants 2026 (ref. 31): published, and with the Biostimulacion sheet values drawn on top](overlays/plants2026_figure_1a_overlay.png)

Fig. 1a of Carbajal-Valenzuela et al. 2026, Plants 15, 1599 (CC BY 4.0), with the Supplementary Material values drawn on top.

## Supporting observations (`python checks.py`)

1. **Sample size.** Every plant-height column has 72 values, as in "n = 72".
2. **Shared control.** The Ph columns A-D are identical in both sheets (72 of 72 rows).
3. **Decimals.** In the Ph columns 10% of the cells of rows 4-27 have a non-zero decimal, against 90% in rows 28-51 and 90% in rows 52-75. In the `Biostimulacion` treatment columns E-P: 29%, 36%, 92%.
4. **Uniform limits.** In 8 of 16 columns both limits of rows 52-75 equal the minimum and maximum of the column's rows 4-27 (low in 12, high in 9).
5. **Normal parameters** are close to the mean and SD of rows 4-27 (Ph 0 dpi: 23.5 ± 3.5 against 23.91 ± 3.60; Ph 30 dpi: 49.5 ± 6.5 against 49.14 ± 7.06).
6. **Stream positions.** Normal block: draws 0-95; uniform block: draws 0-383; no unused draw in either.
7. **Figures.** The bar comparison above (Fig. 2a: 36 of 36 bars on the rows 4-27 means, 16 of 36 on the 72-row means; Plants Fig. 1a: 16 of 16 and 4 of 16).
8. **Other blocks screened.** CPU `rngdetect` screens of rows 4-27 (columns A-P), rows 28-51 (columns E-P) and the `Biocontrol` treatment columns E-AJ (rows 4-27, 28-51, 52-75) found no match (`screen/`).
9. **Whole workbook, seed 42.** A window search of every sheet against the seed-42 uniform and normal streams (draws 0-4999) finds 28 blocks, all in rows 28-75 of the plant-height sections (`screen/seed42_window_search.txt`).
10. **Transcription.** The 60 values of the screen's replay kit equal this transcription.
11. **Rounding.** No generated value lies on a one-decimal rounding tie (the closest is 3.2e-05 away).

## Not explained

- **Rows 4-27** of every column, and **rows 28-51 of columns E-P** of `Biostimulacion`: no match in the screens (checks 8-9). Rows 28-51 of columns E-P have mostly whole numbers, like rows 4-27.
- **`Biocontrol` columns E-AJ** (the eight other treatments, rows 4-75): no match. In rows 28-51 56% of their cells have a decimal, against 24% in rows 4-27 and 32% in rows 52-75 (`checks.py`, check 3).
- **24 against 72 plants.** The figures show the means of 24 plants per treatment (rows 4-27) while the text gives n = 72; the paper does not comment on this.

## Open checks

- The Tukey letters of Fig. 2a were not recomputed (two-way ANOVA on 24 or 72 plants per group).
- The other sections of the workbook (stem diameter, phenols, flavonoids, roots, expression, enzyme activities, flowers and fruits, severity, incidence, the `42-69 dpi` sheet) were covered only by the original screen and the seed-42 window search; they were not compared with their figures.
- Whether the authors' raw records of the second and third replicates exist.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- `np.random.normal(m, s, n)` and `np.random.uniform(a, b, n)` of the legacy `RandomState` equal `m + s * standard_normal()` and `a + (b - a) * random_sample()`; the screen's kit therefore lists the uniform blocks as `a + b * u` with stream positions counted from the seed.
- The screen reported 60 of the 384 uniform cells (three columns, I, J and O); the full block was found by fitting every 24-row column against the stream (draw 24 × column index onward).
- The window search (check 9) fits 10-cell windows, so some blocks start a few rows below 28 or 52 in its output; the complete program above reproduces all 24 rows of every block.
- Rounding is NumPy's `np.round(x, 1)`; no generated value lies on a rounding tie (check 11), so any rounding rule gives the same cells.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | PMC13859483.1/ijms-27-10552-s001.zip.contents/ijms-4636 | `np.random.seed(42)`, then `28 + 10 * np.random.random_sample(240)` | `rng(42)`, then `28 + 10 * rand(240, 1)` | 216–239 | 24 of 24 |
| F1B2 | PMC13859483.1/ijms-27-10552-s001.zip.contents/ijms-4636 | `np.random.seed(42)`, then `37 + 11 * np.random.random_sample(355)` | `rng(42)`, then `37 + 11 * rand(355, 1)` | 336–354 | 19 of 19 |
| F1B3 | PMC13859483.1/ijms-27-10552-s001.zip.contents/ijms-4636 | `np.random.seed(42)`, then `20 + 5 * np.random.random_sample(211)` | `rng(42)`, then `20 + 5 * rand(211, 1)` | 194–210 | 17 of 17 |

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
| `plant_height_biostimulacion.csv` | sheet `Biostimulacion`, plant height, A4:P75 |
| `plant_height_biocontrol.csv` | sheet `Biocontrol`, plant height, A4:AJ75 |
| `transcribe_xlsx.py` | rebuilds the two CSVs from the workbook (needs openpyxl) |
| `replay.py` | NumPy replay; writes `compare.csv` |
| `compare.csv` | 672 cells: sheet, cell, column, block, stream position, published, generated, diff |
| `checks.py` | the numbered observations |
| `make_overlays.py`, `overlays/` | the workbook's means drawn on Fig. 2a and on Fig. 1a of ref. 31 (needs the figure images in `sources/`) |
| `fetch_sources.py` | downloads the published PDFs that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | measured bar heights and recomputed means, one row per bar |
| `screen/` | `rngdetect` screen inputs and outputs for the unexplained blocks; the seed-42 window search and its output |
| `requirements.txt` | `numpy`, plus `matplotlib`, `pillow`, `pymupdf` for `make_overlays.py` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was partially supported by IDEA-GTO (Instituto de Innovación, Ciencia y Emprendimiento para la Competitividad para el Estado de Guanajuato), Fondo Mentefacturalo-Conexión Internacional de la Ciencia 2022 (IDEAGTO/CONV/095/2021UPG)."

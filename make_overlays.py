"""Draw the workbook's plant-height values on the published bar charts.

Two raster figures show plant height (mean +/- SD per treatment and day):
  - Fig. 2a of this paper (Biocontrol sheet: 9 treatments x 0, 5, 15, 30 dpi), from the
    publisher's figure image ijms-27-10552-g002.webp (PMC Open Access copy);
  - Fig. 1a of the authors' earlier paper, Carbajal-Valenzuela et al. 2026, Plants 15:1599
    (ref. 31 of this paper; C, FCm50, FCm100, FCm150 x 0, 5, 15, 30 days after elicitation),
    which plots the four treatments of the Biostimulacion sheet. The image is the one embedded
    in that article's PDF.
Neither image is redistributed: put them in sources/ (see the README). Each output PNG has two
panels of the same crop: the figure as published, and the figure with markers added:
  - black open circle and caps: mean +/- SD of sheet rows 4-27 (24 plants; no cell reproduced
    by a generator);
  - red open diamond and caps: mean +/- SD of all 72 rows (4-75) of a column with cells that
    replay.py reproduces (compare.csv);
  - blue open diamond and caps: mean +/- SD of all 72 rows of a column with no reproduced cell.
The y calibration uses two labelled tick marks of each panel (pixel rows below; the 0 and 80 cm
ticks). Bar positions are read from the image (runs of non-white pixels just above the x axis)
and each bar top is the first non-white row of the bar body, read beside the error-bar stem.
The measured bar heights and the recomputed means go to figure_comparison.csv.
Needs Pillow, NumPy, matplotlib and PyMuPDF.
"""
import csv
import io
from pathlib import Path

import fitz
import matplotlib
import numpy as np
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
OUT = HERE / "overlays"
TOL = 0.3          # cm: a bar "equals" a mean when its measured top is within this distance
WHITE = 235        # a pixel is white when all of its RGB channels are >= this
DRAW_TICKS = False  # True draws a short mark at each labelled tick value (calibration check)

FIGURES = [
    dict(name="2a", out="figure_2a_overlay.png",
         title="Fig. 2a", credit="Medina-Ramos et al. 2026",
         image=lambda: Image.open(SRC / "ijms-27-10552-g002.webp").convert("RGB"),
         crop=(0, 0, 800, 470),
         # tick marks: 0 cm at pixel row 380.5, 80 cm at pixel row 45.0 (left axis, x = 88)
         ycal=((380.5, 0.0), (45.0, 80.0)), ticks=[0, 20, 40, 60, 80],
         axis_row=372, x_range=(97, 720), body_from=376,
         data="plant_height_biocontrol.csv",
         groups=["Ph", "PDM", "eDNAFCm 50 + DM", "eDNAFCm 100 + DM", "eDNAFCm 150 + DM",
                 "PCm", "eDNAFCm 50 + Cm", "eDNAFCm 100 + Cm", "eDNAFCm 150 + Cm"],
         sheet="Biocontrol", lw=0.7, ms=3, scale=1.4),
    dict(name="ref31_1a", out="plants2026_figure_1a_overlay.png",
         title="Plants 2026 (ref. 31), Fig. 1a",
         credit="Carbajal-Valenzuela et al. 2026",
         image=lambda: _pdf_image(SRC / "ref31" / "plants15111599.pdf", 2),
         crop=(30, 280, 1800, 1290),
         # tick marks: 0 cm at pixel row 1204.5, 80 cm at pixel row 318.5 (left axis, x = 155)
         ycal=((1204.5, 0.0), (318.5, 80.0)), ticks=[0, 20, 40, 60, 80],
         axis_row=1190, x_range=(180, 1800), body_from=1195,
         data="plant_height_biostimulacion.csv",
         groups=["Ph", "eDNAFCmm 50", "eDNAFCmm 100", "eDNAFCmm 150"],
         sheet="Biostimulacion", lw=1.2, ms=6, scale=0.65),
]
DAYS = [0, 5, 15, 30]


def _pdf_image(pdf, page):
    """The largest image embedded on a page of a PDF."""
    doc = fitz.open(pdf)
    imgs = doc[page].get_images(full=True)
    xref = max(imgs, key=lambda t: t[2] * t[3])[0]
    return Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")


def bars_in(g, row, x0, x1):
    """Runs of non-white pixels along one image row: the bars, left to right."""
    m = g[row, x0:x1] < WHITE
    runs, start = [], None
    for i, v in enumerate(m):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= 8:
                runs.append((x0 + start, x0 + i - 1))
            start = None
    return runs


def bar_top(g, xl, xr, y0):
    """First non-white row of the bar body, read 2-3 px inside both edges (beside the stem)."""
    tops = []
    for xs in (xl + 2, xl + 3, xr - 3, xr - 2):
        y = y0
        while g[y - 1, xs] < WHITE:
            y -= 1
        tops.append(y)
    return float(np.median(tops))


def read_sheet(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0][1:], np.array([[float(x) for x in r[1:]] for r in rows[1:]])


def reproduced_columns(sheet):
    with open(HERE / "compare.csv", encoding="utf-8") as f:
        rows = [r["column"] for r in csv.DictReader(f) if r["sheet"] == sheet]
    return {c: rows.count(c) for c in set(rows)}


def main():
    OUT.mkdir(exist_ok=True)
    table = []
    for fig in FIGURES:
        img = fig["image"]()
        g = np.asarray(img).astype(int).min(axis=2)
        (p0, v0), (p1, v1) = fig["ycal"]
        to_val = lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0)      # noqa: E731
        to_pix = lambda v: p0 + (v - v0) * (p1 - p0) / (v1 - v0)      # noqa: E731
        names, V = read_sheet(fig["data"])
        rep = reproduced_columns(fig["sheet"])
        bars = bars_in(g, fig["axis_row"], *fig["x_range"])
        ng = len(fig["groups"])
        assert len(bars) == ng * 4, (fig["name"], len(bars))
        x0, y0c, x1, y1c = fig["crop"]
        crop = np.asarray(img)[y0c:y1c, x0:x1]
        h, w = crop.shape[:2]
        fs = 11
        k = fig["scale"] / 150          # inches per image pixel at 150 dpi
        fig_, axes = plt.subplots(1, 2, figsize=(2 * w * k, h * k + 1.6), dpi=150)
        for ax in axes:
            ax.imshow(crop, extent=(x0, x1, y1c, y0c))
            ax.set_axis_off()
        ax = axes[1]
        n_ok_24 = n_ok_72 = 0
        for i, (xl, xr) in enumerate(bars):
            day, grp = DAYS[i // ng], fig["groups"][i % ng]
            col = f"{grp} {day} dpi"
            c = names.index(col)
            top = to_val(bar_top(g, xl, xr, fig["body_from"]))
            m24, s24 = V[:24, c].mean(), V[:24, c].std(ddof=1)
            m72, s72 = V[:, c].mean(), V[:, c].std(ddof=1)
            ok24, ok72 = abs(top - m24) <= TOL, abs(top - m72) <= TOL
            n_ok_24 += ok24
            n_ok_72 += ok72
            n_rep = rep.get(col, 0)
            table.append({"figure": fig["name"], "sheet": fig["sheet"], "column": col,
                          "bar_measured_cm": f"{top:.2f}",
                          "mean_rows_4_27": f"{m24:.2f}", "sd_rows_4_27": f"{s24:.2f}",
                          "mean_rows_4_75": f"{m72:.2f}", "sd_rows_4_75": f"{s72:.2f}",
                          "diff_rows_4_27": f"{top - m24:+.2f}", "diff_rows_4_75": f"{top - m72:+.2f}",
                          "reproduced_cells": n_rep})
            xc = (xl + xr) / 2
            dx = (xr - xl) * 0.22
            colour = "red" if n_rep else "blue"
            for x, m, s, mk, cl in ((xc - dx, m72, s72, "D", colour), (xc + dx, m24, s24, "o", "black")):
                y, ylo, yhi = to_pix(m), to_pix(m - s), to_pix(m + s)
                ax.plot([x, x], [ylo, yhi], color=cl, lw=fig["lw"] * 0.8)
                for yy in (ylo, yhi):
                    ax.plot([x - dx * 0.8, x + dx * 0.8], [yy, yy], color=cl, lw=fig["lw"])
                ax.plot([x], [y], marker=mk, mfc="none", mec=cl, ms=fig["ms"], mew=fig["lw"])
        if DRAW_TICKS:
            for t in fig["ticks"]:
                ax.plot([x0 + 5, x0 + 60], [to_pix(t)] * 2, color="magenta", lw=0.6)
        nb = len(bars)
        axes[0].set_title(f"{fig['title']} as published", fontsize=fs)
        axes[1].set_title(f"{fig['title']}: {n_ok_24} of {nb} bars equal the mean of sheet rows 4-27,\n"
                          f"{n_ok_72} of {nb} the mean of all 72 rows (\u00b1{TOL} cm; {fig['sheet']} sheet)",
                          fontsize=fs)
        handles = [
            plt.Line2D([], [], marker="o", mfc="none", mec="black", color="black", lw=0.8,
                       label="mean \u00b1 SD, sheet rows 4-27 (24 plants, none reproduced)"),
            plt.Line2D([], [], marker="D", mfc="none", mec="red", color="red", lw=0.8,
                       label="mean \u00b1 SD, all 72 rows; column with cells reproduced by\n"
                             "np.random.seed(42) normal/uniform"),
        ]
        if any(r["reproduced_cells"] == 0 for r in table if r["figure"] == fig["name"]):
            handles.append(plt.Line2D([], [], marker="D", mfc="none", mec="blue", color="blue", lw=0.8,
                                      label="mean \u00b1 SD, all 72 rows; column with no reproduced cell"))
        fig_.legend(handles=handles, loc="lower center", ncol=len(handles), fontsize=fs - 2,
                    frameon=False)
        fig_.tight_layout(rect=(0, 0.1, 1, 1))
        fig_.savefig(OUT / fig["out"], dpi=150)
        plt.close(fig_)
        print(f"{fig['out']}: {n_ok_24} of {nb} bars within {TOL} cm of the rows 4-27 mean, "
              f"{n_ok_72} of {nb} within {TOL} cm of the 72-row mean")
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, list(table[0]))
        wr.writeheader()
        wr.writerows(table)


if __name__ == "__main__":
    main()

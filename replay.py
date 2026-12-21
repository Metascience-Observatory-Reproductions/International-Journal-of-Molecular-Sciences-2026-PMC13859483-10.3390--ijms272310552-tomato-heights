"""Regenerate the plant-height cells of the supplementary workbook that equal NumPy output.

Two blocks, each drawn after np.random.seed(42) (NumPy's legacy RandomState, whose streams
have not changed between NumPy versions):
  1. rows 28-51 of the four Ph columns (A-D): np.random.normal(mean, sd, 24) per column;
  2. rows 52-75 of all 16 columns (A-P) of sheet "Biostimulacion":
     np.random.uniform(low, high, 24) per column.
Both are rounded to one decimal. The Ph columns A-D of sheet "Biocontrol" repeat the
Biostimulacion Ph columns cell for cell, so their rows 28-75 are compared as well.

Reads plant_height_biostimulacion.csv and plant_height_biocontrol.csv (transcriptions of the
workbook), writes compare.csv (published, generated, diff for every compared cell) and exits
non-zero unless every compared cell equals its generated value rounded to one decimal.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLS = "ABCDEFGHIJKLMNOP"

# (mean, sd) of the four Ph columns, rows 28-51: 0, 5, 15, 30 dpi
NORMAL = [(23.5, 3.5), (30, 4), (40.5, 4.5), (49.5, 6.5)]
# (low, high) of the 16 columns A-P, rows 52-75: Ph, eDNAFCmm 50, 100, 150 x 0, 5, 15, 30 dpi
UNIFORM = [(15, 30), (20, 40), (25, 45), (30, 60),
           (18, 25), (26, 40), (40, 60), (45, 70),
           (20, 25), (28, 38), (34, 58), (42, 68),
           (20, 25), (28, 36), (37, 48), (40, 56)]


def generate():
    """Return {(column letter, sheet row): (generated value, block, stream position)}."""
    out = {}
    np.random.seed(42)
    for c, (mean, sd) in enumerate(NORMAL):
        x = np.random.normal(mean, sd, 24)
        for i in range(24):
            out[(COLS[c], 28 + i)] = (float(x[i]), "normal", 24 * c + i)
    np.random.seed(42)
    for c, (low, high) in enumerate(UNIFORM):
        x = np.random.uniform(low, high, 24)
        for i in range(24):
            out[(COLS[c], 52 + i)] = (float(x[i]), "uniform", 24 * c + i)
    return out


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], rows[1:]
    return header[1:], {int(r[0]): r[1:] for r in body}


def main():
    gen = generate()
    out, tally = [], {}
    for sheet, fname in [("Biostimulacion", "plant_height_biostimulacion.csv"),
                         ("Biocontrol", "plant_height_biocontrol.csv")]:
        names, rows = read(fname)
        for (col, row), (g, block, pos) in sorted(gen.items(), key=lambda k: (COLS.index(k[0][0]), k[0][1])):
            ci = COLS.index(col)
            if sheet == "Biocontrol" and ci >= 4:
                continue   # Biocontrol columns E onwards are other treatments
            pub = float(rows[row][ci])
            ok = pub == round(g, 1)
            key = (sheet, block)
            t = tally.setdefault(key, [0, 0])
            t[0] += ok
            t[1] += 1
            d = pub - g
            out.append({"sheet": sheet, "cell": f"{col}{row}", "sheet_row": row, "column": names[ci],
                        "block": block, "stream_position": pos, "published": rows[row][ci],
                        "generated": repr(g), "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    labels = {"normal": "rows 28-51, Ph columns A-D, np.random.normal after seed 42",
              "uniform": "rows 52-75, columns A-P, np.random.uniform after seed 42",
              "uniform_ph": "rows 52-75, Ph columns A-D, np.random.uniform after seed 42"}
    for (sheet, block), (k, n) in tally.items():
        label = labels["uniform_ph" if sheet == "Biocontrol" and block == "uniform" else block]
        print(f"{sheet}, {label}: {k} of {n} cells reproduced")
    ok = sum(t[0] for t in tally.values())
    n = sum(t[1] for t in tally.values())
    print(f"\n{ok} of {n} cells reproduced (480 distinct generated values; the 192 Biocontrol "
          f"cells repeat Biostimulacion Ph cells).")
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main())

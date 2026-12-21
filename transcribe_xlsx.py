"""Transcribe the plant-height sections of the supplementary workbook into CSV.

Reads sources/ijms-4636616-supplementary.xlsx (the paper's Supplementary Material, file
ijms-27-10552-s001.zip) and writes
  plant_height_biostimulacion.csv  sheet "Biostimulacion", cells A4:P75 (4 groups x 4 days)
  plant_height_biocontrol.csv      sheet "Biocontrol",     cells A4:AJ75 (9 groups x 4 days)
Column names join the group header of row 2 and the day of row 3 ("Ph 0 dpi"). Values are
written with repr() of the stored number, so 24.5 stays 24.5 and 30 stays 30.
Needs openpyxl.
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "ijms-4636616-supplementary.xlsx"


def text(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return repr(v)


def dump(ws, ncols, out):
    names, group = [], None
    for c in range(1, ncols + 1):
        if ws.cell(2, c).value is not None:
            group = str(ws.cell(2, c).value).strip()
        names.append(f"{group} {ws.cell(3, c).value} dpi")
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet_row"] + names)
        for r in range(4, 76):
            w.writerow([r] + [text(ws.cell(r, c).value) for c in range(1, ncols + 1)])
    print(f"{out}: rows 4-75, columns A-{get_column_letter(ncols)}")


wb = openpyxl.load_workbook(XLSX, data_only=True)
dump(wb["Biostimulacion"], 16, "plant_height_biostimulacion.csv")
dump(wb["Biocontrol"], 36, "plant_height_biocontrol.csv")

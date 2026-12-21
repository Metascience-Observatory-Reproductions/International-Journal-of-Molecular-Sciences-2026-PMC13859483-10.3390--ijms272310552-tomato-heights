"""Search every sheet of the supplementary workbook for stretches equal to seed-42 NumPy draws.

For every run of >= 10 consecutive numeric cells (down a column or along a row) of every sheet
of sources/ijms-4636616-supplementary.xlsx, each 10-cell window is fitted by least squares as
a + b * draw against every offset 0-4990 of three NumPy legacy streams after
np.random.seed(42): random_sample (uniform), standard_normal, and standard_normal after one
random_sample. A window is a hit when every cell is within 0.55 units of its last printed
decimal of the fit and |b| is more than 20 times that tolerance. Hits are grouped into blocks
(same sheet, column or row, stream and offset - cell index) and written to
seed42_window_search.txt. Needs openpyxl.
"""
import re
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
XLSX = HERE.parent / "sources" / "ijms-4636616-supplementary.xlsx"
N, K = 5000, 10

rs = np.random.RandomState(42)
streams = {"uniform": rs.random_sample(N)}
rs = np.random.RandomState(42)
streams["normal"] = rs.standard_normal(N)
rs = np.random.RandomState(42)
rs.random_sample(1)
streams["normal_odd"] = rs.standard_normal(N)
windows = {n: sliding_window_view(s, K) for n, s in streams.items()}


def decimals(v):
    for d in range(8):
        if abs(round(v, d) - v) < 1e-9:
            return d
    return 8


def runs(cells):
    cur = []
    for coord, v in cells:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            cur.append((coord, float(v)))
            continue
        if len(cur) >= K:
            yield cur
        cur = []
    if len(cur) >= K:
        yield cur


def colrow(coord):
    m = re.match(r"([A-Z]+)(\d+)", coord)
    c = 0
    for ch in m[1]:
        c = c * 26 + ord(ch) - 64
    return c, int(m[2])


wb = openpyxl.load_workbook(XLSX, data_only=True)
hits, n_runs, n_windows = [], 0, 0
for ws in wb:
    seqs = [list(runs([(c.coordinate, c.value) for c in col])) for col in ws.iter_cols()]
    seqs += [list(runs([(c.coordinate, c.value) for c in row])) for row in ws.iter_rows()]
    for run in (r for s in seqs for r in s):
        n_runs += 1
        y = np.array([v for _, v in run])
        for i in range(len(y) - K + 1):
            w = y[i:i + K]
            if np.ptp(w) == 0:
                continue
            n_windows += 1
            tol = 0.55 * 10.0 ** -max(decimals(v) for v in w)
            for name, X in windows.items():
                xc = X - X.mean(1, keepdims=True)
                wc = w - w.mean()
                b = (xc @ wc) / (xc ** 2).sum(1)
                a = w.mean() - b * X.mean(1)
                res = np.abs(w[None, :] - (a[:, None] + b[:, None] * X)).max(1)
                for o in np.where((res <= tol) & (np.abs(b) > 20 * tol))[0]:
                    hits.append((ws.title.strip(), run[i][0], run[i + K - 1][0], name, int(o)))

blocks = {}
for sheet, s, e, name, o in hits:
    (c1, r1), (c2, r2) = colrow(s), colrow(e)
    down = c1 == c2
    lead, fixed = (r1, c1) if down else (c1, r1)
    key = (sheet, name, down, fixed, lead - o)
    lo, hi, olo = blocks.get(key, (lead, lead + K - 1, o))
    blocks[key] = (min(lo, lead), max(hi, lead + K - 1), min(olo, o))
with open(HERE / "seed42_window_search.txt", "w", encoding="utf-8") as f:
    f.write(f"{n_runs} runs of >= {K} numeric cells, {n_windows} windows, offsets 0-{N - K}\n")
    f.write(f"{len(hits)} window hits in {len(blocks)} blocks\n")
    f.write("sheet\tstream\tdirection\tcolumn/row\tcells\tdraws\n")
    for (sheet, name, down, fixed, _), (lo, hi, o) in sorted(blocks.items()):
        where = openpyxl.utils.get_column_letter(fixed) if down else str(fixed)
        cells = f"{where}{lo}:{where}{hi}" if down else f"{openpyxl.utils.get_column_letter(lo)}{fixed}:{openpyxl.utils.get_column_letter(hi)}{fixed}"
        f.write(f"{sheet}\t{name}\t{'column' if down else 'row'}\t{where}\t{cells}\t{o}-{o + hi - lo}\n")
print(open(HERE / "seed42_window_search.txt").read())

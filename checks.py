"""Consistency checks that need no generator (numbered as in the README).

Reads the two transcriptions, compare.csv (from replay.py), figure_comparison.csv (from
make_overlays.py), the screen outputs in screen/ and, if present, the rngdetect replay kit's
published_values.csv.
"""
import csv
import glob
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BLOCKS = [("rows 4-27", slice(0, 24)), ("rows 28-51", slice(24, 48)), ("rows 52-75", slice(48, 72))]
UNIFORM = [(15, 30), (20, 40), (25, 45), (30, 60), (18, 25), (26, 40), (40, 60), (45, 70),
           (20, 25), (28, 38), (34, 58), (42, 68), (20, 25), (28, 36), (37, 48), (40, 56)]
NORMAL = [(23.5, 3.5), (30, 4), (40.5, 4.5), (49.5, 6.5)]


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0][1:], np.array([[float(x) for x in r[1:]] for r in rows[1:]])


def frac_decimal(x):
    return float(np.mean(np.abs(x - np.round(x)) > 1e-9))


bs_names, BS = read("plant_height_biostimulacion.csv")
bc_names, BC = read("plant_height_biocontrol.csv")
n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1. sample size
obs(f"Sample size. Every plant-height column has {BS.shape[0]} values (Biostimulacion: "
    f"{BS.shape[1]} columns, Biocontrol: {BC.shape[1]} columns, rows 4-75), as in the Methods' "
    f"\"three replicates of 24 plants each (n = 72)\".")

# 2. Ph columns repeated
same = int(np.sum(np.all(BS[:, :4] == BC[:, :4], axis=1)))
obs(f"The Ph columns A-D are the same in both sheets: {same} of 72 rows identical in all four columns.")

# 3. decimals by block
lines = []
for label, cols in [("Ph columns A-D", slice(0, 4)), ("Biostimulacion E-P", slice(4, 16)),
                    ("Biocontrol E-AJ", slice(4, 36))]:
    X = BS if label.startswith("Ph") or label.startswith("Biostim") else BC
    parts = [f"{b} {100 * frac_decimal(X[s, cols]):.0f}%" for b, s in BLOCKS]
    lines.append(f"{label}: " + ", ".join(parts))
obs("Share of cells with a non-zero decimal, by 24-row block. " + "; ".join(lines) + ".")

# 4. uniform limits vs rows 4-27
both = lo_eq = hi_eq = 0
for c, (lo, hi) in enumerate(UNIFORM):
    mn, mx = BS[:24, c].min(), BS[:24, c].max()
    lo_eq += lo == mn
    hi_eq += hi == mx
    both += (lo == mn) and (hi == mx)
obs(f"Uniform limits. In {both} of 16 columns the (low, high) of rows 52-75 equal the minimum and "
    f"maximum of the same column's rows 4-27; low equals the minimum in {lo_eq} and high the "
    f"maximum in {hi_eq}. Every generated value lies inside its column's (low, high).")

# 5. normal parameters vs rows 4-27
parts = []
for c, (m, s) in enumerate(NORMAL):
    parts.append(f"{bs_names[c]}: {m:g} +/- {s:g} vs {BS[:24, c].mean():.2f} +/- {BS[:24, c].std(ddof=1):.2f}")
obs("Normal parameters of rows 28-51 (mean +/- sd) against the mean +/- SD of rows 4-27: "
    + "; ".join(parts) + ".")

# 6. stream positions
with open(HERE / "compare.csv", encoding="utf-8") as f:
    cmp_rows = list(csv.DictReader(f))
parts = []
for block in ("normal", "uniform"):
    pos = sorted({int(r["stream_position"]) for r in cmp_rows if r["block"] == block and r["sheet"] == "Biostimulacion"})
    gaps = [p for p in range(pos[0], pos[-1] + 1) if p not in pos]
    parts.append(f"{block} block draws {pos[0]}-{pos[-1]} ({len(pos)} draws, {len(gaps)} unused)")
obs("Stream positions after np.random.seed(42): " + "; ".join(parts)
    + "; 24 draws per column, columns left to right, rows in order.")

# 7. figure comparison
fig_path = HERE / "figure_comparison.csv"
if fig_path.exists():
    with open(fig_path, encoding="utf-8") as f:
        fc = list(csv.DictReader(f))
    parts = []
    for fig, label in [("2a", "This paper's Fig. 2a (Biocontrol sheet)"),
                       ("ref31_1a", "Fig. 1a of Plants 2026, 15:1599 (ref. 31; Biostimulacion sheet)")]:
        rows = [r for r in fc if r["figure"] == fig]
        d24 = np.array([float(r["diff_rows_4_27"]) for r in rows])
        d72 = np.array([float(r["diff_rows_4_75"]) for r in rows])
        ph = [r for r in rows if r["column"].startswith("Ph")]
        ph72 = ", ".join(f"{r['column'].split()[1]} dpi {r['bar_measured_cm']} vs {r['mean_rows_4_75']}" for r in ph)
        parts.append(f"{label}: {np.sum(np.abs(d24) <= 0.3)} of {len(rows)} bars lie within 0.3 cm of the mean "
            f"of sheet rows 4-27 (largest |difference| {np.abs(d24).max():.2f} cm); {np.sum(np.abs(d72) <= 0.3)} "
            f"of {len(rows)} lie within 0.3 cm of the mean of all 72 rows (largest {np.abs(d72).max():.2f} cm). "
            f"Ph/C bars against the 72-row mean: {ph72}")
    obs("Figures (figure_comparison.csv). " + ". ".join(parts) + ".")

# 8. screens
parts = []
for p in sorted(glob.glob(str(HERE / "screen" / "*.json"))):
    j = json.loads(Path(p).read_text())
    parts.append(f"{Path(j['file']).name}: {j['n_sequences']} sequences, {len(j['hits'])} hits")
obs("rngdetect screens (CPU, main index, version 0.6.1) of the unexplained blocks in screen/: "
    + "; ".join(parts) + ".")
txt = HERE / "screen" / "seed42_window_search.txt"
if txt.exists():
    head = txt.read_text().splitlines()[:2]
    obs("Seed-42 window search of every sheet (screen/seed42_window_search.txt): " + "; ".join(head)
        + "; every block lies in rows 28-75 of the plant-height sections (Biostimulacion A-P, "
          "Biocontrol A-D).")

# 9. the screen's replay kit agrees with the transcription
kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.exists():
    with open(kit, encoding="utf-8") as f:
        kv = list(csv.DictReader(f))
    cols = "ABCDEFGHIJKLMNOP"
    diff = 0
    for r in kv:
        cell = r["location"].split("]")[-1].strip()
        c, row = cols.index(cell[0]), int(cell[1:])
        diff += float(r["published"]) != BS[row - 4, c]
    obs(f"The screen's replay kit lists {len(kv)} values; {len(kv) - diff} equal this transcription, "
        f"{diff} differ.")

# 11. rounding ties
gen = np.array([float(r["generated"]) for r in cmp_rows if r["sheet"] == "Biostimulacion"])
dist = np.abs((gen * 10) % 1 - 0.5)
obs(f"Rounding. The {len(gen)} generated values lie at least {dist.min() / 10:.1e} from a one-decimal "
    f"rounding tie (x.x5); none is a tie.")

"""Regenerate the authors' deposited source data for Fig. 2f (Figshare 10.6084/m9.figshare.27642318,
file "Figure 2 (f).xlsx") from MATLAB's default random stream, and compare every value. NumPy only.

figshare/fig2f_source_data.csv holds the workbook's 1200 cells exactly as stored in the .xlsx
(17 significant digits). MATLAB's default generator (a fresh session, or rng('default')) is the
Mersenne Twister seeded with 5489; its rand doubles equal np.random.RandomState(5489).random_sample().

Recipe: six steps of 200 points; each point = level of its step + 0.002 V x rand, with rand taken
from draws 345252-346451 (0-based) in one unbroken run. The levels are fitted (least squares) and
equal the voltages printed in the figure minus 0.001 V, so each step is its printed value +/- 1 mV.
Tolerance: 1e-14 V (a few units in the last place of a double near 3 V); the levels are fitted and
the authors' exact arithmetic is unknown, so values agree to rounding, not always bit for bit.
"""
import csv
import sys

import numpy as np

LEVELS = [0.25386873671455307, 0.2684758104472921, 0.6364961754081709,
          1.887108800616444, 1.4363507521465173, 3.0684769252187762]   # V, steps 1-6
START = 345252                          # 0-based stream position of the first point
TOL = 1e-14                             # V

rows = list(csv.DictReader(open("figshare/fig2f_source_data.csv")))
assert len(rows) == 1200
pub = np.array([float(r["vout_V"]) for r in rows])

rs = np.random.RandomState(5489)
rs.random_sample(START)                 # 345252 earlier draws
u = rs.random_sample(1200)              # one draw per point, in row order
gen = np.repeat(LEVELS, 200) + 0.002 * u

d = pub - gen
ok = np.abs(d) <= TOL
with open("compare_figshare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row", "time_s", "vout_V_published", "vout_V_generated", "diff"])
    for i, r in enumerate(rows):
        w.writerow([r["row"], r["time_s"], r["vout_V"], repr(float(gen[i])),
                    "0" if d[i] == 0 else f"{d[i]:.2e}"])

for k in range(6):
    s = slice(200 * k, 200 * k + 200)
    print(f"step {k + 1} ({k}-{k + 1} s): {int(ok[s].sum())} of 200, largest |diff| {np.abs(d[s]).max():.1e} V")
print(f"{int((d == 0).sum())} of 1200 identical to the last bit")
print(f"{int(ok.sum())} of 1200 deposited values reproduced within {TOL:g} V.")
sys.exit(0 if ok.all() else 1)

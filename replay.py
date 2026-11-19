"""Regenerate the blue dots of the Fig. 2f inset in PMC11695594 (Nature Communications 2025,
doi:10.1038/s41467-024-55395-4) from MATLAB's default random stream, and compare them with the
page coordinates stored in the article PDF (dac_inset_points.csv). NumPy only.

MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
with 5489; its rand doubles equal np.random.RandomState(5489).random_sample().
"""
import csv
import sys

import numpy as np

# axis of the inset, read from the figure: left axis 0.22 V (bottom tick) to 0.25 V (top tick);
# the ticks' centres sit at these PDF page y coordinates (points)
Y0, H = 462.654997558, 37.001          # page y of 0.22 V, and points per 0.03 V
V0, VSPAN = 0.22, 0.03

rs = np.random.RandomState(5489)
rs.random_sample(12149)                 # 12149 earlier draws
u = rs.random_sample(101)               # the 101 blue dots
level = np.r_[np.full(51, 0.2258838), np.full(50, 0.2390406)]   # V, dots 1-51 and 52-101
v = level + 0.005 * u                   # |V_out,DAC| in volts
y = Y0 + (v - V0) / VSPAN * H           # page y coordinate (points), before the PDF's rounding

rows = [r for r in csv.DictReader(open("dac_inset_points.csv")) if r["series"] == "blue"]
assert len(rows) == 101
pub = np.array([float(r["y_pt"]) for r in rows])
ok = np.floor(y * 1000 + 0.5).astype(int) == np.round(pub * 1000).astype(int)   # round to 3 decimals

with open("compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["point", "x_pt", "y_pt_published", "y_pt_generated", "y_pt_diff",
                "V_generated"])
    for i, r in enumerate(rows):
        d = pub[i] - y[i]
        w.writerow([i + 1, r["x_pt"], r["y_pt"], repr(float(y[i])),
                    "0" if d == 0 else f"{d:.2e}", repr(float(v[i]))])

print("blue dots 1-51  :", int(ok[:51].sum()), "of 51")
print("blue dots 52-101:", int(ok[51:].sum()), "of 50")
print(f"largest |published - generated| = {np.abs(pub - y).max():.2e} pt (half a rounding step = 5e-04)")
print(f"{int(ok.sum())} of {ok.size} published coordinates reproduced at their stored precision (3 decimals).")
sys.exit(0 if ok.all() else 1)

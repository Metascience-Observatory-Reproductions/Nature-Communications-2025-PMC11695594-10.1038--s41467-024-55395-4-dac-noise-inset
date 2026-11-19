"""Consistency checks on the Fig. 2f inset points (dac_inset_points.csv). NumPy only."""
import csv

import numpy as np

rows = list(csv.DictReader(open("dac_inset_points.csv")))
blue = [r for r in rows if r["series"] == "blue"]
red = [r for r in rows if r["series"] == "red"]
yb = np.array([float(r["y_pt"]) for r in blue])
yr = np.array([float(r["y_pt"]) for r in red])
xb = np.array([float(r["x_pt"]) for r in blue])
raw = np.array([float(r["y_stream_text"]) for r in rows])

# axis calibration read from the figure's tick marks (PDF page y, points)
Y0, H = 462.654997558, 37.001          # blue axis: 0.22 V at Y0, 0.25 V at Y0 + H
YR0 = 481.156                          # red axis: 0 uV; the axis runs -50 to +50 uV over the same H
vb = 0.22 + (yb - Y0) / H * 0.03       # volts
ur = (yr - YR0) / H * 100.0            # microvolts

u = np.random.RandomState(5489).random_sample(12149 + 101 + 200000)
print("1. Stored precision")
f32 = np.round(raw, 3).astype(np.float32).astype(np.float64)
print(f"   all {raw.size} stored coordinates are 3-decimal values written as 32-bit floats:",
      bool(np.abs(f32 - raw).max() < 1e-6))
print(f"   x spacing of the dots: {np.diff(xb).min():.3f} to {np.diff(xb).max():.3f} pt (same x for blue and red:",
      bool(np.allclose(xb, [float(r['x_pt']) for r in red])), ")")

print("2. The blue dots in volts (axis 0.22-0.25 V)")
for name, sl in (("dots 1-51 ", slice(0, 51)), ("dots 52-101", slice(51, 101))):
    s = vb[sl]
    print(f"   {name}: min {s.min():.5f}, max {s.max():.5f}, width {1e3*(s.max()-s.min()):.3f} mV, mean {s.mean():.5f}")
print(f"   difference of the two means: {1e3*(vb[51:].mean()-vb[:51].mean()):.2f} mV")
print('   the paper: "The unit quantization voltage (UQV) reached 14.15 mV, and the noise level remained at 24 μV"')
print(f"   20*log10(14.15 mV / 24 uV) = {20*np.log10(14.15e-3/24e-6):.1f} dB (paper: 55.4 dB)")

print("3. Fit of the blue dots to the stream: slope and levels with a free offset per level")
for name, sl in (("dots 1-51 ", slice(0, 51)), ("dots 52-101", slice(51, 101))):
    A = np.c_[np.ones(len(vb[sl])), u[12149:12250][sl]]
    c = np.linalg.lstsq(A, vb[sl], rcond=None)[0]
    print(f"   {name}: level {c[0]:.6f} V, slope {1e3*c[1]:.4f} mV per unit draw, max residual {1e6*np.abs(A@c-vb[sl]).max():.2f} uV")

print("4. Same recipe at other stream offsets (slope fixed at 5 mV, level refitted per block, 3-decimal rounding)")
def exact(off):
    d = u[off:off + 101]
    n = 0
    for sl in (slice(0, 51), slice(51, 101)):
        r = yb[sl] - H / 0.03 * 0.005 * d[sl]
        lo, hi = r.max() - 5e-4, r.min() + 5e-4      # level interval that rounds every dot correctly
        if lo <= hi:
            n += sl.stop - sl.start
    return n
res = {o: exact(o) for o in range(12149 - 300, 12149 + 301)}
print(f"   offset 12149: {res[12149]} of 101 dots; best of the other 600 offsets in 11849-12449: {max(v for o, v in res.items() if o != 12149)}")

print("5. Red series (101 dots, same x positions)")
print(f"   range {ur.min():.2f} to {ur.max():.2f} uV, mean {ur.mean():.2f}, SD {ur.std(ddof=1):.2f} uV")
def best_corr(y, lead):
    win = np.lib.stride_tricks.sliding_window_view(u[:lead], 101)
    w = (win - win.mean(1, keepdims=True)) / win.std(1, keepdims=True)
    t = (y - y.mean()) / y.std()
    c = w @ t / 101
    k = int(np.abs(c).argmax())
    return k, c[k]
k, c = best_corr(yr, 100000)
print(f"   strongest correlation with a 101-draw window of the seed-5489 uniform stream (offsets 0-99,899): r = {c:.3f} at {k}")
resid = np.r_[vb[:51] - vb[:51].mean(), vb[51:] - vb[51:].mean()]
k, c = best_corr(resid, 100000)
print(f"   the same for the blue dots after removing the two level means: r = {c:.3f} at offset {k}")

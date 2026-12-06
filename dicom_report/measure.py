"""Estimate size of a bright (fluid) structure across slices by thresholding.

Usage: python -I measure.py <series.npy> <pixel_mm> <slice_spacing_mm> <first_slice> <last_slice> <y0:y1,x0:x1> [percentile]
Box is given as image fractions, slices are 1-based. Results are approximate.
"""
import sys
import numpy as np
from scipy import ndimage

a = np.load(sys.argv[1]); px, step = float(sys.argv[2]), float(sys.argv[3])
s0, s1 = int(sys.argv[4]), int(sys.argv[5])
(y0, y1), (x0, x1) = [map(float, p.split(':')) for p in sys.argv[6].split(',')]
pct = float(sys.argv[7]) if len(sys.argv) > 7 else 99.6
H, W = a.shape[1:]; thr = np.percentile(a, pct); rows = []
for s in range(s0, s1 + 1):
    sub = a[s - 1, int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
    lab, n = ndimage.label(sub > thr)
    if n == 0:
        continue
    sizes = ndimage.sum(np.ones_like(sub), lab, range(1, n + 1)); k = np.argmax(sizes) + 1
    ys, xs = np.where(lab == k)
    rows.append((s, sizes[k - 1] * px * px, (ys.ptp() + 1) * px, (xs.ptp() + 1) * px))
for r in rows:
    print('slice %d  area %.0f mm2  dim1 %.1f mm  dim2 %.1f mm' % r)
big = [r for r in rows if r[1] > 15]
print('extent ~%.0f mm over %d slices, volume ~%.1f mL' % (len(big) * step, len(big), sum(r[1] for r in big) * step / 1000))

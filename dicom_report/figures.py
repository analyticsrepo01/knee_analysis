"""Render annotated key images described in a case file.

Usage: python -I figures.py <work_dir_with_npy> <case.json> <out_dir>

Each entry in case["figures"] may set:
  series  - series-name prefix (e.g. "302")    slice - 1-based slice number
  title   - caption drawn above the image       crop  - [y0, y1, x0, x1] as fractions
  circle  - {"box": [y0, y1, x0, x1], "label": "...", "pad": 1.6}
            circles the largest bright blob inside box (fluid on fat-sat/STIR)
  labels  - [[x_frac, y_frac, "text"], ...] orientation/anatomy labels
"""
import glob, json, os, sys
import numpy as np
from scipy import ndimage
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

W, case, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
os.makedirs(out, exist_ok=True)


def load(prefix):
    return np.load(glob.glob(f'{W}/{prefix}_*.npy')[0])


def blob(img, box, pct=99.6):
    H, Wd = img.shape
    y0, y1, x0, x1 = [int(v * s) for v, s in zip(box, (H, H, Wd, Wd))]
    sub = img[y0:y1, x0:x1]
    lab, n = ndimage.label(sub > np.percentile(img, pct))
    if n == 0:
        return None
    k = np.argmax(ndimage.sum(np.ones_like(sub), lab, range(1, n + 1))) + 1
    ys, xs = np.where(lab == k)
    return xs.mean() + x0, ys.mean() + y0, xs.ptp() + 1, ys.ptp() + 1


for fig in case['figures']:
    a = load(fig['series']); im = a[fig['slice'] - 1]
    lo, hi = np.percentile(a, [1, 99.7]); H, Wd = im.shape
    f, ax = plt.subplots(figsize=(6, 6), facecolor='k')
    ax.imshow(im, cmap='gray', vmin=lo, vmax=hi); ax.axis('off')
    if 'circle' in fig:
        c = fig['circle']; b = blob(im, c['box'])
        if b:
            pad = c.get('pad', 1.6)
            ax.add_patch(Ellipse(b[:2], b[2] * pad + 20, b[3] * pad + 20, fill=False, ec='#f43f5e', lw=2.5))
            if c.get('label'):
                ax.text(b[0] + (b[2] * pad + 20) / 2 + 6, b[1], c['label'], color='#f43f5e', fontsize=12, weight='bold', va='center')
        else:
            print(f"warning: no blob found for {fig['id']}")
    for x, y, t in fig.get('labels', []):
        ax.text(x * Wd, y * H, t, color='#7dd3fc', fontsize=11, weight='bold')
    if 'crop' in fig:
        y0, y1, x0, x1 = fig['crop']; ax.set_xlim(x0 * Wd, x1 * Wd); ax.set_ylim(y1 * H, y0 * H)
    ax.set_title(fig['caption'], color='w', fontsize=11)
    plt.savefig(f"{out}/{fig['id']}.png", dpi=90, facecolor='k', bbox_inches='tight'); plt.close()
print(f"{len(case['figures'])} figures -> {out}")

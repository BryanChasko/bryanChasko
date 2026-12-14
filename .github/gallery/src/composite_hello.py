"""fiona hello, friend over a winter plate: blurred village, twinkling string
lights, snow behind her and a few soft flakes in front, her shadow kept soft.
every layer loops on the render frame count.

python3 composite_hello.py <frames dir> <winter plate png> <out webp>
"""
import glob
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

fdir, plate, out = sys.argv[1:4]
frames = sorted(glob.glob(os.path.join(fdir, "f*.png")))
N = len(frames)
W, H = Image.open(frames[0]).size
rng = np.random.default_rng(1214003)

bg = Image.open(plate).convert("RGB")
bw, bh = bg.size
cw = int(bh * W / H)
bg = bg.crop(((bw - cw) // 2, 0, (bw - cw) // 2 + cw, bh)).resize((W, H), Image.LANCZOS)
base = np.asarray(bg.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255
base *= 0.82

# string lights and windows: warm bright spots twinkle slowly
mx, mn = base.max(2), base.min(2)
mask = (mx > 0.62) & (base[..., 0] > base[..., 2] + 0.12)
lab, n = ndimage.label(mask)
sl = ndimage.find_objects(lab)
blobs = []
for k in range(1, n + 1):
    ys, xs = sl[k - 1]
    if (ys.stop - ys.start) * (xs.stop - xs.start) > 900:
        continue
    y0, y1, x0, x1 = max(ys.start - 5, 0), min(ys.stop + 5, H), max(xs.start - 5, 0), min(xs.stop + 5, W)
    m = ndimage.gaussian_filter((lab[y0:y1, x0:x1] == k).astype(np.float32), 2)
    blobs.append(((y0, y1, x0, x1), m / max(m.max(), 1e-6), rng.uniform(0, 2 * math.pi), rng.choice([1, 2])))


def flakes(count, rmin, rmax, alpha, speed):
    return [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(rmin, rmax), rng.uniform(*alpha), rng.choice(speed), rng.uniform(0, 2 * math.pi)) for _ in range(count)]


back = flakes(140, 0.7, 1.6, (0.35, 0.8), (1, 2))
front = flakes(10, 2.2, 3.6, (0.5, 0.85), (1,))


def snow_layer(fl, t, blur):
    L = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(L)
    for x, y, r, a, sp, ph in fl:
        yy = (y + t * sp * (H + 20)) % (H + 20) - 10
        xx = x + 7 * math.sin(2 * math.pi * t + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=int(255 * a))
    return np.asarray(L.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)[..., None] / 255


DROP = 22
SNOW = np.array([0.93, 0.96, 1.0])
out_frames = []
for i, f in enumerate(frames):
    t = i / N
    img = base.copy()
    for (y0, y1, x0, x1), m, ph, sp in blobs:
        g = 0.86 + 0.26 * (0.5 + 0.5 * math.sin(2 * math.pi * sp * t + ph))
        img[y0:y1, x0:x1] *= 1 + (g - 1) * m[..., None]
    s = snow_layer(back, t, 0.5)
    img = img * (1 - s) + SNOW * s
    fg = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32) / 255
    fg = np.concatenate([np.zeros((DROP, W, 4), np.float32), fg[:-DROP]], 0)  # room for her hair under the crt bezel
    a = fg[..., 3:4]
    # shadow-catcher pixels: partial alpha, dark rgb. keep them soft
    sh = (a < 0.97) & (fg[..., :3].max(2, keepdims=True) < 0.08)
    a = np.where(sh, np.minimum(a * 1.8, 0.62), a)
    img = img * (1 - a) + fg[..., :3] * a
    s = snow_layer(front, t, 1.4)
    img = img * (1 - s * 0.8) + SNOW * s * 0.8
    out_frames.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
out_frames[0].save(out, save_all=True, append_images=out_frames[1:], duration=42, loop=0, lossless=True)
out_frames[N // 2].save(os.path.splitext(out)[0] + "-mid.png")
print(out, N, W, H, len(blobs))

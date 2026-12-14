"""animated avatar: ink on lit paper. light circles once per loop, so it repeats clean.
python3 avatar_gif.py avatar.png avatar.gif"""
import math, sys
import numpy as np
from PIL import Image
from scipy import ndimage
src = np.asarray(Image.open(sys.argv[1]).convert("L").resize((400, 400), Image.LANCZOS)).astype(np.float32) / 255
ink = np.clip((0.75 - src) / 0.5, 0, 1)  # 1 where ink
H, W = ink.shape
rng = np.random.default_rng(29641610)
# paper: fine grain plus soft fibers
grain = rng.normal(0, 1, (H, W)).astype(np.float32)
fib = ndimage.gaussian_filter(rng.normal(0, 1, (H, W)), (0.6, 6)).astype(np.float32)
blot = ndimage.gaussian_filter(rng.normal(0, 1, (H, W)), 40).astype(np.float32)
paper_h = 0.5 * ndimage.gaussian_filter(grain, 0.8) + 2.5 * fib + 30 * blot
# ink height: raised, rounded edges
ink_h = ndimage.gaussian_filter(ink, 3) * 3.0 + 0.15 * ndimage.gaussian_filter(grain, 1.2) * ink
height = paper_h * 0.04 + ink_h
gy, gx = np.gradient(height)
nz = np.ones_like(gx)
norm = np.sqrt(gx * gx + gy * gy + nz * nz)
nx, ny, nz = -gx / norm, -gy / norm, nz / norm
shadow_base = ndimage.gaussian_filter(ink, 6)
N = 20
frames = []
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
for i in range(N):
    a = 2 * math.pi * i / N
    lx, ly, lz = math.cos(a) * 0.6, math.sin(a) * 0.6, 0.8
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    # paper color, warm, with a soft lamp pool that drifts with the light
    pool = np.exp(-(((xx - W / 2 - 90 * math.cos(a)) ** 2 + (yy - H / 2 - 90 * math.sin(a)) ** 2) / (2 * 230 ** 2)))
    paper = np.array([0.97, 0.955, 0.93]) * (0.86 + 0.14 * pool[..., None]) * (0.9 + 0.1 * diff[..., None])
    # cast shadow of the ink, opposite the light
    sh = ndimage.shift(shadow_base, (-ly * 7, -lx * 7), order=1)
    paper = paper * (1 - 0.22 * sh[..., None])
    # ink: near black, with a gloss highlight on edges facing the light
    hx, hy, hz = lx, ly, lz + 1
    hl = math.sqrt(hx * hx + hy * hy + hz * hz)
    spec = np.clip(nx * hx / hl + ny * hy / hl + nz * hz / hl, 0, 1) ** 40
    inkc = np.array([0.015, 0.015, 0.02]) + 0.025 * diff[..., None] + 0.5 * spec[..., None]
    out = paper * (1 - ink[..., None]) + inkc * ink[..., None]
    # vignette
    v = 1 - 0.18 * (((xx / W - 0.5) * 2) ** 2 + ((yy / H - 0.5) * 2) ** 2) / 2
    out = out * v[..., None]
    frames.append(Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)))
pal = frames[0].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
q[0].save(sys.argv[2], save_all=True, append_images=q[1:], duration=110, loop=0, optimize=False, disposal=1)
frames[0].save("af0.png"); frames[6].resize((64, 64), Image.LANCZOS).resize((256, 256), Image.NEAREST).save("athumb.png")

"""crt treatment for readme art: barrel warp, rgb split, scanlines, bloom,
vignette, rolling band, rounded bezel. works on stills and animated webp.

python3 crt.py in.(png|webp) out.webp --width 480 [--frames 24] [--ms 80] [--tint g|c|m]
a still input with --frames > 1 gets an animated crt (band roll, flicker).
"""
import argparse
import math

import numpy as np
from PIL import Image, ImageFilter, ImageSequence

TINTS = {"g": (0.85, 1.0, 0.88), "c": (0.85, 0.97, 1.0), "m": (1.0, 0.88, 1.0), "n": (1, 1, 1)}


def warp_maps(w, h, k=0.06):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx / (w - 1)) * 2 - 1, (yy / (h - 1)) * 2 - 1
    r2 = nx * nx + ny * ny
    f = 1 + k * r2
    sx, sy = nx * f, ny * f
    inside = (np.abs(sx) <= 1) & (np.abs(sy) <= 1)
    mx = np.clip(((sx + 1) / 2 * (w - 1)).round().astype(int), 0, w - 1)
    my = np.clip(((sy + 1) / 2 * (h - 1)).round().astype(int), 0, h - 1)
    return mx, my, inside


def bezel_mask(w, h, rad):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = np.maximum(np.maximum(rad - xx, xx - (w - 1 - rad)), 0)
    dy = np.maximum(np.maximum(rad - yy, yy - (h - 1 - rad)), 0)
    d = np.sqrt(dx * dx + dy * dy)
    return np.clip(rad - d, 0, 1)


def treat(frame, i, n, maps, tint, seed):
    a = np.asarray(frame.convert("RGB")).astype(np.float32) / 255
    h, w, _ = a.shape
    mx, my, inside = maps
    # rgb split, 1px each way
    r = np.roll(a[..., 0], 1, axis=1)
    b = np.roll(a[..., 2], -1, axis=1)
    a = np.stack([r, a[..., 1], b], axis=2)
    a = a[my, mx] * inside[..., None]
    # bloom
    blur = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    a = a + 0.28 * blur * blur
    # scanlines
    rows = (np.arange(h) % 3 == 2).astype(np.float32)
    a = a * (1 - 0.32 * rows)[:, None, None]
    # rolling band, one full pass per loop so the loop is seamless
    t = i / max(n, 1)
    yb = (t * (h + 80)) - 40
    band = np.exp(-((np.arange(h) - yb) ** 2) / (2 * 14 ** 2)) * 0.10
    a = a + band[:, None, None]
    # flicker: tiny, deterministic
    rng = np.random.default_rng(seed + i)
    a = a * (1 + rng.uniform(-0.018, 0.018))
    # vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - 0.45 * (((xx / w - 0.5) * 2) ** 2 + ((yy / h - 0.5) * 2) ** 2) ** 1.4 / 2
    a = a * v[..., None] * np.array(tint)
    # bezel
    m = bezel_mask(w, h, max(10, w // 28))
    bez = np.array([0.02, 0.025, 0.03])
    a = a * m[..., None] + bez * (1 - m[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--frames", type=int, default=1)
    ap.add_argument("--ms", type=int, default=80)
    ap.add_argument("--tint", default="n")
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--seed", type=int, default=1213)
    o = ap.parse_args()
    im = Image.open(o.src)
    src = [f.convert("RGB") for f in ImageSequence.Iterator(im)]
    durs = [f.info.get("duration", o.ms) for f in ImageSequence.Iterator(Image.open(o.src))]
    if len(src) == 1 and o.frames > 1:
        src = src * o.frames
        durs = [o.ms] * o.frames
    w = o.width
    h = round(src[0].height * w / src[0].width)
    src = [f.resize((w, h), Image.LANCZOS) for f in src]
    maps = warp_maps(w, h)
    out = [treat(f, i, len(src), maps, TINTS[o.tint], o.seed) for i, f in enumerate(src)]
    if len(out) == 1:
        out[0].save(o.dst, "WEBP", quality=o.quality, method=6)
    else:
        out[0].save(o.dst, "WEBP", save_all=True, append_images=out[1:], duration=durs, loop=0, quality=o.quality, method=6)
    print(o.dst, w, h, len(out))


if __name__ == "__main__":
    main()

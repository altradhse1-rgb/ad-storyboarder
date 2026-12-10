"""Blood-on-the-lens + smear-wipe overlay for the V1 opening (user 2026-12-10).

The car drops on him -> hard cut on the instant before contact -> this overlay:
  0.00-0.12 s  impact: thick splats burst over the lens and a red film covers it fully
  0.12-1.70 s  blood runs: drips crawl downward, the film thickens and darkens
  1.70-2.50 s  a diagonal smear sweeps left->right and clears it, leaving
               smooth smear streaks that thin out and vanish by 3.2 s
Rendered as a liquid surface (height field + glossy light). No body or injury is drawn.

  python3 剪辑/n01_blood.py out.mov [dur=3.4]
"""
import sys, math
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from n01_fx import W, H, FPS, render, ease

rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def blur(a, r):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, np.float32) / 255.0


def fbm(scale, octaves=4):
    out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2, int(scale / 2 ** o))
        n = rng.random((H // s + 2, W // s + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W + 2 * s, H + 2 * s), Image.BICUBIC), np.float32)[:H, :W] / 255
        out += n * amp; tot += amp; amp *= 0.5
    return out / tot


def smooth(e0, e1, x): x = np.clip((x - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)


# --- splat height field: irregular blobs + radial spikes around impact centres
N1 = fbm(90); N2 = fbm(28)
h = np.zeros((H, W), np.float32)
for cx, cy, k in [(930, 470, 1.0), (500, 330, .65), (1430, 620, .75), (260, 830, .45), (1680, 230, .5)]:
    d = np.hypot(xx - cx, yy - cy); ang = np.arctan2(yy - cy, xx - cx)
    spikes = 0.6 + 0.4 * (np.abs(np.sin(ang * rng.integers(5, 9) + rng.uniform(0, 6) + N1 * 5)) ** 3) * (0.5 + N2)
    h = np.maximum(h, np.exp(-(d / (330 * k * spikes)) ** 2) * (0.75 + 0.5 * N1))
for _ in range(140):                                   # flung droplets
    x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(3, 22)
    x0, x1, y0, y1 = int(max(0, x - 3 * r)), int(min(W, x + 3 * r)), int(max(0, y - 3 * r)), int(min(H, y + 3 * r))
    if x1 > x0 and y1 > y0:
        h[y0:y1, x0:x1] = np.maximum(h[y0:y1, x0:x1], np.exp(-((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (2 * r * r)) * 1.1)
SPL = blur(smooth(0.3, 0.65, h + (N2 - 0.5) * 0.45), 3)

DRIPS = [(rng.uniform(0, W), rng.uniform(0, H * .55), rng.uniform(5, 14), rng.uniform(200, 700), rng.uniform(.7, 1.3)) for _ in range(55)]
SMEAR = blur(fbm(220, 2), 2)                                           # large-scale streak variation
SMEAR = (np.sin(yy * 0.03 + SMEAR * 4 + xx * 0.0015) * .5 + .5) ** 3 * (0.4 + 0.6 * fbm(300, 2))            # smooth horizontal smear lanes
SMEAR = np.asarray(Image.fromarray((SMEAR * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H)), np.float32) / 255


def blood_lens(t, dur):
    hit = ease(t / 0.12)
    g = max(0.0, t - 0.12)
    film = hit * (0.90 + 0.08 * ease(g / 1.6))                        # full cover film
    th = SPL * hit                                                     # thick splat layer
    for x, y, w, L, sp in DRIPS:                                       # running drips
        ln = L * ease(g * sp / 1.5)
        if ln < 3: continue
        x0, x1, y0, y1 = int(max(0, x - 2.5 * w)), int(min(W, x + 2.5 * w)), int(y), int(min(H, y + ln + 2 * w))
        if x1 <= x0 or y1 <= y0: continue
        wob = x + np.sin(yy[y0:y1, x0:x1] * 0.02 + x) * 3
        col = np.exp(-((xx[y0:y1, x0:x1] - wob) ** 2) / (2 * w * w))
        tip = smooth(-w, w * 2, y + ln - yy[y0:y1, x0:x1]) * smooth(-w * 3, w * 2, yy[y0:y1, x0:x1] - y)
        bead = np.exp(-((xx[y0:y1, x0:x1] - wob) ** 2 + (yy[y0:y1, x0:x1] - (y + ln)) ** 2) / (2 * (w * 1.5) ** 2))
        th[y0:y1, x0:x1] = np.maximum(th[y0:y1, x0:x1], np.maximum(col * tip, bead) * 0.8)
    a = np.maximum(film, th)
    thick = th
    wp = (t - 1.70) / 0.80                                             # smear wipe
    if wp > 0:
        edge = -350 + ease(wp) * (W + 800) - (yy - H / 2) * 0.4
        cleared = smooth(0, 220, edge - xx)
        resid = SMEAR * 0.6 * (1 - ease((t - 2.15) / 1.05))
        a = a * (1 - cleared) + resid * cleared
        thick = thick * (1 - cleared) + resid * 0.6 * cleared
        lip = np.exp(-((edge - xx) / 60) ** 2) * (wp < 1)              # wet ridge at the wiping edge
        a = np.maximum(a, lip * 0.95); thick = np.maximum(thick, lip)
    a = np.clip(a, 0, 1)
    # liquid shading: light from top-left on the thickness gradient
    hb = blur(np.clip(thick, 0, 1), 7)
    gy, gx = np.gradient(hb)
    spec = np.clip(-(gx + gy) * 18, 0, 1) ** 2 * 0.28
    shade = np.clip((gx + gy) * 12, 0, 1) * 0.12
    base_r = 0.40 - 0.14 * np.clip(thick, 0, 1) - shade
    rgb = np.stack([base_r + spec, 0.015 + spec * 0.75, 0.025 + spec * 0.7], -1)
    out = np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


if __name__ == '__main__':
    out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 3.4
    render(out, blood_lens, dur); print(out)

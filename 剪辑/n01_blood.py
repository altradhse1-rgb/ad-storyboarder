"""Blood-on-the-lens + cloth-wipe overlay for the V1 opening (user 2026-12-10).

The car drops on him -> hard cut on the instant before contact -> this overlay:
  0.00-0.12 s  impact: thick splats burst over the lens and a red film covers it fully
  0.12-1.70 s  blood runs: drips crawl downward, the film thickens and darkens
  1.60-2.35 s  the Supervisor's black glove sweeps a rag across the lens left->right
               (out of focus, touching the lens) and clears it; faint streaks fade by 3.0 s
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


# --- the cloth: a rag in the Supervisor's black glove, red sleeve behind, right against the lens
#     (so it is heavily out of focus and motion-blurred, like a real lens wipe)
CW, CH = 1500, 1900
def _cloth():
    cy, cx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    lr = np.random.default_rng(5)
    def noise(cell):
        n = lr.random((CH // cell + 2, CW // cell + 2))
        return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((CW + 2 * cell, CH + 2 * cell), Image.BICUBIC), np.float32)[:CH, :CW] / 255
    n1, n2, n3 = noise(140), noise(45), noise(14)
    # rag outline: lumpy, bunched cotton, leading edge on the right
    ang = np.arctan2(cy - CH / 2, cx - CW * .55)
    rad = np.hypot((cx - CW * .55) / 600, (cy - CH / 2) / 860) * (1 + 0.07 * np.sin(ang * 4 + 1) + 0.10 * (n1 - .5) + 0.03 * (n2 - .5))
    rag = smooth(1.03, 0.95, rad)
    # creases: several crossing fold directions, sharp-ish ridges
    folds = 0
    for k, (fx, fy, fr) in enumerate([(0.55, 0.85, .010), (0.9, -0.4, .016), (0.2, 1.0, .028)]):
        v = np.sin((cx * fx + cy * fy) * fr + n1 * (5 + k * 2) + k)
        folds = folds + (1 - np.abs(v)) ** 3 / (k + 1)
    tone = 0.86 - 0.30 * np.clip(folds, 0, 1) - 0.06 * n2 + 0.03 * n3      # cotton, light from top-left
    # blood soaked in, smeared along the wiping direction (horizontal streaks), heaviest at the leading edge
    streak = (np.sin(cy * 0.045 + n2 * 4) * .5 + .5) ** 2
    soak = np.clip(smooth(CW * .50, CW * .95, cx + (n1 - .5) * 380) * (0.55 + 0.45 * streak) + 0.25 * smooth(.62, .8, n1) * smooth(CW * .3, CW * .6, cx), 0, 1)
    r = tone * (1 - soak) + (0.36 + 0.08 * n3) * soak
    g = tone * (1 - soak) + 0.025 * soak
    b = tone * 0.96 * (1 - soak) + 0.03 * soak
    # the Supervisor's red sleeve: a long blurred arm coming in from the lower-left behind the rag
    ux, uy = (cx - CW * .05), (cy - CH * .95)
    along = ux * 0.6 - uy * 0.8; across = ux * 0.8 + uy * 0.6
    arm = smooth(1.0, 0.85, np.abs(across) / 260) * smooth(-500, -350, -along) * smooth(-40, 120, -along + 900)
    band = smooth(1.0, 0.6, np.abs(along + 420) / 45) * arm                # one silver reflective band
    arm_r, arm_g, arm_b = 0.52 * (1 - band) + 0.78 * band, 0.05 * (1 - band) + 0.80 * band, 0.05 * (1 - band) + 0.82 * band
    m = arm * (1 - rag)
    r = r * (1 - m) + arm_r * m; g = g * (1 - m) + arm_g * m; b = b * (1 - m) + arm_b * m
    # black work glove gripping the bunched rag: palm on the trailing side, four fingers curled over the rag's face
    def capsule(x0, y0, x1, y1, rr):
        vx, vy = x1 - x0, y1 - y0; L2 = vx * vx + vy * vy
        u = np.clip(((cx - x0) * vx + (cy - y0) * vy) / L2, 0, 1)
        return smooth(rr, rr * 0.8, np.hypot(cx - (x0 + u * vx), cy - (y0 + u * vy)))
    glove = smooth(1.0, 0.85, np.hypot((cx - CW * .20) / 250, (cy - CH * .60) / 330))
    for i in range(4):
        y = CH * (0.43 + 0.075 * i)
        glove = np.maximum(glove, capsule(CW * .22, y, CW * (.47 - .02 * abs(i - 1.5)), y + 40, 62 - 4 * i))
    knuckle = np.clip(np.sin(cy * 0.04) * .5 + .5, 0, 1) * glove * 0.05
    gm = glove
    r = r * (1 - gm) + (0.07 + knuckle) * gm; g = g * (1 - gm) + (0.07 + knuckle) * gm; b = b * (1 - gm) + (0.08 + knuckle) * gm
    a = np.maximum(np.maximum(rag, arm), glove)
    im = Image.fromarray(np.dstack([np.stack([r, g, b], -1) * 255, a[..., None] * 255]).astype(np.uint8), 'RGBA')
    im = im.filter(ImageFilter.GaussianBlur(26))               # defocus: it is touching the lens
    arr = np.asarray(im, np.float32)
    k = 51; ker = np.ones(k, np.float32) / k                   # horizontal motion blur
    arr = np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), 1, arr)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
CLOTH = _cloth()
WIPE0, WIPE1 = 1.60, 2.35                                      # cloth crosses the lens


def cloth_x(t):
    """x of the cloth sprite's left edge; its leading edge sits at x + 0.92*CW."""
    return -CW + ease((t - WIPE0) / (WIPE1 - WIPE0)) * (W + CW + 200)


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
    if t > WIPE0:                                                      # cloth wipe: clears behind its leading edge
        cxl = cloth_x(t)
        edge = cxl + CW * 0.80 + np.sin(yy / H * math.pi) * 90 - xx    # >0 where the cloth has passed
        cleared = smooth(-40, 160, edge)
        resid = SMEAR * 0.45 * (1 - ease((t - 2.2) / 0.8))            # thin streaks the rag leaves
        a = a * (1 - cleared) + resid * cleared
        thick = thick * (1 - cleared) + resid * 0.5 * cleared
    a = np.clip(a, 0, 1)
    # liquid shading: light from top-left on the thickness gradient
    hb = blur(np.clip(thick, 0, 1), 7)
    gy, gx = np.gradient(hb)
    spec = np.clip(-(gx + gy) * 18, 0, 1) ** 2 * 0.28
    shade = np.clip((gx + gy) * 12, 0, 1) * 0.12
    base_r = 0.40 - 0.14 * np.clip(thick, 0, 1) - shade
    rgb = np.stack([base_r + spec, 0.015 + spec * 0.75, 0.025 + spec * 0.7], -1)
    out = np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    if WIPE0 < t < WIPE1 + 0.05:
        cxl = int(cloth_x(t)); cyl = int(H / 2 - CH / 2 + 120 - 160 * math.sin(ease((t - WIPE0) / (WIPE1 - WIPE0)) * math.pi))
        layer = Image.new('RGBA', (W, H)); layer.paste(CLOTH, (cxl, cyl)); im = Image.alpha_composite(im, layer)
    return im


if __name__ == '__main__':
    out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 3.4
    render(out, blood_lens, dur); print(out)

"""Blood on the lens + the Supervisor's cloth wipe, composited onto the real shot (user 2026-12-10:
"the swiping blood scene should look same as seen in films").

Not a flat red layer: the blood is a liquid sheet ON THE LENS and is rendered against the picture behind it.
  * it is translucent: thin film = the scene seen through red; thick blobs = deep maroon (per-channel absorption)
  * it refracts: the scene behind bends and blurs through the drops
  * drops have rounded, surface-tension edges with sharp specular highlights from the sun
  * thick blobs run down in rivulets with a bead at the tip
  * the rag sweeps left->right in a slight arc; behind it the lens is left with translucent smear streaks
    along the wipe direction, thicker blood lines at the edges the rag dragged, and remnants in the corners
    it missed; the smear thins as it slides down.

  python3 剪辑/n01_blood.py background.mp4 out.mp4 [dur=6.0]
Timeline (s from the cut): 0-0.10 impact | 0.10-1.60 blood runs | 1.60-2.35 rag wipes | 2.35+ smear thins.
No body or injury is ever drawn.
"""
import sys, math, subprocess
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageFilter

W, H, FPS = 1920, 1080, 25
h, w = H // 2, W // 2                                   # the liquid field is built at half resolution
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def sm(e0, e1, x):
    x = np.clip((x - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)


def noise(cell, shape=(h, w), seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    n = r.random((shape[0] // cell + 3, shape[1] // cell + 3)).astype(np.float32)
    return ndi.zoom(n, cell, order=3)[:shape[0], :shape[1]]


# ---------------------------------------------------------------- the splash (metaball field)
F = np.zeros((h, w), np.float32)
def blob(x, y, rx, ry, ang, k):
    R = 3.2 * max(rx, ry)
    x0, x1, y0, y1 = int(max(0, x - R)), int(min(w, x + R)), int(max(0, y - R)), int(min(h, y + R))
    if x1 <= x0 or y1 <= y0: return
    dx, dy = xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y
    c, s = math.cos(ang), math.sin(ang)
    u, v = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
    F[y0:y1, x0:x1] += k * np.exp(-(u * u + v * v))

CENTRES = [(0.47, 0.40, 1.0), (0.22, 0.28, 0.55), (0.78, 0.62, 0.70), (0.12, 0.78, 0.40), (0.86, 0.18, 0.45), (0.58, 0.85, 0.40)]
for cx, cy, s in CENTRES:
    cx, cy = cx * w, cy * h
    for _ in range(int(14 * s) + 4):                    # the heavy core: clustered lumps
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0, 70 * s)
        r = rng.uniform(25, 75) * s
        blob(cx + d * math.cos(a), cy + d * math.sin(a), r, r * rng.uniform(.7, 1.0), rng.uniform(0, 3), 1.0)
    for _ in range(int(60 * s) + 10):                   # radial spatter: elongated along the throw
        a = rng.uniform(0, 2 * math.pi); d = (60 + rng.gamma(2.0, 55)) * s
        L = rng.uniform(8, 30) * s * (1 + d / 200); Wd = L * rng.uniform(.25, .45)
        blob(cx + d * math.cos(a), cy + d * math.sin(a), L, Wd, a, rng.uniform(.8, 1.3))
for _ in range(700):                                    # fine mist all over the lens
    r = rng.gamma(1.5, 2.0) + 0.8
    blob(rng.uniform(0, w), rng.uniform(0, h), r, r, 0, 1.2)

field_n = noise(60)
T_SPLASH = np.clip((F - 0.45) / 0.55, 0, None) ** 0.6 * (0.55 + 0.35 * field_n)   # rounded liquid edges
T_SPLASH = np.minimum(T_SPLASH, 1.6) * (0.80 + 0.22 * noise(45) + 0.10 * noise(110))   # uneven pooling inside the lumps
FILM = 0.18 + 0.16 * noise(140)                         # the thin sheet that covers the whole lens

# rivulets: start under thick lumps, crawl down, bead at the tip
DRIPS = []
ys, xs = np.nonzero(T_SPLASH > 0.8)
for i in rng.choice(len(ys), 34, replace=False):
    DRIPS.append((xs[i], ys[i], rng.uniform(2.0, 4.5), rng.uniform(60, 230), rng.uniform(0.15, 0.5)))


def drips(t):
    D = np.zeros((h, w), np.float32)
    for x, y, wd, L, delay in DRIPS:
        g = t - delay
        if g <= 0: continue
        ln = L * (1 - math.exp(-g * 0.9))               # fast start, slows as the blood thins
        x0, x1, y0, y1 = int(max(0, x - 4 * wd)), int(min(w, x + 4 * wd)), int(y), int(min(h, y + ln + 4 * wd))
        if x1 <= x0 or y1 <= y0: continue
        X, Y = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
        wob = x + np.sin(Y * 0.05 + x) * 1.5
        col = np.exp(-((X - wob) / wd) ** 2) * sm(-wd, wd, y + ln - Y) * 0.55
        bead = np.exp(-((X - wob) ** 2 + (Y - (y + ln)) ** 2) / (1.6 * wd) ** 2) * 0.95
        D[y0:y1, x0:x1] = np.maximum(D[y0:y1, x0:x1], np.maximum(col, bead))
    return D


# ---------------------------------------------------------------- the wipe
WIPE0, WIPE1 = 1.60, 2.35
RAG_RX, RAG_RY = 560, 600                               # rag silhouette (full-res px)
def rag_centre(t):
    p = ease((t - WIPE0) / (WIPE1 - WIPE0))
    return -RAG_RX - 160 + p * (W + 2 * RAG_RX + 320), H * (0.58 - 0.14 * math.sin(p * math.pi))   # slight arc

# smear left behind: streaks along the wipe direction (stretched in x), ragged
_s = noise(10, (h, w), seed=3)
SMEAR = ndi.gaussian_filter(_s, (2.5, 60)); SMEAR = (SMEAR - SMEAR.min()) / (SMEAR.max() - SMEAR.min())
SMEAR = np.clip((SMEAR - 0.35) / 0.65, 0, 1) ** 1.4
EDGE_N = noise(30, seed=4)


def lens_thickness(t):
    hit = ease(t / 0.10)
    if hit <= 0: return np.zeros((h, w), np.float32)
    film = FILM * ease(t / 0.25)
    T = np.where(F * hit > 0.45, np.maximum(T_SPLASH, film), film)   # blobs grow out from their centres on impact
    T = np.maximum(T, drips(t))
    if t > WIPE0:
        swept = np.zeros((h, w), np.float32)             # where the rag has been (its path sampled over time)
        for tt in np.linspace(WIPE0, min(t, WIPE1), 18):
            cx, cy = rag_centre(tt)
            d = ((xx * 2 - cx) / RAG_RX) ** 2 + ((yy * 2 - cy) / (RAG_RY * (1 + 0.08 * (EDGE_N - .5)))) ** 2
            swept = np.maximum(swept, sm(1.0, 0.82, d))
        fade = 1 - 0.85 * ease((t - WIPE1) / 2.6)        # smear slides down and thins
        band_edge = ndi.gaussian_filter(swept * (1 - swept) * 4, 4)              # rim of the swept band: the blood the rag dragged
        smear = (0.025 + 0.14 * SMEAR) * fade + band_edge * 0.22 * (0.3 + EDGE_N) * (1 - 0.6 * ease((t - WIPE1) / 2.6))
        T = T * (1 - swept) + smear * swept
        T = T * (1 - (1 - swept) * 0.45 * ease((t - WIPE1) / 3.0))   # what the rag missed thins a little as it runs
    return T


# ---------------------------------------------------------------- the rag sprite (glove, red sleeve), out of focus
def _cloth():
    CW, CH = 1500, 1500
    cy, cx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    n1, n2, n3 = noise(140, (CH, CW), 11), noise(45, (CH, CW), 12), noise(14, (CH, CW), 13)
    ang = np.arctan2(cy - CH / 2, cx - CW / 2)
    rad = np.hypot((cx - CW / 2) / RAG_RX, (cy - CH / 2) / RAG_RY) * (1 + 0.06 * np.sin(ang * 4 + 1) + 0.09 * (n1 - .5))
    rag = sm(1.03, 0.95, rad)
    folds = 0
    for k, (fx, fy, fr) in enumerate([(0.55, 0.85, .010), (0.9, -0.4, .016), (0.2, 1.0, .028)]):
        v = np.sin((cx * fx + cy * fy) * fr + n1 * (5 + k * 2) + k)
        folds = folds + (1 - np.abs(v)) ** 3 / (k + 1)
    tone = 0.84 - 0.30 * np.clip(folds, 0, 1) - 0.06 * n2 + 0.03 * n3
    streak = (np.sin(cy * 0.045 + n2 * 4) * .5 + .5) ** 2
    soak = np.clip(sm(CW * .45, CW * .9, cx + (n1 - .5) * 380) * (0.55 + 0.45 * streak) + 0.25 * sm(.62, .8, n1), 0, 1)
    r = tone * (1 - soak) + (0.33 + 0.08 * n3) * soak; g = tone * (1 - soak) + 0.02 * soak; b = tone * 0.96 * (1 - soak) + 0.03 * soak
    def capsule(x0, y0, x1, y1, rr):
        vx, vy = x1 - x0, y1 - y0; L2 = vx * vx + vy * vy
        u = np.clip(((cx - x0) * vx + (cy - y0) * vy) / L2, 0, 1)
        return sm(rr, rr * 0.8, np.hypot(cx - (x0 + u * vx), cy - (y0 + u * vy)))
    glove = sm(1.0, 0.85, np.hypot((cx - CW * .16) / 240, (cy - CH * .58) / 300))
    for i in range(4):
        y = CH * (0.42 + 0.07 * i)
        glove = np.maximum(glove, capsule(CW * .18, y, CW * (.42 - .02 * abs(i - 1.5)), y + 36, 58 - 4 * i))
    glove *= sm(0.0, 0.2, cx / CW)
    ux, uy = cx - CW * .02, cy - CH * .98
    along, across = ux * 0.6 - uy * 0.8, ux * 0.8 + uy * 0.6
    arm = sm(1.0, 0.85, np.abs(across) / 240) * sm(-460, -320, -along) * sm(-40, 120, -along + 900)
    band = sm(1.0, 0.6, np.abs(along + 380) / 40) * arm
    m = arm * (1 - rag)
    r = r * (1 - m) + (0.50 * (1 - band) + 0.78 * band) * m; g = g * (1 - m) + (0.05 * (1 - band) + 0.80 * band) * m; b = b * (1 - m) + (0.05 * (1 - band) + 0.82 * band) * m
    kn = (np.sin(cy * 0.04) * .5 + .5) * 0.05
    r = r * (1 - glove) + (0.07 + kn) * glove; g = g * (1 - glove) + (0.07 + kn) * glove; b = b * (1 - glove) + (0.08 + kn) * glove
    a = np.maximum(np.maximum(rag, arm), glove)
    im = Image.fromarray(np.dstack([np.stack([r, g, b], -1) * 255, a[..., None] * 255]).astype(np.uint8), 'RGBA')
    im = im.filter(ImageFilter.GaussianBlur(24))
    arr = ndi.uniform_filter1d(np.asarray(im, np.float32), 51, axis=1)      # motion blur along the wipe
    return arr / 255.0
CLOTH = None


# ---------------------------------------------------------------- compositing
A = np.array([1.05, 4.6, 5.2], np.float32)               # absorption per channel: red passes, green/blue die
C = np.array([0.20, 0.008, 0.012], np.float32)           # light scattered back by the blood itself
LIGHT = np.array([-0.35, -0.65, 1.0], np.float32); LIGHT /= np.linalg.norm(LIGHT)
HV = LIGHT + np.array([0, 0, 1], np.float32); HV /= np.linalg.norm(HV)
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)


def composite(bg, t):
    """bg: HxWx3 float 0..1 -> composited frame."""
    global CLOTH
    T = lens_thickness(t)
    if T.max() <= 0 and not (WIPE0 < t < WIPE1 + 0.05): return bg
    T = ndi.zoom(T, 2, order=1)[:H, :W]
    T = ndi.gaussian_filter(T, 2.2)                      # the lens is close: soft, slightly defocused liquid
    gy, gx = np.gradient(T)
    R = 70.0                                             # refraction: the scene bends through the drops
    ref = np.stack([ndi.map_coordinates(bg[..., c], [np.clip(GY + gy * R, 0, H - 1), np.clip(GX + gx * R, 0, W - 1)], order=1) for c in range(3)], -1)
    blurred = np.stack([ndi.gaussian_filter(ref[..., c], 7) for c in range(3)], -1)
    k = np.clip(T * 2.5, 0, 1)[..., None]
    ref = ref * (1 - k) + blurred * k                    # and blurs under thick blood
    trans = np.exp(-T[..., None] * A)
    out = ref * trans + C * (1 - np.exp(-T[..., None] * 1.6))
    S = 26.0                                             # sun highlights on the wet surface
    n = np.dstack([-gx * S, -gy * S, np.ones_like(T)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    nh = np.clip(n @ HV, 0, 1)
    wet = np.clip(T * 6, 0, 1)
    out = out + ((nh ** 90) * 1.1 + (nh ** 10) * 0.06)[..., None] * wet[..., None] * np.array([1.0, 0.93, 0.9], np.float32)
    out = np.clip(out, 0, 1)
    if WIPE0 < t < WIPE1 + 0.05:
        if CLOTH is None: CLOTH = _cloth()
        cx, cy = rag_centre(t)
        x0, y0 = int(cx - CLOTH.shape[1] / 2), int(cy - CLOTH.shape[0] / 2)
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        ww = min(W - dx0, CLOTH.shape[1] - sx0); hh = min(H - dy0, CLOTH.shape[0] - sy0)
        if ww > 0 and hh > 0:
            c = CLOTH[sy0:sy0 + hh, sx0:sx0 + ww]
            al = c[..., 3:4]
            out[dy0:dy0 + hh, dx0:dx0 + ww] = out[dy0:dy0 + hh, dx0:dx0 + ww] * (1 - al) + c[..., :3] * al
    return out


def main():
    src, out = sys.argv[1], sys.argv[2]
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    n = int(round(dur * FPS))
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H},fps={FPS}', '-frames:v', str(n),
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    last = None
    for i in range(n):
        buf = rd.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        fr = composite(last, i / FPS)
        wr.stdin.write((fr * 255 + 0.5).astype(np.uint8).tobytes())
    wr.stdin.close(); wr.wait(); rd.wait(); print(out)


if __name__ == '__main__':
    main()

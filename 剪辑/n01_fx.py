"""Cinematic motion graphics for the V1 opening scene (V1_N01): freeze, weight lock-on, transform counter,
kinetic 'kill' type, rewind, DROP SECURED. Every element is an RGBA frame function f(t, dur, **kw).
Positions (x, y) are pinned to the object once the clip is in; see CUE in build()."""
import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
FD = '/usr/share/fonts/opentype/inter/'
def F(n, s): return ImageFont.truetype(FD + n, s)
RED, WHITE, AMBER, GREEN, ICE = (235, 40, 35), (255, 255, 255), (255, 190, 40), (40, 200, 110), (170, 220, 255)


def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ein(x): x = max(0.0, min(1.0, x)); return x * x * x
def fade(t, dur, a=0.25, b=0.35): return min(ease(t / a), ease((dur - t) / b))


def blank(): im = Image.new('RGBA', (W, H)); return im, ImageDraw.Draw(im)


def spaced(d, xy, txt, font, fill, track, anchor_center=True):
    """Text with letter tracking; returns width."""
    ws = [d.textlength(c, font=font) for c in txt]; tw = sum(ws) + track * (len(txt) - 1)
    x, y = xy; x = x - tw / 2 if anchor_center else x
    for c, w in zip(txt, ws): d.text((x, y), c, font=font, fill=fill); x += w + track
    return tw


def freeze_hit(t, dur, x=960, y=420):
    """The moment time stops: 2-frame white flash, shockwave ring from the object, cold vignette, 'TIME STOPPED' slate."""
    im, d = blank()
    if t < 0.09: d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(220 * (1 - t / 0.09))))
    r = 40 + 1400 * ease(t / 0.9); a = int(200 * (1 - ease(t / 0.9)))
    if a > 0:
        for k, wd in ((0, 6), (18, 2)): d.ellipse([x - r - k, y - r - k, x + r + k, y + r + k], outline=ICE + (a,), width=wd)
    # cold edge vignette that stays for the whole freeze
    v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
    vd.ellipse([-260, -300, W + 260, H + 300], fill=255); v = v.filter(ImageFilter.GaussianBlur(160))
    k = fade(t, dur, 0.4, 0.4)
    cold = Image.new('RGBA', (W, H), (30, 80, 160, 255)); cold.putalpha(Image.eval(v, lambda p: int((255 - p) * 0.9 * k)))
    im.alpha_composite(cold)
    if 0.5 < t:
        kk = min(ease((t - 0.5) / 0.4), fade(t, dur, 0.4, 0.4)); d = ImageDraw.Draw(im)
        spaced(d, (W / 2, 80), 'TIME STOPPED', F('Inter-Bold.otf', 40), ICE + (int(240 * kk),), 18)
        d.line([(W / 2 - 160, 128), (W / 2 + 160, 128)], fill=ICE + (int(120 * kk),), width=1)
    return im


def lock_on(t, dur, x=960, y=420, s=90, label='COUPLER', value='0.5 kg', sub='a few seconds ago'):
    """Target brackets snap onto the frozen object, thin leader line to a clean label."""
    im, d = blank(); k = fade(t, dur, 0.3, 0.3)
    g = s * (1.8 - 0.8 * ease(t / 0.35)); a = int(255 * k); L = s * 0.35
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + sx * g, y + sy * g
            d.line([(cx, cy), (cx - sx * L, cy)], fill=WHITE + (a,), width=4); d.line([(cx, cy), (cx, cy - sy * L)], fill=WHITE + (a,), width=4)
    if t > 0.3:
        p = ease((t - 0.3) / 0.35); lx, ly = x + g + 20, y - g
        ex = lx + 160 * p; d.line([(lx, ly), (lx + 60 * p, ly - 60 * p), (ex, ly - 60 * p)], fill=WHITE + (a,), width=2)
        if p > 0.95:
            spaced(d, (ex + 16, ly - 112), label, F('Inter-SemiBold.otf', 24), (220, 220, 220, a), 8, False)
            d.text((ex + 14, ly - 82), value, font=F('Inter-Black.otf', 64), fill=WHITE + (a,))
            if sub: d.text((ex + 16, ly - 8), sub, font=F('Inter-Medium.otf', 24) if os.path.exists(FD + 'Inter-Medium.otf') else F('Inter-SemiBold.otf', 24), fill=AMBER + (a,))
    return im


def weight_roll(t, dur, x=960, y=300, roll=1.8):
    """During the transform: the number rolls 0.5 kg -> 1,000 kg, grows and turns red, then '≈ 1 TONNE'."""
    im, d = blank(); k = fade(t, dur, 0.2, 0.4); a = int(255 * k)
    p = ein(min(1, t / roll)); kg = 0.5 + 999.5 * p
    txt = f'{kg:,.0f} kg' if kg >= 10 else f'{kg:.1f} kg'
    sz = int(70 + 90 * p); c = (255, int(255 - 215 * p), int(255 - 220 * p))
    f = F('Inter-Black.otf', sz); tw = d.textlength(txt, font=f)
    if t < roll + 0.1:
        jx = (math.sin(t * 90) * 4 * p) if p > 0.6 else 0
        d.text((x - tw / 2 + jx, y - sz / 2), txt, font=f, fill=c + (a,))
    else:
        tt = t - roll; s = 1 + 0.5 * (1 - ease(tt / 0.15))
        f2 = F('Inter-Black.otf', int(190 * s)); big = '≈ 1 TONNE'; bw = d.textlength(big, font=f2)
        glow = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(glow)
        gd.text((x - bw / 2, y - 95 * s), big, font=f2, fill=RED + (int(200 * k),)); glow = glow.filter(ImageFilter.GaussianBlur(18))
        im.alpha_composite(glow); d = ImageDraw.Draw(im)
        d.text((x - bw / 2, y - 95 * s), big, font=f2, fill=WHITE + (a,))
        if tt > 0.4:
            kk = min(ease((tt - 0.4) / 0.4), k)
            spaced(d, (x, y + 120), 'THE WEIGHT OF A CAR', F('Inter-Bold.otf', 34), AMBER + (int(255 * kk),), 10)
    return im


def kill_type(t, dur, y=840):
    """Kinetic type, word by word, low third (narration says the line too)."""
    im, d = blank(); k = fade(t, dur, 0.1, 0.4)
    words = [('IT CAN', WHITE), ('KILL HIM', RED), ('INSTANTLY.', WHITE)]
    f = F('Inter-Black.otf', 92); gap = 28
    ws = [d.textlength(w, font=f) for w, _ in words]; x = W / 2 - (sum(ws) + gap * 2) / 2
    for i, ((w, c), ww) in enumerate(zip(words, ws)):
        tt = t - 0.28 * i
        if tt > 0:
            p = ease(tt / 0.22); yy = y + 40 * (1 - p)
            d.text((x, yy), w, font=f, fill=c + (int(255 * p * k),))
        x += ww + gap
    return im


def rewind(t, dur):
    """Reverse: thin streaks, ◀◀ and a time counter running backwards."""
    im, d = blank(); k = fade(t, dur, 0.15, 0.25); a = int(255 * k)
    for i in range(26):
        xx = (i * 137 + int(t * 2400)) % W; yy = (i * 241) % H
        d.line([(xx, yy), (xx, yy - 90 - (i % 5) * 40)], fill=(255, 255, 255, int(70 * k)), width=2)
    sec = max(0.0, 2.02 * (1 - t / dur))
    d.polygon([(92, 92), (122, 72), (122, 112)], fill=WHITE + (a,)); d.polygon([(122, 92), (152, 72), (152, 112)], fill=WHITE + (a,))
    d.text((172, 66), f'-{sec:0.2f} s', font=F('Inter-Bold.otf', 40), fill=WHITE + (a,))
    return im


def secured(t, dur, y=760):
    """DROP SECURED: green line wipes across, words rise, tick."""
    im, d = blank(); k = fade(t, dur, 0.1, 0.5); a = int(255 * k)
    p = ease(t / 0.5); lw = 620 * p
    d.rectangle([W / 2 - lw, y + 112, W / 2 + lw, y + 117], fill=GREEN + (a,))
    if t > 0.25:
        q = ease((t - 0.25) / 0.35)
        spaced(d, (W / 2, y + 22 * (1 - q)), 'DROP SECURED.', F('Inter-Black.otf', 96), WHITE + (int(a * q),), 12)
    if t > 0.7:
        q = ease((t - 0.7) / 0.3); cx, cy, r = W / 2, y - 70, 34 * q
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (a,))
        if q > 0.6: d.line([(cx - 14, cy), (cx - 4, cy + 12), (cx + 16, cy - 12)], fill=WHITE + (a,), width=6)
    return im


def render(path, fn, dur, **kw):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'qtrle', path], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))): p.stdin.write(fn(i / FPS, dur, **kw).tobytes())
    p.stdin.close(); p.wait(); return path


def calc_card(t, dur, x=1330, y=230):
    """'DROP CALCULATOR' card: rows type in one by one, the result lands in red.
    0.5 kg, 20 m: v = sqrt(2gh) = 19.8 m/s (71 km/h); E = mgh = 98 J (2.5x the 40 J serious-injury guide);
    stopped in 1 cm by the helmet/head: F = E/d = 9.8 kN = ~1,000 kg-force."""
    im, d = blank(); k = fade(t, dur, 0.3, 0.4); a = int(235 * k)
    w, h = 500, 470
    glass = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(glass)
    gd.rounded_rectangle([x, y, x + w, y + h], 18, fill=(8, 14, 24, int(205 * k)), outline=(170, 220, 255, int(90 * k)), width=2)
    im.alpha_composite(glass); d = ImageDraw.Draw(im)
    spaced(d, (x + 30, y + 26), 'DROP CALCULATOR', F('Inter-Bold.otf', 24), ICE + (a,), 8, False)
    rows = [('MASS', '0.5 kg'), ('HEIGHT', '20 m'), ('IMPACT SPEED', '71 km/h'), ('ENERGY', '98 J'), ('STOPPED IN', '1 cm')]
    fl, fv = F('Inter-SemiBold.otf', 24), F('Inter-Bold.otf', 34)
    for i, (lab, val) in enumerate(rows):
        tt = t - 0.35 - 0.32 * i
        if tt <= 0: break
        p = ease(tt / 0.25); yy = y + 80 + 56 * i
        d.text((x + 30, yy + 6), lab, font=fl, fill=(170, 180, 195, int(a * p)))
        n = max(1, int(len(val) * min(1, tt / 0.25)))
        vw = d.textlength(val, font=fv); d.text((x + w - 30 - vw, yy), val[:n], font=fv, fill=WHITE + (int(a * p),))
    tt = t - 0.35 - 0.32 * len(rows)
    if tt > 0:
        p = ease(tt / 0.3); yy = y + 80 + 56 * len(rows) + 10
        d.line([(x + 30, yy), (x + w - 30, yy)], fill=(255, 255, 255, int(120 * p * k)), width=2)
        d.text((x + 30, yy + 16), 'HITS WITH', font=F('Inter-Bold.otf', 26), fill=RED + (int(a * p),))
        s = 1 + 0.4 * (1 - ease(tt / 0.2)); f = F('Inter-Black.otf', int(56 * s)); r = '≈ 1,000 kg'
        rw = d.textlength(r, font=f); d.text((x + w - 30 - rw, yy + 8), r, font=f, fill=RED + (int(255 * p * k),))
    return im

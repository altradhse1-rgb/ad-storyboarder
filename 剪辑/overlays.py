"""Motion-graphics pass for V1: impact HUD on the opening fall, hazard / safe tags, thud SFX.
Usage: python3 剪辑/overlays.py <base.mp4> <timeline.json> <out.mp4>
Physics (0.5 kg from 20 m): t = 2.02 s, v = 19.8 m/s (71 km/h), E = 98 J; stopped in 1 cm -> F = E/d = 9.8 kN = ~1,000 kgf.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 24
FD = '/usr/share/fonts/opentype/inter/'
def F(name, size): return ImageFont.truetype(FD + name, size)
RED, GREEN, WHITE, AMBER = (226, 35, 35), (30, 170, 80), (255, 255, 255), (255, 196, 0)
WORK = '剪辑/cache/overlays'; os.makedirs(WORK, exist_ok=True)


def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def warn_icon(d, x, y, s, col):
    d.polygon([(x + s / 2, y), (x + s, y + s * 0.9), (x, y + s * 0.9)], fill=col, outline=WHITE)
    d.rectangle([x + s * 0.46, y + s * 0.3, x + s * 0.54, y + s * 0.62], fill=WHITE)
    d.rectangle([x + s * 0.46, y + s * 0.7, x + s * 0.54, y + s * 0.78], fill=WHITE)


def tick_icon(d, x, y, s):
    d.ellipse([x, y, x + s, y + s], fill=WHITE)
    d.line([(x + s * .25, y + s * .52), (x + s * .43, y + s * .7), (x + s * .76, y + s * .32)], fill=GREEN, width=max(4, s // 8))


def tag_frame(t, dur, title, sub, safe):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    fin = ease(t / 0.35); fout = ease((dur - t) / 0.35); k = min(fin, fout)
    col = GREEN if safe else RED
    ft, fs = F('Inter-ExtraBold.otf', 46), F('Inter-SemiBold.otf', 30)
    tw = max(d.textlength(title, font=ft), d.textlength(sub, font=fs) if sub else 0)
    bw, bh = int(tw + 150), (132 if sub else 92)
    x = int(-bw + (bw + 90) * k); y = 150
    a = int(235 * k)
    d.rounded_rectangle([x, y, x + bw, y + bh], 14, fill=(15, 15, 18, a))
    d.rectangle([x, y, x + 14, y + bh], fill=col + (a,))
    if safe: tick_icon(d, x + 36, y + 22, 48)
    else: warn_icon(d, x + 34, y + 20, 54, col)
    d.text((x + 108, y + 18), title, font=ft, fill=WHITE + (a,))
    if sub: d.text((x + 110, y + 78), sub, font=fs, fill=(AMBER if not safe else (190, 255, 205)) + (a,))
    # pulsing line under danger tags
    if not safe and k > 0.9:
        p = 0.5 + 0.5 * math.sin(t * 8)
        d.rectangle([x, y + bh + 6, x + int(bw * p), y + bh + 10], fill=col + (200,))
    return im


def hud_frame(t, dur):
    """Right-side fall HUD: the counters run the REAL 2.02 s fall stretched over the slow-motion shot."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    k = min(ease(t / 0.3), 1.0)
    u = max(0.0, min(1.0, (t - 0.3) / (dur - 0.3)))
    tau = 2.02 * u; fallen = 4.905 * tau * tau; fallen = min(fallen, 20.0)
    height = 20 - fallen; speed = 9.81 * tau * 3.6; force = max(0.5, 50.0 * fallen)
    x0, y0, pw, ph = 1420, 110, 430, 600
    a = int(225 * k)
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], 16, fill=(12, 12, 16, a))
    d.text((x0 + 24, y0 + 16), 'SLOW MOTION', font=F('Inter-ExtraBold.otf', 28), fill=AMBER + (a,))
    d.text((x0 + 24, y0 + 50), 'real fall takes only 2 seconds', font=F('Inter-SemiBold.otf', 22), fill=(200, 200, 200, a))
    rows = [('OBJECT', 'coupler  0.5 kg'), ('HEIGHT', f'{height:4.1f} m'), ('TIME', f'{tau:4.2f} s'), ('SPEED', f'{speed:3.0f} km/h')]
    fl, fv = F('Inter-SemiBold.otf', 22), F('Inter-Bold.otf', 38)
    yy = y0 + 100
    for lab, val in rows:
        d.text((x0 + 24, yy), lab, font=fl, fill=(170, 170, 170, a)); d.text((x0 + 24, yy + 24), val, font=fv, fill=WHITE + (a,)); yy += 78
    # impact force: grows from 0.5 kg to ~1,000 kg
    d.line([(x0 + 24, yy + 6), (x0 + pw - 24, yy + 6)], fill=(80, 80, 80, a), width=2)
    d.text((x0 + 24, yy + 16), 'HITS LIKE', font=F('Inter-ExtraBold.otf', 24), fill=RED + (a,))
    txt = f'{force:,.0f} kg' if force >= 10 else f'{force:.1f} kg'
    sz = int(44 + 26 * min(1, fallen / 20))
    d.text((x0 + 24, yy + 44), txt, font=F('Inter-Black.otf', sz), fill=(255, int(255 - 200 * min(1, fallen / 20)), int(255 - 220 * min(1, fallen / 20)), a))
    # height bar on the left edge of the panel, with the object marker dropping
    bx, by0, by1 = x0 - 40, y0 + 10, y0 + ph - 10
    d.rounded_rectangle([bx, by0, bx + 12, by1], 6, fill=(255, 255, 255, int(70 * k)))
    my = by0 + (by1 - by0) * fallen / 20
    d.rounded_rectangle([bx, by0, bx + 12, my], 6, fill=RED + (int(220 * k),))
    d.ellipse([bx - 9, my - 15, bx + 21, my + 15], fill=WHITE + (a,), outline=RED, width=4)
    d.text((bx - 70, by0 - 4), '20 m', font=F('Inter-Bold.otf', 22), fill=WHITE + (a,))
    d.text((bx - 50, by1 - 24), '0 m', font=F('Inter-Bold.otf', 22), fill=WHITE + (a,))
    return im


def slam_frame(t, dur, big='≈ 1 TONNE', l1='0.5 kg coupler · 20 m fall · stopped in 1 cm', l2='The weight of a small car — on one head'):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if t < 0.35: d.rectangle([0, 0, W, H], fill=(255, 30, 20, int(150 * (1 - t / 0.35))))
    k = min(ease(t / 0.18), ease((dur - t) / 0.4))
    s = 1.0 + 0.6 * (1 - ease(t / 0.18))
    fb = F('Inter-Black.otf', int(170 * s))
    tw = d.textlength(big, font=fb); a = int(255 * k)
    cy = 330
    d.rounded_rectangle([W / 2 - 560, cy - 40, W / 2 + 560, cy + 330], 22, fill=(10, 10, 12, int(200 * k)))
    d.text((W / 2 - tw / 2, cy - 10 * s), big, font=fb, fill=RED + (a,), stroke_width=4, stroke_fill=(255, 255, 255, a))
    for i, (txt, f, c) in enumerate([(l1, F('Inter-Bold.otf', 40), WHITE), (l2, F('Inter-SemiBold.otf', 34), AMBER)]):
        if t > 0.35 + 0.35 * i:
            kk = min(ease((t - 0.35 - 0.35 * i) / 0.3), k)
            w = d.textlength(txt, font=f); d.text((W / 2 - w / 2, cy + 200 + 62 * i), txt, font=f, fill=c + (int(255 * kk),))
    return im


def mini_frame(t, dur, l1, l2):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    k = min(ease(t / 0.3), ease((dur - t) / 0.3)); a = int(230 * k)
    x0, y0 = 1380, 150
    d.rounded_rectangle([x0, y0, x0 + 470, y0 + 190], 16, fill=(12, 12, 16, a))
    d.text((x0 + 24, y0 + 18), l1, font=F('Inter-Bold.otf', 30), fill=WHITE + (a,))
    p = min(1, t / 1.6); kg = 0.5 + (1000 - 0.5) * p ** 2
    d.text((x0 + 24, y0 + 62), f'0.5 kg  →  {kg:,.0f} kg', font=F('Inter-Black.otf', 48), fill=RED + (a,))
    d.text((x0 + 24, y0 + 132), l2, font=F('Inter-SemiBold.otf', 24), fill=AMBER + (a,))
    return im


def render(name, fn, dur, *args):
    out = f'{WORK}/{name}.mov'
    if os.path.exists(out): return out
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(fn(i / FPS, dur, *args).tobytes())
    p.stdin.close(); p.wait(); return out


def thud(path):
    if not os.path.exists(path):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=52:d=1.2', '-f', 'lavfi', '-i', 'anoisesrc=color=brown:d=0.5:amplitude=0.9',
                        '-filter_complex', '[0]volume=1.0,afade=t=out:st=0.05:d=1.1[a];[1]lowpass=f=900,afade=t=out:st=0.02:d=0.45[b];[a][b]amix=inputs=2:normalize=0,aformat=channel_layouts=stereo,aresample=48000',
                        path], check=True)
    return path


def main(base, tl, outp):
    T = json.load(open(tl)); vs = [v['start'] for v in T['voice']]
    pre = vs[7] - 0.3 if len(vs) > 7 else None
    ev = []  # (start, name, fn, dur, args)
    thuds = [(23.65, 0.55)]
    # --- opening (cuts measured on the base: 1.2 at 5.04, 1.3 at 9.67, 1.4 at 19.46, 1.5 at 23.83) ---
    ev.append((0.6, 'tag_coupler', tag_frame, 4.2, ('LOOSE COUPLER AT THE EDGE', '0.5 kg  ·  20 m above the walkway', False)))
    ev.append((5.4, 'tag_brush', tag_frame, 3.8, ('ONE BOOT BRUSH', 'and it goes over the edge', False)))
    ev.append((9.8, 'hud_fall', hud_frame, 13.85, ()))          # slow-motion fall, hits the camera at C1 24.4 = 23.65
    ev.append((23.65, 'slam', slam_frame, 5.0, ()))
    # --- 1.7 .. 1.10 ---
    ev.append((39.2, 'tag_tube', tag_frame, 4.0, ('LOOSE TUBE + OPEN GAP', 'nothing stops it rolling off', False)))
    ev.append((48.3, 'tag_roll', tag_frame, 3.6, ('OVER THE EDGE', 'steel tube · 20 m drop', False)))
    ev.append((53.0, 'tag_knee', tag_frame, 4.0, ('KNEE BRUSHES THE FITTING', 'one touch and it goes over', False)))
    ev.append((62.7, 'mini_drop', mini_frame, 3.9, ('FITTING FALLS 20 m', 'what it hits with at the bottom')))
    thuds.append((66.69, 0.4))
    ev.append((72.4, 'tag_swing', tag_frame, 4.0, ('SWINGING TUBE HITS THE SPANNER', 'untethered tools fall', False)))
    ev.append((81.9, 'tag_bag', tag_frame, 4.0, ('BOARD PUSHES THE CLIP', 'bags and boards nudge loose items', False)))
    ev.append((93.8, 'tag_edge2', tag_frame, 2.8, ('NO TOE BOARD', 'gone in one second', False)))
    ev.append((97.0, 'tag_safe1', tag_frame, 4.5, ('BOARDS BUTTED TIGHT', 'no gaps · nothing can slip through', True)))
    # --- motion-graphics part: segment k starts 0.4 s before its narration ---
    def L(i, off=0.4): return vs[i] - 0.4 + off if i < len(vs) else None
    for i, name, args in [
        (7, 'tag_l7', ('NO TOE BOARD', 'the tube rolls straight off', False)),
        (8, 'tag_l8', ('TOE BOARD FITTED', 'it stops the roll', True)),
        (9, 'tag_l9', ('NO TOOL LANYARD', 'a dropped spanner falls 20 m', False)),
        (15, 'tag_l15', ('DROP ZONE — GO AROUND', 'never walk under work above', False)),
        (16, 'tag_l16b', ('SAME COUPLER · SAME BOOT', 'check the edge before it checks you', False))]:
        if L(i): ev.append((L(i), name, tag_frame, 4.2, args))
    if L(9): ev.append((L(9, 3.5), 'mini_l9', mini_frame, 4.0, ('SPANNER · 0.5 kg', 'stopped in 1 cm = ~1 tonne')))
    if L(11):
        ev.append((L(11, 9.75), 'mini_l11', mini_frame, 3.9, ('DROPPED FROM 20 m', 'impact grows with every metre')))
        thuds.append((L(11, 13.73), 0.4))
    ins, fc, last = ['-i', base], [], '[0:v]'
    for j, (t0, name, fn, dur, args) in enumerate(ev):
        ins += ['-i', render(name, fn, dur, *args)]
        fc.append(f'[{j+1}:v]format=rgba,setpts=PTS-STARTPTS+{t0:.3f}/TB[o{j}]')
        fc.append(f"{last}[o{j}]overlay=eof_action=pass:format=auto:enable='between(t,{t0:.3f},{t0+dur:.3f})'[v{j}]"); last = f'[v{j}]'
    n = len(ev) + 1; th = thud(f'{WORK}/thud.wav'); lab = []
    for k, (tt, g) in enumerate(thuds):
        ins += ['-i', th]; ms = int(tt * 1000)
        fc.append(f'[{n+k}:a]volume={g},adelay={ms}|{ms}[th{k}]'); lab.append(f'[th{k}]')
    fc.append(f"[0:a]{''.join(lab)}amix=inputs={len(lab)+1}:normalize=0:duration=first,alimiter=limit=0.75:level=false[aout]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', f'{last}', '-map', '[aout]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-movflags', '+faststart', outp], check=True)
    print('overlays:', len(ev), 'events ->', outp)


if __name__ == '__main__':
    main(*sys.argv[1:4])

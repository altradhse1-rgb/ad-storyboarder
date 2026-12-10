"""Full-length cut per video: existing 3D footage where it exists, animated motion-graphic panels
(push/pan over composed stills: scene plate, role-coloured character, key-point card, logo) for every
other narration line, burned captions, ambience bed, end card + sting, loudness -16 LUFS.
usage: python3 剪辑/mg_build.py <video#> <out.mp4>"""
import json, os, re, subprocess, sys, textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(R, *p)
W, H, FPS = 1920, 1080, 24
SW, SH = 3840, 2160
TITLES = {1: "The Two-Second Fall", 2: "The Human Chain", 3: "Thirty Steps", 4: "The Way Out", 5: "Ready Check"}
F_B = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
if not os.path.exists(F_B): F_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
RED = (226, 0, 26); INK = (28, 28, 32)
ROLE = {'SUPERVISOR': ('main_front.png', 'main_side.png', RED, 'SUPERVISOR'),
        'NEW EMPLOYEE': ('配色/front_yellow.png', '配色/side_yellow.png', (245, 190, 0), 'NEW EMPLOYEE'),
        'PA': (None, None, (40, 120, 220), 'SITE PA')}
def _pre1():
    for l in open(J('剪辑/audio_report.txt')):
        if 'endcard_sting' in l: return float(l.split()[0].rstrip('s'))


PRE1 = _pre1()


def extra3d(n):
    # accepted 3D clips for video n, in order; V1 C01-C03 already live in the V1 prefix edit
    import glob
    out = []
    for js in sorted(glob.glob(J('生成/clips', f'V{n}_C*.json'))):
        mp4 = js[:-5] + '.mp4'
        if n == 1 and os.path.basename(js) in ('V1_C01.json', 'V1_C02.json', 'V1_C03.json'): continue
        if not os.path.exists(mp4): continue
        if json.load(open(js)).get('status') != 'accepted': continue
        ci_ = float(json.load(open(js)).get('in', 0.0))
        al = json.load(open(js)).get('at_line')
        if al is None: continue
        out.append((mp4, ci_, round(float(json.load(open(js)).get('out', dur(mp4) - 0.15)) - ci_, 3), al))
    return out
CREW = ['配色/front_blue.png', '配色/front_orange.png', '配色/side_blue.png', '配色/side_orange.png']


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def font(s): return ImageFont.truetype(F_B, s)


plate = Image.open(J('素材库/场景/V1_plate.png')).convert('RGB')
lineup = Image.open(J('素材库/角色/lineup_v1.png')).convert('RGBA')
logo = Image.open(J('素材库/品牌/altrad_logo.png')).convert('RGBA')


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))


def bg(k):
    b = cover(plate, SW, SH)
    b = b.filter(ImageFilter.GaussianBlur(10 if k % 2 else 4))
    dark = Image.new('RGB', (SW, SH), (10, 12, 18))
    return Image.blend(b, dark, 0.45)


def card(img_path, h):
    im = Image.open(J('素材库/角色', img_path)).convert('RGB')
    w0 = im.width
    for c in [(0, 0), (w0 - 1, 0), (0, w0 - 1), (w0 - 1, w0 - 1), (w0 // 2, 2), (2, w0 // 2), (w0 - 3, w0 // 2)]:
        if im.getpixel(c) != (255, 0, 255):
            ImageDraw.floodfill(im, c, (255, 0, 255), thresh=70)
    import numpy as np
    a = np.array(im); m = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
    a[m] = (234, 235, 238); im = Image.fromarray(a)
    im = im.resize((h, h), Image.LANCZOS)
    m = Image.new('L', (h, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, h, h), 60, fill=255)
    out = Image.new('RGBA', (h, h)); out.paste(im, (0, 0), m)
    return out


def shadow_paste(base, im, xy, r=40):
    sh = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 170), (2 * r, 2 * r, 2 * r + im.width, 2 * r + im.height), im.getchannel('A'))
    sh = sh.filter(ImageFilter.GaussianBlur(r))
    base.alpha_composite(sh, (xy[0] - 2 * r + 20, xy[1] - 2 * r + 30))
    base.alpha_composite(im, xy)


def keypoint(text):
    s = re.split(r'(?<=[.!?])\s+', text.strip())[0]
    if len(s) > 90:
        s = s[:90].rsplit(' ', 1)[0] + '…'
    return s


def compose(k, speaker, text, n, idx, total, title=False):
    base = bg(k).convert('RGBA')
    d = ImageDraw.Draw(base)
    role = 'SUPERVISOR' if 'SUPERVISOR' in speaker else 'NEW EMPLOYEE' if 'EMPLOYEE' in speaker else 'PA'
    f1, f2, col, label = ROLE[role]
    if title:
        lu = lineup.copy(); s = SW * 0.52 / lu.width
        lu = lu.resize((int(lu.width * s), int(lu.height * s)), Image.LANCZOS)
        m = Image.new('L', lu.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0) + lu.size, 60, fill=255)
        lu.putalpha(Image.composite(lu.getchannel('A'), m, m))
        shadow_paste(base, lu, (SW - lu.width - 220, (SH - lu.height) // 2 + 60))
        d.rectangle((220, 700, 236, 1380), fill=RED)
        d.text((290, 700), f'SAFETY SERIES · VIDEO {n}', font=font(70), fill=(235, 235, 235))
        y = 820
        for ln in textwrap.wrap(TITLES[n].upper(), 10):
            d.text((290, y), ln, font=font(150), fill='white'); y += 170
        d.text((290, y + 40), 'ALTRAD QSGTL', font=font(70), fill=RED)
    else:
        if f1:
            ch = card((f1, f2)[k % 2], 1500)
            shadow_paste(base, ch, (SW - 1500 - 200, 380))
            crew = card(CREW[(k + n) % 4], 620)
            shadow_paste(base, crew, (SW - 1500 - 200 - 380, 380 + 1500 - 520))
        else:
            lu = lineup.copy(); s = 2000 / lu.width
            lu = lu.resize((2000, int(lu.height * s)), Image.LANCZOS)
            m = Image.new('L', lu.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0) + lu.size, 60, fill=255)
            lu.putalpha(Image.composite(lu.getchannel('A'), m, m))
            shadow_paste(base, lu, (SW - 2000 - 200, 420))
        # key point panel
        px, py, pw = 330, 560, 1560
        lines = textwrap.wrap(keypoint(text), 18)[:5]
        ph = 330 + 150 * len(lines)
        panel = Image.new('RGBA', (pw, ph), (255, 255, 255, 238))
        mm = Image.new('L', (pw, ph), 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, pw, ph), 40, fill=255)
        panel.putalpha(Image.composite(panel.getchannel('A'), mm, mm))
        shadow_paste(base, panel, (px, py))
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((px, py, px + 26, py + ph), 13, fill=col)
        d.text((px + 90, py + 80), label, font=font(66), fill=col)
        d.text((px + 90, py + 160), f'POINT {idx}/{total}', font=font(46), fill=(120, 120, 128))
        y = py + 270
        for ln in lines:
            d.text((px + 90, y), ln, font=font(124), fill=INK); y += 150
    # brand bar
    lg = logo.resize((300, 300), Image.LANCZOS)
    base.alpha_composite(lg, (SW - 300 - 330, 170))
    d = ImageDraw.Draw(base)
    d.text((330, 230), f'VIDEO {n} · {TITLES[n].upper()}', font=font(58), fill=(230, 230, 230))
    d.rectangle((330, 320, 630, 332), fill=RED)
    return base.convert('RGB')


def render_seg(still, seconds, k, out):
    nfr = max(1, round(seconds * FPS))
    px, py = [(0.5, 0.5), (0.0, 0.3), (1.0, 0.6), (0.3, 1.0)][k % 4]
    zin = k % 3 != 2
    z = f"1+0.07*on/{nfr}" if zin else f"1.07-0.07*on/{nfr}"
    vf = (f"zoompan=z='{z}':x='(iw-iw/zoom)*{px}':y='(ih-ih/zoom)*{py}':d={nfr}:s={W}x{H}:fps={FPS},"
          f"format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', still, '-vf', vf, '-frames:v', str(nfr),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-r', str(FPS), out], check=True)


def build_reprise(pieces, sd, out):
    ins, fl = [], []
    for i, (c, a, b) in enumerate(pieces):
        ins += ['-i', J('生成/clips', c + '.mp4')]
        fl.append(f'[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[p{i}]')
    tot = sum(b - a for _, a, b in pieces)
    fl.append(f"{''.join(f'[p{i}]' for i in range(len(pieces)))}concat=n={len(pieces)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={max(0.0, sd - tot) + 0.1:.3f},trim=0:{sd},setpts=PTS-STARTPTS[v]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[v]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-r', str(FPS), '-an', out], check=True)


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def phrases(text, maxc=42):
    words, out, cur = text.split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > maxc and cur:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
        if cur.endswith(('.', '?', '!')) and len(cur) > 18:
            out.append(cur); cur = ''
    if cur: out.append(cur)
    return out


def main(n, outp):
    work = J('剪辑/cache', f'mg_V{n}'); os.makedirs(work, exist_ok=True)
    L = [x for x in json.load(open(J('脚本/台词.json'))) if x['video'] == n]
    vos = [J('剪辑', f'vo_v{n}_L{i:02d}.wav') for i in range(len(L))]
    t = 0.0; segs = []; voice = []  # (abs_start, wav, text)
    first = 0
    if n == 1:
        pre = PRE1
        rep = [l.split() for l in open(J('剪辑/audio_report.txt')) if ' voice ' in l]
        for i, r in enumerate(rep):
            voice.append((float(r[0].rstrip('s')), None, L[i]['text']))
        first = len(rep); t = pre
        segs.append(('pre', pre))
    else:
        segs.append(('title', 4.0)); t = 4.0
    jobs = []
    for i in range(first, len(L)):
        dv = dur(vos[i]); sd = round(dv + 0.9, 3)
        voice.append((t + 0.4, vos[i], L[i]['text']))
        segs.append((i, sd)); t += sd
    total_pts = len(L)
    rp = J('剪辑', f'V{n}_reprise.json')
    REP = {k: v for k, v in json.load(open(rp)).items() if not k.startswith('_')} if os.path.exists(rp) else {}
    # render stills + segments in parallel
    def do(k_seg):
        k, (key, sd) = k_seg
        if key == 'pre': return None
        mp4 = os.path.join(work, f'seg_{k:02d}.mp4')
        if os.path.exists(mp4) and abs(dur(mp4) - sd) < 0.1: return mp4
        png = os.path.join(work, f'seg_{k:02d}.png')
        if REP.get(str(key)):
            build_reprise(REP[str(key)], sd, mp4); return mp4
        if key == 'title':
            im = compose(k, 'SUPERVISOR', '', n, 0, total_pts, title=True)
        else:
            im = compose(k + n, L[key]['speaker'], L[key]['text'], n, key + 1, total_pts)
        im.save(png); render_seg(png, sd, k + n, mp4); return mp4
    with ThreadPoolExecutor(4) as ex:
        mp4s = list(ex.map(do, enumerate(segs)))
    # video concat list
    lst = os.path.join(work, 'list.txt')
    with open(lst, 'w') as f:
        for (key, sd), m in zip(segs, mp4s):
            if m: f.write(f"file '{m}'\n")
    mgv = os.path.join(work, 'mg.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', mgv], check=True)
    end_at = t
    total = t + 5.0
    # captions
    ass = os.path.join(work, f'captions_V{n}.ass')
    with open(ass, 'w') as f:
        f.write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\n'
                'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
                'Style: Default,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3.2,1,2,80,80,60,1\n\n'
                '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
        for st, wav, text in voice:
            dv = dur(wav) if wav else None
            if wav is None:
                for l in open(J('剪辑/audio_report.txt')):
                    p = l.split()
                    if ' voice ' in l and abs(float(p[0].rstrip('s')) - st) < 0.01:
                        dv = float(p[p.index('dur') + 1])
            ph = phrases(text); tot = sum(len(p) for p in ph); c = st
            for p in ph:
                e = c + dv * len(p) / tot
                f.write(f'Dialogue: 0,{ass_time(c)},{ass_time(min(e, c + 6))},Default,,0,0,0,,{p}\n'); c = e
    # audio graph
    inputs = []; fc = []; labels = []
    if n == 1:
        inputs += ['-i', J('剪辑/草稿/V1_draft.mp4')]
    for st, wav, _ in voice:
        if wav:
            inputs += ['-i', wav]; idx = len(inputs) // 2 - 1
            fc.append(f'[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-3,adelay={int(st*1000)}|{int(st*1000)}[a{idx}]')
            labels.append(f'[a{idx}]')
    inputs += ['-i', J('剪辑/音效/endcard_sting.wav')]; si = len(inputs) // 2 - 1
    fc.append(f'[{si}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:5,afade=t=out:st=3.8:d=1.2,volume=-2dB,adelay={int(end_at*1000)}|{int(end_at*1000)}[st]')
    labels.append('[st]')
    mg_from = PRE1 if n == 1 else 0
    fc.append(f'anoisesrc=color=brown:amplitude=0.15:sample_rate=48000:d={total-mg_from:.3f},lowpass=f=700,highpass=f=40,aformat=channel_layouts=stereo,volume=-9dB,afade=t=in:d=1,adelay={int(mg_from*1000)}|{int(mg_from*1000)}[bed]')
    labels.append('[bed]')
    if n == 1:
        fc.append(f'[0:a]atrim=0:{mg_from},aresample=48000,volume=-1.5dB[pre]'); labels.append('[pre]')
    X3 = extra3d(n)
    seg_start = {}; tt = mg_from if n == 1 else 0.0
    for key, sd in segs:
        if key == 'pre': tt = PRE1; continue
        seg_start[key] = tt; tt += sd
    X3 = [(cf, cin, cd, seg_start[al]) for cf, cin, cd, al in X3 if al in seg_start]
    nb = len(inputs) // 2 + 2
    for ci, (cf, cin, cd, t0) in enumerate(X3):
        o = int(t0 * 1000)
        fc.append(f'[{nb+ci}:a]atrim={cin}:{cin+cd},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=-14dB,afade=t=out:st={cd-0.5}:d=0.5,adelay={o}|{o}[xa{ci}]'); labels.append(f'[xa{ci}]')
    fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,apad=pad_dur=8,loudnorm=I=-16:TP=-2.2:LRA=11,aresample=48000,atrim=0:{total:.3f}[aout]")
    # video graph
    vin = ['-i', mgv, '-i', J('剪辑/片尾/endcard_5s.mp4')]
    for cf, cin, cd, t0 in X3: vin += ['-i', cf]
    base = len(inputs) // 2
    vparts = []
    if n == 1:
        fc.append(f'[0:v]trim=0:{mg_from},setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[v0]'); vparts.append('[v0]')
    fc.append(f'[{base}:v]scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[m0]'); last = '[m0]'
    for ci, (cf, cin, cd, t0) in enumerate(X3):
        r0 = t0 - (mg_from if n == 1 else 0.0)
        fc.append(f'[{base+2+ci}:v]trim={cin}:{cin+cd},setpts=PTS-STARTPTS+{r0}/TB,scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[x{ci}]')
        fc.append(f"{last}[x{ci}]overlay=eof_action=pass:enable='between(t,{r0},{r0+cd})'[m{ci+1}]"); last = f'[m{ci+1}]'
    vparts.append(last)
    fc.append(f'[{base+1}:v]trim=0:5,setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[v2]'); vparts.append('[v2]')
    fc.append(f"{''.join(vparts)}concat=n={len(vparts)}:v=1:a=0,subtitles='{ass}'[vout]")
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + vin + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
           '-ar', '48000', '-t', f'{total:.3f}', '-movflags', '+faststart', outp]
    subprocess.run(cmd, check=True)
    sync = {'video': n, 'duration': total, 'voice': [{'start': s, 'file': w and os.path.basename(w)} for s, w, _ in voice]}
    json.dump(sync, open(os.path.join(work, 'timeline.json'), 'w'), indent=1)
    print(f'V{n}: {total:.2f}s, {len(voice)} lines, end card at {end_at:.2f}')


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2])

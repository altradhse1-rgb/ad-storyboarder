"""Cut the new V1 opening from the three clips (V1_N02 fall, V1_N03 freeze + car + drop, V1_N05 reveal + rewind +
tool box + toe board), with narration, sound and the blood wipe. Narration only: no on-screen text (user 2026-12-10).

  python3 剪辑/n01_cut.py [剪辑/n01_cut.json] [out=剪辑/草稿/V1_opening.mp4]

Timing rule (user 2026-12-10, "car only falls in the exact time as the narration"):
the car's fall in N03 shot 3 (fs..fe in the clip) is retimed to L01 6.76 -> 8.74 s
("It would kill him instantly"); the cut to the blood lands on "instantly"'s last syllable.
"""
import json, os, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(R, *p)
FPS = 24
KILL_AT, KILL_END = 6.76, 8.74          # inside vo_N01_L01.wav: "It would kill him" starts / "instantly" ends
WORK = J('剪辑/cache/n01'); os.makedirs(WORK, exist_ok=True)


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])


def norm_v(lbl, out):  # common video format
    return f'{lbl}scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},format=yuv420p,setsar=1{out}'


def norm_a(lbl, out):
    return f'{lbl}aresample=48000,aformat=channel_layouts=stereo{out}'


def splat(path):
    """Wet impact for the cut to blood: a low body thud plus a short filtered noise splash."""
    if os.path.exists(path): return path
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=48:d=1.0', '-f', 'lavfi', '-i', 'anoisesrc=color=pink:d=0.6:amplitude=1.0',
         '-filter_complex', '[0]volume=1.0,afade=t=out:st=0.04:d=0.9[a];[1]bandpass=f=1400:width_type=o:w=2,volume=0.7,afade=t=out:st=0.03:d=0.5[b];'
         '[a][b]amix=inputs=2:normalize=0,aformat=channel_layouts=stereo,aresample=48000,alimiter=limit=0.9', path])
    return path


def main(cfg_path, outp):
    P = json.load(open(cfg_path))
    a, b, c = P['n02'], P['n03'], P['n05']
    # ---- timeline ----
    tA = 0.0
    A_dur = a['out'] - a['in']
    tB = tA + A_dur
    fs, fe = b['fs'], b['fe']
    FS = tB + fs                                    # car starts to fall (output time)
    FE = FS + (KILL_END - KILL_AT)                  # cut to blood
    tC = FE
    blood_dur = c['shot2']                          # N05 shot 1 (animated pull-back) carries the blood + wipe
    tD = tC + blood_dur
    D_dur = c['out'] - c['shot2']
    total = tD + D_dur
    l00 = tB + b['l00_at']
    l01 = FS - KILL_AT
    l03 = tC + c['l03_at']
    l02 = tD + (c['shot3'] - c['shot2']) + c['l02_off']
    L = {k: J(f'剪辑/vo_N01_{k}.wav') for k in ('L00', 'L01', 'L02', 'L03')}
    gap = l01 - (l00 + dur(L['L00']))
    if gap < 0.3: print(f'WARNING: L00 ends only {gap:.2f}s before L01 starts; move l00_at earlier', file=sys.stderr)
    if l02 + dur(L['L02']) > total + 0.05: print('WARNING: L02 runs past the end of the opening', file=sys.stderr)
    # ---- blood pass on N05 shot 1 ----
    sh1 = os.path.join(WORK, 'n05_shot1.mp4'); blood = os.path.join(WORK, 'n05_blood.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', J(c['src']), '-t', f'{blood_dur:.3f}', '-an', '-vf', f'fps={FPS}', '-c:v', 'libx264', '-crf', '12', sh1])
    if not os.path.exists(blood) or os.path.getmtime(blood) < os.path.getmtime(sh1):
        run(['python3', J('剪辑/n01_blood.py'), sh1, blood, f'{blood_dur:.3f}'])
    # ---- graph ----
    ins = ['-i', J(a['src']), '-i', J(b['src']), '-i', blood, '-i', J(c['src'])]
    fc = []
    fc.append(norm_v(f"[0:v]trim={a['in']}:{a['out']},setpts=PTS-STARTPTS,", '[va]'))
    fc.append(norm_v(f"[1:v]trim=0:{fs},setpts=PTS-STARTPTS,", '[vb1]'))
    sp = (KILL_END - KILL_AT) / (fe - fs)           # <1 = the fall is played faster than generated
    fc.append(norm_v(f"[1:v]trim={fs}:{fe},setpts=PTS-STARTPTS,setpts={sp:.5f}*PTS,", '[vb2]'))
    fc.append(norm_v('[2:v]', '[vc]'))
    fc.append(norm_v(f"[3:v]trim={c['shot2']}:{c['out']},setpts=PTS-STARTPTS,", '[vd]'))
    fc.append('[va][vb1][vb2][vc][vd]concat=n=5:v=1:a=0[vcat]')
    # grade: clean sunny day + cold 'stopped time' while the world is frozen + a hit at the freeze
    frz = [(tB + b['freeze'], FS), (tC, tD + (c['shot3'] - c['shot2']))]
    hit = tB + b['freeze']
    en = '+'.join(f'between(t,{x:.3f},{y:.3f})' for x, y in frz)
    fc.append(f"[vcat]scale=2016:1134,crop=1920:1080:x='48+26*sin(t*61)*exp(-(t-{hit:.3f})*7)*gte(t,{hit:.3f})':"
              f"y='27+18*sin(t*47+1)*exp(-(t-{hit:.3f})*7)*gte(t,{hit:.3f})',"
              f"eq=contrast=1.06:saturation=1.06,colorbalance=bs=0.01:rh=0.02:bh=-0.01,"
              f"hue=s=0.55:enable='{en}',colorbalance=rs=-0.05:bs=0.07:rm=-0.03:bm=0.05:enable='{en}',"
              f"eq=contrast=1.10:brightness=-0.015:enable='{en}',noise=alls=4:allf=t,format=yuv420p[vout]")
    # audio: clip sound under the narration
    fc.append(norm_a(f"[0:a]atrim={a['in']}:{a['out']},asetpts=PTS-STARTPTS,volume=0.75,", '[aa]'))
    fc.append(norm_a(f"[1:a]atrim=0:{fs},asetpts=PTS-STARTPTS,volume=0.6,", '[ab1]'))
    tempo = 1 / sp; chain = []
    while tempo > 2.0: chain.append('atempo=2.0'); tempo /= 2.0
    chain.append(f'atempo={tempo:.4f}')
    fc.append(norm_a(f"[1:a]atrim={fs}:{fe},asetpts=PTS-STARTPTS,{','.join(chain)},volume=0.6,", '[ab2]'))
    fc.append(norm_a(f"[3:a]atrim=0:{blood_dur},asetpts=PTS-STARTPTS,volume=0.25,", '[ac]'))
    fc.append(norm_a(f"[3:a]atrim={c['shot2']}:{c['out']},asetpts=PTS-STARTPTS,volume=0.6,", '[ad]'))
    fc.append('[aa][ab1][ab2][ac][ad]concat=n=5:v=0:a=1[aclip]')
    mix = ['[aclip]']; k = 4
    def place(path, at, filt, name):
        nonlocal k
        ins.extend(['-i', path]); ms = max(0, int(round(at * 1000)))
        fc.append(norm_a(f'[{k}:a]{filt},adelay={ms}|{ms},', f'[{name}]')); mix.append(f'[{name}]'); k += 1
    for name, at in (('L00', l00), ('L01', l01), ('L03', l03), ('L02', l02)):
        place(L[name], at, 'loudnorm=I=-18:TP=-3', name.lower())
    place(J('剪辑/音效/timestop.wav'), hit - 0.15, 'volume=-5dB', 'ts')
    place(J('剪辑/音效/transform.wav'), tB + b['transform_at'], 'volume=-6dB', 'tf')
    place(J('剪辑/音效/car_fall.wav'), FE - 2.45, 'volume=-2dB,afade=t=out:st=2.35:d=0.12', 'cf')   # roar peaks into the cut
    place(splat(os.path.join(WORK, 'splat.wav')), tC, 'volume=-3dB', 'sp')
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,atrim=0:{total:.3f}[aout]")
    os.makedirs(os.path.dirname(J(outp)), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
         '-t', f'{total:.3f}', J(outp)])
    tl = dict(total=round(total, 3), N02=[tA, tB], N03=[tB, FE], fall=[round(FS, 3), round(FE, 3)], blood=[tC, tD], N05_rest=[tD, total],
              voice={'L00': round(l00, 3), 'L01': round(l01, 3), 'L03': round(l03, 3), 'L02': round(l02, 3)}, freeze=frz)
    json.dump(tl, open(os.path.join(WORK, 'timeline.json'), 'w'), indent=1)
    print(json.dumps(tl))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else J('剪辑/n01_cut.json'), sys.argv[2] if len(sys.argv) > 2 else '剪辑/草稿/V1_opening.mp4')

"""Stand-in for V1_C01 built from V1_N02, so every later reprise of the coupler shows the user's real double coupler
(the old C01 shows a U-bolt). Same 30 s layout and cut points as C01, so the edit list and V1_reprise.json keep their
in/out points: 0-5.167 coupler at the edge | 5.167-10.042 boot tips it | 10.042-20.083 the fall | 20.083-24.917 last
metre above the helmet | 24.917-30 the sky shot of the old C01 (no coupler in it).

  python3 剪辑/c01_from_n02.py [剪辑/n01_cut.json]   ->  生成/clips/V1_C01n.mp4
"""
import json, os, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(R, *p)
FPS = 24


def main(cfg):
    P = json.load(open(cfg))['n02']
    s = P['shots']                     # N02 shot starts + end, e.g. [0, 3, 6, 9, 12, 15]
    touch = P['touch']                 # when the boot first touches the coupler (shot 1)
    # (source, in, out, target length)
    pieces = [(P['src'], 0.0, max(0.8, touch - 0.1), 5.167),
              (P['src'], s[0], s[1], 10.042 - 5.167),
              (P['src'], s[1], s[4], 20.083 - 10.042),
              (P['src'], s[4], s[5], 24.917 - 20.083),
              ('生成/clips/V1_C01.mp4', 24.917, 30.0, 30.0 - 24.917)]
    ins, fc = [], []
    for i, (src, a, b, L) in enumerate(pieces):
        ins += ['-i', J(src)]
        f = L / (b - a)
        fc.append(f'[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,setpts={f:.5f}*PTS,'
                  f'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},'
                  f'tpad=stop_mode=clone:stop_duration=0.2,trim=0:{L:.4f},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[p{i}]')
    fc.append(f"{''.join(f'[p{i}]' for i in range(len(pieces)))}concat=n={len(pieces)}:v=1:a=0[v]")
    # audio: N02's own slow-motion sound, stretched to the same layout (reprises play it quietly under narration)
    fc.append(f"[0:a]atrim=0:{s[5]},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=30[a]")
    out = J('生成/clips/V1_C01n.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', '30', out], check=True)
    print(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else J('剪辑/n01_cut.json'))

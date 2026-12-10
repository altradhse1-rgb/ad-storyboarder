"""Finishing pass for the V1 opening scene (after the N02-N05 clips are cut together).
python3 剪辑/n01_post.py in.mp4 out.mp4 FREEZE_START FREEZE_END [HIT]
- clean sunny-day film grade + fine grain over the whole scene
- 2.39:1 letterbox bars that ease in over the first second (cinema frame for the opening only)
- HIT: camera shake that decays over 0.5 s at the moment time stops
- FREEZE_START..FREEZE_END: cold, half-desaturated, slightly crushed 'stopped time' look
Audio is copied untouched."""
import subprocess, sys

def chain(fs, fe, hit):
    shake = (f"scale=2016:1134,crop=1920:1080:"
             f"x='48+26*sin(t*61)*exp(-(t-{hit})*7)*gte(t,{hit})':"
             f"y='27+18*sin(t*47+1)*exp(-(t-{hit})*7)*gte(t,{hit})'")
    grade = "eq=contrast=1.06:saturation=1.06,colorbalance=bs=0.01:rh=0.02:bh=-0.01"  # clean sunny-day grade (user 2026-12-10: normal sunny day)
    cold = (f"hue=s=0.45:enable='between(t,{fs},{fe})',"
            f"colorbalance=rs=-0.06:bs=0.08:rm=-0.04:bm=0.06:enable='between(t,{fs},{fe})',"
            f"eq=contrast=1.12:brightness=-0.02:enable='between(t,{fs},{fe})'")
    bar = "138*min(1,t/1.0)"
    bars = f"drawbox=x=0:y=0:w=iw:h='{bar}':color=black:t=fill,drawbox=x=0:y='ih-{bar}':w=iw:h='{bar}':color=black:t=fill"
    return f"{shake},{grade},{cold},noise=alls=5:allf=t,{bars},format=yuv420p"

if __name__ == '__main__':
    i, o, fs, fe = sys.argv[1:5]; hit = sys.argv[5] if len(sys.argv) > 5 else fs
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', i, '-vf', chain(fs, fe, hit), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
                    '-c:a', 'copy', o], check=True)

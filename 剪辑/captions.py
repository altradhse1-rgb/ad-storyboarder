#!/usr/bin/env python3
"""Burn narration captions onto an assembled cut.
Reads 剪辑/audio_report.txt (where each vo_vN_LNN.wav sits and how long it runs) and 脚本/台词.json (the exact words),
splits each line into short phrases (max ~42 chars, 2 lines), times them by character share inside the line,
writes 剪辑/captions_<name>.ass and burns it: python3 剪辑/captions.py <video> <in.mp4> <out.mp4>
Style: white bold sans, dark outline + soft shadow, lower third; on a red-edged dark plate for readability on bright sky.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
video, src, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
L = json.load(open(os.path.join(ROOT, "脚本/台词.json"), encoding="utf-8"))
lines = [x for x in L if x["video"] == video]

rep = open(os.path.join(ROOT, "剪辑/audio_report.txt"), encoding="utf-8").read()
events = []
for m in re.finditer(r"^\s*([\d.]+)s voice vo_v(\d+)_L(\d+)\.wav.*?dur ([\d.]+)", rep, re.M):
    t, v, n, d = float(m[1]), int(m[2]), int(m[3]), float(m[4])
    if v == video:
        events.append((t, d, lines[n]["text"]))


def phrases(text, maxc=42):
    out = []
    for sent in re.split(r"(?<=[.?!:])\s+", text.strip()):
        words, cur = sent.split(), ""
        for w in words:
            if len(cur) + 1 + len(w) > maxc and cur:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            out.append(cur)
    # merge very short tails into the previous phrase
    merged = []
    for p in out:
        if merged and len(p) < 12 and len(merged[-1]) + len(p) < 60:
            merged[-1] += " " + p
        else:
            merged.append(p)
    return merged


def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


lead, tail = 0.15, 0.25   # speech starts a little after the file starts and ends before it ends
dia = []
for t, d, text in events:
    ps = phrases(text)
    total = sum(len(p) for p in ps)
    span = max(d - lead - tail, 0.5)
    cur = t + lead
    for p in ps:
        dur = span * len(p) / total
        dia.append((cur, cur + dur, p))
        cur += dur

ass = os.path.join(ROOT, f"剪辑/captions_V{video}.ass")
with open(ass, "w", encoding="utf-8") as f:
    f.write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0.5,0,1,3.2,1.5,2,160,160,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for s, e, p in dia:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(120,120)}}{p}\n")
print(f"{len(dia)} captions -> {ass}")

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"ass={ass}", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True, cwd=ROOT)
print("burned ->", out)

"""Video 1 — Dropped Objects. Edit list for .claude/tools/assemble.py.
Timeline follows the narration: each shot is held (freeze on its last frame) where a line needs more time than the shot.
Clips: V1_C01 = shots 1.1-1.5 (cuts at 5.167,10.042,20.083,24.708/24.917), V1_C02 = 1.6-1.8 (cuts at 9.833,19.833).
V1_C03 = 1.9a/1.9b/1.10 (cuts at 9.875,14.875). End card 5 s.
"""

LOOK = "none"
V, A, SUBS, DUCK_EXTRA = [], [], [], []
DUCK_DB = -8.0
TARGET_I = -16.0          # training video, spoken word: -16 LUFS integrated
SIZE, FRAME = "1920x1080", "none"
C1, C2, C3 = "生成/clips/V1_C01.mp4", "生成/clips/V1_C02.mp4", "生成/clips/V1_C03.mp4"
VO = "剪辑/vo_v1_L%02d.wav"
CLIP_A = 0.55             # clip SFX sit under narration


def v(src, i, o, **kw):
    V.append(dict(src=src, **{"in": i, "out": o}, **kw)); return len(V) - 1


def a(src, at, **kw):
    A.append(dict(src=src, at=at, **kw))


def push(live_s, hold_s, zoom=0.12):
    """Slow push-in over a held last frame so nothing sits still on screen (R-00: fully animated)."""
    n = int(round(live_s * 24)); r = zoom / max(hold_s * 24, 1)
    return (f"zoompan=z='if(lt(on,{n}),1,1+{r:.6f}*(on-{n}))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d=1:s=1920x1080:fps=24")


def vo(n, shot, off):
    a(VO % n, ("V", shot, off), kind="voice", norm=-18, clarity=False, raw=True)


# 1.1 coupler at the edge, slow push-in (no VO, let the heat haze breathe)
s11 = v(C1, 0.0, 5.042, a=CLIP_A, clarity=False, fi=0.6, id="1.1")
# 1.2 boot brushes the coupler -> L00 "Two seconds..."
s12 = v(C1, 5.292, 9.917, a=CLIP_A, clarity=False, id="1.2")
vo(0, s12, 0.4)
# 1.3 time-freeze, camera follows the falling coupler -> L01 "Two seconds is not enough time..."
s13 = v(C1, 10.167, 19.958, a=CLIP_A, clarity=False, id="1.3")
vo(1, s13, 2.4)
# 1.4 real speed drop, 1.5 sky beat
s14 = v(C1, 20.208, 24.583, a=CLIP_A, clarity=False, id="1.4")
s15 = v(C1, 25.042, 30.0, a=CLIP_A, clarity=False, id="1.5")
# 1.6 Supervisor on camera -> L02 "Every dropped object starts with a gap..." (12.8 s; tail runs over 1.7)
s16 = v(C2, 0.0, 9.708, a=CLIP_A, clarity=False, id="1.6")
vo(2, s16, 0.3)
# 1.7 tube rolls into the gap -> L03 "Open gaps in the platform..." (10.1 s); hold the empty boards 4.2 s
s17 = v(C2, 9.958, 19.5, a=CLIP_A, clarity=False, freeze=4.408, fx=push(19.5 - 9.958, 4.408), id="1.7")
vo(3, s17, 3.6)
# 1.8 (kneeling worker, spanner in hand) FAILED realism review 2026-12-10 (looks staged). Replaced:
# reprise of 1.2, the boot nudging the coupler off the edge, under "A boot, a knee or an elbow touches a coupler..."
s18 = v(C1, 5.292, 9.667, a=CLIP_A * 0.8, clarity=False, id="1.8 -> reprise of 1.2")
vo(4, s18, 0.3)
s18p = v(C1, 10.167, 19.958, a=CLIP_A * 0.8, clarity=False, id="1.8 cover: reprise of 1.3 (the fall)")
s18q = v(C1, 25.042, 26.917, a=CLIP_A * 0.8, clarity=False, id="1.8 cover: sky")
# 1.9a (tube across the face, floating spanner) FAILED realism review: removed.
# 1.9b board slides the clip in, bag nudges the pin over -> L05 (24.4 s)
s19b = v(C3, 10.0, 14.5, a=CLIP_A, clarity=False, freeze=3.75, fx=push(4.5, 3.75), id="1.9b")
vo(5, s19b, 3.8)
s19p = v(C1, 20.208, 24.583, a=CLIP_A * 0.8, clarity=False, id="1.9 cover: reprise of 1.4 (drop)")
s19q = v(C1, 26.917, 29.125, a=CLIP_A * 0.8, clarity=False, id="1.9 cover: sky")
# reprise of 1.7 (tube rolls into the gap) under "If it's near the gap, it's already in the drop zone."
s19r = v(C2, 9.958, 19.5, a=CLIP_A * 0.8, clarity=False, freeze=4.208, fx=push(19.5 - 9.958, 4.208), id="1.9 reprise of 1.7")
# 1.10 (blue worker crawling over the boards) FAILED realism review: panel instead -> L06 (22.8 s)
s110 = v(C2, 9.958, 17.5, a=CLIP_A * 0.8, clarity=False, id="1.10 cover: boards and loose tube")
s110c = v(C1, 0.0, 5.042, a=CLIP_A * 0.8, clarity=False, id="1.10 cover: coupler at the edge")
s110d = v(C3, 10.0, 11.417, a=CLIP_A * 0.8, clarity=False, id="1.10 cover: board clip")
vo(6, s110, 0.4)
# Supervisor reprise (from 1.6) to carry the rest of L06 ("...in the bag, on the rack, or tied off.")
s110b = v(C2, 0.0, 9.708, a=CLIP_A * 0.8, clarity=False, id="1.10b Supervisor reprise")
# end card
s_end = v("剪辑/片尾/endcard_5s.mp4", 0.0, 5.0, a=0, fi=0.5, id="endcard")
# instrumental sting (seed_audio, checked: swell, hit at ~2 s, held chord; no speech)
a("剪辑/音效/endcard_sting.wav", ("V", s_end, 0.0), dur=5.0, kind="sfx", norm=-22, gain=4.0, fo=1.2)

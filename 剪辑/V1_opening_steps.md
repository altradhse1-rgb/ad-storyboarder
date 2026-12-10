# V1 new opening: finishing steps (set up 2026-12-10 13:20 UTC)

1. As each clip arrives (生成/clips/V1_N02.mp4, V1_N03.mp4, V1_N05.mp4):
   - gate-check it: real coupler, helmets plain, colours right, no crash, the coupler or car never touches the head;
   - read the shot cuts: `ffmpeg -i X -vf "select='gt(scene,0.2)',showinfo" -f null -`;
   - fill 剪辑/n01_cut.json from the contact sheet.
2. Fill in 剪辑/n01_cut.json. The keys are the same as the scratch test.
   - n02: in, out, shots [0, c1, c2, c3, c4, end], touch (the boot first touches the coupler).
   - n03: freeze (time stops), fs and fe (the car starts falling, and the frame before contact), l00_at, transform_at.
   - n05: shot2, shot3, out, l03_at (just after the wipe, ~2.5), l02_off.
3. `python3 剪辑/n01_cut.py` → 剪辑/草稿/V1_opening.mp4. The car fall is retimed to L01 6.76–8.74 s ("It would kill him instantly").
4. `python3 剪辑/c01_from_n02.py` → 生成/clips/V1_C01n.mp4, the later reprises with the real coupler.
   - Point the edit list's C1 at V1_C01n.mp4.
   - In V1_reprise.json, change V1_C01 → V1_C01n. Line "16" ("Same coupler. Same boot. Nothing falls.") → V1_N05 shot3..out (tool box + toe board).
   - Delete 剪辑/cache/mg_V1/seg_*.mp4 for the reprise keys.
5. Rebuild the rest:
   - `python3 .claude/tools/assemble.py --edl 剪辑/剪辑表_V1.py --out 剪辑/草稿/V1_draft.mp4`
   - → `python3 剪辑/mg_build.py 1 <mg.mp4>`
   - → `python3 剪辑/overlays.py <mg.mp4> 剪辑/cache/mg_V1/timeline.json <ov.mp4>`
6. Splice: V1_opening.mp4 + ov.mp4 from 28.7917 s (frame 691: the old opening ends where the Supervisor's first shot starts).
   - Re-encode, with a 0.3 s audio crossfade.
   - Check loudness: -16 LUFS, true peak ≤ -1.
7. Final steps:
   - Archive the old final to final/_旧版_vN.
   - Run `gate.py --final-dir final --expect 5`.
   - Update 自审 and 需求文档.
   - Commit, push, and send the one video.

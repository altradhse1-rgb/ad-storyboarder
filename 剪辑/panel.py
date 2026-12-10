"""Render one motion-graphic panel (same look as mg_build) for a given video line and duration.
usage: python3 剪辑/panel.py <video#> <line#> <seconds> <out.mp4> [k]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mg_build as M
n, li, sec, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
k = int(sys.argv[5]) if len(sys.argv) > 5 else li
L = [x for x in json.load(open(M.J('脚本/台词.json'))) if x['video'] == n]
png = out[:-4] + '.png'
M.compose(k + n, L[li]['speaker'], L[li]['text'], n, li + 1, len(L)).save(png)
M.render_seg(png, sec, k + n, out)

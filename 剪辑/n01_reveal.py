"""Close-to-wide reveal under the blood/cloth wipe (user 2026-12-10:
"it is a close frame and the frame widens and see the whole car still hanging").

Time is frozen in this beat, so the plate is a still (素材库/场景/V1_reveal_plate.png, no Supervisor in it:
his hand is the one wiping the lens). The camera holds tight on the New Employee's helmet with the car's
underside above it while the blood is on the lens, then eases back to the full frame as the rag clears it.

  python3 剪辑/n01_reveal.py plate.png out.mp4 [dur=6.0] [cx=0.5] [cy=0.58] [zoom=2.0] [t0=2.1] [t1=5.2]
    cx, cy  centre of the close frame, as a fraction of the plate (his helmet / car underside)
    zoom    how tight the close frame is (2.0 = half the plate width; keep <=2.0 on a 2k plate so it stays sharp)
    t0..t1  when the widening runs (seconds from the cut to blood; the rag clears the lens at ~1.6-2.35 s)
"""
import sys, subprocess
from PIL import Image

W, H, FPS = 1920, 1080, 25


def ease_io(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)          # smootherstep: slow start, slow landing


def main():
    a = sys.argv[1:]
    plate, out = a[0], a[1]
    dur, cx, cy, zoom, t0, t1 = [float(v) for v in (a[2:] + ['6.0', '0.5', '0.58', '2.0', '2.1', '5.2'][len(a[2:]):])]
    src = Image.open(plate).convert('RGB')
    # fit the plate to 16:9 (centre crop) at its own resolution
    sw, sh = src.size
    if sw / sh > W / H:
        nw = int(sh * W / H); src = src.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw * H / W); src = src.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    sw, sh = src.size
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        t = i / FPS
        k = ease_io((t - t0) / (t1 - t0))
        z = zoom + (1.0 - zoom) * k                      # zoom factor -> 1
        w, h = sw / z, sh / z
        # centre glides from the close-up point to the plate centre, clamped inside the plate
        x = (cx * sw) * (1 - k) + (sw / 2) * k
        y = (cy * sh) * (1 - k) + (sh / 2) * k
        x = min(max(x, w / 2), sw - w / 2); y = min(max(y, h / 2), sh - h / 2)
        box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        fr = src.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); print(out)


if __name__ == '__main__':
    main()

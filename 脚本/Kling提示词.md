# ALTRAD V1 Opening Scene: Kling prompts (Artlist / Kling 3.0)

How to use these in Kling:

- **Mode.** Use image-to-video. Kling is strongest there.
  - Load the start frame in the **Start Frame** slot.
  - Where a clip has a set ending (the morph, the fold-back), also load the **End Frame**.
- **Elements / references.** Attach the mascot sheet, the coupler photos, the ALTRAD badge and the location image to every clip. Add the car image for clips 5–7 and the tool box image for clip 8.
- **Settings.**
  - 16:9, 1080p.
  - Use Draft mode while testing; switch to Pro/Master for the keepers.
  - Duration is listed per clip.
- **Sound.** Leave Kling audio off, or treat it as a guide only. The narration and SFX are already built and get mixed in the edit.
- **Prompts.** Paste each prompt as written; each one already contains everything it needs. Paste the negative prompt in the **Negative Prompt** box every time.
- **Chaining.** The last frame of each clip becomes the start frame of the next. This keeps the mascots, light and positions identical.

---

## Negative prompt (every clip)

```
text, captions, subtitles, watermark, logo other than red ALTRAD badge, faces on mascots, eyes, mouth, stripes on helmet, extra people, crowd, deformed hands, extra fingers, melting objects, warped scaffold tubes, bent coupler, morphing background, flickering, camera shake, night, sunset, cloudy sky, rain, cartoon 2D, low detail
```

## Style tail (already inside every prompt below)

```
High-end 3D animated feature-film render, Pixar-meets-realism, physically based materials, anamorphic cinematic look, bright midday sun from high above, deep clean blue sky, hard crisp shadows, light heat haze, Qatar oil and gas plant.
```

---

## A. Oil and gas plant: establishing shots and camera angles

These build the world. Use them as the location reference image, or as extra cutaways if the edit needs them. They are text-to-video, or image-to-video from the location plate. 5 s each.

**A1 · Aerial establishing push-in (drone)**
```
Slow aerial drone push-in toward a vast Qatar oil and gas processing plant at midday: silver pipe racks running in long parallel lines, tall distillation columns, spherical storage tanks, a flare stack with a small steady orange flame, heat haze over pale desert sand. In the foreground a single galvanised tube-and-fitting scaffold, eight lifts high with timber boards, stands against one process unit on the right of frame. Camera descends gently from 80 m to 30 m. High-end 3D animated feature-film render, physically based materials, anamorphic cinematic look, bright midday sun from high above, deep blue sky, hard crisp shadows.
```

**A2 · Low-angle hero of the scaffold against the flare stack**
```
Low-angle ground shot looking up at a galvanised steel scaffold, eight lifts high, timber boards on every lift, couplers glinting at every joint, standing on the right of frame against a gas-plant process unit; behind it a tall flare stack with a small flame and steel columns rising into a deep blue sky. Slow upward crane tilt. Wide 18 mm lens, strong perspective. High-end 3D animated feature-film render, physically based materials, bright midday sun from high above, hard crisp shadows, sun flare at the top edge.
```

**A3 · Lateral dolly through the pipe rack**
```
Smooth lateral dolly shot moving left to right beneath a huge steel pipe rack in an oil and gas plant: insulated silver pipes, yellow valve wheels, cable trays, steel I-beams casting hard striped shadows on the sand. The galvanised scaffold slides into view at the end of the move, on the right of frame. 35 mm lens, steady motion. High-end 3D animated feature-film render, physically based materials, bright midday sun, deep blue sky, light heat haze.
```

**A4 · Top-down drone over the scaffold**
```
Top-down overhead drone shot directly above a galvanised tube-and-fitting scaffold beside a gas-plant process unit: the timber boards of the top lift, the gridded tubes, pipe racks on one side and pale sand below with sharp short midday shadows. Slow clockwise rotation and gentle descent. High-end 3D animated feature-film render, physically based materials, crisp detail, bright midday sun.
```

**A5 · Telephoto heat-haze wide**
```
Long telephoto shot, 200 mm compression, across shimmering heat haze: the scaffold on the right of frame stacked against the gas-plant process unit, columns and the flare stack compressed behind it, steam venting softly from one stack. Locked-off camera, subtle haze movement only. High-end 3D animated feature-film render, bright midday sun, deep blue sky.
```

---

## B. The 12-shot scene as 8 Kling clips

The Time column is where the clip sits in the finished 51 s scene.

| Clip | Script shots | Time | Kling length | Start frame | End frame |
|---|---|---|---|---|---|
| K1 | 1 | 0:00–0:04 | 5 s | location plate / KF1 | — |
| K2 | 2 | 0:04–0:08 | 5 s | last frame K1 | — |
| K3 | 3 | 0:08–0:12 | 5 s | KF3 | — |
| K4 | 4–5 | 0:12–0:22 | 10 s | KF4 | — |
| K5 | 6–7 | 0:22–0:33.3 | 15 s (or 10 s + cut) | last frame K4 | car hanging still |
| K6 | 8 | 0:33.3–0:35.2 | 5 s (trim to 1.9 s) | KF8 | — |
| — | 9 | 0:35.2–0:38 | edit overlay | — | — |
| K7 | 10–11 | 0:38–0:46 | 10 s | KF10 | coupler back on board |
| K8 | 12 | 0:46–0:51 | 5 s | last frame K7 / KF12 | — |

### K1 · Board edge, boot brushes the coupler (5 s)
```
Extreme low close-up at board level on the top lift of a galvanised scaffold, lens just above the timber boards, 24 mm. A real steel EN 74 double scaffold coupler, two galvanised clamp jaws at 90 degrees with T-bolts and hex nuts, lies at the open board edge; there is no toe board. A chunky mascot in an orange coverall with silver reflective bands walks along the board edge from left to right; his black-and-grey boot brushes the coupler and it rocks on the edge. Beyond the edge, a long drop to the oil and gas plant below, pipe racks and a flare stack softly out of focus. Static camera, real-time speed. High-end 3D animated feature-film render, physically based materials, bright midday sun from high above, deep blue sky, hard crisp shadows.
```

### K2 · Coupler tips off, camera tilts down (5 s)
```
Same low angle at the board edge on the top lift. The steel double coupler tips over the edge and falls in slow motion; the camera tilts down over the edge following it, revealing far below on the sand a chunky mascot in a yellow coverall and plain white hard hat walking toward the scaffold foot while reading a clipboard. Pipe racks and the gas-plant process unit fill the background. Smooth slow tilt-down, slow motion. High-end 3D animated feature-film render, physically based materials, bright midday sun from high above, hard crisp shadows.
```

### K3 · Looking straight up, coupler falling at the lens (5 s)
```
Ground-level camera at the scaffold foot looking straight up the galvanised scaffold, 18 mm, tubes converging to a deep blue sky. A small steel double scaffold coupler tumbles end over end down toward the lens in slow motion, growing larger, the midday sun flaring behind it; the gas-plant columns and flare stack edge the frame. Locked camera, slow motion, the coupler keeps its exact shape: two clamp jaws at 90 degrees, T-bolts, hex nuts. High-end 3D animated feature-film render, physically based materials, anamorphic lens flare.
```

### K4 · Time stops, Supervisor walks in (10 s)
```
Close-up from slightly above on the plain glossy white hard hat with a red ALTRAD badge worn by a mascot in a yellow coverall. The steel double coupler drops into frame from the top and stops dead in mid-air half a metre above the helmet; everything freezes, dust motes hanging in the sunlight, colour turning slightly cooler. The camera pulls back smoothly to a wide shot of the scaffold beside the oil and gas plant, the yellow worker frozen mid-step, the coupler frozen above his head. A mascot in a red coverall walks in from the left edge of frame, the only thing moving, looks up at the coupler, then turns to face the camera. Worker, dust and coupler stay perfectly still. High-end 3D animated feature-film render, physically based materials, midday sun, hard shadows, slightly desaturated cool grade.
```

### K5 · Coupler becomes a car, arc around it (15 s; Start + End frame)
```
Frozen world beside the gas-plant scaffold, cool slightly desaturated grade. The camera eases back and rises slowly. The red-coverall mascot gestures upward; the frozen steel coupler above the yellow worker swells and morphs smoothly into a photoreal silver hatchback hanging motionless in mid-air, clear air between the car and the helmet. The camera then arcs slowly in a half circle around the hanging car while the red mascot walks a half circle beneath it, points up at it, and walks out of frame left. The car, the worker and the dust never move. Pipe racks, columns and the flare stack behind. High-end 3D animated feature-film render, physically based materials, midday sun from high above, hard crisp shadows.
```
If 15 s isn't available, split it in two:
- K5a (5 s): the gesture and the morph. End frame is the car hanging.
- K5b (10 s): the arc and the walk-off.

### K6 · Time restarts, car drops (5 s, trim to 1.9 s)
```
Live time, full warm colour. Wide side view of the scaffold beside the oil and gas plant, the whole height in frame, 35 mm. A photoreal silver hatchback high above drops straight down toward the yellow-coverall mascot at the scaffold foot, accelerating under gravity, the whole fall visible; the clip ends just before it reaches him. Locked camera. High-end 3D animated feature-film render, physically based materials, bright midday sun, deep blue sky, hard shadows.
```

### Shot 9 · Lens wipe plate (optional, 5 s, trim to 2.8 s)
```
Extreme close to the camera on a plain black background. A black-gloved hand in a red coverall sleeve wipes a cloth rag across the camera lens from left to right in one firm stroke. Shallow depth of field. High-end 3D animated render.
```
The blood splatter is done as an overlay in the edit.

### K7 · Unhurt, snap, car folds back up (10 s; Start + End frame)
```
Frozen world, cool slightly desaturated grade. Start on a close-up of the yellow mascot's white hard hat with the underside of a silver hatchback just above it; the camera pulls smoothly back to a wide shot showing the whole car hanging still above the unhurt worker beside the gas-plant scaffold. The red-coverall mascot stands beside him, spreads his hands to the camera, then snaps his fingers. The car folds and shrinks back into a small steel double coupler, which flies back up the scaffold along its fall path; the camera whip-tilts up after it and it lands on the top board edge. High-end 3D animated feature-film render, physically based materials, midday sun, hard shadows.
```

### K8 · Fix it: tool box and toe board (5 s)
```
Board level on the top lift of the galvanised scaffold, the same spot as the opening shot, oil and gas plant and blue sky behind. The orange-coverall mascot kneels, drops the steel double coupler into an open red steel site tool box and slams the hinged lid, then clamps a timber toe board along the board edge with clips. The camera pushes in slowly and ends on the fitted toe board against the deep blue sky. High-end 3D animated feature-film render, physically based materials, bright midday sun from high above, hard crisp shadows.
```

---

## C. Camera-move vocabulary that Kling follows well

| Want | Write |
|---|---|
| Rise over the plant | "slow aerial drone push-in, camera descends from 80 m to 30 m" |
| Hero scaffold | "low-angle ground shot, slow upward crane tilt, 18 mm" |
| Pipe-rack energy | "smooth lateral dolly left to right beneath the pipe rack" |
| Map view | "top-down overhead drone, slow clockwise rotation" |
| Compression | "200 mm telephoto, locked-off, heat haze shimmer" |
| Orbit | "camera arcs slowly in a half circle around the subject" |
| Reveal | "camera tilts down over the edge, revealing…" |
| Snap energy | "camera whip-tilts up" |
| Ending | "slow push-in, ends on…" |

Keep one camera move per prompt (two at most). Kling mixes them up when you stack three.

## D. Checks before you keep a clip

- **Coupler:** two jaws at 90°, T-bolts and hex nuts, dull silver. Compare it against the photos.
- **Mascots:** no face, blue visor, a plain white hat with only the red badge, the right coverall colour.
- **Frozen shots:** the worker, the dust and the flags do not move.
- **The scaffold:** tubes stay straight, with no warping.
- **The car never touches the worker.**

Any clip that fails gets a reroll. Credits on Artlist/Kling are not tracked by me.

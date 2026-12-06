---
name: color-grade
description: the creator's colour-grading toolkit — grade his footage, reels and Remotion edits like a colorist. 20 built-in movie looks (Wizard of Oz, Mad Max, Hero, Blade Runner 2049, Dune, Revenant, La La Land, Matrix, Sin City …), matching to reference stills, our own tuned hike LUTs (rainforest, rainforest-rich, minecraft-green, wizard-of-oz-tuned), one-LUT-per-project fitting so shots never jump, .cube export for CapCut/Premiere/DaVinci. Trigger for "color grade", "colour grade", "LUT", "make it look like [movie]", "match this look", "better colors", "more saturation/depth", "regrade V8", or /color-grade. Use alongside the video-editing skill.
---

# Colour grade — how to grade for the creator

Engine: a colorist-style grader (balance → tone curve → zone colour transfer → hue-specific palette transfer → recipe ops →
skin/sky masks → finish). It never changes content, only colour/tone/texture. Scripts in `scripts/`, looks in `looks/`,
op reference in `reference/ops.md`, ready LUTs in `luts/`. Needs `numpy`, `opencv-python-headless`, `av` (installed on
this PC). ffmpeg is NOT on the bash PATH here — `video.py` and `project_lut.py` find the WinGet copy themselves.

## The rules that came from his feedback (read first)
1. **Grade the ungraded source, never a render.** Re-cut the shots from the original 4K clips with no grade
   (`identity` LUT), fit the look on those, then grade. Stacking a look on an already graded V-render muddies it.
2. **One grade per project.** Fit the look ONCE on frames sampled from every shot (`project_lut.py`), export one LUT,
   apply it to all shots. Per-clip fitting makes skies and skin jump at every cut.
3. **Overlays stay out of the grade.** Game UI, nametags, text, logos, stickers keep their true colours — grade only the
   footage layers (pre-graded segments), never the final composite.
4. **He wants vivid but real**: "we are brown skin people" → bright, saturated, faces warm and readable, never grey or
   muddy, never blue/teal-dark on faces. Rejected so far: milky/hazy grades, an over-blue shot, dark teal shots,
   mint-green skies, pink stone.
5. **Show before you commit**: a contact sheet of 6–8 real shots × candidate looks (original | current | candidates)
   at 640 px wide, then pick with taste and say why. When he gives creative freedom, choose — don't ask.
6. **LUT route vs full engine**: the full engine (skin protection, bloom, halation, grain) costs ~17 s per 2K frame —
   hours for a reel. On his footage the LUT-only result differed by ~3/255 from the full render, so: LUT + ffmpeg
   `noise=alls=4:allf=t` grain is the default; use the full engine only for stills or a few seconds.
7. Deliver the LUT too (`out/<Name>-LUT.cube`) so he can reuse it in CapCut/Premiere/DaVinci.

## Workflow
```bash
S=.claude/skills/color-grade/scripts
python $S/grade.py --list                                          # 20 movie looks
python $S/grade.py frame.jpg --look hero --max-side 1200 --out p.jpg     # one still
python $S/sheet.py sheet.jpg frame.jpg p.jpg --labels original hero       # side-by-side
python $S/project_lut.py --look the-wizard-of-oz --clips raw/*.mp4 --out look.cube --sheet look.jpg
python $S/project_lut.py ... --apply raw/ graded/ --grain 4               # grade every segment
python $S/video.py clip.mp4 --look dune --preview 2.0                     # single clip, graded still
python $S/video.py clip.mp4 --look dune [--mode full]                     # single clip (fast = LUT in ffmpeg)
```
Tuning flags (same for every script): `--set key=value` (tone, color, palette, sat, skin, balance, strength,
max_cast, sat_limit, match_exposure), `--add-op '<json>'` (replaces the op of the same name), `--drop-op NAME`,
`--ref still.jpg …` (match references; combine with `--look`, weight `--ref-weight`). Lab hue angles: red ~30,
orange/skin 55–65, yellow 90–100, green 130–150, cyan 190–220, blue 260–290.

## Which look for which footage (tested on the hike clips, `out/Hike-Looks-Preview.jpg`)
| Look | On his daylight hike footage |
|---|---|
| **the-wizard-of-oz (tuned)** | best overall: deep blue sky, green-biome greens, warm stone. Used for Minecraft V9. |
| mad-max-fury-road | punchiest orange/teal; sky goes cyan — good for hype edits |
| hero, blade-runner-2049, her | golden / orange haze; kills greens — sunset/moody pieces |
| the-revenant, pans-labyrinth | cold, moody, close to his "rainforest" ask |
| sin-city, saving-private-ryan | B&W / bleach |
| avoid: the-matrix, grand-budapest, apocalypse-now, joker | turn the whole hike green / pink / red |

**Wizard of Oz tuning that fixed mint skies + pink stone** (`luts/hike-wizard-of-oz-tuned.cube`):
`--look the-wizard-of-oz --set strength=0.92 --set palette=0.15 --set color=0.4 --set balance=0.9 --set max_cast=10
--add-op '{"op":"technicolor","amount":0.25}'` + grain 4. Lesson: hazy near-neutral skies are moved by the
technicolor and palette steps, not by hue curves (hue curves scale with chroma, so they barely touch grey haze).

## Our own LUTs (`luts/`, scripts that rebuild them in `scripts/`)
| LUT | Script | Look |
|---|---|---|
| minecraft-green.cube | mcgrade.py | dry foliage → green, saturated greens, teal-green shadow lift, cream highlights (Minecraft reel V1–V2) |
| rainforest.cube | rfgrade.py | "rainy forest" — exposure down, deep emerald greens leaning teal, misty cyan-grey sky, wet grey stone, lifted teal blacks, warm skin (V3–V7) |
| rainforest-rich.cube | rf2grade.py | rainforest + vibrance (dull colours more), stronger mid S-curve for face shape, deeper blacks, mid lift; pair with ffmpeg `unsharp=lx=7:ly=7:la=0.55` for depth (V8) |
| hike-wizard-of-oz-tuned.cube | project_lut.py | the V9 look above |
Hand-built LUT recipe (numpy → `.cube`, 33³): work in HSV for hue moves with Gaussian `bump(hue, width)` weights,
protect skin (hue 15–30), then tone in RGB (S-curve, exposure, roll-off, lifted blacks), then zone tints by luminance.
Always print a sheet original | old | new on 6+ real frames before baking.

## Applying in a Remotion project
1. Cut every shot ungraded at the final size (2560×1440 for 2K) from the originals, same in/out as the edit.
2. `project_lut.py` → one `.cube`; check the sheet (watch skies, stone, skin, greens).
3. Grade the segments with ffmpeg `lut3d=<cube>,noise=alls=4:allf=t` into a new folder (`mc9/`), never overwrite the
   previous version's folder.
4. Copy the composition to a new version (V(n+1)), point the clip paths at the new folder; overlays untouched.
5. Re-run any per-shot cleanups (stranger paint-outs) on the regraded segment.
6. Render 2K with `--scale=1.3333333333333333` (a shorter 1.3333333333 gives height 1439.99999996 and Remotion refuses).

## Limits
Colour, not light: a night look on daylight footage becomes dark day-for-night. Busy posters make weak references —
prefer clean film stills. `fetch_stills.py` downloads film stills from TMDB via curl (network) — only when he asks.

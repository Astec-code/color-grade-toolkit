#!/usr/bin/env python3
"""Fit ONE grade across a whole project (many clips) so every shot gets the same look with no shot-to-shot jumps,
export it as a .cube, optionally write a before/after sheet and grade every clip with ffmpeg.

  python project_lut.py --look the-wizard-of-oz --clips a.mp4 b.mp4 ... --out look.cube --sheet sheet.jpg
  python project_lut.py --look the-wizard-of-oz --set palette=0.15 --set color=0.4 --set balance=0.9 --set max_cast=10 \
         --add-op '{"op":"technicolor","amount":0.25}' --clips raw/*.mp4 --out look.cube --apply raw/ graded/ --grain 4
  python project_lut.py --ref still1.jpg still2.jpg --clips raw/*.mp4 --out match.cube      # match reference stills

Grade UNGRADED sources (never stack a look on an already graded render) and keep UI/text overlays out of the grade.
"""
import argparse, glob, json, os, shutil, subprocess, sys, types
from pathlib import Path
import numpy as np, av
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cg_core as cg, grade as G

def ffmpeg():
    p = shutil.which("ffmpeg")
    if p: return p
    hits = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe"))
    return hits[0] if hits else "ffmpeg"

def frame_at(path, t, size):
    c = av.open(path); vs = c.streams.video[0]
    c.seek(int(max(0, t) / vs.time_base), stream=vs, backward=True)
    for f in c.decode(video=0):
        if f.pts * vs.time_base >= t - 0.02:
            im = f.to_image().convert("RGB"); c.close(); return np.asarray(im.resize(size), np.float32) / 255
    c.close()

def duration(path):
    c = av.open(path); d = c.duration / 1e6 if c.duration else float(c.streams.video[0].frames / c.streams.video[0].average_rate); c.close(); return d

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", nargs="+", required=True)
    ap.add_argument("--samples", type=int, default=2, help="frames sampled per clip for the fit")
    ap.add_argument("--out", required=True, help=".cube to write")
    ap.add_argument("--size", type=int, default=65)
    ap.add_argument("--sheet", help="before/after sheet (jpg), one row per clip (max 10)")
    ap.add_argument("--apply", nargs=2, metavar=("SRC_DIR", "DST_DIR"), help="grade every *.mp4 in SRC_DIR into DST_DIR")
    ap.add_argument("--grain", type=int, default=0, help="ffmpeg noise strength added after the LUT (look 'grain' 0.009 ~ 4)")
    ap.add_argument("--crf", type=int, default=15)
    G.add_common(ap)
    a = ap.parse_args()
    clips = [c for pat in a.clips for c in (glob.glob(pat) or [pat])]
    fit = []
    for c in clips:
        d = duration(c)
        for k in range(a.samples):
            fr = frame_at(c, d * (k + 1) / (a.samples + 1), (480, 270))
            if fr is not None: fit.append(fr)
    print("fitting on", len(fit), "frames from", len(clips), "clips")
    g = G.build(a, cg.image_lab_sample(fit))
    g.cube(a.out, size=a.size, title=a.look or "project match"); print("wrote", a.out)
    if a.sheet:
        lut = g.lut(); rows = clips[:10]
        S = Image.new("RGB", (640 * 2, 360 * len(rows))); d = ImageDraw.Draw(S)
        for r, c in enumerate(rows):
            x = frame_at(c, duration(c) * 0.5, (640, 360))
            for k, im in enumerate([x, cg.apply_lut(lut, x)]):
                S.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), (640 * k, 360 * r))
            d.text((6, 360 * r + 6), Path(c).stem, fill=(255, 230, 0))
        S.save(a.sheet, quality=85); print("wrote", a.sheet)
    if a.apply:
        src, dst = a.apply; os.makedirs(dst, exist_ok=True); cube = Path(a.out).resolve()
        for f in sorted(Path(src).glob("*.mp4")):
            vf = f"lut3d=file='{cube.as_posix().replace(':', chr(92) + ':')}'" + (f",noise=alls={a.grain}:allf=t" if a.grain else "")
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(f), "-vf", vf, "-c:v", "libx264", "-crf", str(a.crf),
                            "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", str(Path(dst) / f.name)], check=True)
            print("graded", f.name)

if __name__ == "__main__":
    main()

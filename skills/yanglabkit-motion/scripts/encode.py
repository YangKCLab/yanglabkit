# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Encode a folder of PNG frames into a GIF, an MP4, and a poster image.

Usage:
  uv run encode.py FRAMES_DIR --out STEM [--gif-width 1200] [--mp4-width 1920] [--gif-fps 15]

Writes STEM.gif, STEM.mp4, STEM.poster.png (the end frame) and STEM.encode.json
(sizes and GIF settings, read by check.py).
Needs ffmpeg. Uses gifski for the GIF when it is installed (better colours,
smaller file) and gifsicle to shrink the result; both are optional.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"{cmd[0]} failed:\n{proc.stderr[-1500:]}")


def size_mb(p: Path) -> float:
    return p.stat().st_size / 1e6


def encode(frames_dir: Path, stem: Path, gif_width: int, gif_fps: float, gif: bool = True, mp4: bool = True, mp4_width: int = 1920) -> dict:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is not installed (macOS: brew install ffmpeg)")
    meta = json.loads((frames_dir / "meta.json").read_text())
    frames = sorted(frames_dir.glob("frame_*.png"))
    if not frames:
        raise SystemExit(f"No frames in {frames_dir}")
    fps = float(meta["fps"])
    stem.parent.mkdir(parents=True, exist_ok=True)
    out: dict = {}

    poster = stem.with_suffix(".poster.png")
    shutil.copyfile(frames[-1], poster)
    out["poster"] = str(poster)

    if mp4:
        target = stem.with_suffix(".mp4")
        run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{fps:g}",
            "-i", str(frames_dir / "frame_%05d.png"),
            # H.264 needs even dimensions; yuv420p plays everywhere.
            "-vf", f"scale='min({mp4_width},iw)':-2:flags=lanczos",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
            str(target),
        ])
        out["mp4"] = str(target)

    if gif:
        target = stem.with_suffix(".gif")
        width = min(gif_width, int(meta["width"]))
        step = max(1, round(fps / gif_fps))
        real_fps = fps / step
        picked = frames[::step]
        if shutil.which("gifski"):
            run(["gifski", "--quiet", "--fps", f"{real_fps:g}", "--width", str(width), "-o", str(target), *map(str, picked)])
            out["gif_encoder"] = "gifski"
        else:
            with tempfile.TemporaryDirectory() as tmp:
                for i, f in enumerate(picked):
                    shutil.copyfile(f, Path(tmp) / f"g_{i:05d}.png")
                run([
                    "ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{real_fps:g}",
                    "-i", str(Path(tmp) / "g_%05d.png"),
                    "-vf", f"scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
                    "-loop", "0", str(target),
                ])
            out["gif_encoder"] = "ffmpeg"
        if shutil.which("gifsicle"):
            run(["gifsicle", "-O3", "--batch", str(target)])
        gif_height = round(int(meta["height"]) * width / int(meta["width"]))
        out.update(gif=str(target), gif_fps=real_fps, gif_width=width, gif_height=gif_height, gif_frames=len(picked))

    for key in ("gif", "mp4", "poster"):
        if key in out:
            out[key + "_mb"] = round(size_mb(Path(out[key])), 3)
    Path(str(stem) + ".encode.json").write_text(json.dumps(out, indent=2))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frames", type=Path, help="folder written by capture.py")
    ap.add_argument("--out", type=Path, required=True, help="output path without extension")
    ap.add_argument("--gif-width", type=int, default=1200)
    ap.add_argument("--mp4-width", type=int, default=1920, help="largest MP4 width; frames are never enlarged")
    ap.add_argument("--gif-fps", type=float, default=15)
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--no-mp4", action="store_true")
    args = ap.parse_args()
    out = encode(args.frames, args.out, args.gif_width, args.gif_fps, not args.no_gif, not args.no_mp4, args.mp4_width)
    for key in ("gif", "mp4", "poster"):
        if key in out:
            extra = f", {out['gif_fps']:g} fps, {out['gif_width']} px wide, {out['gif_encoder']}" if key == "gif" else ""
            print(f"{out[key]}  {out[key + '_mb']:.2f} MB{extra}")


if __name__ == "__main__":
    main()

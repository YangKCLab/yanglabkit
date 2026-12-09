# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.45", "matplotlib>=3.8", "pillow>=10.1"]
# ///
"""Render sample frames of a motion scene: one still, in one or several styles.

Use it before the motion is written. Build the scene so that its end frame is
complete, render that frame in the candidate styles, and let the user choose.

Usage:
  uv run sample.py SCENE --out out/NAME.sample.png
  uv run sample.py SCENE --out out/NAME.sample.png --skins plain,paper,slate --palette pair
  uv run sample.py SCENE --out out/NAME.sample.png --at 4.5

  --skins     comma-separated skins to compare (default: the scene's own style only)
  --palettes  comma-separated palettes to compare (default: the scene's own)
  --at        time in seconds, or "end" (default) for the last frame

Writes one PNG per style next to --out (NAME.sample.<skin>-<palette>.png) and
--out itself: all of them side by side, each with its name, at layout size.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from capture import open_scene  # noqa: E402

LABEL_H = 44


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", type=Path, help="scene.html or scene.py")
    ap.add_argument("--out", type=Path, required=True, help="the side-by-side image to write (PNG)")
    ap.add_argument("--skins", default="", help="comma-separated skins to compare")
    ap.add_argument("--palettes", "--palette", default="", help="comma-separated palettes to compare")
    ap.add_argument("--at", default="end", help='time in seconds, or "end"')
    ap.add_argument("--scale", type=float, default=1.0, help="pixels rendered per layout pixel")
    args = ap.parse_args()

    skins = [s for s in args.skins.split(",") if s] or [None]
    palettes = [p for p in args.palettes.split(",") if p] or [None]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    stem = args.out.with_suffix("")

    tiles: list[tuple[str, Image.Image]] = []
    for skin in skins:
        for palette in palettes:
            with open_scene(args.scene, args.scale, skin, palette) as scene:
                last = max(0.0, scene.duration - 1 / scene.fps)
                t = last if args.at == "end" else min(float(args.at), last)
                name = f"{scene.skin or 'own'}-{scene.palette or 'own'}"
                one = Path(f"{stem}.{name}.png")
                scene.render(t, one)
                tiles.append((f"{scene.skin or 'own colours'} / {scene.palette or 'own colours'}", Image.open(one).convert("RGB")))
                print(f"  {name}: t = {t:.2f} s -> {one}")

    cols = 1 if len(tiles) == 1 else 2
    rows = -(-len(tiles) // cols)
    w, h = tiles[0][1].size
    sheet = Image.new("RGB", (cols * w, rows * (h + LABEL_H)), "#e9e9e9")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=26)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * w, (i // cols) * (h + LABEL_H)
        draw.text((x + 16, y + 8), f"{i + 1}. {label}", fill="#1a1a1a", font=font)
        sheet.paste(im, (x, y + LABEL_H))
    sheet.save(args.out)
    print(f"{len(tiles)} sample frame(s) -> {args.out}")


if __name__ == "__main__":
    main()

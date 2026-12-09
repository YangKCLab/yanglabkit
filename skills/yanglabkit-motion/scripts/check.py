# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.45", "matplotlib>=3.8", "pillow>=10"]
# ///
"""Check a motion scene and its outputs against the mechanical target items.

Usage:
  uv run check.py SCENE --frames FRAMES_DIR --out STEM [--max-gif-mb 5]

SCENE is the scene.html or scene.py, FRAMES_DIR the folder written by
capture.py, and STEM the output path given to encode.py. The script prints one
line per item (M1 to M10 of reference/target.md), writes STEM.check.json, and
makes two review images:
  STEM.sheet.png  frames at the start and at the end of every step
  STEM.third.png  the end frame at one third of its size

Exit code 0 when every item passes, 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from capture import open_scene  # noqa: E402

SCAFFOLD = Path(__file__).resolve().parent.parent / "assets" / "scaffold.html"
KIT_RE = re.compile(r"/\* ---- kit: do not edit\..*?</script>", re.S)

# Reference sizes are for a 1200 px wide frame and scale with the frame width.
MIN_TEXT_PX = 24
MIN_NOTE_PX = 16
LARGE_TEXT_PX = 40
MARGIN_PX = 24
MIN_DURATION, MAX_DURATION = 3.0, 15.0
MIN_HOLD = 2.0
SECONDS_PER_WORD = 0.25
MAX_GIF_FRAMES = 350
MAX_GIF_PIXELS = 300_000_000

HTML_RULES = [
    (r"Math\.random", "Math.random (use motion.rng(seed))"),
    (r"Date\.now|new Date\(|performance\.now", "a clock call"),
    (r"setTimeout|setInterval|requestAnimationFrame", "a timer (draw from t in render)"),
    (r"fetch\(|XMLHttpRequest|WebSocket|EventSource", "a network call"),
    (r"https?://(?!www\.w3\.org/)", "an external URL"),
    (r"<link\b|@import|<iframe\b", "an external resource tag"),
    (r"@keyframes|<animate\b|\.animate\(", "an animation that runs on the wall clock"),
    (r"<script[^>]+src=[\"'](?:/|\.\./|[a-z]+:)", "a script that is not a local file next to the scene"),
]
PY_RULES = [
    (r"bbox_inches\s*=", "bbox_inches (it changes the frame size between frames)"),
    (r"time\.time\(|datetime\.(now|today)\(|perf_counter\(", "a clock call"),
    (r"np\.random\.(rand|randn|random|normal|uniform|choice|randint|shuffle|permutation)\(", "unseeded numpy random (use np.random.default_rng(seed))"),
    (r"\brandom\.(random|uniform|choice|randint|shuffle|gauss)\(", "unseeded random"),
    (r"FuncAnimation|plt\.show\(", "matplotlib's own animation loop (capture.py calls draw(t))"),
    (r"urlopen|requests\.(get|post)", "a network call"),
]


def lint(scene: Path) -> tuple[list[str], list[str]]:
    """Return (problems, notes) from reading the scene source."""
    src = scene.read_text()
    problems, notes = [], []
    if scene.suffix.lower() == ".py":
        rules, body = PY_RULES, src
    else:
        rules = HTML_RULES
        kit = KIT_RE.search(src)
        if not kit:
            problems.append("the kit block of the scaffold is missing")
            body = src
        else:
            body = src.replace(kit.group(0), "")
            ref = KIT_RE.search(SCAFFOLD.read_text()) if SCAFFOLD.exists() else None
            if ref and ref.group(0) != kit.group(0):
                notes.append("the kit block differs from assets/scaffold.html")
    for pattern, what in rules:
        m = re.search(pattern, body)
        if m:
            line = body[: m.start()].count("\n") + 1
            where = f"line {line}" if scene.suffix.lower() == ".py" else "in the scene's own code"
            problems.append(f"{what}: '{m.group(0)}' ({where})")
    return problems, notes


def pixels(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB")


# Headless Chromium can rasterise the same text with a difference of one or two
# levels (out of 255) depending on the frame drawn before it. A clock or a random
# call changes far more, so frames within this tolerance count as the same.
PIXEL_TOLERANCE = 3


def max_diff(a: Image.Image, b: Image.Image) -> int:
    if a.size != b.size:
        return 255
    return max(hi for _, hi in ImageChops.difference(a, b).getextrema())


def same(a: Image.Image, b: Image.Image) -> bool:
    return max_diff(a, b) <= PIXEL_TOLERANCE


def boxes_overlap(a, b, slack=2.0) -> bool:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= slack or iy <= slack:
        return False
    inside = lambda p, q: p[0] >= q[0] - 1 and p[1] >= q[1] - 1 and p[2] <= q[2] + 1 and p[3] <= q[3] + 1
    return not (inside(a, b) or inside(b, a))  # a child inside its parent is one piece of text


def contact_sheet(frames: list[Path], picks: list[tuple[str, float, int]], target: Path, cols: int = 3, tile_w: int = 480) -> None:
    first = pixels(frames[0])
    tile_h = round(first.height * tile_w / first.width)
    label_h, gap = 26, 8
    rows = -(-len(picks) // cols)
    sheet = Image.new("RGB", (cols * tile_w + (cols + 1) * gap, rows * (tile_h + label_h + gap) + gap), "#d0d0d0")
    draw = ImageDraw.Draw(sheet)
    for n, (label, t, idx) in enumerate(picks):
        x = gap + (n % cols) * (tile_w + gap)
        y = gap + (n // cols) * (tile_h + label_h + gap)
        draw.text((x + 2, y + 6), f"{label}  t={t:.2f}s  frame {idx}", fill="#000000")
        sheet.paste(pixels(frames[idx]).resize((tile_w, tile_h), Image.LANCZOS), (x, y + label_h))
    sheet.save(target)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", type=Path)
    ap.add_argument("--frames", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True, help="the output stem given to encode.py")
    ap.add_argument("--max-gif-mb", type=float, default=5.0)
    args = ap.parse_args()

    meta = json.loads((args.frames / "meta.json").read_text())
    frames = sorted(args.frames.glob("frame_*.png"))
    fps, duration, width = float(meta["fps"]), float(meta["duration"]), int(meta["width"])
    steps = meta["steps"]
    scale = float(meta.get("scale", 1.0))
    k = width / scale / 1200  # size factor against the 1200 px reference frame
    results: list[dict] = []

    def record(item: str, ok: bool, evidence: str) -> None:
        results.append({"id": item, "pass": bool(ok), "evidence": evidence})

    # M1 duration
    record("M1", MIN_DURATION <= duration <= MAX_DURATION, f"duration {duration:.2f} s (allowed {MIN_DURATION:g} to {MAX_DURATION:g} s)")

    # M2 source rules
    problems, notes = lint(args.scene)
    if meta.get("blocked_requests"):
        problems.append(f"{len(meta['blocked_requests'])} non-local request(s) were blocked during capture")
    record("M2", not problems, "; ".join(problems) if problems else "no clock, random, network or wall-clock animation in the scene source" + (f" (note: {notes[0]})" if notes else ""))

    # Render again for the determinism check and the text audit.
    audit_times = sorted({0.0, *[max(0.0, s["t1"] - 1 / fps) for s in steps]})
    probe = sorted({len(frames) - 1, len(frames) // 2, len(frames) // 5}, reverse=True)
    mismatched, audits, worst = [], [], 0
    override = meta.get("style_override") or {}  # the frames may have been captured in another style
    with open_scene(args.scene, scale, override.get("skin"), override.get("palette")) as scene, tempfile.TemporaryDirectory() as tmp:
        for idx in probe:  # out of order on purpose: a frame must not depend on earlier frames
            out = Path(tmp) / f"again_{idx}.png"
            scene.render(idx / fps, out)
            d = max_diff(pixels(out), pixels(frames[idx]))
            worst = max(worst, d)
            if d > PIXEL_TOLERANCE:
                mismatched.append(idx)
        for t in audit_times:
            audits.append(scene.audit(t))
    record("M3", not mismatched, "frames " + ", ".join(map(str, probe)) + f" rendered again out of order match (largest difference {worst} of 255, tolerance {PIXEL_TOLERANCE})" if not mismatched else f"frames {mismatched} differ when rendered again (difference {worst} of 255): the scene keeps state or reads a clock")

    # M4 first frame is not blank
    first = pixels(frames[0])
    colors = first.getcolors(maxcolors=1 << 24) or []
    most = max(c for c, _ in colors) if colors else first.width * first.height
    drawn = 1 - most / (first.width * first.height)
    record("M4", drawn >= 0.01, f"{drawn:.1%} of the first frame differs from its background (needs 1% or more)")

    # M5 the end frame holds
    last = pixels(frames[-1])
    still = 1
    for f in reversed(frames[:-1]):
        if not same(pixels(f), last):
            break
        still += 1
    record("M5", still / fps >= MIN_HOLD, f"the last {still} frames match the end frame: {still / fps:.2f} s hold (needs {MIN_HOLD:g} s)")

    # M6 reading time per step
    short = []
    for s in steps:
        words = len(s["words"].split())
        need = 1.0 + SECONDS_PER_WORD * words if words else 0.0
        if s["t1"] - s["t0"] + 1e-6 < need:
            short.append(f"{s['name']} lasts {s['t1'] - s['t0']:.2f} s, {words} new words need {need:.2f} s")
    total_words = sum(len(s["words"].split()) for s in steps)
    record("M6", not short, "; ".join(short) if short else f"every step lasts 1 s + {SECONDS_PER_WORD:g} s per new word ({total_words} declared words in {len(steps)} steps)")

    # M7 to M9 from the text audit
    small, faint, outside, overlap = set(), set(), set(), set()
    for a in audits:
        items = a["items"]
        for it in items:
            if it["opacity"] >= 0.5 and it["fontSize"] + 0.05 < (MIN_NOTE_PX if it["note"] else MIN_TEXT_PX) * k:
                small.add(f"'{it['text'][:30]}' {it['fontSize']:g} px")
            need = 3.0 if it["fontSize"] >= LARGE_TEXT_PX * k else 4.5
            if it["opacity"] >= 0.99 and it["contrast"] < need:
                faint.add(f"'{it['text'][:30]}' {it['contrast']:g}:1")
            b = it["box"]
            if b[0] < MARGIN_PX * k or b[1] < MARGIN_PX * k or b[2] > a["width"] - MARGIN_PX * k or b[3] > a["height"] - MARGIN_PX * k:
                outside.add(f"'{it['text'][:30]}' at t={a['t']:.2f}")
        solid = [it for it in items if it["opacity"] >= 0.5]
        for i in range(len(solid)):
            for j in range(i + 1, len(solid)):
                if boxes_overlap(solid[i]["box"], solid[j]["box"]):
                    overlap.add(f"'{solid[i]['text'][:20]}' and '{solid[j]['text'][:20]}' at t={a['t']:.2f}")
    count = sum(len(a["items"]) for a in audits)
    record("M7", not small, "; ".join(sorted(small)) if small else f"all text is {MIN_TEXT_PX * k:g} px or larger (notes {MIN_NOTE_PX * k:g} px), {count} text items checked at {len(audits)} times")
    record("M8", not faint, "; ".join(sorted(faint)) if faint else "all full-strength text has 4.5:1 contrast or more (3:1 for text of 40 px or more)")
    layout = sorted(outside) + sorted(overlap)
    record("M9", not layout, ("outside the margin: " + "; ".join(sorted(outside)) + ". " if outside else "") + ("overlapping: " + "; ".join(sorted(overlap)) if overlap else "") if layout else f"all text stays {MARGIN_PX * k:g} px inside the frame and no two texts overlap")

    # M10 output files
    missing = []
    gif, mp4, poster, alt = (args.out.with_suffix(s) for s in (".gif", ".mp4", ".poster.png", ".alt.txt"))
    for p in (gif, mp4, poster):
        if not p.exists() or p.stat().st_size == 0:
            missing.append(f"{p.name} is missing")
    if not alt.exists() or len(alt.read_text().split()) < 10:
        missing.append(f"{alt.name} is missing or shorter than 10 words")
    gif_mb = gif.stat().st_size / 1e6 if gif.exists() else 0.0
    if gif.exists() and gif_mb > args.max_gif_mb:
        missing.append(f"{gif.name} is {gif_mb:.2f} MB, over the {args.max_gif_mb:g} MB limit")
    # X accepts a GIF of at most 350 frames and 300 million pixels in total (width x height x frames).
    enc_path = Path(str(args.out) + ".encode.json")
    enc = json.loads(enc_path.read_text()) if enc_path.exists() else {}
    if enc.get("gif_frames"):
        total_px = enc["gif_width"] * enc["gif_height"] * enc["gif_frames"]
        if enc["gif_frames"] > MAX_GIF_FRAMES:
            missing.append(f"the GIF has {enc['gif_frames']} frames, over {MAX_GIF_FRAMES}: lower --gif-fps")
        if total_px > MAX_GIF_PIXELS:
            missing.append(f"the GIF has {total_px / 1e6:.0f} million pixels in total, over {MAX_GIF_PIXELS / 1e6:.0f} million: lower --gif-width or --gif-fps")
    record("M10", not missing, "; ".join(missing) if missing else f"GIF {gif_mb:.2f} MB" + (f" ({enc['gif_frames']} frames, {enc['gif_width']}x{enc['gif_height']})" if enc.get("gif_frames") else "") + f", MP4 {mp4.stat().st_size / 1e6:.2f} MB, poster and alt text present")

    # Review images for the judged items.
    picks, seen = [], set()
    for label, t in [("start", 0.0)] + [(s["name"] + " end", max(0.0, s["t1"] - 1 / fps)) for s in steps]:
        idx = min(len(frames) - 1, round(t * fps))
        if idx not in seen:
            seen.add(idx)
            picks.append((label, t, idx))
    sheet, third = Path(str(args.out) + ".sheet.png"), Path(str(args.out) + ".third.png")
    contact_sheet(frames, picks, sheet)
    # One third of the layout size (not of the rendered pixels), about what a phone shows.
    div = 3 * scale
    last.resize((max(1, round(last.width / div)), max(1, round(last.height / div))), Image.LANCZOS).save(third)

    for r in results:
        print(f"{r['id']} {'pass' if r['pass'] else 'FAIL'} — {r['evidence']}")
    print(f"Review images: {sheet} and {third}")
    report = {"scene": str(args.scene), "frames_sha256": hashlib.sha256(b"".join(f.read_bytes() for f in frames[:: max(1, len(frames) // 20)])).hexdigest(), "results": results}
    Path(str(args.out) + ".check.json").write_text(json.dumps(report, indent=2))
    sys.exit(0 if all(r["pass"] for r in results) else 1)



if __name__ == "__main__":
    main()

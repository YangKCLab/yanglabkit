# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.45", "matplotlib>=3.8", "pillow>=10"]
# ///
"""Render a motion scene to numbered PNG frames.

The backend follows the scene file:
  scene.html  HTML scaffold, rendered in headless Chromium through Playwright
  scene.py    matplotlib scene with setup() and draw(t)

Usage:
  uv run capture.py SCENE --out FRAMES_DIR [--scale 1] [--fps N] [--skin NAME] [--palette NAME]

First use of the HTML backend on a machine:
  uv run --with playwright playwright install chromium

Both backends call the scene once per frame with the frame's time, so a frame
depends on its time only. The frames and a meta.json go to FRAMES_DIR.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def frame_times(duration: float, fps: float) -> list[float]:
    n = max(1, round(duration * fps))
    return [i / fps for i in range(n)]


# ---------------------------------------------------------------- HTML backend


class HtmlScene:
    backend = "html"

    def __init__(self, path: Path, scale: float = 1.0, skin: str | None = None, palette: str | None = None):
        from playwright.sync_api import sync_playwright

        self.path = path
        self._pw = sync_playwright().start()
        try:
            self._browser = self._pw.chromium.launch()
        except Exception as exc:  # the browser is not downloaded yet
            self._pw.stop()
            raise SystemExit(
                "Chromium for Playwright is missing. Run once:\n"
                "  uv run --with playwright playwright install chromium\n"
                f"({exc})"
            )
        context = self._browser.new_context(
            viewport={"width": 1200, "height": 675}, device_scale_factor=scale
        )
        # A scene may load local files only. Anything else is refused.
        self.blocked: list[str] = []

        def route(r):
            url = r.request.url
            if url.startswith(("file:", "data:", "about:")):
                r.continue_()
            else:
                self.blocked.append(url)
                r.abort()

        context.route("**/*", route)
        self.page = context.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        # A style override goes in the address; the kit reads it before the scene is built.
        query = "&".join(f"{k}={v}" for k, v in (("skin", skin), ("palette", palette)) if v)
        self.page.goto(path.resolve().as_uri() + (f"?{query}" if query else "") + "#still")
        try:
            self.page.wait_for_function("window.motion && window.motion.duration > 0", timeout=10000)
        except Exception:
            self.close()
            raise SystemExit(
                f"{path.name} did not start a scene. Page errors: {self.errors or 'none'}"
            )
        self.page.evaluate("document.fonts.ready")
        info = self.page.evaluate(
            "({w: motion.W, h: motion.H, fps: motion.fps, duration: motion.duration, steps: motion.stepList,"
            " skin: motion.skin || null, palette: motion.palette || null})"
        )
        self.skin, self.palette = info["skin"], info["palette"]
        self.width, self.height = int(info["w"]), int(info["h"])
        self.fps, self.duration, self.steps = float(info["fps"]), float(info["duration"]), info["steps"]
        self.scale = scale
        self.page.set_viewport_size({"width": self.width, "height": self.height})

    # Draw time t, then take the stage out of the page and put it back. This makes
    # Chromium paint the frame from nothing, so a frame does not keep rasterised
    # text or shapes from the frame drawn before it.
    SEEK = """t => {
      const s = window.motion.stage;
      window.motion.seek(t);
      s.style.display = 'none'; void s.offsetHeight;
      s.style.display = ''; void s.offsetHeight;
    }"""

    def render(self, t: float, out: Path) -> None:
        self.page.evaluate(self.SEEK, t)
        self.page.screenshot(
            path=str(out),
            clip={"x": 0, "y": 0, "width": self.width, "height": self.height},
        )
        if self.errors:
            raise SystemExit(f"The scene threw at t={t:.3f}: {self.errors[0]}")

    def audit(self, t: float) -> dict:
        self.page.evaluate("t => window.motion.seek(t)", t)
        return self.page.evaluate("window.motion.audit()")

    def close(self) -> None:
        self._browser.close()
        self._pw.stop()


# ---------------------------------------------------------- matplotlib backend


class MplScene:
    backend = "matplotlib"

    def __init__(self, path: Path, scale: float = 1.0, skin: str | None = None, palette: str | None = None):
        import matplotlib

        matplotlib.use("Agg")
        self.path = path
        # motion_helpers.style() reads these, so the override reaches a scene that uses it.
        for key, value in (("MOTION_SKIN", skin), ("MOTION_PALETTE", palette)):
            if value:
                os.environ[key] = value
            else:
                os.environ.pop(key, None)
        sys.path.insert(0, str(SCRIPTS_DIR))
        sys.path.insert(0, str(path.resolve().parent))
        spec = importlib.util.spec_from_file_location("motion_scene", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for name in ("setup", "draw", "S"):
            if not hasattr(mod, name):
                raise SystemExit(f"{path.name} must define {name} (see assets/scene.py)")
        self.mod = mod
        used = getattr(mod, "ST", None)
        self.skin, self.palette = getattr(used, "skin", None), getattr(used, "palette", None)
        self.fig = mod.setup()
        self.scale = scale
        self.fps = float(getattr(mod, "FPS", 30))
        self.duration = float(mod.S.total)
        self.steps = mod.S.as_list()
        w, h = self.fig.get_size_inches() * self.fig.dpi
        self.width, self.height = int(round(w)), int(round(h))
        self.errors: list[str] = []
        self.blocked: list[str] = []

    def render(self, t: float, out: Path) -> None:
        self.mod.draw(t)
        # No bbox_inches="tight": it would change the frame size from frame to frame.
        self.fig.savefig(out, dpi=self.fig.dpi * self.scale)

    def audit(self, t: float) -> dict:
        from matplotlib import colors as mcolors
        from matplotlib.text import Text

        self.mod.draw(t)
        self.fig.canvas.draw()
        renderer = self.fig.canvas.get_renderer()
        ground = mcolors.to_rgb(self.fig.get_facecolor())

        def lum(c):
            f = lambda u: u / 12.92 if u <= 0.03928 else ((u + 0.055) / 1.055) ** 2.4
            return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])

        items = []
        for art in self.fig.findobj(Text):
            text = " ".join(art.get_text().split())
            if not text or not art.get_visible():
                continue
            alpha = art.get_alpha()
            alpha = 1.0 if alpha is None else float(alpha)
            if alpha < 0.05:
                continue
            box = art.get_window_extent(renderer)
            if box.width == 0 or box.height == 0:
                continue
            bg = ground
            if art.axes is not None and art.axes.patch.get_visible():
                face = art.axes.get_facecolor()
                if face[3] > 0.98:
                    bg = face[:3]
            fg = mcolors.to_rgb(art.get_color())
            l1, l2 = lum(fg), lum(bg)
            items.append(
                {
                    "text": text[:80],
                    "words": len(text.split()),
                    "note": art.get_gid() == "note",
                    "opacity": round(alpha, 3),
                    "fontSize": round(art.get_fontsize() * self.fig.dpi / 72, 1),
                    "contrast": round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2),
                    "box": [
                        round(box.x0, 1),
                        round(self.height - box.y1, 1),
                        round(box.x1, 1),
                        round(self.height - box.y0, 1),
                    ],
                }
            )
        return {"t": t, "width": self.width, "height": self.height, "items": items}

    def close(self) -> None:
        import matplotlib.pyplot as plt

        plt.close(self.fig)


# ------------------------------------------------------------------- shared


@contextmanager
def open_scene(path: Path, scale: float = 1.0, skin: str | None = None, palette: str | None = None):
    suffix = path.suffix.lower()
    if suffix in (".html", ".htm"):
        scene = HtmlScene(path, scale, skin, palette)
    elif suffix == ".py":
        scene = MplScene(path, scale, skin, palette)
    else:
        raise SystemExit(f"Unknown scene type {suffix!r}: use .html or .py")
    try:
        yield scene
    finally:
        scene.close()


def capture(scene_path: Path, out_dir: Path, scale: float = 2.0, fps: float | None = None,
            skin: str | None = None, palette: str | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.png"):
        old.unlink()
    with open_scene(scene_path, scale, skin, palette) as scene:
        use_fps = fps or scene.fps
        times = frame_times(scene.duration, use_fps)
        for i, t in enumerate(times):
            scene.render(t, out_dir / f"frame_{i:05d}.png")
            if i % 30 == 0:
                print(f"  frame {i + 1}/{len(times)}", file=sys.stderr)
        meta = {
            "scene": str(scene_path.resolve()),
            "backend": scene.backend,
            "scale": scale,
            "width": int(scene.width * scale),
            "height": int(scene.height * scale),
            "fps": use_fps,
            "duration": scene.duration,
            "frames": len(times),
            "steps": scene.steps,
            "skin": scene.skin,
            "palette": scene.palette,
            "style_override": {"skin": skin, "palette": palette},
            "blocked_requests": scene.blocked,
        }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", type=Path, help="scene.html or scene.py")
    ap.add_argument("--out", type=Path, required=True, help="folder for the PNG frames")
    ap.add_argument("--scale", type=float, default=2.0, help="pixels rendered per layout pixel; 2 (the default) stays sharp on high-density screens")
    ap.add_argument("--fps", type=float, default=None, help="override the scene's frame rate")
    ap.add_argument("--skin", default=None, help="render in this skin in place of the scene's own (plain, paper, slate, poster)")
    ap.add_argument("--palette", default=None, help="render with this palette in place of the scene's own")
    args = ap.parse_args()
    meta = capture(args.scene, args.out, args.scale, args.fps, args.skin, args.palette)
    print(
        f"{meta['frames']} frames, {meta['width']}x{meta['height']}, "
        f"{meta['duration']:.2f} s at {meta['fps']:g} fps ({meta['backend']}) -> {args.out}"
    )
    if meta["blocked_requests"]:
        print(f"Blocked {len(meta['blocked_requests'])} non-local request(s): {meta['blocked_requests'][:3]}")


if __name__ == "__main__":
    main()

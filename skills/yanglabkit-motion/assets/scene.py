"""Motion scene, matplotlib backend. Copy this file and replace the parts marked "Replace".

Run it through the scripts of this skill:
  uv run <skill>/scripts/capture.py scene.py --out frames
  uv run <skill>/scripts/encode.py frames --out out/scene
  uv run <skill>/scripts/check.py scene.py --frames frames --out out/scene

The contract with capture.py:
  S        the steps, from motion_helpers.steps([...]); the last step holds the end frame
  FPS      frames per second (optional, default 30)
  setup()  build the figure and every artist once, and return the figure
  draw(t)  set the artists for time t; compute from t only, never from the frame before
"""
import matplotlib.pyplot as plt
from motion_helpers import ease, seg, steps, style  # noqa: F401  (also: lerp, line_up_to)

FPS = 30
PX = 0.72  # points per pixel at dpi 100: write sizes as pixels of the 1200 x 675 frame, times PX

# 1. The facts, once, each with its source. Every drawn amount is computed from them.
FACTS = {
    "share": 0.48,  # Replace: where this number comes from
}

# The style (method §15). Skins: paper, plain, slate, poster. Palettes: pair, highlight,
# categorical, sequential, diverging. A project palette replaces ST.colors with its own list.
ST = style("paper", "pair")
GROUND, INK, MUTED, ACCENT = ST.ground, ST.ink, ST.muted, ST.accent

# 2. The steps, in order: (name, seconds, words that first appear in the step).
S = steps([
    ("title", 2.8, "Replace this title with the viewer's question"),
    ("bar", 2.0, "48%"),
    ("hold", 3.0),
])

A = {}  # the artists that draw(t) updates


def setup():
    """3. Build every artist once."""
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]})
    # 12 x 6.75 inches at dpi 100 is a 1200 x 675 frame. Place axes by hand: a tight bounding box
    # or a layout pass per frame would change the frame from one frame to the next.
    fig = plt.figure(figsize=(12, 6.75), dpi=100, facecolor=GROUND)
    ax = fig.add_axes([0.13, 0.36, 0.74, 0.2], facecolor=GROUND)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], labels=["0%", "25%", "50%", "75%", "100%"])
    ax.set_yticks([])
    ax.tick_params(labelsize=24 * PX, colors=INK, length=6, width=1.2)
    ax.spines["bottom"].set_color(INK)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)

    fig.text(0.05, 0.93, "Replace this title with the viewer's question", fontsize=40 * PX, fontweight=ST.title_weight, color=INK, va="top")
    # gid="note" marks small print (sources, caveats): check.py allows it to be smaller than other text.
    A["note"] = fig.text(0.05, 0.045, "Source: replace with the source of the numbers.", fontsize=18 * PX, color=MUTED, gid="note")
    (A["bar"],) = ax.barh([0.45], [0], height=0.6, color=ACCENT)
    A["label"] = ax.text(0, 0.95, "", fontsize=34 * PX, fontweight="bold", color=INK, va="bottom")
    return fig


def draw(t):
    """4. Draw time t. The first frame is the thumbnail, so the title is there at t = 0."""
    # A quantity moves linearly. Only entrances are eased.
    v = FACTS["share"] * S.bar.p(t)
    A["bar"].set_width(v)
    A["label"].set_x(v + 0.01)
    A["label"].set_text(f"{round(v * 100)}%")
    A["label"].set_visible(S.bar.on(t))
    A["note"].set_alpha(ease.out(S.hold.at(t, 0, 0.5)))

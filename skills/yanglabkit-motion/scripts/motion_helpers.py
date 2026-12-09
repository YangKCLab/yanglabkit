"""Timing helpers for a matplotlib motion scene.

They mirror the helpers of the HTML scaffold, so a scene reads the same in both
backends. Every function is pure: the same input always gives the same output.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from types import SimpleNamespace


def clamp01(v: float) -> float:
    return min(1.0, max(0.0, v))


def seg(t: float, a: float, b: float) -> float:
    """Progress of t through [a, b], clamped to 0..1. Linear."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp01((t - a) / (b - a))


def lerp(a: float, b: float, p: float) -> float:
    return a + (b - a) * p


class ease:
    """Easing for entrances. A quantity that carries data stays linear."""

    @staticmethod
    def linear(p: float) -> float:
        return clamp01(p)

    @staticmethod
    def out(p: float) -> float:
        return 1 - (1 - clamp01(p)) ** 3

    @staticmethod
    def in_out(p: float) -> float:
        p = clamp01(p)
        return 4 * p**3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2

    @staticmethod
    def back(p: float) -> float:
        """Goes slightly past 1 and settles. For a label or marker that arrives, never for data."""
        p = clamp01(p)
        c = 1.70158
        return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def stagger(t: float, t0: float, i: int, gap: float = 0.12, dur: float = 0.4) -> float:
    """Progress of item i when items start one after another, gap seconds apart, from t0."""
    return seg(t, t0 + i * gap, t0 + i * gap + dur)


def focus(t: float, spans, i: int, dim: float = 0.4, fade: float = 0.3) -> float:
    """Highlight and dim. spans[i] = (start, end) is the time item i is the one to look at.

    Returns the strength (alpha) of item i at time t: 1 when it is lit or nothing
    is lit, `dim` while another item is lit.
    """
    def lit(span):
        a, b = span
        return seg(t, a, a + fade) * (1 - seg(t, b, b + fade))

    other = max((lit(sp) for j, sp in enumerate(spans) if j != i), default=0.0)
    return lerp(1.0, dim, other * (1 - lit(spans[i])))


@dataclass(frozen=True)
class Step:
    name: str
    t0: float
    t1: float
    words: str = ""

    @property
    def dur(self) -> float:
        return self.t1 - self.t0

    def p(self, t: float) -> float:
        """0..1 across the step."""
        return seg(t, self.t0, self.t1)

    def at(self, t: float, a: float, b: float) -> float:
        """0..1 across seconds a..b of the step."""
        return seg(t, self.t0 + a, self.t0 + b)

    def on(self, t: float) -> bool:
        """The step has started."""
        return t >= self.t0


class Steps:
    """Steps laid end to end. The film's duration is their sum.

    steps([("title", 1.5, "words that first appear"), ("line", 4.0), ("hold", 2.5)])
    The last step is the hold on the end frame.
    """

    def __init__(self, defs):
        self._steps = []
        t0 = 0.0
        for d in defs:
            name, dur = d[0], float(d[1])
            words = d[2] if len(d) > 2 else ""
            step = Step(name, t0, t0 + dur, words)
            setattr(self, name, step)
            self._steps.append(step)
            t0 += dur
        self.total = t0

    def __iter__(self):
        return iter(self._steps)

    def as_list(self):
        return [{"name": s.name, "t0": s.t0, "t1": s.t1, "words": s.words} for s in self._steps]


def steps(defs) -> Steps:
    return Steps(defs)


def line_up_to(xs, ys, p: float):
    """The part of a line revealed up to fraction p of its x extent.

    Linear in x, so equal time shows equal data. Returns (xs, ys) of the visible
    part; the last point is the head of the line.
    """
    xs, ys = list(xs), list(ys)
    cut = lerp(xs[0], xs[-1], clamp01(p))
    out_x, out_y = [xs[0]], [ys[0]]
    for i in range(1, len(xs)):
        if xs[i] <= cut:
            out_x.append(xs[i])
            out_y.append(ys[i])
            continue
        if xs[i - 1] < cut:
            k = (cut - xs[i - 1]) / (xs[i] - xs[i - 1])
            out_x.append(cut)
            out_y.append(lerp(ys[i - 1], ys[i], k))
        break
    return out_x, out_y


# ---------------------------------------------------------------- named styles
# A style is a skin (ground, ink, line weight) plus a palette (the data colours).
# The same names and values are in the kit styles of assets/scaffold.html: change both.
# Palette colours are members of yanglabkit-scicolor schemes (Okabe-Ito, batlow 10, vik 10).

SKINS = {
    #          ground     ink        muted      rule       panel      stroke radius title weight, dark ground
    "plain":  ("#ffffff", "#1a1a1a", "#5f6368", "#d0d3d6", "#f3f4f5", 2.0, 2, 700, False),
    "paper":  ("#faf7f0", "#1f1d1a", "#5e5a52", "#d8d2c4", "#ffffff", 2.0, 4, 700, False),
    "slate":  ("#15212b", "#f1f4f6", "#a7b3bd", "#3a4a57", "#1e2d3a", 2.5, 4, 700, True),
    "poster": ("#ffffff", "#0d0d0d", "#4d4d4d", "#0d0d0d", "#f0f0f0", 4.0, 0, 800, False),
}

PALETTES = {
    # name: (colours on a light ground, colours on a dark ground)
    "pair": (["#0071b2", "#d55e00"], ["#56b4e9", "#e69f00"]),
    "highlight": (["#d55e00", "#8a8a8a"], ["#e69f00", "#7f8b96"]),
    "categorical": (
        ["#0071b2", "#d55e00", "#009e73", "#cc79a7", "#e69f00", "#56b4e9"],
        ["#56b4e9", "#e69f00", "#009e73", "#cc79a7", "#f0e442", "#d55e00"],
    ),
    "sequential": (
        ["#011959", "#1c5a62", "#687b3e", "#d29343", "#fdb7bc"],
        ["#3c6d56", "#9d892b", "#d29343", "#f8a17b", "#faccfa"],
    ),
    "diverging": (
        ["#033e7d", "#71a8c4", "#d39774", "#8b2706"],
        ["#71a8c4", "#c9dde7", "#eacebd", "#d39774"],
    ),
}


def style(skin: str = "paper", palette: str = "pair") -> SimpleNamespace:
    """The colours and weights of a named style.

    Returns ground, ink, muted, rule, panel, stroke, radius, title_weight, dark,
    colors (the palette for this ground), accent (colors[0]) and second (colors[1]).
    capture.py and sample.py can override both names (--skin, --palette) through
    the MOTION_SKIN and MOTION_PALETTE environment variables, so a scene that
    takes every colour from style() can be rendered in another style unchanged.
    """
    skin = os.environ.get("MOTION_SKIN") or skin
    palette = os.environ.get("MOTION_PALETTE") or palette
    if skin not in SKINS:
        raise ValueError(f"unknown skin {skin!r}: use one of {', '.join(SKINS)}")
    if palette not in PALETTES:
        raise ValueError(f"unknown palette {palette!r}: use one of {', '.join(PALETTES)}")
    ground, ink, muted, rule, panel, stroke, radius, weight, dark = SKINS[skin]
    colors = list(PALETTES[palette][1 if dark else 0])
    return SimpleNamespace(
        skin=skin, palette=palette, ground=ground, ink=ink, muted=muted, rule=rule, panel=panel,
        stroke=stroke, radius=radius, title_weight=weight, dark=dark,
        colors=colors, accent=colors[0], second=colors[1],
    )

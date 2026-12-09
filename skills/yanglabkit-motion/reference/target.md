# yanglabkit-motion — Target

The acceptance spec for a finished animation. Mode-independent: an interactive
session runs it as the final revision checklist; an automated run treats it as
the definition of done (see "Automated mode" in `SKILL.md`).

Item format: `id [tier] check → source section`, where sections refer to
`motion-conventions.md`. Tier semantics:

- `[mechanical]` — checkable by `scripts/check.py` or from the scene source.
  Automated runs must pass every one.
- `[judged]` — needs a look at the review images and a judgment call.
  Automated runs must pass every one, each with one line of evidence.
- `[advisory]` — a quality signal. Reported, never blocking.

`scripts/check.py` decides M1 to M10 and prints one line of evidence for each.
M11 is checked from the scene source.

## Items

- M1 `[mechanical]` The animation lasts 3 to 15 seconds? → §1
- M2 `[mechanical]` The scene source has no clock call, unseeded random
  number, network request, external URL, timer, or wall-clock animation, and
  (matplotlib) no `bbox_inches`? → §3, §11
- M3 `[mechanical]` Frames rendered again, out of order, match the captured
  frames? → §3
- M4 `[mechanical]` The first frame is not blank? → §6
- M5 `[mechanical]` The end frame stays unchanged for at least 2 seconds? → §6
- M6 `[mechanical]` Every step lasts at least 1 second plus 0.25 seconds per
  word that first appears in it? → §2
- M7 `[mechanical]` All text is at least 24 px, and small print at least
  16 px, on a 1200 px wide frame? → §4
- M8 `[mechanical]` All full-strength text has a contrast of at least 4.5:1
  (3:1 at 40 px or more)? → §4
- M9 `[mechanical]` All text stays 24 px inside the frame, and no two texts
  overlap? → §4
- M10 `[mechanical]` The GIF, MP4, poster image, and alt text exist; the GIF
  is within the size, frame-count, and pixel limits? → §9
- M11 `[mechanical]` Every colour comes from the project's own palette, a
  named skin and palette of §15, or `yanglabkit-scicolor`, with no rainbow or jet, and each colour has one
  meaning? → §4, §15
- M12 `[judged]` The animation answers one question, and that question and its
  one-line answer are written at the top of the plan? → §1
- M13 `[judged]` The first frame shows the title or question; and the opening
  is not a long still: the first step lasts about 3 seconds or less, or a
  motion that carries data starts within its first half second? → §6
- M14 `[judged]` Every number, date, and quoted text on screen matches the
  facts and their source, and every drawn amount is computed from the facts
  (counts drawn to scale)? → §2, §7
- M15 `[judged]` Quantities move at a constant rate; only entrances and
  non-data movement are eased; no overshoot, zoom, or spinning number on a
  mark that carries data; no movement is decoration; a chart is not animated
  into existence unless the growth is the data? → §5, §13
- M16 `[judged]` Each step adds one new thing, and earlier data stays on
  screen where a comparison needs it? → §5
- M17 `[judged]` The end frame alone gives the finding: the finished chart or
  tally, a one-line takeaway, and the source? → §6
- M18 `[judged]` A single case that stands for many, a schematic drawing, an
  illustrative amount, and a preliminary result each carry a label that says
  so? → §7
- M19 `[judged]` On the contact sheet, nothing is cut off, crowded, or left
  over from an earlier step, and no text crosses a line or a marker? → §8
- M20 `[judged]` On the third-size image, the title, labels, values, and
  takeaway are still readable? → §8
- M21 `[judged]` The alt text describes what the animation shows, with its
  numbers and source? → §9
- M22 `[judged]` The declared words of each step include every word a viewer
  must read in it, so M6 was not passed by under-counting? → §2
- M25 `[judged]` Every polish technique in use meets its condition in the
  §13 table (for example, object constancy only between states of the same
  things), and nothing is dimmed, zoomed, or mid-move in the end frame? → §13
- M27 `[judged]` The plan has a "Choices" list that marks each design choice
  as given by the user or assumed by the agent; the animation follows every
  given choice; and no number, date, or quotation was assumed? → §14
- M28 `[judged]` The look was agreed on a sample frame before the motion was
  written (in an unattended run: the style is recorded in the plan as
  assumed), and the finished end frame keeps that ground, palette, type, and
  layout, or the delivery note says what changed and why? → §15
- M23 `[advisory]` A first-time viewer could repeat the takeaway after one
  loop? → §1, §6
- M24 `[advisory]` The pacing feels right at normal speed: neither rushed nor
  idle? → §8
- M26 `[advisory]` The animation uses the polish that fits it (highlight and
  dim for items explained in turn, stagger for groups, one consistent visual
  identity), and no more than two or three techniques? → §13

## Target report (automated mode)

Write `<stem>.target-report.md` next to the outputs, one line per item. Copy
the evidence for M1 to M10 from the output of `scripts/check.py`.

```
# Target report — design.gif
- M1 pass — duration 14.70 s (allowed 3 to 15 s)
- M2 pass — no clock, random, network or wall-clock animation in the scene source
- …
- M14 pass — 200 dots drawn from facts.participants; group counts 98 and 102 match Table 1
- …
- M24 advisory — the first step is static for 4.0 s while the item is read
```

Done = every `[mechanical]` and `[judged]` item is `pass`, each with one line
of evidence. `[advisory]` items are reported either way and never block. If an
item does not apply (for example M18 when nothing is simplified), mark it
`n/a` with the reason — `n/a` counts as pass.

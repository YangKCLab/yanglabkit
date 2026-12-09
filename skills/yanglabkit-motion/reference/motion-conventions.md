# Motion conventions

How to turn one study design or one result into a short looping animation for
social media and talks. This file owns the method. The acceptance checklist is
`target.md`; each of its items cites a section here.

The reader of the animation scrolls past it in a feed, on a phone, with no
sound. They give it a few seconds. Every rule below follows from that.

Sizes in this file are for the default 1200 × 675 px frame. Scale them with the
frame width for another size.

---

## §1 Message

- **One animation answers one question.** Write the question and its one-line
  answer before anything else. If the answer needs "and also", make two
  animations.
- **Length is 3 to 15 seconds.** How much fits:

  | Seconds | Carries |
  |---|---|
  | 5–8 | One claim, shown once. |
  | 9–12 | The question, the design or mechanism in one or two steps, the answer. |
  | 13–15 | The same, plus one comparison or one qualification. |

- **Too much for the seconds: cut content, never speed up.** Cut in this order:
  background, a second comparison, side results. Never cut the question, the
  answer, or the qualification that keeps the answer true.
- **Two kinds of animation**, often combined in one:
  - *Design*: what was done. Show one concrete case going through the
    procedure (one question, one participant, one account), then show how many
    such cases there were.
  - *Result*: what was found. A chart that builds up in the order a reader
    should take it in.
- **Use one concrete case, not boxes and arrows.** A viewer has to learn a
  diagram of labelled boxes before they can follow it. A real survey item, a
  real post, or a real query is understood at once. If the paper has a
  design figure that already lays out the reasoning, redraw it and follow its
  order.

## §2 Plan

Write these two things down before any code. They become the top of the scene
file.

The choices behind the plan (message, audience, what to keep, wording, look)
come from the user's answers or from the agent's defaults. §14 gives the two
routes and the "Choices" list that the plan carries.

- **The facts, once.** Every number, date, and quoted text the animation shows,
  each with its source (file, table, or page). The scene keeps them in one
  `facts` object and computes every drawn amount from it: say 200, draw 200. A
  number typed twice will be wrong in one place after the next revision.
- **The steps.** Three to six steps in order. Each step does one thing and
  names the words that first appear in it. The last step is the hold on the end
  frame. Example:

  | Step | Seconds | What happens | New words |
  |---|---|---|---|
  | show | 4.0 | One survey item, as a participant saw it | title, the item |
  | assign | 2.5 | The participant is assigned to one of two versions | two labels |
  | tally | 3.5 | All 200 participants are counted into the two groups | counter label |
  | hold | 3.0 | The takeaway line appears and stays | takeaway |

- **Reading time.** A step lasts at least 1 second plus 0.25 seconds for each
  word that first appears in it. Count the words a viewer must read to follow
  the step. Do not count small print (sources, caveats) or a translation of a
  line already counted. At this rate a 15-second animation holds about 40
  words. If the words do not fit, cut words.
- **What the motion means.** Decide what time on screen stands for:

  | Motion stands for | Use | Notes |
  |---|---|---|
  | Time in the data | Best understood. Viewers read motion as time by default. | Lines advance along a date axis; states change in order. |
  | Steps of a procedure | Good for a design. | One step at a time; earlier steps stay on screen. |
  | One group after another | Harder. Viewers must remember the earlier group. | Keep earlier groups visible (§5). |
  | Building a chart, with no data meaning | Avoid on a chart. | Viewers misread growing bars as change over time. |

## §3 The frame contract

**Each frame is a pure function of time.** A scene has two parts: a build step
that creates every element once, and a draw step that receives a time `t` in
seconds and sets every element's state for that time. The draw step computes
from `t` and the facts only. It never reads the frame before it, a clock, or a
random number without a fixed seed, and it loads nothing from the network.

This is what makes the output reproducible, lets the capture script render any
frame alone, and lets a reviewer jump to any moment.

- No CSS transitions, CSS animations, SVG `<animate>`, timers, or
  `FuncAnimation`. They run on the wall clock, and the capture cannot follow
  them.
- A value that must look random uses a seeded generator (`motion.rng(seed)`,
  `numpy.random.default_rng(seed)`).
- A counter or a position is computed from `t`, never added to frame by frame.

## §4 Layout, type, colour

- **Frame.** 1200 × 675 layout pixels (16:9) by default. The capture renders
  it at twice that, 2400 × 1350 (see §9); all sizes in this file stay in
  layout pixels. Use 1080 × 1080 for a square
  post. One animation has one size; a second size is a second layout, not a
  crop.
- **Text sizes.** People see the animation at about half its size or less.

  | Role | Minimum | Examples |
  |---|---|---|
  | To read | 24 px | title, labels, axis ticks, values, the takeaway |
  | Small print | 16 px | source line, caveats, collection dates |

  Use two or three sizes with a clear step between them (for example 40, 24,
  16). When text does not fit, cut words or widen the box. Never go below the
  minimum.
- **Contrast.** Text has a contrast of at least 4.5:1 against what is behind
  it (3:1 for text of 40 px or more). Light grey text on white fails this.
- **Margins.** Text stays at least 24 px inside the frame. No text overlaps
  other text, a line, or a marker.
- **Colour roles.** A ground, an ink for text and axes, a muted tone for
  context, and one accent for the thing to look at. Add a second accent only
  when two groups are compared. One colour means one thing for the whole
  animation.
- **Where the colours come from.** If the project already has a palette (its
  website, its paper figures), use it, so the animation matches. Otherwise use
  a named skin and palette of §15, or take the colours from
  `yanglabkit-scicolor`. Never rainbow or jet.
- **Encode groups twice.** Two series differ by more than colour: line style,
  marker shape, or a direct label.
- **Label directly.** Put the series name next to the line or bar. A legend
  costs the viewer a look away that a short animation cannot afford.
- **Charts follow `yanglabkit-figures`** where it applies: left and bottom
  spines only, a subtle dashed grid on the value axis, percentages as
  percentages, no pie charts. Three exceptions for motion: raster frames
  instead of PDF, larger text, and a title inside the frame (the animation
  travels without a caption).

## §5 Motion

- **One new thing at a time.** The thing that moves is the thing to read.
  Everything else is still.
- **Quantities move linearly.** A bar length, a count, a line advancing along
  a date axis, or a rate is data. It moves at a constant rate, so equal time
  shows equal data. Easing a quantity distorts it.
- **Only entrances are eased.** A label, a card, or a marker that arrives may
  fade in while moving 8 to 24 px, over 0.4 to 0.6 seconds, with ease-out. Use
  one or two properties per entrance. No bounce or spin. §13 lists the
  techniques that make an animation more attractive and when each one fits.
- **Motion carries data or directs reading.** If a movement does neither,
  remove it. Do not animate the construction of a chart (bars growing from
  zero, a pie sweeping) unless the growth itself is the data.
- **Measured points stay marked.** When a line is revealed between
  measurements, show a marker and its value at each measured point as the line
  reaches it. The viewer can then tell data from interpolation.
- **Keep earlier data on screen.** What has been shown stays (a drawn line, a
  counted dot, a baseline), so the viewer can compare without remembering. Dim
  it if it competes with the new thing. Do not add a preview of data that has
  not arrived yet.
- **Hold after each step.** Leave 0.6 to 1 second after an action before the
  next one starts. The step's reading time (§2) usually covers this.
- **Nothing blinks, flashes, or cuts more than three times a second.**

## §6 First frame, loop, end frame

- **The first frame is the thumbnail.** At `t = 0` the title or question and
  the subject are already on screen. An entrance that starts at 0 is invisible
  in the thumbnail, so the first elements have no entrance.
- **Do not open with a long still.** A feed viewer takes a frame that does
  not move for several seconds for a still image. If the first step lasts
  more than about 3 seconds, start a motion that carries data within the first
  half second, while the title is being read. Counting the units in (the
  participants, the outlets, the posts) works well. The title itself stays
  still. If that motion draws the subject, the thumbnail shows the title
  alone, which is acceptable. Another fix is to move words out of the first
  step so that it becomes shorter.
- **The title is the viewer's question or a neutral description.** Let the
  animation deliver the answer.
- **The end frame holds the whole result:** the finished chart or tally, the
  takeaway in one line a viewer could repeat, and the source. It stays
  unchanged for at least 2 seconds. A viewer who sees only this frame gets the
  finding.
- **The loop restarts with a clean cut.** No fade-out at the end, no reverse
  playback. Viewers read a reverse pass as part of the trend.
- **Show progress when the motion is time.** Date labels on the axis, or a
  step label, tell the viewer where in the sequence they are.

## §7 Honesty

- **Numbers appear exactly as the source gives them.** Keep the source's
  strength: "about 80%" stays "about 80%". Use only numbers the user provided
  or that a named source states. Never fill in a missing value.
- **One case stands for many: say so.** When one example is shown for a set
  (one survey item of twelve), a small-print line gives the full count.
- **A drawing that simplifies is labelled.** A schematic screen, an
  illustrative amount, or a rough sum carries a small label that says so.
- **Counts are drawn to scale.** If 200 participants are drawn as dots, there
  are 200 dots. A very large count becomes a bar or a level, not a sample of dots
  that looks like the full count.
- **Preliminary results say so** in the small print, with the authors or the
  source.
- **Unpublished results stay private.** Write the outputs next to the user's
  project files. Do not upload, post, or commit them anywhere public unless the
  user asks.

## §8 Review

Run `scripts/check.py` (it covers items M1 to M10 of `target.md`), then look at
the two review images it writes. The script cannot see everything.

- **The contact sheet** (`<stem>.sheet.png`) shows the first frame and the end
  of each step. Check each tile as a stranger would: Is any text crossing a
  line or a marker? Is anything cut off, crowded, or left over from an earlier
  step? Does each step add exactly one thing?
- **The third-size image** (`<stem>.third.png`) is the end frame at one third
  of its size, about what a phone shows. The title, labels, values, and
  takeaway must still be readable. Small print may not be.
- **Check every number on the end frame against the facts.**
- **Play it once at normal speed** (open the scene in a browser, or the MP4).
  Still frames show layout, not pacing.
- After a fix, run the check again. Report what was measured, which frames
  were looked at, and what a person still needs to judge (pacing, tone).

## §9 Export and delivery

`scripts/encode.py` writes four files from the frames:

| File | Use |
|---|---|
| `<stem>.mp4` | The default upload. Smaller and sharper than a GIF. Several platforms convert an uploaded GIF to video anyway. 1920 px wide at most. |
| `<stem>.gif` | For places that need a GIF (a README, a slide, an email). 1200 px wide at 15 frames per second by default. |
| `<stem>.poster.png` | The end frame, for places that show no animation. |
| `<stem>.encode.json` | Sizes and GIF settings, read by the check. |

- **Sharpness.** The capture renders 2 pixels per layout pixel
  (`--scale 2`, the default), and the GIF keeps 1200 of them across. A GIF
  smaller than the area it is shown in is enlarged by the viewer and looks
  soft, above all on a high-density screen. Never capture at `--scale 1` and
  never set `--gif-width` below the width the animation will be shown at. A
  GIF and an MP4 are pixel formats; no vector format plays on social
  platforms. Where the page is yours (a project website, an HTML slide), embed
  the scene HTML itself: it is vector and sharp at any size.
- **Alt text.** Write `<stem>.alt.txt`: what the animation shows, step by
  step, with the numbers and the source. A screen-reader user gets the finding
  from it.
- **GIF limits.** The check enforces at most 350 frames and 300 million pixels
  in total (width × height × frames), which is X's published guidance, and a
  5 MB file by default (`--max-gif-mb`). Flat graphics stay far below these
  limits. Platform limits change, so check the platform's current limits
  before a post that matters.
- **Deliver** the files, the scene source, and the check output. State that
  the outputs have not been posted anywhere.

## §10 HTML backend

Use it for study designs, mixed text and graphics, and charts where layout
control matters. It needs Playwright with Chromium (one-time
`uv run --with playwright playwright install chromium`).

- **Start from `assets/scaffold.html`.** Copy it and fill the three marked
  slots: `scene:style` (CSS), `scene:markup` (static elements), and
  `scene:script` (facts, steps, `init`, `render`). Leave the kit block
  unchanged; the check compares it with the scaffold.
- **The kit** is exposed as `motion`:

  | Group | Functions |
  |---|---|
  | Time | `seg(t, a, b)`, `lerp`, `ease.out`, `ease.inOut`, `ease.linear`, `rng(seed)` |
  | Steps | `steps([[name, seconds, words], …])` → `S.name.p(t)`, `S.name.at(t, a, b)`, `S.name.on(t)`, `S.name.t0`, `S.name.t1` |
  | Elements | `$`, `$$`, `h(html)`, `s(tag, attrs, parent)` for SVG, `text(el, value)` |
  | State | `put(el, {opacity, x, y, scale, rotate, clip})`, `enter(el, p, {dx, dy, scale})`, `move(el, p, from, to)`, `stroke(path, p)` |
  | Polish (§13) | `stagger(t, t0, i, gap, dur)`, `focus(t, spans, i, dim)`, `mix(colourA, colourB, p)`, `ease.back` |
  | Style (§15) | `color(token)`, `skin`, `palette` |
  | Charts | `scale(domain, range)` with `.ticks(n)`, `axis(parent, {side, scale, at, ticks, format, grid})`, `linePath(points)`, `lineUpTo(points, p)` |

- **`put` writes the whole state** of an element each time. A property left
  out returns to its default. This keeps `render` free of leftovers from other
  frames.
- **Text in the page, shapes in SVG.** HTML elements wrap text and are easy to
  position. Use one full-frame `<svg>` for marks, lines, and axes.
- **Mark small print** with `data-role="note"` so the check applies the
  small-print minimum. When text sits on a coloured shape that is not its
  ancestor, add `data-bg="#hex"` so the contrast is measured against that
  colour.
- **Simple charts use the kit helpers.** For a dense or unusual chart (many
  series, a map, a network, a stacked or hierarchical layout), copy
  `assets/d3.min.js` next to the scene and load it with
  `<script src="d3.min.js"></script>` before the scene script. Use D3 for
  scales, shapes, and layouts only. Do not use `d3.transition` or `d3.timer`:
  set the drawn state from `t` in `render`.
- **Preview.** Opening the scene in a browser plays it in a loop with a
  scrubber. The capture opens it with `#still`, which shows the stage alone.
- **The capture repaints every frame from nothing.** Chromium otherwise reuses
  rasterised text from the frame before, and the same time can then give
  slightly different pixels.

## §11 matplotlib backend

Use it for result charts, above all when plotting code for the figure already
exists. It needs no browser.

- **Start from `assets/scene.py`.** It defines `FACTS`, `S`, `setup()`, and
  `draw(t)`. `setup` builds the figure and every artist once and returns the
  figure. `draw(t)` sets data, visibility, and alpha on those artists.
- **Frame size.** `figsize=(12, 6.75)` at `dpi=100` gives the 1200 × 675
  layout; the capture saves it at twice the dpi. Write
  sizes in pixels times `PX` (0.72 points per pixel at dpi 100), so a size
  means the same in both backends.
- **Place axes by hand** with `fig.add_axes([left, bottom, width, height])`.
  Never use `bbox_inches="tight"`, `tight_layout`, or constrained layout: they
  recompute the layout from the content, and the frame then shifts as elements
  appear.
- **Update artists, do not redraw.** Create each line, marker, and label once
  in `setup`. In `draw` call `set_data`, `set_visible`, `set_alpha`,
  `set_text`, `set_width`. Do not call `ax.clear()` or create artists in
  `draw`.
- **Helpers** come from `scripts/motion_helpers.py`: `steps`, `seg`, `lerp`,
  `ease`, `stagger`, `focus`, `line_up_to(xs, ys, p)`, and `style(skin, palette)`
  (§15). The capture script puts that folder on the import path.
- **Mark small print** with `gid="note"` on the text artist.
- **Fonts.** Set a font stack that exists on the machine. The same scene can
  look slightly different on another machine with other fonts.

## §12 Choosing a backend

| Situation | Backend |
|---|---|
| The user names one | That one |
| A study design, a procedure, text with graphics | HTML |
| A result chart, and matplotlib code for it exists | matplotlib |
| A result chart from numbers only | Either. matplotlib if the user works in Python figures; HTML if the animation mixes the chart with design elements |
| No browser can be installed | matplotlib |

One animation uses one backend. State the choice and the reason before
building.

## §13 Polish: techniques that make it attractive

A correct animation can still look flat. The techniques below are what
explainer videos and animated data stories use. Each one is allowed only where
its condition holds. Use two or three in one animation, not all of them. Apply
them after the plan, the facts, and the timing are settled, and never trade a
rule of §5 or §7 for one.

| Technique | What it does | Use it when | Do not use it when |
|---|---|---|---|
| Highlight and dim | The item being explained is at full strength; the others drop to about 40% | Several rows, series, or groups are explained one after another | There is one item, or the comparison between items is the point of that moment |
| Stagger | Items of a group enter one after another, 0.08 to 0.15 s apart | A group of 3 to 12 like items arrives (rows, labels, cards) | The order would suggest a ranking or a time order that does not exist |
| Object constancy | An element moves or changes instead of being replaced, so the viewer follows the same object | The same things are shown in two states: the same participants before and after, the same units regrouped | The two states show different things or different units. Dots that stand for 15 outlets must not turn into a bar that stands for a share of citations |
| Eased movement | A position changes with ease-in-out instead of a constant rate | A non-data object travels: a card, a copy of a group, a label | The position is data (a point moving along an axis, a line advancing through dates) |
| Small overshoot | An arriving label or marker goes slightly past its place and settles (`ease.back`), over 0.3 to 0.5 s | One key value or callout arrives and deserves emphasis. At most two or three times per animation | On a bar, line, count, or anything whose size or position is data. An overshooting bar shows a value that was never measured |
| Camera move | The view zooms to one region and returns | A detail is too small to read in the full view, and the viewer has already seen the whole | To add energy. All text must still meet the size minimum in the widest view |
| Counting number | A number runs up to its value while the mark it labels grows | The growth is data (§5), and the number is computed from the same progress as the mark | The mark does not grow. A number that spins up next to a static bar is decoration |
| Visual identity | One palette, one typeface, consistent corner radius and stroke width, generous margins | Always | — |
| Icons | A simple pictogram next to a name or in place of a dot | The icon is understood without a caption and one icon stands for one unit | A real logo or trademark, unless the user supplies it and has the right to use it. Use the name instead |
| Emphasis in the takeaway | The key number or word is larger, bolder, or in the accent colour | The takeaway has one number or contrast that carries it | More than two emphasized words. Emphasis on everything is emphasis on nothing |

Rules that apply to all of them:

- **The end frame returns to full strength.** Nothing is dimmed, zoomed, or
  mid-move during the hold. The poster image must read as a complete figure.
- **Dimmed text is context, not content.** Words a viewer must read are at
  full strength while their step's reading time runs.
- **Polish never changes a number.** Check the end frame against the facts
  again after adding any technique.
- **When unsure, leave it out.** A plain animation of a clear result is better
  than a lively one that a viewer misreads.

Helpers: `motion.focus(t, spans, i)` and `motion.stagger(t, t0, i)` give the
strength and the progress for item `i`; `motion.move(el, p, from, to)` carries
an element between two states; `motion.mix(a, b, p)` blends two colours;
`ease.back` overshoots. `motion_helpers.py` has `focus`, `stagger`, and
`ease.back` for matplotlib scenes. A camera move is a `put` with `scale`, `x`,
and `y` on one element that wraps the scene content.

## §14 The brief: Q&A route and automatic route

The plan of §2 rests on choices: the question, the audience, what to show,
what to cut, how the takeaway is worded, how it looks. There are two routes to
those choices. Both end in the same plan, and both show the plan to the user
before the motion is written. The look is then agreed on one sample frame
(§15).

| Route | Who decides | Use it when |
|---|---|---|
| Q&A | The user, one question at a time | The user asks for it ("ask me first", "interview me"); or a choice in the *must ask* rows below has no answer in the request or the project |
| Automatic | The agent, from the request and the project | The user asks for it ("just make it", "you decide"), or does not name a route and the *must ask* rows are answered |

The user's choice of route wins, and the user can change it at any time:
"decide the rest" ends the questions, and "ask me about X" opens one. An
unattended run (`yanglabkit-goalrun`) always uses the automatic route and asks
nothing.

**The choices.** Both routes settle the same list. The Q&A route asks about
each; the automatic route takes the default.

| # | Choice | Ask | Automatic default |
|---|---|---|---|
| 1 | Message | Which one question should this answer, and what is the one-line answer? | The main claim of the paper, abstract, or figure the user pointed to. *Must ask* if the material supports several claims and none stands out. |
| 2 | Source of the numbers | Which file, table, or figure holds the numbers? | The project's own data files or published figure. *Must ask* if none is found. Never estimate a number. |
| 3 | Audience and place | Who sees it and where: a social feed, a talk slide, a README? | A social feed, on a phone, without sound. |
| 4 | Kind and concrete case | Show the design, the result, or both? Which single case stands for the design? | §1: the result if one chart carries the claim; the design if the method is the news. The case is the first real example in the materials. |
| 5 | Keep and cut | Which comparison or qualification must stay? What can go? | Keep the qualification that keeps the answer true; cut in the order of §1. |
| 6 | Takeaway wording | How strongly should the takeaway state the finding? | The authors' own wording, shortened. Never stronger than the source. |
| 7 | Look | Is there a palette, a figure, or a site to match? If not: which skin and palette (§15)? Plain, or with more polish? | The project's palette if it has one. Otherwise `paper`, unless the place of row 3 calls for another skin (`plain` on a white README or next to journal figures, `slate` for a dark talk, `poster` for a phone feed), and the palette that fits the data (§15); two or three polish techniques whose conditions hold (§13). The sample frame of §15 settles it. |
| 8 | Format | Length, frame shape, language, backend? | The shortest row of the §1 table that fits; 1200 × 675; the language of the source; backend by §12. |
| 9 | Sharing | Are the results public? | Treat them as unpublished: outputs stay local. |

**Rules for the Q&A route.**

- **Look up before asking.** Read the request and the project first. Ask only
  what they leave open. A fact that a file can answer (a count, a date, a
  colour) is looked up, never asked.
- **One question at a time,** in the order of the table. An earlier answer
  often settles a later question.
- **Offer answers.** Give two to four concrete options drawn from the
  material, and say which one you recommend and why in one line. "Which
  question should it answer?" with three candidate questions is quick to
  answer; an open question is not.
- **Ask about choices, not about craft.** Timing, easing, positions, and font
  sizes are the agent's job under §3 to §6. Ask about them only if the user
  raised them.
- **Stop early.** Most requests need three to six questions. Stop when the
  remaining choices have an obvious default, and take that default.
- Use the question tool of the agent runtime if it has one. Otherwise ask in
  plain text with numbered options and wait for the answer.

**Rules for the automatic route.**

- **Decide, do not guess facts.** The agent chooses design details. It never
  fills in a number, a date, or a quotation that the sources do not give.
- **Switch to one question when a *must ask* row is open.** Ask that question
  only, then continue automatically.
- **Mark the assumptions.** Each choice the user did not give is an
  assumption.

**The plan records the brief.** Under the question and its answer, the plan
has a short "Choices" list: one line per row of the table that mattered, each
marked *given* (the user said it, in the request or in an answer) or *assumed*
(the agent took the default, with the reason in a few words). The user can
then correct an assumption in one reply. A *given* choice is binding: the
finished animation follows it, or the delivery note says why it could not.

## §15 Named styles and the sample frame

A style is two choices: a **skin** (the ground, the ink, the weight of lines
and type) and a **palette** (the colours that carry data). Both have names, so
the user can choose one in a word and the agent can render the same scene in
another style without rewriting it.

**Order of precedence.** A project that already has a palette or a house style
(its website, its paper figures, a lab template) uses that, as §4 says. The
named styles are for the case with no such source, and for the parts a project
palette does not cover.

**Skins.**

| Skin | Looks like | Use it for |
|---|---|---|
| `paper` (default) | Warm off-white ground, soft black ink. | Most posts: a paper thread, a post or essay for a general audience. |
| `plain` | White ground, near-black ink, thin lines. The look of a journal figure. | A README or page with a white background; a result chart that sits next to the paper's own figures. |
| `slate` | Dark blue-grey ground, light ink, lighter data colours. | A talk in a dark room; a slide deck or a site with a dark theme. |
| `poster` | White ground, black ink, heavy title, thick lines, square corners. | A phone feed or outreach, where the frame is seen very small. Few marks, large. |

A skin sets these tokens: `ground`, `ink`, `muted`, `rule` (dividers and
outlines), `panel` (a box behind a group), `stroke` (line weight), `radius`
(corner radius), and `title-weight`. Draw lines, boxes, and titles from the
tokens, so that a change of skin changes all of them.

**Palettes.** Every colour is a member of a `yanglabkit-scicolor` scheme that
is safe for colour-vision deficiency. Each palette has a second set of
members for the dark ground of `slate`, chosen by the skin.

| Palette | Colours | Use it for | From |
|---|---|---|---|
| `pair` (default) | 2: blue, vermilion | Two groups compared; or one accent (`c1`) | Okabe–Ito |
| `highlight` | 2: vermilion, grey | One thing to look at among context | Okabe–Ito + neutral |
| `categorical` | 6 | Three to six groups with no order | Okabe–Ito |
| `sequential` | 5, dark to light | Ordered levels of one quantity | batlow |
| `diverging` | 4: two blues, two red-browns | Values on two sides of a midpoint; draw the midpoint in `muted` | vik |

Rules for both:

- **Data colours are for marks.** On a light ground only the blue of `pair`
  and `categorical`, and the dark ends of `sequential` and `diverging`, reach
  4.5:1 as text. Write labels in `ink` next to the mark, or use a data colour
  for text only at 40 px or more where it reaches 3:1. The check (M8) measures
  it.
- **Order has meaning.** Use `c1` first. In `sequential` and `diverging`, keep
  the order of the levels.
- **More than six groups** is not a palette problem. Group them, or show them
  one after another (§5).
- **The skins and palettes are starting points.** A user may mix them, change
  one token, or describe another style. Then write the tokens into the scene's
  own CSS or `style()` call, and take new data colours from
  `yanglabkit-scicolor`.
- **A style never changes a number, a position, or a timing.** Two styles of
  one scene differ only in tokens.

**In the scene.**

- HTML: `<div id="stage" … data-skin="paper" data-palette="pair">`. The tokens
  are CSS variables (`var(--ground)`, `var(--ink)`, `var(--muted)`,
  `var(--rule)`, `var(--panel)`, `var(--stroke)`, `var(--radius)`,
  `var(--title-weight)`, `var(--c1)` to `var(--c6)`, with `--accent` = `c1`
  and `--second` = `c2`). `motion.color('accent')` returns a token's value
  for use in code. A project palette overrides tokens in the scene's own CSS:
  `#stage { --c1: #…; }`.
- matplotlib: `ST = style("paper", "pair")` from `motion_helpers`, then
  `ST.ground`, `ST.ink`, `ST.muted`, `ST.rule`, `ST.panel`, `ST.stroke`,
  `ST.radius`, `ST.title_weight`, `ST.colors`, `ST.accent`, `ST.second`.
- Take every colour from the tokens. A hex code typed into the scene does not
  follow a change of style.

**The sample frame.** Before the motion is written, the user sees one still
frame and agrees to the look. A look that is wrong is cheap to change in one
frame and costly to change in a finished animation.

1. Build the scene far enough that its **end frame is complete**: every
   element in its final place, with the real words and numbers of the plan.
   The end frame is the one that must hold the whole result (§6), so it tests
   the layout hardest.
2. Render it:

   ```
   uv run <skill>/scripts/sample.py scene.html --out out/<name>.sample.png
   uv run <skill>/scripts/sample.py scene.html --out out/<name>.sample.png --skins plain,paper,slate
   ```

   With `--skins` or `--palettes` the script renders the same frame once per
   style and puts them side by side, each with its name. `--at SECONDS` picks
   another moment.
3. Look at it yourself first, at full size and at about a third of it. Fix
   what §4 forbids (small text, low contrast, crowding) before showing it.
4. Show it and stop:

   | Route (§14) | What to show | Then |
   |---|---|---|
   | Q&A | Two or three styles side by side, when the user has not named one. Say which you recommend and why in one line. | Wait for the choice. |
   | Automatic | One sample frame in the style you chose, together with the plan. | One stop for both. |
   | Unattended (`yanglabkit-goalrun`) | Nothing. Record the style in the plan's Choices list as assumed. | No stop. |

5. The agreed frame is binding for the look: ground, palette, type, and
   layout. If the finished animation has to depart from it (text did not fit,
   a colour failed contrast), say so at delivery.

Do not offer more than three styles at once, and do not offer a style that
does not fit the use (for example `slate` for a figure that will sit in a
white README).

---

## Sources

- Shu, Wu, Tang, Bach, Wu & Qu (2021), "What Makes a Data-GIF Understandable?",
  IEEE TVCG 27(2), doi:10.1109/TVCG.2020.3030396. The basis for §2 (what the
  motion means), §5 (no construction animation, keep earlier data), and §6
  (the end frame, no reverse playback, progress).
- [Open Artifacts](https://github.com/openartifactsai/open-artifacts)
  (Apache-2.0), Motion type. §1 (one question, how much fits, a concrete
  case), §2 (facts once, reading time; its rate is 0.3 seconds per word, and this
  skill uses 0.25 to shorten the opening still), §5 (ease entrances, not quantities),
  and §8 (review as a first-time viewer) adapt its explainer guidance.
- The frame contract (§3) and the checks before delivery (§8) follow common
  practice in code-driven video tools, including Open Artifacts and
  [BaoCut](https://github.com/jimliu/baocut). No code or text from BaoCut is
  included.
- X API media best practices, for the GIF limits in §9.

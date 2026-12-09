---
name: yanglabkit-motion
user-invocable: true
disable-model-invocation: false
description: >-
  Turn one study design or one research result into a short looping animation
  (GIF and MP4) for social media, talks, and READMEs. Plans one question per
  animation (asking the user clarification questions, or deciding the details
  itself), writes the scene as code in which every frame is a pure function
  of time, renders it with an HTML backend (Playwright) or a matplotlib
  backend, encodes the files, and checks them against a target: duration,
  determinism, reading time, text size, contrast, end-frame hold. Trigger when
  the user asks for an animated GIF, a data-GIF, an animated figure or chart,
  an explainer animation of a paper, study design, or finding, or a short
  video to share a result.
---

# yanglabkit-motion — Short animations of a study design or a result

Make a 3 to 15 second looping animation that a stranger can follow in a feed,
on a phone, without sound. One animation answers one question. The scene is
code: every frame is drawn from its time, so the output is reproducible and
every number on screen is computed from one set of facts.

The skill reads `reference/motion-conventions.md` (the method) and
`reference/target.md` (the acceptance spec). Unlike the other yanglabkit
skills, it ships code: two scene templates in `assets/` and four scripts in
`scripts/`.

## When to Use

- "Make a GIF of this result / this figure / our study design."
- An animated chart or explainer for a paper thread, a talk slide, or a README.
- Turning an existing matplotlib figure into an animation.
- Not for narrated or long videos, and not for static figures (use
  `yanglabkit-figures`).

## Requirements

- `uv` and `ffmpeg`. Optional: `gifski` (better GIFs) and `gifsicle` (smaller
  GIFs).
- HTML backend only: Chromium for Playwright, installed once with
  `uv run --with playwright playwright install chromium`.
- The scripts declare their own Python dependencies, so `uv run` needs no
  setup. If a matplotlib scene imports other packages, add them:
  `uv run --with pandas <skill>/scripts/capture.py …`.

## Workflow

`<skill>` below is the folder that holds this file. Work in the user's project
folder, never inside `<skill>`.

1. **Brief and plan (§14, §1, §2).** Settle the design choices by one of two
   routes, then write the plan.
   - **Q&A route:** ask the user clarification questions about intent and
     design, one at a time, each with options and a recommendation. Use it
     when the user asks to be asked, or when the request and the project do
     not say which question the animation answers or where its numbers come
     from.
   - **Automatic route:** decide every design detail yourself from the
     request, the project, and the defaults of §14. Use it when the user says
     so, or names no route and nothing essential is open.

   In both routes, write the question, its one-line answer, the "Choices"
   list (each choice marked given or assumed), the facts with their sources,
   and the table of steps with seconds and new words. Show the plan to the
   user and wait for agreement. On the automatic route, show the plan together
   with the sample frame of step 3.
2. **Choose the backend (§12).** The user's choice wins. Otherwise HTML for a
   study design and matplotlib for a result chart with existing plotting code.
   State the choice.
3. **Sample frame (§15).** Copy `assets/scaffold.html` (§10) or
   `assets/scene.py` (§11) and build the scene until its end frame is
   complete. Choose a skin (`paper` is the default; also `plain`, `slate`,
   `poster`) and a palette (`pair`, `highlight`, `categorical`, `sequential`,
   `diverging`), unless the project has its own palette. Render the still:

   ```
   uv run <skill>/scripts/sample.py scene.html --out out/<name>.sample.png --skins paper,plain,slate
   ```

   Q&A route: show two or three styles side by side and wait for the user's
   choice. Automatic route: show one sample frame together with the plan of
   step 1, in one stop.
4. **Write the motion.** Fill in the rest of the scene, following §3 to §7.
   Then add the polish techniques of §13 whose conditions hold (highlight and
   dim, stagger, object constancy, emphasis), two or three at most.
5. **Render and encode.**

   ```
   uv run <skill>/scripts/capture.py scene.html --out frames
   uv run <skill>/scripts/encode.py frames --out out/<name>
   ```

   Then write the alt text to `out/<name>.alt.txt` (§9).
6. **Check and review (§8).**

   ```
   uv run <skill>/scripts/check.py scene.html --frames frames --out out/<name>
   ```

   Fix what fails and run steps 5 and 6 again. Then look at
   `out/<name>.sheet.png` and `out/<name>.third.png`, and go through the
   judged items of `reference/target.md`.
7. **Deliver.** Give the user the GIF, MP4, poster image, alt text, and scene
   source. Report what the check measured, which frames you looked at, and
   what the user still needs to judge.

## Rules

- **One question per animation,** 3 to 15 seconds.
- **Design choices may be assumed; facts may not.** On the automatic route
  the agent decides details and marks each as assumed in the plan. A choice
  the user gave is binding.
- **Every frame is a pure function of time.** No clock, no unseeded random
  number, no network, no CSS or library animation that runs by itself.
- **The facts are written once,** each with its source, and every drawn amount
  is computed from them. Never invent or fill in a number.
- **Quantities move linearly.** Only entrances and non-data movement are
  eased, and no polish technique touches a mark that carries data. No
  decorative motion, and no animating a chart into existence unless the growth is the
  data.
- **The first frame is the thumbnail; the end frame holds the whole result**
  for at least 2 seconds. No fade-out and no reverse playback.
- **Text is at least 24 px (small print 16 px) on a 1200 px frame,** with
  4.5:1 contrast.
- **Colours come from the project's palette, a named style of §15, or
  `yanglabkit-scicolor`,** and the scene takes them from the style tokens, not
  from typed hex codes. Never rainbow or jet. Never a pie chart.
- **Leave the kit block of the scaffold unchanged.**
- **Outputs stay local.** Never post, upload, or commit an animation to a
  public place unless the user asks. Results may be unpublished.

## Automated mode

Handled by the sibling `yanglabkit-goalrun` skill (explicit opt-in only),
which iterates an animation against `reference/target.md` and writes the
target report. It always takes the automatic route of §14 and asks no
questions and shows no sample frame. This skill's own workflow is interactive
in both routes: it stops for the user's agreement on the plan and the sample
frame, and ends at step 7.

## Cross-skill

- Colour choices defer to `yanglabkit-scicolor`, unless the project already
  has a palette. The named palettes of §15 are members of scicolor schemes.
- Chart styling follows `yanglabkit-figures`, with the three exceptions listed
  in §4 of the method.

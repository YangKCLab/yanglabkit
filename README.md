# Introduction

`yanglabkit` is a skill set for AI agents.
It's a focused collection tailored to the [Yang Lab](https://www.kaichengyang.me)'s research workflows — **not** a general-purpose research toolkit.

Skills use the portable `SKILL.md` convention, so they're usable by any AI agent that supports the standard.

## Installation

Each skill lives in its own folder under `skills/<name>/` and follows the portable
`SKILL.md` convention, so any agent that reads markdown instruction files can use
it. Compatible with Claude Code, Cursor, Windsurf, GitHub Copilot, and others.
Pick whichever install approach fits your agent.

### Claude Code plugin (recommended)

Add this repo as a plugin marketplace, then install the `yanglabkit` plugin — this
registers every skill in the set and keeps them updatable:

```
/plugin marketplace add YangKCLab/yanglabkit
/plugin install yanglabkit
```

### Clone into your agent's skills directory

Clone the repo, then point your agent at the individual skill folder(s) you want:

```bash
# Claude Code — clone, then symlink the skill you want into ~/.claude/skills/
git clone git@github.com:YangKCLab/yanglabkit.git ~/src/yanglabkit
ln -s ~/src/yanglabkit/skills/yanglabkit-scicolor ~/.claude/skills/yanglabkit-scicolor

# Cursor — link into your project (or global) rules/skills directory
ln -s ~/src/yanglabkit/skills/yanglabkit-scicolor .cursor/skills/yanglabkit-scicolor

# Any agent — clone anywhere, then point it at skills/<name>/SKILL.md
git clone git@github.com:YangKCLab/yanglabkit.git /path/to/yanglabkit
```

### `skills` CLI

For agents that support the [`vercel-labs/skills`](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills install https://github.com/YangKCLab/yanglabkit
```

Once a skill is available to your agent, it activates automatically when your
request matches its description.

## Skills

- **[`yanglabkit-scicolor`](skills/yanglabkit-scicolor/SKILL.md)** — Pick a
  scientifically sound colour palette for a figure, chart, heatmap, map, slide,
  or UI. Applies the decision logic from Crameri et al. (2020), [*"The misuse of
  colour in science communication"*](https://www.nature.com/articles/s41467-020-19160-7),
  to a self-contained snapshot of the lab's
  [scicolor](https://github.com/yang3kc/scicolor) palettes and returns concrete
  hex codes (discrete or continuous). Defaults to colourblind-safe, perceptually
  uniform choices and refuses rainbow/jet. No runtime dependencies — pure
  markdown + bundled JSON.
- **[`yanglabkit-figures`](skills/yanglabkit-figures/SKILL.md)** — Style
  matplotlib/seaborn figures the Yang Lab way: minimal, print-first design with
  spines dropped by plot type, frameless legends, percentage axes, gray dashed
  reference lines, and vector PDF export, with colour deferred to
  `yanglabkit-scicolor`. Refuses pie charts and rainbow/jet. Triggers when you
  write plotting code or ask how to style/export a scientific figure. No runtime
  dependencies — pure markdown guidance.
- **[`yanglabkit-writing`](skills/yanglabkit-writing/SKILL.md)** — Revise and
  tighten prose the Yang Lab way, and draft new prose to the same standard.
  Works at four levels in a fixed order: P0 Argument (is the claim stated,
  supported, and scoped for this reader), P1 Structure (proportion, paragraph
  order, lead with the claim), P2 Flow (each sentence does its local job, one
  name per thing, linear sentences), and P3 Polish (never add explanation a
  sentence already carries, merge redundancy, delete padding not content,
  prefer removals). Ask for a full revision or for one level — "just polish
  this" runs P3 Polish only. It also scans for AI-writing tells (14 moves such
  as significance inflation and tail participle clauses), on request or as a
  check on its own suggestions. It can also check a text without editing it,
  adapt a text for a different venue or reader, and draft from bullet points,
  notes, or dictation. In revision mode it diagnoses with evidence and
  proposes an outline or drop-in replacements with rationales, never applying
  edits without approval. No runtime dependencies — pure markdown guidance.
- **[`yanglabkit-motion`](skills/yanglabkit-motion/SKILL.md)** — Turn one
  study design or one result into a 3 to 15 second looping animation (GIF and
  MP4) for social media, talks, and READMEs. The scene is code in which every
  frame is a pure function of time, so the output is reproducible and every
  number on screen is computed from one set of facts. Two routes to the
  plan: the agent asks you clarification questions about intent and design,
  or it decides the details itself and lists what it assumed. Named styles
  (four skins, five colour-blind-safe palettes), agreed on a sample frame
  before the motion is written. Two backends: HTML
  (rendered by headless Chromium) for study designs, and matplotlib for
  result charts. A check script measures duration, determinism, reading time,
  text size, contrast, and the end-frame hold before delivery. This skill
  ships scripts: it needs `uv` and `ffmpeg`, and Chromium for Playwright for
  the HTML backend.
- **[`yanglabkit-goalrun`](skills/yanglabkit-goalrun/SKILL.md)** — Run any of
  the above unattended against its acceptance target. Works differently from
  the other skills — see [Automated mode](#automated-mode-yanglabkit-goalrun)
  below. No runtime dependencies — pure markdown guidance.

## Automated mode (`yanglabkit-goalrun`)

The four domain skills are **interactive**: they activate automatically when
your request matches, and (for writing) propose edits rather than apply them.
`yanglabkit-goalrun` is the exception — a runner that drives a domain skill to
a finished, verified artifact **without you in the loop**.

It works because every domain skill ships an acceptance spec at
`skills/<name>/reference/target.md`: a checklist of tiered items —
`[mechanical]` (checkable from code/output), `[judged]` (needs a judgment
call, passed with one line of evidence), `[advisory]` (reported, never
blocking). The runner does the work with the domain skill's method, iterates
until every mechanical and judged item passes, and writes
`<artifact>.target-report.md` next to the output — an auditable
item-by-item record of why the run counts as done.

**It never self-activates.** You opt in explicitly, typically one of:

1. **Ask for it, then set a goal** (the usual flow, in Claude Code):

   ```
   Use yanglabkit-goalrun: make a single-column bar chart of data.csv
   as figs/fig1.pdf, run it to target.

   /goal figs/fig1.pdf exists and figs/fig1.target-report.md marks
   every mechanical and judged item pass or n/a
   ```

   The `/goal` condition tests the **report**, not the figure's quality —
   that keeps it decidable for the goal evaluator while the judgment stays
   with the model doing the work. Pair with auto-accepted permissions for a
   truly unattended run.

2. **Invoke it directly**: `/yanglabkit:yanglabkit-goalrun tighten
   paper/discussion.tex to target`.

3. **Headless**: `claude -p '…use yanglabkit-goalrun…'` for scripted runs;
   the report file doubles as the audit trail.

Safety notes: advisory items can never fail a run (checklist-chasing shouldn't
flatten quality), and `n/a` needs a stated reason. In a git repository the
runner never touches your current branch: it works on a dedicated
`goalrun/<slug>` branch, committing and pushing as it progresses, so nothing
is lost if a run dies and every iteration is auditable — you review the
branch diff and decide whether to merge.

## Evaluation tasks

See [`tasks/`](tasks/README.md) for the task format, workflow, and full index.

- **[Public-data figure comparison](tasks/public-data-figure-comparison/README.md)**
  — Give different coding agents the same six plot-ready public-data inputs and
  compare how they apply `yanglabkit-figures` and `yanglabkit-scicolor`. The
  versioned task includes an agent-neutral brief, submission contract,
  validator, blinded comparison builder, provenance, and scoring rubric. Six
  candidate submissions (four baseline, two using the skills) are included —
  see [example outcomes](tasks/public-data-figure-comparison/README.md#example-outcomes).

## Related projects 


`yanglabkit` is intentionally narrow. Those interested in research skills that
cover the broad research lifecycle can refer to these skill sets:

- [`yy/claude-scholar`](https://github.com/yy/claude-scholar)
- [`letitbk/claude-academic-setup`](https://github.com/letitbk/claude-academic-setup)

## Acknowledgements

`yanglabkit` draws on other skill sets:

- **[`yanglabkit-figures`](skills/yanglabkit-figures/SKILL.md)** drew on
  [Zhangyanbo/nature-style-skill](https://github.com/Zhangyanbo/nature-style-skill),
  a Nature house-style figure skill, for several conventions — sizing figures at
  their final print width, defaulting to single-column layouts, label/number
  typography (sentence case, units in parentheses, leading-zero decimals,
  LaTeX/mathtext for maths and Greek), and print-scale marker sizing.
- **[`yanglabkit-writing`](skills/yanglabkit-writing/SKILL.md)** drew on
  [mizzlelover/cida](https://github.com/mizzlelover/cida), a skill for
  high-quality modern Chinese writing (MIT), for its level-by-level order of
  work (meaning and logic first, wording last), the intake of claim, reader,
  and purpose, the argument-level checks, the preservation check after a
  restructure, the drafting sequence, and the rule that a good text may stay
  unchanged. Its AI tells are adapted from the `unslop` skill in
  [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan
  (MIT).

- **[`yanglabkit-motion`](skills/yanglabkit-motion/SKILL.md)** bases its
  method on Shu et al. (2021),
  [*"What Makes a Data-GIF Understandable?"*](https://doi.org/10.1109/TVCG.2020.3030396),
  and adapts explainer guidance from the Motion type of
  [Open Artifacts](https://github.com/openartifactsai/open-artifacts)
  (Apache-2.0): one question per animation, facts stored once, reading time
  per word, and easing entrances but never quantities. It bundles
  [D3](https://d3js.org) v7.9.0 (ISC) for dense charts.

## License

See [LICENSE](LICENSE).

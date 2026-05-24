# Workflow-Prompt Template & Conventions

How to generate the optional `workflows/<workflow.name>/` directory. A
**workflow prompt** is the domain-level task spec a user pastes to *drive* the
generated bundle end-to-end. It is the analogue of ColliderAgent's
`paper-reproduction/<id>/prompt_figure_N.md`.

Generate this only when the manifest has a `workflow:` block.

## The single load-bearing rule

**Write the workflow prompt entirely in domain terms. Never name the generated
skills, agents, or tools.** The orchestrator/agents are responsible for choosing
and sequencing their own skills; the prompt only states the problem. (In
ColliderAgent's prompts, the only software names that appear are domain givens the
run must honor — e.g. an output format or a required library — never the agents or
skills themselves.)

## Files to emit

```
workflows/<name>/
├── TEMPLATE.md     # the fill-in-the-blanks task prompt (always)
└── example.md      # one fully filled example (when workflow.example is true)
```

## TEMPLATE.md structure

A markdown file whose top-level numbered `#`/`##` sections come from
`workflow.sections` (in order). For each section, emit a short instruction line
plus fill-in placeholders. The canonical HEP section set is
`[Target, Model, Process, Analysis, Output]`; adapt the headings to the domain
but keep the same skeleton intent:

| Section intent | Contents |
|---|---|
| **Target** | The single deliverable (figure/table/number) and the quantity it shows. |
| **Model / Inputs** | The domain inputs: definitions, parameters split into **free** vs **fixed**, quantum numbers / config. Given as raw domain notation (e.g. LaTeX) + a glossary of every symbol. |
| **Process / Run config** | The process/task string, environment settings, and — when there is a scan or multiple scenarios — an explicit **"runs" decomposition** (Run 1 / Run 2 …) each with its own settings. |
| **Analysis** | A numbered `step 1 / step 2 / …` recipe: extract → select/transform → normalize/weight → fit → produce. Put quantitative recipes as explicit formulas the agent must implement. |
| **Output** | A precise output/plot spec (axes, ranges, scales, labels, colors, layout). This **doubles as the acceptance criterion** — there is no separate machine check. |

## Conventions to bake in

- **Parameters in two layers**: model/static parameters (free vs fixed) in the
  Model section; per-run parameters in the Run-config section, often as a scan
  list or a per-run table.
- **Runs decomposition**: a single deliverable is split into named runs that
  differ by one axis (energy / scenario / coupling). Each run enumerates its own
  settings as bullets.
- **Analysis as numbered steps** with inline formulas where math is involved.
- **Auxiliary data** is referenced by relative path (e.g.
  `data/<name>.yaml`) with its schema described inline; it is committed beside the
  prompt.
- **Acceptance = the Output spec** (visual/structural conformance) plus comparison
  against any committed ground-truth artifact. Do not invent tolerances unless the
  domain provides them.

## TEMPLATE.md skeleton to emit

```markdown
# <Workflow Title> — Task Prompt

> Fill every <…> placeholder. Paste this file into a fresh session in a clean
> working directory. Outputs land in the working directory.

# 1. Target
<one sentence: the figure/table/number to produce and the quantity it shows>

# 2. Model
## 2.1 Definition
<domain notation, e.g. $$ ... $$>
- <symbol>: <meaning>
## 2.2 Parameters
- Free: <param = …>
- Fixed: <param = …>

# 3. Process / Run config
## 3.1 Process
<process/task string>
## 3.2 Settings
- <setting>: <value>
## 3.3 Runs
- Run 1: <axis value + per-run settings>
- Run 2: <axis value + per-run settings>

# 4. Analysis
**step 1**: <extract …>
**step 2**: <select/transform …>
**step 3**: <produce …>

# 5. Output
- x-axis: <label, range, scale>
- y-axis: <label, range, scale>
- style: <colors, line styles, layout, legend, title>
```

## How the bundle README ties it together

The generated bundle README points users at `workflows/<name>/TEMPLATE.md` as the
entry point: copy it, fill it in, paste into a fresh session; the orchestrator (or
the relevant agent) runs the pipeline and writes outputs to the working directory.

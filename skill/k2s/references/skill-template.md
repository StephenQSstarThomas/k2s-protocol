# Skill Template & Conventions

How to generate one `skills/<name>/` directory. Faithful to the ColliderAgent
skill format.

## Directory layout

```
skills/<name>/
├── SKILL.md            # required
├── references/         # optional — encyclopedic, distilled, cited knowledge
│   └── <topic>.md
└── templates/          # optional — copyable starter artifacts with TODO markers
    └── <file>
```

- Emit `references/` when `skills[].references` is true (default) AND there is
  enough deep knowledge (from the body + web research) to fill at least one doc.
- Emit `templates/` only for filenames listed in `skills[].templates`.

## SKILL.md frontmatter

Exactly two keys, `name` and `description`. No `tools`/`model`/`skills` keys on a
skill.

```yaml
---
name: <kebab-name>      # MUST equal the directory name
description: <one sentence: what it does>. Triggers when <natural-language conditions>.
---
```

- Use a single-line `description` when short. Use a folded block scalar (`>`) only
  when the trigger spec is long (multi-condition, with a "Do NOT trigger" clause).
- The `description` is the **agent-facing trigger** — it decides when the skill
  fires. Always include the literal word **"Triggers when …"**. Add **"Do NOT
  trigger for …"** when `do_not_trigger` is supplied or the skill could over-fire.

## SKILL.md body (section order)

1. `# <Title Case Name>` — H1 derived from the kebab name.
2. `## Overview` — 1–3 short paragraphs: what it does, where it sits in the
   pipeline (what feeds it / what consumes it), and an **execution-mode note**:
   - `execution: llm` → "This is a **pure LLM generation task** — no shell
     execution is involved."
   - `execution: cli`/`mixed` → name the tool(s) and that steps run locally via
     Bash.
3. `## Workflow` — numbered `### Step N: …`. For `cli`/`mixed` skills, each step
   that runs a command embeds a fenced command block immediately followed by a
   parameter table:

   ````markdown
   ### Step 2: Generate events

   ```bash
   <tool> <subcommand> --in <model> --out <dir>
   ```

   | Parameter | Required | Description |
   |---|---|---|
   | `--in`  | yes | path to the model |
   | `--out` | yes | output directory |
   ````

   Reference deep docs inline, e.g. write `See references/<topic>.md section N`
   as a real markdown link to the file.
4. `## Output Paths` (for skills that produce files) — a path-pattern table. State
   "All paths are relative to the working directory."
5. `## Key Conventions` — bulleted hard rules / gotchas pulled from the body +
   research. Use `**CRITICAL:**` / `**WARNING:**` callouts for the load-bearing
   ones.
6. `## Examples` — one or more fenced blocks for distinct scenarios.
7. `## Reference Documentation` — bullet links to each `references/*.md` with a
   one-line summary. Omit the section if there are no references.
8. `## Templates` — bullet links to each `templates/*` with a one-line
   description. Omit if none.

Keep SKILL.md actionable and mid-sized. Push exhaustive knowledge into
`references/`.

## references/*.md

- One file per cohesive topic (`<package>_reference.md`, `<task>_syntax.md`, …).
- Lead with `# <Title>` then a one-line purpose.
- This is where the **distilled web-research output** lands. Every non-obvious
  fact pulled from the web carries an inline source link, e.g.
  `(source: https://… )`. End the file with a `## Sources` list of all URLs used.
- Content = the encyclopedic layer: full command/option references, file-format
  internals, error→fix tables, version-specific bugs, option catalogs.

## templates/*

- Copyable starter artifacts. Bake guidance into the file itself with `TODO:`
  markers and `WARNING:` guardrails, plus back-pointers like
  `See references/<topic>.md section N`.

## Naming

- Skill names are tool/verb-nouns: `feynrules-model-generator`,
  `madgraph-simulator`, `ufo-generator`. Tool-named skills lead with the tool.

## Worked snippet (the canonical shape)

```markdown
---
name: feynrules-model-generator
description: Generate FeynRules .fr model files from LaTeX Lagrangian descriptions. Triggers when the user provides a Lagrangian in LaTeX notation and wants it converted to a FeynRules model file.
---

# FeynRules Model Generator

## Overview

This skill converts LaTeX Lagrangian descriptions into validated FeynRules `.fr`
files. The output feeds the validator and UFO-generator skills downstream.

This is a **pure LLM generation task** — no shell execution is involved.

## Workflow

### Step 1: Analyze the Lagrangian
- Identify new fields, quantum numbers, couplings, chirality structure.

### Step 2: Create the .fr file from the skeleton
Copy [templates/skeleton.fr](templates/skeleton.fr) into `models/<Model>.fr`.

## Key Conventions
- **Do NOT generate the SM part** — only the BSM extension.

## Reference Documentation
- [references/feynrules_syntax.md](references/feynrules_syntax.md) — full `.fr` syntax.

## Templates
- [templates/skeleton.fr](templates/skeleton.fr) — copyable BSM `.fr` starter with TODO markers.
```

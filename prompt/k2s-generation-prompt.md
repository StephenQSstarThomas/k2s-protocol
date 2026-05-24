# k2s Generation Prompt (standalone)

Paste this entire file into a Claude Code session, then point it at your k2s input
file. It is self-contained — it does NOT require the `k2s` skill to be installed.
It produces the same output as the skill.

> **Usage:** "Using the k2s protocol below, generate the bundle from
> `<path/to/knowledge.md>`. Output root: `<dir>` (default `./<bundle.name>/`).
> Research: on (use `--no-research` to disable)."

---

## What you are doing

Turn ONE domain-knowledge markdown file (a YAML manifest header + a markdown
knowledge body) into an installable bundle of Claude Code **skills + agents** (plus
an optional **orchestrator** skill and an optional domain **workflow prompt**),
structured like a clean agent/skills repo. There is **no cloud/blueprint tier** —
skills run their own tooling directly via Bash/CLI.

Output layout:

```
<bundle.name>/
├── agents/<agent>.md
├── skills/<skill>/SKILL.md (+ references/ + templates/)
├── skills/<orchestrator>/SKILL.md      # only if manifest has orchestrator:
├── workflows/<workflow>/TEMPLATE.md + example.md   # only if manifest has workflow:
├── README.md
├── k2s_plan.md
└── k2s_report.md
```

## Input format (manifest + body)

The input file starts with YAML front-matter (the contract) then markdown
knowledge (the source). Required: `k2s_version`, `bundle.name`, ≥1 `skills[]`.
Full field list:

```yaml
---
k2s_version: 1
bundle: { name: <kebab>, title: <str?>, domain: <str?>, description: <str?> }
research: { enabled: true, max_sources_per_skill: 5, allow_domains: [] }
skills:
  - name: <kebab>            # == directory name
    summary: <one line>
    triggers: [<conditions>] # optional
    do_not_trigger: [<conditions>]  # optional
    knowledge_refs: ["#body-anchor", "https://url"]  # optional
    execution: llm|cli|mixed # default mixed
    references: true         # default true
    templates: [<filename>]  # optional
    inputs: [<…>]            # optional
    outputs: [<…>]           # optional
agents:                      # optional
  - name: <kebab>
    role: <one line>         # optional
    use_when: <trigger clause>   # required for each agent
    tools: [Read, Write, Edit, Bash, Glob, Grep]  # optional default
    model: inherit           # optional default
    skills: [<skill-name>…]  # required; ⊆ declared skills
    progress_file: <path>    # optional
orchestrator:                # optional
  name: <kebab>
  summary: <one line>        # optional
  pipeline: [<agent-name>…]  # ordered; ⊆ declared agents
  incremental: true          # optional default
workflow:                    # optional
  name: <kebab>
  sections: [Target, Model, Process, Analysis, Output]  # ordered
  example: true              # optional default
---
```

Body = Package Knowledge Cards + optional "范式"/paradigms + optional "Suggested
Skills/Agents". `knowledge_refs` `#anchors` point at `## ` headings by GitHub slug.

## Procedure (phases 0–7)

**Phase 0 — Load & validate.** Split front-matter from body. Validate: required
fields present; all `name`s kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`); each
`agents[].skills` ⊆ declared skills; each `orchestrator.pipeline` ⊆ declared
agents; no duplicates; each `#anchor` resolves to a body heading. **If `skills` or
`agents` are missing**, infer a draft from the body's Suggested section / cards and
STOP for the user to confirm. On any error, report all and STOP — write nothing.

**Phase 1 — Plan.** Write `<out>/k2s_plan.md` (resolved manifest + target tree +
research plan). Pick mode: ≤3 skills → single-pass; >3 → one parallel builder
subagent per skill, then build agents/orchestrator/workflow in the main context.

**Phase 2 — Research** (unless disabled). Per skill: gather `knowledge_refs` URLs +
package names; WebSearch/WebFetch up to `max_sources_per_skill` (respect
`allow_domains`); distill commands/options/file-formats/gotchas/examples into notes
and **record a source URL for every non-obvious fact**. On fetch failure, fall back
to body-only and note the gap.

**Phase 3 — Emit skills.** For each skill write `skills/<name>/SKILL.md`:
- Frontmatter: ONLY `name` (== dir) and `description`. The `description` ends with
  "Triggers when …" (+ "Do NOT trigger for …" if `do_not_trigger`).
- Body order: `# Title` → `## Overview` (include an execution-mode note: `llm` →
  "pure LLM generation task — no shell execution"; `cli`/`mixed` → name the tool,
  steps run locally via Bash) → `## Workflow` (numbered `### Step N`; for cli/mixed
  each command step = a fenced ```bash block + a `| Parameter | Required |
  Description |` table) → `## Output Paths` (if it writes files; "All paths
  relative to working directory") → `## Key Conventions` (bullets; `**CRITICAL:**`/
  `**WARNING:**` for load-bearing rules) → `## Examples` → `## Reference
  Documentation` (if references) → `## Templates` (if templates).
- If `references` and there is real depth, write `skills/<name>/references/<topic>.md`
  — distilled encyclopedic knowledge, inline source links, ending in `## Sources`.
- For each `templates` filename write `skills/<name>/templates/<file>` — a copyable
  starter with `TODO:`/`WARNING:` markers and back-pointers to the reference.

**Phase 4 — Emit agents.** For each agent write `agents/<name>.md`:
- Frontmatter: `name`; folded `description` (`>`) of 2–3 sentences ending in "Use
  when/after …" (from `use_when`); `tools` as an **inline comma list** (default
  `Read, Write, Edit, Bash, Glob, Grep`); `model: inherit`; `skills:` as a YAML
  block list (omit the key only if empty).
- Body: `# <Title> Agent` → persona line → `## Input You Expect` (single-skill,
  ending with the "If any information is missing, check the Step N progress file…"
  fallback) OR `## Your Responsibilities` (multi-skill, naming the skill per item)
  → `## Workflow` (numbered steps referencing skills by name; add `**Retry
  policy**` if bounded) → `## Output Requirements` = write a **detailed** summary
  to the progress file (default `progress/stepN_<name>.md` or `progress_file`) +
  return **ONLY a concise** summary (status, key paths, key results, path to
  detailed file).

**Phase 5 — Emit orchestrator** (only if `orchestrator:`). Write
`skills/<orchestrator.name>/SKILL.md`: frontmatter `description` with multi-stage
"Triggers when …" + "ALSO triggers for incremental …" + "Do NOT trigger for
single-stage …". Body: persona → `## Standard Directory Layout` (ASCII tree with
`progress/run_manifest.yaml` + `progress/<run_label>/`) → `## Run Initialization`
(derive run label, disambiguate, create dir + manifest entry) → `## Incremental
Runs` (if `incremental`) → `## Pipeline` (`### Step N: <Stage> → <agent> subagent`
with Input / action / output progress file / what structural info to extract) →
`## Rules` → `## Separation of Concerns` (orchestrator passes paths/scheduling, NOT
parsed results; subagents talk only through `progress/` files).

**Phase 6 — Emit workflow prompt** (only if `workflow:`). Write
`workflows/<workflow.name>/TEMPLATE.md` with top-level numbered sections from
`workflow.sections`, **in domain terms only — never name the generated
skills/agents/tools**. Cover Target (the deliverable) / Model-or-Inputs (free vs
fixed params, glossary) / Process-or-Run-config (task string + a "Run 1/Run 2"
decomposition for scans) / Analysis (numbered steps with inline formulas) /
Output (precise spec that doubles as the acceptance criterion). If
`workflow.example`, also write `example.md` with one filled instance.

**Phase 7 — Validate & report.**
1. Write `<out>/README.md`: title/description, artifact inventory, install
   instructions (`agents/*` → `.claude/agents/`, `skills/*` → `.claude/skills/`),
   and the workflow entry point if present.
2. If you have the k2s-protocol repo available, run
   `python3 <k2s-protocol>/scripts/validate_bundle.py <out>`. Otherwise self-check:
   every frontmatter parses; each `name` == its path; skill descriptions contain
   "Triggers when"; agent descriptions contain "Use when"/"Use after"; agent
   `skills:` resolve to existing skill dirs; intra-bundle markdown links resolve;
   no leftover `TODO`/`<…>`/`PLACEHOLDER` in non-template files.
3. Fix all errors and re-check until clean.
4. Write `<out>/k2s_report.md`: artifacts generated, web sources per skill (or
   "offline"), research gaps, final validation result.

## Hard rules

- Manifest is the contract — build exactly what it declares (or the confirmed
  inferred draft). No extra skills/agents.
- No cloud/blueprint tier. Skills call their own tools.
- Cite web sources. Never overwrite an existing bundle without confirming.

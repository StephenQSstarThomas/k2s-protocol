# k2s Generation Protocol

The algorithm Claude Code follows to turn one k2s input file into an installable
bundle of skills + agents (+ optional orchestrator + workflow). Execute the phases
in order. Companion references:
[input-schema.md](input-schema.md), [skill-template.md](skill-template.md),
[agent-template.md](agent-template.md),
[orchestrator-template.md](orchestrator-template.md),
[workflow-prompt-template.md](workflow-prompt-template.md).

## Inputs & options

- **input file** (required): the k2s knowledge file (manifest + body).
- `--out <dir>` (optional): output root. Default: `./<bundle.name>/`.
- `--no-research` (optional): force `research.enabled = false`.

---

## Phase 0 — Load & validate

1. Read the input file. Split YAML front-matter from the markdown body.
2. Parse the manifest. Validate against [input-schema.md](input-schema.md):
   - `k2s_version`, `bundle.name`, and ≥1 `skills[]` present.
   - every `name` is kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`).
   - every `agents[].skills` entry is a declared `skills[].name`.
   - every `orchestrator.pipeline` entry is a declared `agents[].name`.
   - no duplicate skill/agent names.
   - every `knowledge_refs` body-anchor resolves to a heading slug (any level) in
     the body (URL refs are not checked here).
3. **If the manifest omits `skills` or `agents`**, infer a draft from the body's
   "Suggested Skills" / "Suggested Agents" section (and from the Package Knowledge
   Cards if that section is absent). Present the inferred draft manifest and STOP
   for user confirmation (HITL gate) before continuing.
4. On any validation error, report all errors at once and STOP. Do not write files.

## Phase 1 — Plan

1. Compute the target tree under `--out`: `agents/`, `skills/`, optional
   `skills/<orchestrator>/`, optional `workflows/<workflow>/`, `README.md`,
   `k2s_report.md`.
2. Choose **execution mode**:
   - `len(skills) <= 3` → **single-pass** (build everything inline, in order).
   - `len(skills) > 3` → **parallel** (dispatch one builder subagent per skill,
     then build agents, then validate).
3. Write `<out>/k2s_plan.md`: the resolved manifest, the target tree, the chosen
   mode, and the research plan (which skills will fetch which URLs/packages).
4. (Optional HITL) If invoked interactively, surface the plan; otherwise proceed.

## Phase 2 — Research (skip if research disabled)

For each skill, gather grounding material (this runs inside each builder subagent
in parallel mode):

1. Collect candidate sources: the skill's `knowledge_refs` URLs, plus package
   names mentioned in its body cards. WebSearch for `"<package> documentation"`,
   `"<package> example"`, `"<package> cli reference"` as needed.
2. WebFetch up to `research.max_sources_per_skill` sources (respect
   `research.allow_domains` if set). Prefer official docs, then well-known
   tutorials/repos.
3. Distill into notes: commands + options, file formats, gotchas/known bugs,
   minimal examples. **Record the source URL for every non-obvious fact.**
4. If the network is unavailable or a fetch fails, fall back to body-only content
   and note the gap in `k2s_report.md`. Never block generation on a failed fetch.

## Phase 3 — Emit skills

For each `skills[]` entry, follow [skill-template.md](skill-template.md):

1. Create `skills/<name>/SKILL.md` with the two-key frontmatter (`name` ==
   directory; `description` ending in "Triggers when …", plus "Do NOT trigger …"
   when `do_not_trigger` is set).
2. Body sections in order: `# Title`, `## Overview` (with the execution-mode note
   matching `execution`), `## Workflow` (fenced commands + parameter tables for
   `cli`/`mixed`), `## Output Paths` (if it produces files), `## Key Conventions`,
   `## Examples`, `## Reference Documentation` (if references), `## Templates` (if
   templates).
3. If `references` is true and there is enough material, write
   `skills/<name>/references/<topic>.md` — the distilled, **cited** encyclopedic
   knowledge, ending in a `## Sources` list.
4. For each filename in `templates`, write `skills/<name>/templates/<file>` as a
   copyable starter with `TODO:`/`WARNING:` markers and back-pointers to the
   reference doc.

## Phase 4 — Emit agents

For each `agents[]` entry, follow [agent-template.md](agent-template.md):

1. `agents/<name>.md` with frontmatter: `name`, folded `description` ending in
   "Use when/after …" (from `use_when`), inline `tools`, `model: inherit`, and a
   `skills:` block list (omit the key only if `skills` is empty).
2. Body: persona line, then `## Input You Expect` (single-skill) or `## Your
   Responsibilities` (multi-skill, naming the skill per responsibility), `##
   Workflow` (steps referencing skills by name), and `## Output Requirements` with
   the detailed-progress-file + concise-return contract. Use the agent's
   `progress_file` (or the pipeline-derived default `progress/stepN_<name>.md`).

## Phase 5 — Emit orchestrator (skip if no `orchestrator:`)

Follow [orchestrator-template.md](orchestrator-template.md). Write
`skills/<orchestrator.name>/SKILL.md` sequencing `orchestrator.pipeline` agents
via `progress/<run_label>/stepN_*.md` + `progress/run_manifest.yaml`. Include
`## Incremental Runs` when `orchestrator.incremental` is true. Enforce the
Separation-of-Concerns invariant (paths/scheduling, not parsed results).

## Phase 6 — Emit workflow prompt (skip if no `workflow:`)

Follow [workflow-prompt-template.md](workflow-prompt-template.md). Write
`workflows/<workflow.name>/TEMPLATE.md` using `workflow.sections` as the ordered
section skeleton, in domain terms only (never naming generated skills/agents). If
`workflow.example` is true, also write `example.md` — one fully filled instance.

## Phase 7 — Validate & report

1. Write `<out>/README.md`: bundle title/description, the artifact inventory, and
   **install instructions** (copy `agents/*` → `.claude/agents/`, `skills/*` →
   `.claude/skills/`), plus the workflow entry point if present.
2. Run the deterministic validator:
   ```bash
   python3 <k2s-protocol>/scripts/validate_bundle.py <out>
   ```
   It checks: frontmatter parses; `name` == path; skill descriptions contain
   "Triggers when"; agent descriptions contain "Use when"/"Use after"; agent
   `skills:` resolve to existing skill dirs; intra-bundle markdown links resolve;
   no leftover `TODO`/`<…>`/`PLACEHOLDER` in emitted (non-template) files.
3. Fix any validator errors and re-run until clean.
4. Write `<out>/k2s_report.md`: artifacts generated, web sources used per skill
   (or "offline"), any research gaps, and the final validator result.

---

## Parallel mode notes (Phase 1 chose >3 skills)

- Dispatch one builder subagent per skill. Give each a **self-contained** prompt:
  the skill's manifest entry, the relevant body card text (resolved from
  `knowledge_refs`), the research budget, and the contents of
  [skill-template.md](skill-template.md). Each subagent writes its own
  `skills/<name>/` directory and returns a one-line status + the files it wrote.
- After skill subagents finish, build agents (Phase 4), orchestrator (Phase 5),
  and workflow (Phase 6) in the main context (they are few and need the full skill
  list for cross-references).
- Run Phase 7 once at the end.

## Idempotency & safety

- Generation is additive within `<out>`. If `<out>` already contains a bundle,
  report what would be overwritten and ask before clobbering existing files.
- Never write outside `<out>` except the user's explicitly chosen paths.

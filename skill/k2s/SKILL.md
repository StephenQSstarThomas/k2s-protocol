---
name: k2s
description: >
  Knowledge-to-Skill generator. Turns one structured domain-knowledge markdown
  file (a YAML manifest + knowledge body) into an installable bundle of Claude Code
  skills + agents (+ an optional orchestrator skill and a domain workflow prompt),
  mirroring the ColliderAgent agents/skills structure. Triggers when the user asks
  to "generate skills and agents from this knowledge", "run k2s", "convert this
  domain doc into agents/skills", or invokes `/k2s <input.md>`.
  Do NOT trigger for editing a single existing skill/agent or for running an
  already-generated bundle.
---

# k2s — Knowledge-to-Skill Generator

Convert one domain-knowledge file into a structured, installable bundle of
**skills + agents (+ optional orchestrator + workflow prompt)**. The output mirrors
`/home/shiqiu/ColliderAgent/src` (agents + skills with `references/`/`templates/`),
**without** any cloud-execution/blueprint tier.

## Invocation

```
/k2s <path/to/knowledge.md> [--out <dir>] [--no-research]
```

- `<path/to/knowledge.md>` — the k2s input file (manifest + body). Required.
- `--out <dir>` — output root. Default: `./<bundle.name>/`.
- `--no-research` — disable web enrichment (offline generation).

If the user pasted knowledge inline instead of a path, save it to a temp `.md`
first, then proceed.

## What you produce

```
<bundle.name>/
├── agents/<agent>.md
├── skills/<skill>/SKILL.md (+ references/ + templates/)
├── skills/<orchestrator>/SKILL.md     # if manifest has orchestrator:
├── workflows/<workflow>/TEMPLATE.md + example.md   # if manifest has workflow:
├── README.md            # overview + how to install into .claude/
├── k2s_plan.md          # the resolved plan
└── k2s_report.md        # artifacts + web sources + validation result
```

## How to run it

Follow [references/protocol.md](references/protocol.md) phases 0–7 exactly. The
phase summary:

0. **Load & validate** the manifest against [references/input-schema.md](references/input-schema.md).
   If `skills`/`agents` are missing, infer a draft and STOP for confirmation.
1. **Plan**: write `k2s_plan.md`; pick single-pass (≤3 skills) vs parallel
   subagents (>3 skills).
2. **Research** (unless `--no-research` / `research.enabled: false`): WebSearch/
   WebFetch the manifest's URLs + package names; distill into cited notes.
3. **Emit skills** per [references/skill-template.md](references/skill-template.md).
4. **Emit agents** per [references/agent-template.md](references/agent-template.md).
5. **Emit orchestrator** (if declared) per [references/orchestrator-template.md](references/orchestrator-template.md).
6. **Emit workflow prompt** (if declared) per [references/workflow-prompt-template.md](references/workflow-prompt-template.md).
7. **Validate & report**: write `README.md`, run the validator, fix until clean,
   write `k2s_report.md`.

## Validate every run

After emitting the bundle, you MUST run the deterministic validator and fix all
errors before declaring success:

```bash
python3 <path-to-k2s-protocol>/scripts/validate_bundle.py <out>
```

It checks frontmatter, kebab-case `name`==path, trigger language in descriptions,
agent→skill resolution, cross-link resolution, and placeholder leakage.

## Hard rules

- **Manifest is the contract.** Build exactly the skills/agents it declares
  (or the confirmed inferred draft). Do not invent extra ones.
- **No blueprint/cloud tier.** Skills run their own tooling directly (Bash/CLI).
  If a domain needs remote execution, that is a manual add-on, not k2s output.
- **Skills are descriptive triggers; agents say "Use when…".** Follow the exact
  frontmatter conventions in the template references.
- **Workflow prompts are domain-only** — never name the generated skills/agents.
- **Cite web sources** in `references/*.md` and `k2s_report.md`.
- **Never overwrite an existing bundle** without confirming first.

## Reference Documentation

- [references/protocol.md](references/protocol.md) — full generation algorithm.
- [references/input-schema.md](references/input-schema.md) — manifest + body schema.
- [references/skill-template.md](references/skill-template.md) — skill conventions.
- [references/agent-template.md](references/agent-template.md) — agent conventions.
- [references/orchestrator-template.md](references/orchestrator-template.md) — orchestrator conventions.
- [references/workflow-prompt-template.md](references/workflow-prompt-template.md) — domain task-prompt conventions.

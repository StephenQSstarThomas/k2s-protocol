# k2s — Knowledge-to-Skill Protocol — Design

> Date: 2026-05-24
> Status: Approved (design), implementation in progress

## 1. Problem & Goal

Domain experts hold their knowledge as prose, PDFs, package docs, and worked
examples. Turning that into an automatable agent system (Claude Code subagents +
skills) is manual, slow, and inconsistent.

**Goal.** Define a simple, repeatable protocol — **k2s** — that takes ONE
structured knowledge file and, with Claude Code, deterministically produces an
installable bundle of **skills + agents (+ an optional orchestrator skill)** for
automating a particular domain workflow.

The output mirrors the structure of `/home/shiqiu/ColliderAgent/src`
(agents + skills, with `references/` and `templates/` inside skills) **minus the
Magnus/blueprint cloud-execution tier**, which is physics-specific and explicitly
out of scope.

## 2. Locked Decisions

| Decision | Choice |
|---|---|
| Packaging | Ship **both** a `k2s` Claude Code skill AND a standalone paste-able generation prompt. They share one protocol text. |
| Output stack | **agents + skills + optional orchestrator skill**. No blueprints / no cloud-execution backend tier. |
| Web research | **Default ON**: fetch official docs/examples from URLs + package names, distill into `references/*.md` with source citations. Toggleable off. |
| Input format | One markdown file = small **YAML manifest header** (the contract) + **markdown knowledge body** (the content source). |
| Execution strategy | **Hybrid**: manifest is the contract; single-pass for ≤3 skills, parallel builder subagents for >3, plus a validator pass. |

## 3. Deliverables (repo layout)

```
k2s-protocol/
├── README.md                         # what k2s is + 60-second quickstart
├── skill/k2s/
│   ├── SKILL.md                      # the generator, invokable as /k2s
│   └── references/
│       ├── protocol.md               # generation algorithm (phases 0–7)
│       ├── input-schema.md           # manifest + body schema, field-by-field
│       ├── skill-template.md         # SKILL.md / references/ / templates/ conventions
│       ├── agent-template.md         # agent .md frontmatter + I/O-contract conventions
│       ├── orchestrator-template.md  # pipeline-orchestrator skill conventions
│       └── workflow-prompt-template.md # domain task-prompt pattern (paper-reproduction style)
├── prompt/k2s-generation-prompt.md   # standalone paste-able copy of the protocol
├── scripts/validate_bundle.py        # deterministic bundle validator (Phase 7 + user-runnable)
├── templates/knowledge-input.template.md  # the fill-in-the-blanks input authors copy
└── example/
    ├── domain_knowledge_agent_skills.md   # canonical input sample (with manifest header)
    └── generated-collider/                # worked output proving the round-trip
```

The skill's `SKILL.md` is the canonical protocol; `prompt/k2s-generation-prompt.md`
is a self-contained copy (inlines the templates) so the protocol works with no
skill installed.

## 4. Input format

A single markdown file: a YAML front-matter **manifest** (the contract — what to
build) followed by a markdown **knowledge body** (the content source — what to
put in). Required manifest fields are minimal; anything omitted is **inferred**
from the body's "Suggested Skills/Agents" section and shown for confirmation
(HITL gate) before building.

```yaml
---
k2s_version: 1
bundle: { name: collider-agent, title: Collider Physics Agent, domain: HEP phenomenology }
research: { enabled: true, max_sources_per_skill: 5 }
skills:
  - name: feynrules-model-generator
    summary: Generate a FeynRules .fr file from a LaTeX Lagrangian
    triggers: ["user provides a Lagrangian", "convert to .fr"]
    knowledge_refs: ["#1-feynrules"]   # anchors into the markdown body
    execution: llm                      # llm | cli | mixed  (no cloud backend)
    references: true
    templates: ["skeleton.fr"]
agents:
  - name: model-generator
    use_when: "user provides a Lagrangian and needs a model"
    skills: [feynrules-model-generator]
orchestrator: { name: pheno-pipeline-orchestrator, pipeline: [model-generator, collider-simulator] }
workflow:    { name: paper-reproduction, sections: [Target, Model, Process, Analysis, Output] }
---
```

The body keeps the style of the existing `domain_knowledge_agent_skills.md`:
Package Knowledge Cards + reusable "范式" templates + a Suggested Skills section,
with `## ` anchors that `knowledge_refs` point to.

## 5. Generation protocol (phases)

- **Phase 0 — Load & validate.** Parse manifest; validate (kebab-case names,
  `agent.skills` ⊆ declared skills, no dupes, anchors resolve). No manifest →
  infer a draft from the body → show for confirmation.
- **Phase 1 — Plan.** Emit `k2s_plan.md` (target tree + artifact list). Choose
  execution mode by skill count (≤3 single-pass; >3 parallel subagents).
- **Phase 2 — Research** (if `research.enabled`). Per skill: WebSearch/WebFetch
  the `knowledge_refs` URLs + package names; distill official docs/examples/
  gotchas into notes **with source citations**.
- **Phase 3 — Emit skills.** `skills/<name>/SKILL.md` (Overview + execution note
  → Workflow steps with fenced commands + parameter tables → Output Paths → Key
  Conventions → Examples → Reference/Template links) + `references/*.md` (cited)
  + `templates/*`.
- **Phase 4 — Emit agents.** `agents/<name>.md`: frontmatter (`name`,
  `description` with embedded **"Use when…"**, `tools`, `model: inherit`,
  `skills:` list) + body (Input You Expect → Workflow → Output Requirements with
  the detailed-progress-file + concise-return contract).
- **Phase 5 — Emit orchestrator** (if declared). A skill that sequences agents
  via `progress/<run_label>/stepN_*.md` + `run_manifest.yaml`, with Rules and
  Separation-of-Concerns.
- **Phase 6 — Emit workflow prompt** (if declared). `workflows/<name>/TEMPLATE.md`
  — a domain-level task prompt (e.g. Target→Model→Process→Analysis→Output)
  written purely in domain terms, **never naming the generated skills/agents**,
  plus one filled example.
- **Phase 7 — Validate & report.** Run `scripts/validate_bundle.py`; write
  `k2s_report.md` listing artifacts + web sources + validation results.

## 6. Generated bundle layout

```
<bundle.name>/
├── agents/<agent>.md
├── skills/<skill>/SKILL.md (+ references/ + templates/)
├── skills/<orchestrator>/SKILL.md
├── workflows/<workflow>/TEMPLATE.md + example.md
├── README.md          # overview + how to install into .claude/agents & .claude/skills
└── k2s_report.md
```

## 7. Conventions baked into templates (from ColliderAgent deep-read)

- Names **kebab-case**; file/dir stem == frontmatter `name`. Agents = role nouns;
  skills = tool/verb-nouns.
- Skill `description`: `"<what it does>. Triggers when <conditions>…"` (+ optional
  "Do NOT trigger…").
- Agent `description`: identity + what it handles + **"Use when/after…"** trigger;
  `tools` is an inline comma list; `model: inherit`; `skills:` is a YAML list
  (omittable for pure-code agents).
- Three-tier split: **thin agents** (coordinate) → **portable skills** (workflow +
  commands + conventions) → **references** (encyclopedic, cited) + **templates**
  (copyable, with TODO markers). No blueprint tier.
- Agent I/O contract: each agent writes a **detailed** progress file and returns
  **only a concise** summary; the orchestrator passes paths/scheduling, not
  parsed results.

## 8. Verification strategy

1. `scripts/validate_bundle.py` checks structure/frontmatter/links/placeholders.
2. **Round-trip:** generate `example/generated-collider/` from the example input
   by following the protocol, then run the validator on it → must pass clean.
3. All YAML frontmatter across deliverables must parse.
4. All intra-bundle markdown cross-links must resolve.

## 9. Out of scope (YAGNI)

- Magnus / cloud blueprints / `scripts/` remote entry points.
- A bespoke parser binary (the protocol is executed by Claude Code; the only
  script is the deterministic validator).
- Non-markdown / non-YAML input formats.

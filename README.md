# k2s — Knowledge-to-Skill Protocol

Turn **one structured domain-knowledge file** into an installable bundle of Claude
Code **skills + agents** (plus an optional orchestrator skill and a domain workflow
prompt). The output mirrors a clean agent/skills repo (e.g. `ColliderAgent/src`) —
thin **agents** that coordinate, portable **skills** with `references/` +
`templates/`, and an optional **orchestrator** — so a domain expert can automate a
workflow without hand-writing the scaffolding.

There is **no cloud/blueprint tier**: generated skills run their own tooling
directly via Bash/CLI.

## 60-second quickstart

1. **Copy the input template** and fill in your domain knowledge:
   ```bash
   cp templates/knowledge-input.template.md my-knowledge.md
   # edit my-knowledge.md: the YAML manifest header + your knowledge cards
   ```
2. **Generate the bundle.** Either:
   - **With the skill** (if installed): `/k2s my-knowledge.md`
   - **Without the skill**: paste `prompt/k2s-generation-prompt.md` into a Claude
     Code session, then say: *"Using the k2s protocol above, generate the bundle
     from `my-knowledge.md`."*
3. **Validate** the result:
   ```bash
   python3 scripts/validate_bundle.py ./<bundle-name>
   ```
4. **Install** the generated bundle: copy `agents/*` into `.claude/agents/` and
   `skills/*` into `.claude/skills/` (global `~/.claude/` or a project-local
   `.claude/`).

## Input = manifest + body

One markdown file:
- a small **YAML manifest** header — the *contract* (which skills/agents/
  orchestrator/workflow to build);
- a markdown **knowledge body** — the *content source* (package knowledge cards).

Anything you omit from the manifest is **inferred** from the body and shown for
your confirmation before any files are written. Full field reference:
[`skill/k2s/references/input-schema.md`](skill/k2s/references/input-schema.md).

## What gets generated

```
<bundle.name>/
├── agents/<agent>.md                         # thin coordinators (frontmatter + I/O contract)
├── skills/<skill>/SKILL.md (+ references/ + templates/)
├── skills/<orchestrator>/SKILL.md            # if manifest declares an orchestrator
├── workflows/<workflow>/TEMPLATE.md + example.md   # if manifest declares a workflow
├── README.md                                 # overview + install instructions
├── k2s_plan.md                               # the resolved plan
└── k2s_report.md                             # artifacts + cited web sources + validation
```

The optional **workflow prompt** is the domain-level task spec a user pastes to
*drive* the generated bundle — written purely in domain terms, never naming the
generated skills/agents.

## How it works (protocol phases)

0. Load & validate the manifest (infer a draft if skills/agents are omitted).
1. Plan; pick single-pass (≤3 skills) vs parallel builder subagents (>3).
2. Research (default on): fetch + distill official docs into cited `references/`.
3–6. Emit skills, agents, orchestrator, and workflow prompt.
7. Validate with `scripts/validate_bundle.py` and write the report.

Full algorithm: [`skill/k2s/references/protocol.md`](skill/k2s/references/protocol.md).

## Repository layout

```
k2s-protocol/
├── README.md                         # this file
├── skill/k2s/                        # the /k2s skill (SKILL.md + references/)
├── prompt/k2s-generation-prompt.md   # standalone paste-able protocol (no skill needed)
├── scripts/validate_bundle.py        # deterministic bundle validator
├── templates/knowledge-input.template.md  # copy this to author an input
├── example/
│   ├── domain_knowledge_agent_skills.md   # a real input (manifest + body)
│   └── generated-collider/                # the bundle produced from it (validated)
└── docs/superpowers/specs/           # design spec
```

## Conventions (baked into the templates)

- Names are **kebab-case**; a file/dir stem equals its frontmatter `name`. Agents
  are role nouns; skills are tool/verb nouns.
- Skill `description`: `"<what it does>. Triggers when …"`. Agent `description`:
  identity + **"Use when/after …"**.
- Three tiers: thin **agents** → portable **skills** → **references**
  (encyclopedic, cited) + **templates** (copyable, with TODO markers).

## Worked example

[`example/domain_knowledge_agent_skills.md`](example/domain_knowledge_agent_skills.md)
(a collider-physics knowledge file) generates
[`example/generated-collider/`](example/generated-collider/) — 2 skills, 2 agents,
1 orchestrator, and a paper-reproduction workflow. It passes
`python3 scripts/validate_bundle.py example/generated-collider`.

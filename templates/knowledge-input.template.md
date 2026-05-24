---
# ── k2s manifest (the contract: what to build) ───────────────────────────────
# Required: k2s_version, bundle.name, and at least one skills[] entry.
# Anything you omit is inferred from the body and shown for confirmation.
k2s_version: 1

bundle:
  name: my-bundle                 # REQUIRED. kebab-case. becomes the output dir name.
  title: My Bundle                # optional. human title.
  domain: <one phrase>            # optional. steers research + wording.
  description: <one sentence — what this bundle automates>   # optional.

research:
  enabled: true                   # set false (or pass --no-research) for offline.
  max_sources_per_skill: 5
  # allow_domains: [docs.example.com]   # optional allow-list.

skills:
  - name: example-runner          # REQUIRED. kebab-case. == skill directory name.
    summary: <one line — what this skill does>     # REQUIRED.
    triggers:                     # optional. when it should fire.
      - "<natural-language condition>"
    # do_not_trigger:
    #   - "<over-fire guard condition>"
    knowledge_refs:               # optional. body anchors and/or URLs to research.
      - "#example-tool"           # → the "## Example Tool" heading below.
      # - "https://example.com/docs"
    execution: cli                # llm | cli | mixed
    references: true              # emit references/*.md from body + research.
    # templates:                  # optional copyable starter files.
    #   - starter.conf
    # inputs:  ["<what the skill needs>"]
    # outputs: ["<paths/artifacts it produces>"]

# ── agents (optional) ─────────────────────────────────────────────────────────
# agents:
#   - name: example-agent
#     role: <one-line persona>
#     use_when: "<when to use this agent>"     # REQUIRED per agent.
#     tools: [Read, Write, Edit, Bash, Glob, Grep]
#     model: inherit
#     skills: [example-runner]                  # ⊆ declared skills.

# ── orchestrator (optional) ───────────────────────────────────────────────────
# orchestrator:
#   name: example-pipeline-orchestrator
#   summary: Orchestrate the full pipeline
#   pipeline: [example-agent]                   # ordered; ⊆ declared agents.
#   incremental: true

# ── workflow prompt (optional) ────────────────────────────────────────────────
# workflow:
#   name: example-task
#   sections: [Target, Inputs, Process, Analysis, Output]
#   example: true
---

# Knowledge Body

> Write your domain knowledge below as Package Knowledge Cards. Add a `## ` heading
> per tool/package; reference it from a skill's `knowledge_refs` using its slug
> (lowercase, spaces→`-`), e.g. `## Example Tool` → `#example-tool`.

## Example Tool

### Basics
- Official site: <url>
- Download: <url>
- Docs / Wiki: <url>
- Issues / questions: <url>

### Function
- Input: <…>
- Output: <…>
- Typical use: <…>
- Upstream/downstream tools: <…>

### Program form
- CLI / library / notebook / package: <…>
- Main entry command: `<command>`

### Examples
- Minimal: <…>
- Detailed / official: <url or snippet>
- In-repo: <path>

### Install
1. <…>

### Run flow
1. <…>
2. <…>

### Important files
- `<path>`: <purpose>

### Gotchas
- <…>

---

## Suggested Skills

> Optional. If you leave the manifest's `skills`/`agents` mostly empty, list the
> skills/agents you want here and the generator will propose a draft manifest for
> your confirmation.

- **<skill name>** — Trigger: <when>. Inputs: <…>. Procedure: <steps>. Output: <…>.

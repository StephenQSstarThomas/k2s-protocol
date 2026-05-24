# Agent Template & Conventions

How to generate one `agents/<name>.md` file. Faithful to the ColliderAgent agent
format. Agents are **thin coordinators**: they declare tools + allowed skills,
define an I/O contract, and keep almost no domain knowledge (that lives in skills).

## Frontmatter

```yaml
---
name: <kebab-name>          # MUST equal the filename stem
description: >
  <One-line identity.> <What it handles, optionally enumerating sub-steps
  as (1) … (2) ….> Use when/after <trigger condition>.
tools: Read, Write, Edit, Bash, Glob, Grep   # inline comma list, NOT a YAML array
model: inherit
skills:                     # YAML list; OMIT this key entirely for pure-code agents
  - <skill-1>
  - <skill-2>
---
```

Rules:
- `name` is kebab-case and equals the filename stem.
- `description` is a folded block scalar (`>`), 2–3 sentences: (1) identity, (2)
  what it handles, (3) an explicit trigger clause beginning with **"Use when …"**
  or **"Use after …"**. The trigger maps from `agents[].use_when`.
- `tools` is the **inline comma-separated** form (not `[a, b]` and not a block
  list). Default: `Read, Write, Edit, Bash, Glob, Grep`.
- `model: inherit` unless the manifest overrides.
- `skills:` is a YAML block list of skill names this agent may use. Omit the key
  for agents that use no skills.

## Body (section order)

1. `# <Title Case Name> Agent` — H1.
2. One-line persona sentence: "You are a <role> specializing in <domain>."
3. **One of:**
   - `## Input You Expect` — bullet list of what the orchestrator/caller passes
     in. End with the fallback line: *"If any information is missing, check the
     Step N progress file path provided by the main agent for details from the
     previous step."*
   - `## Your Responsibilities` (use for multi-skill agents) — numbered list that
     names which skill handles each responsibility, e.g. *"**Generate .fr file**
     from the LaTeX Lagrangian (using `feynrules-model-generator` skill)"*.
4. `## Workflow` — numbered `### Step N: …`. Steps reference skills by name
   ("Follow the `<skill>` skill workflow") and may invoke CLI tools directly.
   Include a `**Retry policy**:` callout if the work has bounded retries.
5. `## Output Requirements` — the two mandated outputs, phrased exactly:
   - *"When finished, write a **detailed summary** to the progress file path
     specified by the main agent (default: `<progress_file>`) containing:"* +
     bullet list of everything the detailed file must hold.
   - *"Return to the main agent **ONLY a concise summary**:"* + a short bullet
     list (status, key paths, key results, path-to-detailed-file).

Keep agents short (≈60–95 lines). If an agent is growing long, the domain depth
belongs in a skill instead.

## Naming

- Agent names are role nouns: `model-generator`, `collider-simulator`,
  `event-analyzer`, `pheno-analyzer`.

## Worked snippet (the canonical shape)

```markdown
---
name: collider-simulator
description: >
  Monte Carlo event generation agent. Compiles a process and generates events
  with optional parton shower and detector simulation. Use after a model is ready
  and the user wants to run event generation.
tools: Read, Write, Edit, Bash, Glob, Grep
model: inherit
skills:
  - madgraph-simulator
---

# Collider Simulator Agent

You are a Monte Carlo event generation specialist.

## Input You Expect
- Model directory path
- Process definition
- Collider settings (energy, number of events)

If any information is missing, check the Step 1 progress file path provided by the
main agent for details from the previous step.

## Workflow
### Step 1: Compile the process
- Follow the `madgraph-simulator` skill workflow.

## Output Requirements
When finished, write a detailed summary to the progress file path specified by the
main agent (default: `progress/step2_events.md`) containing:
- Compilation status and process directory path
- Per-run cross sections, event counts, and event file paths

Return to the main agent ONLY a concise summary:
- Status (success/failure)
- Output directory path
- Event file paths
- Path to detailed summary file
```

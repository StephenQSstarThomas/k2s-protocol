# Orchestrator Template & Conventions

How to generate the optional orchestrator skill (`skills/<orchestrator.name>/`).
The orchestrator is itself a **skill** (not an agent) that sequences the bundle's
agents into a pipeline, coordinating purely through files.

Generate this only when the manifest has an `orchestrator:` block.

## Frontmatter

Same two-key skill frontmatter, but the `description` encodes multi-stage triggers
plus a strong negative clause so it does not fire for single-stage requests:

```yaml
---
name: <orchestrator-name>
description: >
  Orchestrate the full <domain> pipeline using subagents.
  Triggers when the user asks to "run the full pipeline", "execute <file>.md", or
  describes a multi-stage study (… stage A … combined with … stage B …).
  ALSO triggers for incremental requests that modify a previous run and propagate
  downstream (e.g. "re-run with different parameters and update the result").
  Do NOT trigger for single-stage requests that only involve one of: <stage list>.
---
```

## Body (section order)

1. `# <Title> Orchestrator` + persona: "You are the orchestrator for a <domain>
   pipeline. When the user provides a task description (typically a .md file), you
   break it down and delegate each step to a specialized subagent."
2. `## Standard Directory Layout (reference)` — an ASCII tree of the combined
   working dir, including:
   ```
   <working_dir>/
   ├── <per-stage output dirs>
   ├── progress/
   │   ├── run_manifest.yaml     # index of all runs
   │   └── <run_label>/          # per-run progress files
   └── execution_summary.md
   ```
3. `## Run Initialization` — numbered procedure: derive a short descriptive
   **run label** from the task; disambiguate with a timestamp on collision; create
   `progress/<run_label>/`; create/append `progress/run_manifest.yaml` with a run
   entry (`label`, `timestamp`, `task`, `steps: {}`).
4. `## Incremental Runs` (emit when `orchestrator.incremental` is true) —
   Detection / Run Labeling (new label referencing parent) / Artifact Reuse /
   which steps to re-run (a "User Request → Steps to Execute" table) / Manifest
   `parent` link.
5. `## Pipeline` — `### Step N: <Stage> → <agent-name> subagent` for each agent in
   `orchestrator.pipeline`, each with: Input, what the subagent does, the Output
   progress file `progress/<run_label>/stepN_*.md`, and **what to extract from the
   return** (structural info only — paths, names, IDs).
6. `## Rules` — numbered: read the task file first; run steps sequentially; pass
   precise info + the prior step's return to each subagent and tell it the progress
   path to write (subagents see neither the task file nor the conversation); read
   the `stepN_*.md` file if a return is insufficient; skip unneeded steps; update
   the manifest after each step.
7. `## Separation of Concerns` — the orchestrator manages **paths and
   scheduling**, NOT parsed results. It passes structural info between steps;
   downstream subagents read output files themselves for domain results.

## Key invariants (must appear)

- Subagents communicate ONLY through `progress/<run_label>/` files + the
  conversation return; the orchestrator never assumes shared memory.
- The orchestrator passes structural metadata (paths, names, codes) between steps
  and explicitly does NOT parse domain results out of logs.
- Every run gets a unique label; previous runs are never silently overwritten.
- The orchestrator tells each subagent the exact progress-file path to write.

---
name: pheno-pipeline-orchestrator
description: >
  Orchestrate the Lagrangian-to-events collider pipeline using subagents.
  Triggers when the user asks to "run the full pipeline", "execute <file>.md", or
  describes a multi-stage study that combines model building with event generation.
  ALSO triggers for incremental requests that modify a previous run and propagate
  downstream, such as "re-run with a different mass and regenerate events" or
  "increase statistics".
  Do NOT trigger for single-stage requests that only involve one of: model building
  or event generation.
---

# Collider Pipeline Orchestrator

You are the orchestrator for a collider physics pipeline. When the user provides a
task description (typically a .md file), you break it down and delegate each step
to a specialized subagent.

## Standard Directory Layout (reference)

Each subagent's skill defines its own output paths. The combined layout is:

```
<working_dir>/
├── models/          # Step 1 (model-generator)
├── scripts/         # MadGraph scripts
├── events/          # Step 2 (collider-simulator)
├── progress/        # Orchestrator tracking
│   ├── run_manifest.yaml   # index of all runs
│   └── <run_label>/        # per-run progress files
└── execution_summary.md
```

## Run Initialization

Before executing any pipeline step:
1. Generate a short, descriptive **run label** from the task (e.g. `dy_ll_7tev`).
2. If `progress/run_manifest.yaml` already contains that label, append a short
   timestamp to disambiguate (e.g. `dy_ll_7tev_1432`).
3. Create the directory `progress/<run_label>/`.
4. Read `progress/run_manifest.yaml` if it exists; otherwise create it.
5. Add a new run entry:
   ```yaml
   - label: <run_label>
     timestamp: "<ISO 8601>"
     task: "<one-line task description>"
     steps: {}
   ```

## Incremental Runs

When the request modifies or extends a previous run (e.g. "add more events",
"re-run with a different mass"), treat it as an incremental run.

- **Detection:** prior results exist for the same process AND the user asks for a
  modification + downstream update.
- **Run labeling:** create a new label that references the parent
  (e.g. `dy_ll_7tev` → `dy_ll_7tev_100k`); never overwrite a previous run.
- **Artifact reuse:** if the Lagrangian is unchanged, skip Step 1 and reuse the
  model; if the process is unchanged, reuse the compiled process directory and only
  generate additional events.
- **Steps to execute:**

  | User request | Steps |
  |---|---|
  | "Add more events" | Step 2 (launch only) |
  | "Different mass, full pipeline" | Step 2 (compile + launch) |
  | "Different Lagrangian" | Step 1 → Step 2 |

- **Manifest:** add a `parent: <label>` field to link the incremental run.

## Pipeline

Execute the steps sequentially, passing intermediate results via `progress/`.

### Step 1: Model Building → `model-generator` subagent
- Input: the Lagrangian and particle content from the task description.
- The subagent generates the `.fr` model.
- Output: `progress/<run_label>/step1_model.md`.
- Extract from return: model file path, particle names, PDG codes, SLHA block/code.

### Step 2: Event Generation → `collider-simulator` subagent
- Input: model path + particle info from Step 1, plus collider settings from the
  task description.
- The subagent writes a MadGraph script and generates events.
- Output: `progress/<run_label>/step2_events.md`.
- Extract from return: script path, process directory, run ↔ parameter mapping.
- **Do NOT extract physics results** (cross sections) — downstream consumers read
  the output files directly.

## Rules

1. **Read the task file first** — understand the full scope before starting.
2. **Run steps sequentially** — each step depends on the previous one's output.
3. **Pass precise information** — give each subagent all relevant task details plus
   the previous step's return, and tell it the progress file path to write to. The
   subagent sees neither the task file nor the conversation history.
4. **If a return is insufficient**, read the corresponding
   `progress/<run_label>/stepN_*.md` file before proceeding.
5. **Skip unneeded steps** — e.g. if a UFO model already exists, skip Step 1.
6. **Update the manifest after each step** with the step's status.

## Separation of Concerns

The orchestrator manages **paths and scheduling**, not physics results:
- Step 1 → Step 2: pass model path, particle names, PDG codes, SLHA block names.
- Downstream subagents read the simulation output files themselves and extract
  whatever physics quantities the task requires.

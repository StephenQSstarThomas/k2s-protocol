---
name: madgraph-simulator
description: Run MadGraph5_aMC@NLO event generation from a process script, with optional Pythia8 parton shower and Delphes detector simulation. Triggers when the user wants to generate Monte Carlo events, simulate a collider process, or run MadGraph. Do NOT trigger for model building or for pure post-processing of existing events.
---

# MadGraph Simulator

## Overview

This skill drives MadGraph5_aMC@NLO to compile a physics process and generate
Monte Carlo events, optionally adding a Pythia8 parton shower and a Delphes
detector simulation. It runs the `mg5_aMC` command-line tool locally via Bash.
It expects a UFO model (from the model-building step) and produces LHE/HepMC/ROOT
event files consumed by the analysis step.

## Workflow

### Step 1: Write the MadGraph script
Create a script `scripts/<process>.mg5` containing the run commands:

```text
import model <ufo_model_dir>
generate <process>
output events/<process_label>
launch
```

| Field | Required | Description |
|---|---|---|
| `<ufo_model_dir>` | yes | path to the UFO model directory |
| `<process>` | yes | process string, e.g. `p p > e+ e-` |
| `<process_label>` | yes | output project directory name |

### Step 2: Set parameters via launch commands
Inside the `launch` block, enable showering/detector and set physics parameters:

```text
shower=Pythia8
detector=Delphes
done
set <block> <code> <value>
set nevents 10000
set ebeam1 7000
set ebeam2 7000
done
```

| Command | Required | Description |
|---|---|---|
| `shower=Pythia8` | no | enable parton shower |
| `detector=Delphes` | no | enable detector simulation |
| `set <block> <code> <value>` | no | set a param_card entry (from the UFO SLHA block/code) |
| `set nevents N` | yes | number of events to generate |
| `set ebeam1/2 E` | yes | beam energies in GeV (√s/2 each) |

**CRITICAL:** the `launch` interaction is a state machine — use exactly the right
number of `done` commands (one to close the shower/detector menu, one to close the
param/run-card menu). See
[references/madgraph_reference.md](references/madgraph_reference.md).

### Step 3: Run MadGraph
```bash
mg5_aMC scripts/<process>.mg5
```

### Step 4: Verify output
Confirm event files exist and record the cross section for each run.

## Output Paths

All paths are relative to the working directory.

| Path | Meaning |
|---|---|
| `events/<process_label>/Cards/proc_card_mg5.dat` | process + output settings |
| `events/<process_label>/Cards/param_card.dat` | model parameters (masses, couplings) |
| `events/<process_label>/Cards/run_card.dat` | collider settings and cuts |
| `events/<process_label>/Events/run_XX/unweighted_events.lhe.gz` | generated events |
| `events/<process_label>/Events/run_XX/run_XX_tag_1_banner.txt` | run metadata |

## Key Conventions

- **One run per parameter point.** For a mass/energy scan, generate one
  `run_XX` per point and record the run ↔ parameter mapping.
- **Set parameters from the UFO**, using the SLHA block/code reported by the model
  step — do not guess block names.
- **`param_card_default.dat` / `run_card_default.dat` are backups** and are
  normally inactive; edit the non-default cards.

## Examples

Drell-Yan dilepton at 7 TeV with shower, 50k events:

```text
import model models/SM_UFO
generate p p > e+ e-
output events/dy_ll_7tev
launch
shower=Pythia8
done
set nevents 50000
set ebeam1 3500
set ebeam2 3500
done
```

## Reference Documentation

- [references/madgraph_reference.md](references/madgraph_reference.md) — install,
  the `launch` state machine, important files, and Pythia/Delphes setup.

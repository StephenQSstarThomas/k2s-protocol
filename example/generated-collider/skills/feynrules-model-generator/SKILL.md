---
name: feynrules-model-generator
description: Generate FeynRules .fr model files from LaTeX Lagrangian descriptions. Triggers when the user provides a Lagrangian in LaTeX notation and wants it converted to a FeynRules model file for particle physics simulations. Do NOT trigger when the user only wants to run an existing UFO model.
---

# FeynRules Model Generator

## Overview

This skill converts a LaTeX Lagrangian into a complete FeynRules `.fr` model file
that defines a Beyond-the-Standard-Model (BSM) extension. The output `.fr` file is
consumed downstream by model validation and UFO generation, which in turn feed
MadGraph5 event generation.

This is a **pure LLM generation task** — no shell execution is involved. Work
through the steps one at a time: copy the skeleton first, then edit each section
incrementally rather than writing the whole file in one shot.

## Workflow

### Step 1: Analyze the Lagrangian
- Identify every new field (scalar, fermion, vector) and its quantum numbers.
- Identify each coupling constant and its chirality structure (left/right
  projectors `P_L`, `P_R`).
- Determine whether the Lagrangian contains "+ h.c." (controls Hermitian
  conjugation).

### Step 2: Map physics notation to FeynRules conventions
- Use FeynRules' built-in SM symbols: `ee` (EM coupling), `gw` (SU(2)_L), `gs`
  (SU(3)_C), `g1` (U(1)_Y), `sw`/`cw` (Weinberg angle).
- Standard field symbols come from the bundled `SM.fr`: leptons `l[sp, ii]`,
  up-quarks `uq[sp, ii, cc]`, down-quarks `dq[sp, ii, cc]` (note the extra color
  index `cc` on quarks). See
  [references/feynrules_syntax.md](references/feynrules_syntax.md) for the symbol
  table.
- Use `ProjM[sp1, sp2]` for `P_L` and `ProjP[sp1, sp2]` for `P_R`.

### Step 3: Create the .fr file from the skeleton
Copy [templates/skeleton.fr](templates/skeleton.fr) into `models/<Model>.fr`
(e.g. `models/ScalarS.fr`). Fill in `M$ModelName` and `M$Information`, then add any
index definitions your fields need.

### Step 4: Define particle classes
Edit `M$ClassesDescription`. For each BSM particle pick the correct class
(`S[]` scalar, `F[]` fermion, `V[]` vector, `T[]` tensor) with its mass, width,
spin, and charge attributes.

### Step 5: Define parameters
Edit `M$Parameters`. For each new coupling set `ParameterType -> External` with a
`BlockName`, `OrderBlock`, and `Value`, and include `InteractionOrder -> {NP, 1}`.
Do NOT add `Mass`/`Width` symbols here — they belong to the particle class.

### Step 6: Write the Lagrangian
Write each interaction term as a Mathematica assignment, e.g.

```mathematica
LSL := -1/Sqrt[2] * H0 * ( lbar[sp1, ii].l[sp2, jj] ) *
  (YLLe[ii, jj]*ProjM[sp1, sp2] + YLRe[ii, jj]*ProjP[sp1, sp2]);
```

If the Lagrangian has "+ h.c.", use the temporary pattern
`Ltmp := ...; L := Ltmp + HC[Ltmp];`. If there is no "+ h.c.", write the term
directly without `HC[]`.

## Output Paths

All paths are relative to the working directory.

| Path | Meaning |
|---|---|
| `models/<Model>.fr` | the generated FeynRules model file |
| `models/<Model>_UFO/` | UFO directory produced later by the UFO step |

## Key Conventions

- **Do NOT regenerate the SM** — only write the BSM extension.
- **BSM class names must be ≥ 2 characters** (e.g. `H0`, `Zp`, `N1`).
- **Use explicit `*`** for multiplication, never implicit juxtaposition.
- **Quarks carry a color index** `cc`; leptons do not.
- **`HC[]` only when "+ h.c." is present** in the source Lagrangian.
- **WARNING:** if a BSM particle decays, give it a real `Width` (external or
  `Internal`), not `Width -> 0` — a zero width tells MG5 the particle is stable.

## Examples

Charged-lepton interaction term with left/right couplings:

```mathematica
LSL := -1/Sqrt[2] * H0 * ( lbar[sp1, ii].l[sp2, jj] ) *
  (YLLe[ii, jj]*ProjM[sp1, sp2] + YLRe[ii, jj]*ProjP[sp1, sp2]);
```

Up-quark term (note the shared color index `cc`):

```mathematica
LSQu := -1/Sqrt[2] * H0 * ( uqbar[sp1, ii, cc].uq[sp2, jj, cc] ) *
  (YQLu[ii, jj]*ProjM[sp1, sp2] + YQRu[ii, jj]*ProjP[sp1, sp2]);
```

## Reference Documentation

- [references/feynrules_syntax.md](references/feynrules_syntax.md) — `.fr` file
  structure, symbol conventions, and the projector/HC rules.

## Templates

- [templates/skeleton.fr](templates/skeleton.fr) — copyable starting point for a
  BSM `.fr` file with all required sections and TODO markers.

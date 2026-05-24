# Paper Reproduction — Task Prompt

> Fill every placeholder. Paste this file into a fresh session in a clean working
> directory. The pipeline runs model building → event generation and writes outputs
> to the working directory. Describe the physics only — do not name any tool, skill,
> or agent.

# 1. Target

Reproduce figure N of the paper: state the single quantity to plot and against
what (e.g. "the cross section of `process` as a function of √s").

# 2. Model

## 2.1 Lagrangian

$$ <LaTeX Lagrangian> $$

- `<symbol>`: meaning, indices, role
- `<symbol>`: meaning, indices, role

## 2.2 Parameters

- Free parameters: `<param = value>`
- Fixed parameters: `<param = value>`

# 3. Collider Process

## 3.1 Process

$$ <process string, e.g. p p > e+ e-> $$

## 3.2 Simulation settings

- Collider energy √s: value(s)
- Number of events per point: value
- Parton shower / detector: state if required
- Generation-level cuts: list

## 3.3 Runs

Decompose a scan or multiple scenarios into named runs:

- Run 1: axis value + per-run settings
- Run 2: axis value + per-run settings

# 4. Analysis

**step 1**: extract the quantity (e.g. read the cross section per run).
**step 2**: transform/normalize as needed (give explicit formulas).
**step 3**: produce the figure.

# 5. Output

- x-axis: label, range, scale (linear/log)
- y-axis: label, range, scale (linear/log)
- style: line color(s), line style(s), legend, title

> The output spec above is the acceptance criterion: success means the produced
> figure matches figure N of the paper and conforms to this spec.

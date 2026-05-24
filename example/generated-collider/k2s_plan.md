# k2s Plan — collider-agent

## Resolved manifest

- bundle: `collider-agent` — Collider Physics Agent (HEP phenomenology)
- research: enabled, max 5 sources/skill (this example used body-grounded sources)
- skills (2): `feynrules-model-generator` (llm), `madgraph-simulator` (cli)
- agents (2): `model-generator` → [feynrules-model-generator];
  `collider-simulator` → [madgraph-simulator]
- orchestrator: `pheno-pipeline-orchestrator`, pipeline
  [model-generator → collider-simulator], incremental enabled
- workflow: `paper-reproduction` (Target, Model, Process, Analysis, Output) + example

## Execution mode

2 skills ≤ 3 → **single-pass** (build inline, no parallel subagents).

## Target tree

```
collider-agent/
├── agents/model-generator.md
├── agents/collider-simulator.md
├── skills/feynrules-model-generator/SKILL.md (+ references/ + templates/skeleton.fr)
├── skills/madgraph-simulator/SKILL.md (+ references/)
├── skills/pheno-pipeline-orchestrator/SKILL.md
├── workflows/paper-reproduction/TEMPLATE.md + example.md
├── README.md
└── k2s_report.md
```

## Research plan

- feynrules-model-generator: body anchor `#1-feynrules` + FeynRules wiki.
- madgraph-simulator: body anchor `#2-madgraph` + MadGraph wiki.

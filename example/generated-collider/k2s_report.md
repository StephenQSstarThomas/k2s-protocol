# k2s Report — collider-agent

## Artifacts generated

| Type | Path |
|---|---|
| agent | `agents/model-generator.md` |
| agent | `agents/collider-simulator.md` |
| skill | `skills/feynrules-model-generator/` (SKILL.md, references/, templates/) |
| skill | `skills/madgraph-simulator/` (SKILL.md, references/) |
| orchestrator | `skills/pheno-pipeline-orchestrator/SKILL.md` |
| workflow | `workflows/paper-reproduction/TEMPLATE.md`, `example.md` |
| meta | `README.md`, `k2s_plan.md`, `k2s_report.md` |

## Web sources per skill

- **feynrules-model-generator** — body-grounded (offline). Sources cited:
  FeynRules wiki (https://feynrules.irmp.ucl.ac.be/) and the project knowledge
  body section "1. FeynRules".
- **madgraph-simulator** — body-grounded (offline). Sources cited: MadGraph wiki
  (https://cp3.irmp.ucl.ac.be/projects/madgraph/) and the project knowledge body
  section "2. MadGraph".

## Research gaps

- This worked example was generated offline from the knowledge body's content and
  the official URLs it already contains; no live fetch was performed. A normal run
  with `research.enabled: true` would additionally fetch and distill those pages.

## Validation result

Run `python3 scripts/validate_bundle.py example/generated-collider` from the
k2s-protocol root. Expected: `OK: bundle valid (3 skills).`

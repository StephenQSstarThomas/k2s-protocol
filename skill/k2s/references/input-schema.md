# k2s Input Schema

A k2s input is **one markdown file** with two parts:

1. A **YAML front-matter manifest** (between the opening and closing `---`). This
   is the *contract*: it declares exactly which skills, agents, orchestrator, and
   workflow to generate.
2. A **markdown knowledge body** (everything after the front-matter). This is the
   *content source*: the domain knowledge the generator distills into the skills.

The manifest is intentionally small. Any field you omit is **inferred** from the
body and shown to you for confirmation before any files are written.

---

## 1. Manifest fields

```yaml
---
k2s_version: 1                      # required. integer. protocol version.

bundle:                            # required.
  name: collider-agent             # required. kebab-case. becomes the output dir name.
  title: Collider Physics Agent    # optional. human title (defaults to Title-Cased name).
  domain: HEP phenomenology        # optional. one phrase; steers research + wording.
  description: >                   # optional. one sentence: what this bundle automates.
    Lagrangian-to-figure collider physics automation.

research:                          # optional. defaults: {enabled: true, max_sources_per_skill: 5}
  enabled: true                    # bool. when true, Phase 2 fetches + distills web sources.
  max_sources_per_skill: 5         # int. cap on fetched sources per skill.
  allow_domains: []                # optional. if non-empty, only fetch from these hosts.

skills:                            # required (>=1). each item generates skills/<name>/.
  - name: feynrules-model-generator  # required. kebab-case. == directory + SKILL.md `name`.
    summary: Generate a .fr file from a LaTeX Lagrangian  # required. one line, what it does.
    triggers:                        # optional. natural-language fire conditions.
      - "user provides a Lagrangian"
      - "convert interactions to .fr"
    do_not_trigger:                  # optional. negative conditions (over-fire guard).
      - "user only wants to run an existing model"
    knowledge_refs:                  # optional. body anchors / URLs this skill draws from.
      - "#1-feynrules"               # a `## ` heading slug in the body, OR
      - "https://feynrules.org"      # an absolute URL to research.
    execution: llm                   # optional. one of: llm | cli | mixed. default: mixed.
    references: true                 # optional. bool. emit references/*.md. default: true.
    templates:                       # optional. copyable artifacts to scaffold (filenames).
      - skeleton.fr
    inputs:                          # optional. what the skill expects from caller.
      - "LaTeX Lagrangian"
      - "particle content + quantum numbers"
    outputs:                         # optional. what the skill produces (paths/artifacts).
      - "models/<Model>.fr"

agents:                            # optional. each item generates agents/<name>.md.
  - name: model-generator          # required. kebab-case. == filename `name`.
    role: Build & validate a physics model   # optional. one-line persona.
    use_when: "user provides a Lagrangian and needs a model"  # required. trigger clause.
    tools: [Read, Write, Edit, Bash, Glob, Grep]  # optional. default shown.
    model: inherit                 # optional. default: inherit.
    skills: [feynrules-model-generator, feynrules-model-validator]  # required. ⊆ declared skills.
    progress_file: progress/step1_model.md  # optional. default derived from pipeline order.

orchestrator:                      # optional. generates one orchestrator skill.
  name: pheno-pipeline-orchestrator  # required if present. kebab-case.
  summary: Orchestrate the full pipeline   # optional.
  pipeline: [model-generator, collider-simulator]  # required. ordered agent names ⊆ declared agents.
  incremental: true                # optional. emit incremental-run handling. default: true.

workflow:                          # optional. generates a domain task-prompt template.
  name: paper-reproduction         # required if present. kebab-case.
  sections: [Target, Model, Process, Analysis, Output]  # required. ordered prompt section names.
  example: true                    # optional. also emit one filled example. default: true.
---
```

### Field rules

- `k2s_version`, `bundle.name`, and at least one `skills[]` entry are the only
  hard-required fields. Everything else has a default or is inferred.
- All `name` fields are **kebab-case** (`^[a-z0-9]+(-[a-z0-9]+)*$`). The generator
  rejects non-conforming names.
- `agents[].skills` must each be a `skills[].name` declared in the same manifest.
- `orchestrator.pipeline` and `workflow` are optional; omit them for a flat set of
  skills with no multi-agent coordination.
- `execution` semantics:
  - `llm` — the skill is pure reasoning/generation (no shell tool needed).
  - `cli` — the skill drives a command-line tool; SKILL.md gets fenced commands +
    a parameter table per step.
  - `mixed` — both reasoning and CLI steps.

---

## 2. Knowledge body

Plain markdown after the front-matter. Organize it as **Package Knowledge Cards**
and (optionally) reusable workflow paradigms. `knowledge_refs` point at a heading
of **any level** (`#`, `##`, …) by its GitHub-style slug (lowercase, spaces→`-`,
punctuation dropped), e.g. a heading `# 1. FeynRules` is referenced as
`#1-feynrules`.

Recommended card shape (adapt freely — the generator reads prose, not a rigid schema):

```markdown
## <PackageName>

### Basics
- Official site:
- Download:
- Docs / Wiki:
- Issues / questions:

### Function
- Input:
- Output:
- Typical use:
- Upstream/downstream tools:

### Program form
- CLI / library / notebook / package:
- Main entry command:

### Examples
- Minimal:
- Detailed / official:
- In-repo:

### Install
1. ...

### Run flow
1. ...

### Important files
- `<path>`: purpose

### Gotchas
- ...
```

You may also include a `## Suggested Skills` / `## Suggested Agents` section. When
the manifest omits `skills`/`agents`, the generator seeds the inferred draft from
this section.

---

## 3. Minimal valid input

```markdown
---
k2s_version: 1
bundle: { name: hello-tool }
skills:
  - name: greet-runner
    summary: Run the greet CLI and capture its output
    execution: cli
---

## greet

### Basics
- Official site: https://example.com/greet

### Run flow
1. `greet --name <name>` prints a greeting.
```

This is enough to generate `hello-tool/skills/greet-runner/`. No agents,
orchestrator, or workflow are required.

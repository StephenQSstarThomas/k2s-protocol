#!/usr/bin/env python3
"""Deterministic validator for a k2s-generated bundle.

Usage:
    python3 validate_bundle.py <bundle_dir>

Checks (errors fail the run, exit code 1):
  - every agents/*.md and skills/*/SKILL.md has parseable YAML frontmatter
  - frontmatter `name` is kebab-case and equals its path (file stem / dir name)
  - skill descriptions contain "Triggers when"; agent descriptions contain
    "Use when" or "Use after"
  - each agent's `skills:` entries resolve to an existing skills/<name>/ dir
  - intra-bundle relative markdown links resolve to existing files
  - no leftover placeholder markers (TODO/FIXME/PLACEHOLDER/XXX/<...>) outside
    skills/*/templates/

Exit 0 = clean. Exit 1 = at least one error. Warnings never fail the run.

No third-party dependency required; uses PyYAML if available, else a small
frontmatter parser sufficient for name/description/skills/tools.
"""
import os
import re
import sys

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Placeholder markers that must not survive into a generated bundle.
# Use the actionable colon-form for TODO so prose like "with TODO markers"
# (a legitimate description of a template file) is not flagged. Files under a
# templates/ directory are skipped entirely (see check_placeholders).
PLACEHOLDER_PATTERNS = [
    re.compile(r"\bTODO:"),
    re.compile(r"\bFIXME\b"),
    re.compile(r"\bPLACEHOLDER\b"),
    re.compile(r"<\.\.\.>"),
    re.compile(r"<…>"),  # <…>
]
# Markdown link: [text](target)
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
# Fenced code blocks (``` or ~~~) and inline code spans (`...`).
FENCE = re.compile(r"(^|\n)[ \t]*(```|~~~).*?(\n[ \t]*\2|\Z)", re.DOTALL)
INLINE_CODE = re.compile(r"`[^`]*`")


def strip_code(text):
    """Remove fenced blocks and inline code so illustrative example links inside
    documentation are not treated as real links."""
    text = FENCE.sub("\n", text)
    text = INLINE_CODE.sub(" ", text)
    return text

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def split_frontmatter(text):
    """Return (frontmatter_str, body_str) or (None, text) if absent."""
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    if lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm = "\n".join(lines[1:i])
            body = "\n".join(lines[i + 1 :])
            return fm, body
    return None, text


def parse_frontmatter(fm):
    """Parse the small subset we need. Prefer PyYAML; fall back to manual."""
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(fm) or {}
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    return _manual_parse(fm)


def _manual_parse(fm):
    data = {}
    lines = fm.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m = re.match(r"^([A-Za-z_][\w-]*):(.*)$", line)
        if not m:
            i += 1
            continue
        key, rest = m.group(1), m.group(2).strip()
        if rest in (">", "|", ">-", "|-", ">+", "|+", ""):
            # block scalar or nested block — gather indented continuation
            block = []
            i += 1
            while i < n and (lines[i].startswith((" ", "\t")) or lines[i].strip() == ""):
                block.append(lines[i])
                i += 1
            if key == "skills":
                items = []
                for b in block:
                    bm = re.match(r"^\s*-\s*(.+?)\s*$", b)
                    if bm:
                        items.append(bm.group(1))
                data[key] = items
            else:
                data[key] = " ".join(b.strip() for b in block if b.strip())
            continue
        else:
            # inline value; strip surrounding quotes
            val = rest.strip().strip('"').strip("'")
            data[key] = val
            i += 1
    return data


def description_text(val):
    if isinstance(val, str):
        return val
    return "" if val is None else str(val)


def check_markdown_links(path, text, bundle_dir):
    base = os.path.dirname(path)
    for target in LINK.findall(strip_code(text)):
        t = target.strip()
        if t.startswith(("http://", "https://", "mailto:", "#")):
            continue
        # strip anchor
        t_noanchor = t.split("#", 1)[0]
        if not t_noanchor:
            continue
        resolved = os.path.normpath(os.path.join(base, t_noanchor))
        if not os.path.exists(resolved):
            rel = os.path.relpath(path, bundle_dir)
            err(f"{rel}: broken link -> {t}")


def check_placeholders(path, text, bundle_dir):
    if os.sep + "templates" + os.sep in path or path.endswith(os.sep + "templates"):
        return
    rel = os.path.relpath(path, bundle_dir)
    for pat in PLACEHOLDER_PATTERNS:
        m = pat.search(text)
        if m:
            err(f"{rel}: leftover placeholder marker '{m.group(0)}'")
            return


def validate_skill(skill_dir, bundle_dir, skill_names):
    name_on_disk = os.path.basename(skill_dir.rstrip(os.sep))
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        err(f"skills/{name_on_disk}: missing SKILL.md")
        return
    text = read(skill_md)
    fm, _ = split_frontmatter(text)
    if fm is None:
        err(f"skills/{name_on_disk}/SKILL.md: missing YAML frontmatter")
        return
    data = parse_frontmatter(fm)
    name = data.get("name", "")
    if not name:
        err(f"skills/{name_on_disk}/SKILL.md: frontmatter has no 'name'")
    else:
        if not KEBAB.match(name):
            err(f"skills/{name_on_disk}/SKILL.md: name '{name}' is not kebab-case")
        if name != name_on_disk:
            err(
                f"skills/{name_on_disk}/SKILL.md: name '{name}' != directory "
                f"'{name_on_disk}'"
            )
    desc = description_text(data.get("description", ""))
    if "Triggers when" not in desc:
        err(
            f"skills/{name_on_disk}/SKILL.md: description must contain "
            f"'Triggers when ...'"
        )


def validate_agent(agent_md, bundle_dir, skill_names):
    stem = os.path.splitext(os.path.basename(agent_md))[0]
    text = read(agent_md)
    fm, _ = split_frontmatter(text)
    if fm is None:
        err(f"agents/{stem}.md: missing YAML frontmatter")
        return
    data = parse_frontmatter(fm)
    name = data.get("name", "")
    if not name:
        err(f"agents/{stem}.md: frontmatter has no 'name'")
    else:
        if not KEBAB.match(name):
            err(f"agents/{stem}.md: name '{name}' is not kebab-case")
        if name != stem:
            err(f"agents/{stem}.md: name '{name}' != filename stem '{stem}'")
    desc = description_text(data.get("description", ""))
    if "Use when" not in desc and "Use after" not in desc:
        err(f"agents/{stem}.md: description must contain 'Use when'/'Use after'")
    skills_field = data.get("skills", [])
    if isinstance(skills_field, str):
        skills_field = [s.strip() for s in skills_field.split(",") if s.strip()]
    for s in skills_field or []:
        if s not in skill_names:
            err(f"agents/{stem}.md: skill '{s}' not found in skills/")


def main():
    if len(sys.argv) != 2:
        print("usage: validate_bundle.py <bundle_dir>", file=sys.stderr)
        return 2
    bundle_dir = os.path.abspath(sys.argv[1])
    if not os.path.isdir(bundle_dir):
        print(f"not a directory: {bundle_dir}", file=sys.stderr)
        return 2

    skills_root = os.path.join(bundle_dir, "skills")
    agents_root = os.path.join(bundle_dir, "agents")

    skill_dirs = []
    if os.path.isdir(skills_root):
        for d in sorted(os.listdir(skills_root)):
            full = os.path.join(skills_root, d)
            if os.path.isdir(full):
                skill_dirs.append(full)
    skill_names = {os.path.basename(d) for d in skill_dirs}

    if not skill_dirs:
        err("no skills/ directory or no skills found (a bundle needs >=1 skill)")

    for sd in skill_dirs:
        validate_skill(sd, bundle_dir, skill_names)

    if os.path.isdir(agents_root):
        for f in sorted(os.listdir(agents_root)):
            if f.endswith(".md"):
                validate_agent(os.path.join(agents_root, f), bundle_dir, skill_names)

    # Whole-bundle sweeps: links + placeholders on every markdown file.
    for root, _dirs, files in os.walk(bundle_dir):
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(root, f)
            text = read(path)
            check_markdown_links(path, text, bundle_dir)
            check_placeholders(path, text, bundle_dir)

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    if errors:
        print(f"\nFAILED: {len(errors)} error(s), {len(warnings)} warning(s).")
        return 1
    print(f"OK: bundle valid ({len(skill_names)} skills). {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

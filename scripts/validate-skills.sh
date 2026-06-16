#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 - "$REPO_ROOT" <<'PY'
import re
import sys
from pathlib import Path

repo = Path(sys.argv[1])
skill_files = sorted(repo.rglob("SKILL.md"))
installable_skill_files = sorted((repo / "skills").rglob("SKILL.md")) if (repo / "skills").exists() else []
md_files = sorted(repo.rglob("*.md"))

errors = []
warnings = []
skill_names = {}

if not skill_files:
    errors.append("no SKILL.md files found")

if len(installable_skill_files) != 1:
    errors.append(
        "expected exactly one installable SKILL.md under skills/, found "
        + str(len(installable_skill_files))
    )

root_skill = repo / "SKILL.md"
if root_skill.exists():
    errors.append("repository root must not contain SKILL.md; installable skill belongs under skills/<name>/")

for path in skill_files:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        errors.append(f"{path.relative_to(repo)}: missing YAML frontmatter")
        continue
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        errors.append(f"{path.relative_to(repo)}: unterminated YAML frontmatter")
        continue

    fm = "\n".join(lines[1:end])
    name_match = re.search(r"^name:\s*(.+?)\s*$", fm, re.MULTILINE)
    if not name_match:
        errors.append(f"{path.relative_to(repo)}: frontmatter missing 'name'")
    else:
        name = name_match.group(1).strip().strip('"').strip("'")
        skill_names.setdefault(name, []).append(path.relative_to(repo))

    if not re.search(r"^description:\s*", fm, re.MULTILINE):
        errors.append(f"{path.relative_to(repo)}: frontmatter missing 'description'")
    if not re.search(r"^(author:|metadata:\s*(?:\n[ \t]+.+)*\n[ \t]+author:)", fm, re.MULTILINE):
        warnings.append(f"{path.relative_to(repo)}: frontmatter missing author/metadata.author")
    if not re.search(r"^(version:|metadata:\s*(?:\n[ \t]+.+)*\n[ \t]+version:)", fm, re.MULTILINE):
        warnings.append(f"{path.relative_to(repo)}: frontmatter missing version/metadata.version")

for name, paths in skill_names.items():
    if len(paths) > 1:
        errors.append(f"duplicate skill name '{name}': " + ", ".join(str(p) for p in paths))

link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
skip_prefixes = ("http://", "https://", "mailto:", "docs://")

for path in md_files:
    text = path.read_text(encoding="utf-8")
    for raw_target in link_re.findall(text):
        target = raw_target.strip()
        target = target.split(" ", 1)[0]
        target = target.split("#", 1)[0]
        target = target.split("?", 1)[0]
        if not target or target.startswith("#") or target.startswith(skip_prefixes):
            continue
        if target.startswith("/"):
            resolved = repo / target.lstrip("/")
        else:
            resolved = (path.parent / target).resolve()
        try:
            resolved.relative_to(repo.resolve())
        except ValueError:
            warnings.append(f"{path.relative_to(repo)}: link leaves skill repo -> {raw_target}")
            continue
        if not resolved.exists():
            errors.append(f"{path.relative_to(repo)}: broken link -> {raw_target}")

secret_patterns = [
    (re.compile(r"(?i)(appsecret|app_secret|access_token|authorization|bearer)[\"'\s:=]+[A-Za-z0-9_\-]{24,}"), "possible credential literal"),
    (re.compile(r"(?i)(token)[\"'\s:=]+[A-Za-z0-9_\-]{40,}"), "possible long token literal"),
]
allowed_words = ("your_", "example", "placeholder", "mock", "dummy", "sanitized", "redacted")

scan_suffixes = {
    ".md",
    ".js",
    ".json",
    ".py",
    ".sh",
    ".txt",
    ".example",
    ".env",
    ".yml",
    ".yaml",
}
scan_files = []
for path in sorted(repo.rglob("*")):
    if path.is_file() and (path.suffix in scan_suffixes or path.name.endswith(".env.example")):
        scan_files.append(path)

for path in scan_files:
    text = path.read_text(encoding="utf-8")
    for line_no, line in enumerate(text.splitlines(), start=1):
        lowered = line.lower()
        if any(word in lowered for word in allowed_words):
            continue
        for pattern, label in secret_patterns:
            if pattern.search(line):
                errors.append(f"{path.relative_to(repo)}:{line_no}: {label}")

if warnings:
    print("Warnings:")
    for warning in warnings:
        print(f"- {warning}")

if errors:
    print("Validation failed:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"Validation passed: {len(skill_files)} skills, {len(md_files)} markdown files checked.")
PY

#!/usr/bin/env python3
"""Validate the plugin manifests and each skill's metadata.

Usage: check-skills.py [--write] [REPO]

Checks that each SKILL.md front matter and agents/openai.yaml parse as YAML,
that the plugin lists exactly the skill directories, and that user-invoked
skills disable invocation in both Claude Code and Codex.

Also checks that the table under `## Skills` of README.md is the one that the
front matter gives: the name, the first sentence of the description, and who
starts the skill. --write writes that table and checks nothing.
"""

import json
import pathlib
import re
import sys
from typing import Any, cast

import yaml


def front_matter(path: pathlib.Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("no front matter")

    block, separator, _ = text[4:].partition("\n---\n")
    if not separator:
        raise ValueError("front matter is not closed")

    data: object = yaml.safe_load(block)
    if not isinstance(data, dict):
        raise ValueError("front matter is not a mapping")

    return cast(dict[str, object], data)


def skill_table(repo: pathlib.Path) -> list[str]:
    """The lines of the README table, one row for each skill directory."""
    rows = ["| Skill | Purpose | Started by |", "| --- | --- | --- |"]
    for path in sorted((repo / "skills").glob("*/SKILL.md")):
        meta = front_matter(path)
        purpose = re.split(r"(?<=[.!?])\s", str(meta["description"]), maxsplit=1)[0]
        starter = "You" if meta.get("disable-model-invocation") is True else "The agent"
        name = path.parent.name
        rows.append(
            f"| [`{name}`](skills/{name}/SKILL.md) | {purpose.rstrip('.')} | {starter} |"
        )

    return rows


def readme_table(lines: list[str]) -> tuple[int, int]:
    """The range of the table lines under `## Skills`."""
    start = lines.index("## Skills") + 1
    while not lines[start].startswith("|"):
        start += 1

    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1

    return start, end


def check(repo: pathlib.Path) -> list[str]:
    errors: list[str] = []
    plugin = json.loads(
        (repo / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
    )
    json.loads((repo / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    listed = {(repo / entry).resolve() for entry in plugin.get("skills", [])}
    present = {path.parent.resolve() for path in (repo / "skills").glob("*/SKILL.md")}
    for missing in sorted(present - listed):
        errors.append(
            f"{missing.relative_to(repo.resolve())}: not listed in plugin.json"
        )

    for extra in sorted(listed - present):
        errors.append(f"plugin.json: {extra} has no SKILL.md")

    for skill in sorted(present):
        where = skill.relative_to(repo.resolve())
        try:
            meta = front_matter(skill / "SKILL.md")
        except (ValueError, yaml.YAMLError) as error:
            errors.append(f"{where}/SKILL.md: {error}")
            continue

        if meta.get("name") != skill.name:
            errors.append(
                f"{where}/SKILL.md: name {meta.get('name')!r} differs from the directory"
            )

        description = meta.get("description")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{where}/SKILL.md: description is missing")

        codex = skill / "agents/openai.yaml"
        policy: dict[str, Any] = {}
        if codex.exists():
            try:
                settings: Any = yaml.safe_load(codex.read_text(encoding="utf-8"))
                found: Any = settings.get("policy", {}) if settings else {}
                policy = found
            except (AttributeError, yaml.YAMLError) as error:
                errors.append(f"{where}/agents/openai.yaml: {error}")
                continue

        if (
            meta.get("disable-model-invocation") is True
            and policy.get("allow_implicit_invocation") is not False
        ):
            errors.append(
                f"{where}: user-invoked, but agents/openai.yaml allows implicit invocation"
            )

    if not errors:
        lines = (repo / "README.md").read_text(encoding="utf-8").splitlines()
        start, end = readme_table(lines)
        if lines[start:end] != skill_table(repo):
            errors.append(
                "README.md: the skill table is stale: run `scripts/validate.sh --fix`"
            )

    return errors


def write(repo: pathlib.Path) -> None:
    readme = repo / "README.md"
    lines = readme.read_text(encoding="utf-8").splitlines()
    start, end = readme_table(lines)
    lines[start:end] = skill_table(repo)
    readme.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    arguments = [argument for argument in sys.argv[1:] if argument != "--write"]
    root = pathlib.Path(arguments[0] if arguments else ".")
    if "--write" in sys.argv[1:]:
        write(root)
        sys.exit(0)

    problems = check(root)
    for problem in problems:
        print(problem, file=sys.stderr)

    sys.exit(1 if problems else 0)

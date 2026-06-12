#!/usr/bin/env python3
"""Validate the portable Agent Skill structure."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED_DIRS = ("assets", "examples", "references", "scripts")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_root", nargs="?", default=".")
    args = parser.parse_args()

    root = Path(args.skill_root).expanduser().resolve()
    skill_file = root / "SKILL.md"
    errors: list[str] = []

    if not skill_file.is_file():
        errors.append("SKILL.md is missing.")
    else:
        text = skill_file.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", text, flags=re.DOTALL)
        if not match:
            errors.append("SKILL.md must start with YAML frontmatter.")
        else:
            metadata = yaml.safe_load(match.group(1))
            if not isinstance(metadata, dict):
                errors.append("SKILL.md frontmatter must be a YAML mapping.")
            else:
                extra = set(metadata) - {"name", "description"}
                if extra:
                    errors.append(
                        "SKILL.md frontmatter has unsupported fields: "
                        + ", ".join(sorted(extra))
                    )
                name = metadata.get("name")
                description = metadata.get("description")
                if not isinstance(name, str) or not NAME_RE.fullmatch(name):
                    errors.append("Skill name must use lowercase kebab-case.")
                if name and root.name != name:
                    errors.append(
                        f"Skill directory must be named {name!r}, found {root.name!r}."
                    )
                if not isinstance(description, str) or len(description.strip()) < 40:
                    errors.append("Skill description is missing or too short.")

    for dirname in REQUIRED_DIRS:
        if not (root / dirname).is_dir():
            errors.append(f"Required resource directory is missing: {dirname}/")

    openai_yaml = root / "agents" / "openai.yaml"
    if openai_yaml.is_file():
        data = yaml.safe_load(openai_yaml.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("interface"), dict):
            errors.append("agents/openai.yaml must contain an interface mapping.")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(f"OK: valid Agent Skill at {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


#!/usr/bin/env python3
"""Test six platform directory layouts without claiming runtime compatibility."""

from __future__ import annotations

import argparse
import shutil
import tempfile
from pathlib import Path


LAYOUTS = {
    "codex": ".agents/skills/resume-builder-cn",
    "github-copilot": ".agents/skills/resume-builder-cn",
    "gemini-cli": ".agents/skills/resume-builder-cn",
    "claude-code": ".claude/skills/resume-builder-cn",
    "cursor": ".cursor/skills/resume-builder-cn",
    "opencode": ".config/opencode/skills/resume-builder-cn",
}
REPRESENTATIVE_FILES = (
    "SKILL.md",
    "references/candidate_classification.md",
    "assets/templates/resume_ats_clean.html",
    "examples/quick_diagnosis_student_resume.md",
    "scripts/check_resume.py",
)


def verify(target: Path) -> None:
    for relative in REPRESENTATIVE_FILES:
        path = target / relative
        if not path.is_file():
            raise RuntimeError(f"Missing supporting file: {path}")
        path.read_bytes()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", default=".")
    args = parser.parse_args()

    skill_root = Path(args.skill_root).expanduser().resolve()
    if not (skill_root / "SKILL.md").is_file():
        raise FileNotFoundError(skill_root / "SKILL.md")

    with tempfile.TemporaryDirectory(prefix="resume-builder-cn-layouts-") as temp:
        root = Path(temp)
        for platform, relative in LAYOUTS.items():
            platform_root = root / platform
            symlink_target = platform_root / "symlink" / relative
            symlink_target.parent.mkdir(parents=True, exist_ok=True)
            symlink_target.symlink_to(skill_root, target_is_directory=True)
            verify(symlink_target)

            copy_target = platform_root / "copy" / relative
            copy_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(skill_root, copy_target, ignore=shutil.ignore_patterns(".git"))
            verify(copy_target)

            print(f"STRUCTURAL PASS: {platform}: symlink, copy, supporting files")

    print("NOTE: structural passes do not prove platform discovery or invocation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


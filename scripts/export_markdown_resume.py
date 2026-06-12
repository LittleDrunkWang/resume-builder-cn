#!/usr/bin/env python3
"""Fill {{placeholder}} fields in a Markdown resume template from JSON data."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


PLACEHOLDER = re.compile(r"\{\{([^{}]+)\}\}")

ALIASES = {
    "姓名": ("姓名", "name", "personal.name"),
    "NAME": ("NAME", "name", "personal.name"),
    "电话": ("电话", "phone", "personal.phone"),
    "PHONE": ("PHONE", "phone", "personal.phone"),
    "邮箱": ("邮箱", "email", "personal.email"),
    "EMAIL": ("EMAIL", "email", "personal.email"),
    "所在城市": ("所在城市", "location", "personal.location"),
    "LOCATION": ("LOCATION", "location", "personal.location"),
    "求职意向": ("求职意向", "目标岗位", "target_role", "target.role"),
    "TARGET_ROLE": ("TARGET_ROLE", "目标岗位", "target_role", "target.role"),
    "教育经历": ("教育经历", "education"),
    "EDUCATION": ("EDUCATION", "education"),
    "工作经历": ("工作经历", "实习经历", "experience"),
    "WORK_EXPERIENCE": ("WORK_EXPERIENCE", "experience"),
    "科研经历": ("科研经历", "research"),
    "RESEARCH_EXPERIENCE": ("RESEARCH_EXPERIENCE", "research"),
    "项目经历": ("项目经历", "projects"),
    "PROJECT_EXPERIENCE": ("PROJECT_EXPERIENCE", "projects"),
    "技能": ("技能", "skills"),
    "SKILLS": ("SKILLS", "skills"),
    "论文": ("论文", "publications", "outputs.publications"),
    "PUBLICATIONS": ("PUBLICATIONS", "publications", "outputs.publications"),
    "专利": ("专利", "patents", "outputs.patents"),
    "PATENTS": ("PATENTS", "patents", "outputs.patents"),
    "奖励": ("奖励", "奖项", "awards"),
    "AWARDS": ("AWARDS", "awards"),
    "自我评价": ("自我评价", "self_evaluation"),
    "EVIDENCE_BASED_SUMMARY": (
        "EVIDENCE_BASED_SUMMARY",
        "self_evaluation",
    ),
}


def flatten(value: Any, prefix: str = "") -> dict[str, str]:
    output: dict[str, str] = {}
    if isinstance(value, dict):
        for key, child in value.items():
            child_prefix = f"{prefix}.{key}" if prefix else str(key)
            output.update(flatten(child, child_prefix))
            output.setdefault(str(key), render(child))
    else:
        output[prefix] = render(value)
    return output


def render(value: Any) -> str:
    if value in (None, ""):
        return ""
    if isinstance(value, list):
        return "\n".join(
            f"- {render(item)}" if not isinstance(item, str) or not item.startswith("- ")
            else item
            for item in value
        )
    if isinstance(value, dict):
        return "; ".join(f"{key}: {render(item)}" for key, item in value.items())
    return str(value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", required=True)
    parser.add_argument("--template", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument(
        "--keep-missing",
        action="store_true",
        help="Keep unresolved placeholders instead of replacing them with 待补充.",
    )
    args = parser.parse_args()

    data = json.loads(Path(args.json).expanduser().read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON must be an object.")
    values = flatten(data)
    template = Path(args.template).expanduser().read_text(encoding="utf-8")

    def replace(match: re.Match[str]) -> str:
        key = match.group(1).strip()
        value = ""
        for candidate in ALIASES.get(key, (key,)):
            if values.get(candidate):
                value = values[candidate]
                break
        if value:
            return value
        return match.group(0) if args.keep_missing else "待补充"

    output_text = PLACEHOLDER.sub(replace, template)
    output = Path(args.out).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(output_text, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

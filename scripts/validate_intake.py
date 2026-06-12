#!/usr/bin/env python3
"""Validate critical fields in a resume intake JSON document."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ALIASES = {
    "name": ("name", "姓名", "preferred_name"),
    "email": ("email", "邮箱"),
    "phone": ("phone", "电话", "mobile"),
    "target_role": ("target_role", "目标岗位", "求职意向"),
    "language": ("language", "简历语言"),
    "candidate_type": ("candidate_type", "用户类型", "候选人类型"),
    "education": ("education", "教育经历"),
    "experience": (
        "experience",
        "工作经历",
        "实习经历",
        "科研经历",
        "项目经历",
    ),
}


def first_value(data: dict[str, Any], names: tuple[str, ...]) -> Any:
    for name in names:
        value = data.get(name)
        if value not in (None, "", [], {}):
            return value
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", required=True, help="Input intake JSON")
    args = parser.parse_args()

    path = Path(args.json).expanduser().resolve()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON must be an object.")

    missing_critical = []
    missing_important = []

    for field in ("name", "email", "target_role", "language", "candidate_type"):
        if first_value(data, ALIASES[field]) is None:
            missing_critical.append(field)

    if first_value(data, ALIASES["phone"]) is None:
        missing_important.append("phone")
    if first_value(data, ALIASES["education"]) is None:
        missing_important.append("education")
    if first_value(data, ALIASES["experience"]) is None:
        missing_important.append("experience/research/projects")

    print(f"Input: {path}")
    print(f"Critical missing: {', '.join(missing_critical) or 'none'}")
    print(f"Important missing: {', '.join(missing_important) or 'none'}")

    return 1 if missing_critical else 0


if __name__ == "__main__":
    raise SystemExit(main())

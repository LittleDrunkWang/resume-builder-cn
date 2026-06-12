#!/usr/bin/env python3
"""Extract provisional atomic requirements from normalized job-source text."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


CATEGORY_KEYWORDS = [
    ("experience_years", ("年经验", "years of experience", "year experience")),
    ("qualification", ("学历", "学位", "bachelor", "master", "phd", "博士", "硕士", "本科")),
    ("major", ("专业", "major in", "degree in")),
    ("language", ("英语", "英文", "english", "language", "普通话")),
    ("certificate", ("证书", "资质", "certification", "license")),
    ("restriction", ("必须", "required", "must", "travel", "出差", "工作地点", "授权")),
    ("responsibility", ("负责", "主导", "执行", "develop", "lead", "manage", "responsible")),
    ("tool", ("软件", "工具", "仪器", "platform", "software", "instrument", "python", "sql", "r语言")),
    ("output", ("报告", "交付", "发表", "专利", "deliverable", "publication", "report")),
    ("standard", ("gmp", "glp", "gcp", "iso", "规范", "标准", "regulatory")),
    ("method", ("方法", "实验", "分析", "建模", "assay", "analysis", "modeling")),
    ("skill", ("能力", "技能", "熟悉", "掌握", "proficient", "experience with")),
]


def split_units(text: str) -> list[str]:
    units = []
    for line in text.splitlines():
        cleaned = re.sub(r"^[\s\-*•\d.、()（）]+", "", line).strip()
        if not cleaned:
            continue
        parts = re.split(r"(?<=[。！？；;])\s*|(?<=[.!?])\s+(?=[A-Z])", cleaned)
        for part in parts:
            part = part.strip()
            if len(part) < 4:
                continue
            clauses = [
                clause.strip()
                for clause in re.split(r"[，,、]", part)
                if len(clause.strip()) >= 4
            ]
            units.extend(clauses or [part])
    return units


def classify(text: str) -> str:
    lower = text.lower()
    for category, keywords in CATEGORY_KEYWORDS:
        if any(keyword in lower for keyword in keywords):
            return category
    return "daily_task"


def requirement_type(source_type: str, credibility: str) -> str:
    if credibility == "F":
        return "market_general"
    if credibility in {"D", "E"}:
        return "tentative"
    if credibility in {"A", "B", "C"}:
        return "explicit"
    if source_type in {"industry_reference", "comparable_other_company_role"}:
        return "market_general"
    return "tentative"


def importance(text: str, category: str) -> str:
    lower = text.lower()
    if any(token in lower for token in ("核心", "主要职责", "core", "primary responsibility")):
        return "core"
    if any(token in lower for token in ("必须", "必需", "required", "must", "minimum")):
        return "required"
    if any(token in lower for token in ("优先", "加分", "preferred", "plus", "bonus")):
        return "preferred"
    if category == "responsibility":
        return "core"
    return "auxiliary"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    source_data = json.loads(
        Path(args.sources).expanduser().read_text(encoding="utf-8")
    )
    sources = source_data.get("sources", source_data)
    if not isinstance(sources, list):
        raise ValueError("Sources JSON must contain a list or a 'sources' list.")

    requirements: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for source in sources:
        if not isinstance(source, dict):
            continue
        source_id = str(source.get("source_id") or "")
        text = str(source.get("raw_text") or source.get("summary") or "")
        source_type = str(source.get("source_type") or "user_text")
        source_credibility = str(source.get("credibility") or "E").upper()
        for unit in split_units(text):
            normalized = " ".join(unit.split())
            category = classify(normalized)
            if category == "daily_task" and len(normalized) <= 14:
                continue
            key = (source_id, normalized.lower())
            if key in seen:
                continue
            seen.add(key)
            requirements.append(
                {
                    "requirement_id": f"RQ-{len(requirements) + 1:03d}",
                    "requirement_text": normalized,
                    "category": category,
                    "requirement_type": requirement_type(
                        source_type, source_credibility
                    ),
                    "importance": importance(normalized, category),
                    "source_id": source_id,
                    "source_credibility": source_credibility,
                    "access_date": str(source.get("access_date") or ""),
                    "evidence_excerpt": normalized[:240],
                    "notes": "Automatically extracted; review and split if needed.",
                }
            )

    output = Path(args.out).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"requirements": requirements}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Normalize common Chinese/English resume intake fields into a stable JSON schema."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any


def pick(data: dict[str, Any], *names: str, default: Any = "") -> Any:
    for name in names:
        value = data.get(name)
        if value not in (None, "", [], {}):
            return value
    return default


def as_list(value: Any) -> list[Any]:
    if value in (None, ""):
        return []
    return value if isinstance(value, list) else [value]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="input_json", required=True)
    parser.add_argument("--out", dest="output_json", required=True)
    args = parser.parse_args()

    source = Path(args.input_json).expanduser().resolve()
    output = Path(args.output_json).expanduser().resolve()
    raw = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Top-level JSON must be an object.")

    normalized = {
        "schema_version": "1.0",
        "updated": date.today().isoformat(),
        "candidate_type": pick(raw, "candidate_type", "用户类型", "候选人类型"),
        "resume_scenario": pick(raw, "resume_scenario", "简历类型"),
        "language": pick(raw, "language", "简历语言", default="zh-CN"),
        "target": {
            "role": pick(raw, "target_role", "目标岗位", "求职意向"),
            "industry": pick(raw, "target_industry", "目标行业"),
            "organization": pick(raw, "target_organization", "目标公司"),
            "location": pick(raw, "target_city", "目标城市"),
            "job_url": pick(raw, "job_url", "岗位链接"),
        },
        "personal": {
            "name": pick(raw, "name", "姓名", "preferred_name"),
            "gender": pick(raw, "gender", "性别"),
            "native_place": pick(raw, "native_place", "籍贯"),
            "date_of_birth": pick(raw, "date_of_birth", "出生日期", "生日"),
            "phone": pick(raw, "phone", "电话", "mobile"),
            "email": pick(raw, "email", "邮箱"),
            "location": pick(raw, "location", "所在城市", "联系地址"),
            "political_affiliation": pick(raw, "political_affiliation", "政治面貌"),
            "links": as_list(pick(raw, "links", "个人链接", default=[])),
            "photo_preference": pick(raw, "photo_preference", "照片需求"),
        },
        "education": as_list(pick(raw, "education", "教育经历", default=[])),
        "experience": as_list(
            pick(raw, "experience", "工作经历", "实习经历", default=[])
        ),
        "research": as_list(pick(raw, "research", "科研经历", default=[])),
        "projects": as_list(pick(raw, "projects", "项目经历", default=[])),
        "skills": as_list(pick(raw, "skills", "技能", default=[])),
        "outputs": {
            "publications": as_list(pick(raw, "publications", "论文", default=[])),
            "patents": as_list(pick(raw, "patents", "专利", default=[])),
            "software": as_list(pick(raw, "software_outputs", "软件著作权", default=[])),
            "talks_posters": as_list(
                pick(raw, "talks_posters", "会议报告", "墙报", default=[])
            ),
            "portfolio": as_list(pick(raw, "portfolio", "作品集", default=[])),
        },
        "awards": as_list(pick(raw, "awards", "奖励", "奖项", default=[])),
        "self_evaluation": pick(raw, "self_evaluation", "自我评价"),
        "career_interests": pick(raw, "career_interests", "职业兴趣"),
        "preferences": pick(raw, "preferences", "偏好", default={}),
        "unresolved": as_list(pick(raw, "unresolved", "待确认", default=[])),
        "source_files": as_list(pick(raw, "source_files", "来源文件", default=[])),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(normalized, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

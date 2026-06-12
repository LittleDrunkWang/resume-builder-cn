#!/usr/bin/env python3
"""Normalize job URLs, OCR text, pasted text, or source JSON into source records."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any


VALID_CREDIBILITY = {"A", "B", "C", "D", "E", "F"}


def infer_credibility(source_type: str) -> str:
    if source_type in {
        "official_job",
        "official_ats",
        "official_pdf",
    }:
        return "A"
    if source_type in {
        "official_company",
        "official_team",
        "official_lab",
        "official_department",
        "official_product",
        "official_project",
    }:
        return "B"
    if source_type in {
        "official_recruiter_email",
        "verified_official_account",
        "official_social",
    }:
        return "C"
    if source_type == "job_platform":
        return "D"
    if source_type in {"screenshot", "poster", "user_text"}:
        return "E"
    if source_type in {"industry_reference", "comparable_other_company_role"}:
        return "F"
    return "E"


def load_input(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return [{"raw_text": text, "title": path.stem}]
    if isinstance(value, list):
        return [item if isinstance(item, dict) else {"raw_text": str(item)} for item in value]
    if isinstance(value, dict):
        sources = value.get("sources")
        if isinstance(sources, list):
            return [
                item if isinstance(item, dict) else {"raw_text": str(item)}
                for item in sources
            ]
        return [value]
    return [{"raw_text": str(value)}]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="input_path", required=True)
    parser.add_argument("--out", dest="output_path", required=True)
    parser.add_argument("--source-type", default="user_text")
    parser.add_argument("--title", default="")
    parser.add_argument("--url", default="")
    parser.add_argument("--organization", default="")
    parser.add_argument("--credibility", choices=sorted(VALID_CREDIBILITY))
    parser.add_argument("--access-date", default=date.today().isoformat())
    args = parser.parse_args()

    input_path = Path(args.input_path).expanduser().resolve()
    records = load_input(input_path)
    normalized = []

    for index, item in enumerate(records, start=1):
        source_type = str(item.get("source_type") or args.source_type)
        credibility = str(
            item.get("credibility")
            or args.credibility
            or infer_credibility(source_type)
        ).upper()
        if credibility not in VALID_CREDIBILITY:
            credibility = infer_credibility(source_type)

        raw_text = str(item.get("raw_text") or item.get("text") or "")
        summary = str(item.get("summary") or "")
        if not summary and raw_text:
            summary = " ".join(raw_text.split())[:280]

        normalized.append(
            {
                "source_id": f"JS-{index:03d}",
                "title": str(item.get("title") or args.title or input_path.stem),
                "url_or_description": str(
                    item.get("url_or_description")
                    or item.get("url")
                    or args.url
                    or f"File: {input_path.name}"
                ),
                "source_type": source_type,
                "organization": str(
                    item.get("organization") or args.organization
                ),
                "publication_date": str(item.get("publication_date") or ""),
                "access_date": str(item.get("access_date") or args.access_date),
                "status": str(item.get("status") or "unknown"),
                "credibility": credibility,
                "summary": summary,
                "raw_text": raw_text,
            }
        )

    output = Path(args.output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"sources": normalized}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

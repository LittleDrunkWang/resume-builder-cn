#!/usr/bin/env python3
"""Rank evidence records and assign resume adoption levels from a match matrix."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    matrix_data = json.loads(Path(args.matrix).expanduser().read_text(encoding="utf-8"))
    evidence_data = json.loads(
        Path(args.evidence).expanduser().read_text(encoding="utf-8")
    )
    matches = matrix_data.get("matches", matrix_data)
    evidence_items = evidence_data.get("evidence", evidence_data)
    if not isinstance(matches, list) or not isinstance(evidence_items, list):
        raise ValueError("Matrix and evidence inputs must contain lists.")

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for match in matches:
        if isinstance(match, dict):
            grouped[str(match.get("evidence_id") or "")].append(match)

    ranking = []
    for evidence in evidence_items:
        if not isinstance(evidence, dict):
            continue
        evidence_id = str(evidence.get("evidence_id") or "")
        rows = grouped.get(evidence_id, [])
        positive = [row for row in rows if float(row.get("composite_score") or 0) > 0]
        scores = sorted(
            (float(row.get("composite_score") or 0) for row in positive), reverse=True
        )
        highest = scores[0] if scores else 0.0
        effective_total = round(sum(scores[:5]), 3)
        covered = [
            row.get("requirement_id")
            for row in positive
            if float(row.get("composite_score") or 0) >= 8
        ]
        high_priority_hits = [
            row
            for row in positive
            if float(row.get("requirement_weight") or 0) >= 4
            and float(row.get("composite_score") or 0) >= 16
        ]
        risky_or_unverifiable = any(
            row.get("credibility_level") == "uncertain"
            or float(row.get("credibility_coefficient") or 0) < 0.6
            for row in rows
        )

        if not evidence.get("resume_usable", True):
            decision = "omit"
            reason = "Evidence is marked as not resume-usable."
            placement = "omit"
            bullets = 0
        elif risky_or_unverifiable:
            decision = "omit"
            reason = "Evidence is uncertain, risky, or not sufficiently verifiable."
            placement = "omit or retain only in master profile"
            bullets = 0
        elif high_priority_hits:
            decision = "lead"
            reason = "High-priority requirement with composite score >= 16."
            placement = "front/main experience"
            bullets = 3
        elif 8 <= highest <= 15 or effective_total >= 8:
            decision = "support"
            reason = (
                "Composite score is 8-15 or evidence is useful complementary support."
            )
            placement = "supporting experience/skills/outputs"
            bullets = 1
        else:
            decision = "omit"
            reason = (
                "Composite score < 8, low role relevance, or space-inefficient evidence."
            )
            placement = "omit or retain only in master profile"
            bullets = 0

        ranking.append(
            {
                "evidence_id": evidence_id,
                "title": evidence.get("title", ""),
                "highest_composite_score": round(highest, 3),
                "effective_total_score": effective_total,
                "covered_requirements": covered,
                "adoption_decision": decision,
                "recommended_placement": placement,
                "recommended_bullet_count": bullets,
                "reason": reason,
                "needs_review": True,
            }
        )

    ranking.sort(
        key=lambda item: (
            item["adoption_decision"] == "lead",
            item["adoption_decision"] == "support",
            item["effective_total_score"],
            item["highest_composite_score"],
        ),
        reverse=True,
    )
    for index, item in enumerate(ranking, start=1):
        item["rank"] = index

    output = Path(args.out).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"ranking": ranking}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Create a conservative lexical baseline matching job requirements to evidence."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


COEFFICIENTS = {
    "verified_document": 1.0,
    "user_stated": 0.8,
    "inferred": 0.6,
    "uncertain": 0.4,
}


def tokens(value: Any) -> set[str]:
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    text = text.lower()
    words = set(re.findall(r"[a-z0-9][a-z0-9+.#/-]{1,}", text))
    chinese_chunks = re.findall(r"[\u4e00-\u9fff]+", text)
    for chunk in chinese_chunks:
        if len(chunk) == 1:
            words.add(chunk)
        else:
            words.update(chunk[i : i + 2] for i in range(len(chunk) - 1))
    return words


def weight(requirement: dict[str, Any]) -> float:
    explicit_weight = requirement.get("requirement_weight")
    if isinstance(explicit_weight, (int, float)) and 1 <= explicit_weight <= 5:
        return float(explicit_weight)
    if requirement.get("requirement_type") == "market_general":
        return 1.0
    importance = requirement.get("importance")
    category = requirement.get("category")
    eligibility_categories = {
        "restriction",
        "qualification",
        "major",
        "experience_years",
        "language",
        "certificate",
    }
    if category in eligibility_categories and importance in {"core", "required"}:
        return 5.0
    if importance in {"core", "required"}:
        return 5.0
    if importance == "preferred":
        return 4.0
    if category in {
        "responsibility",
        "function",
        "daily_task",
        "skill",
        "domain",
        "tool",
        "platform",
        "method",
        "standard",
        "output",
    }:
        return 3.0
    if importance == "auxiliary":
        return 2.0
    return 1.0


def credibility(evidence: dict[str, Any]) -> tuple[str, float]:
    status = str(evidence.get("verification_status") or "").lower()
    proof_source = str(evidence.get("proof_source") or "").lower()
    if status in {"needs_confirmation", "conflicting"} or proof_source == "unknown":
        return "uncertain", COEFFICIENTS["uncertain"]
    verified_sources = {
        "document",
        "publication",
        "transcript",
        "certificate",
        "portfolio",
        "resume",
    }
    if proof_source in verified_sources:
        return "verified_document", COEFFICIENTS["verified_document"]
    if proof_source == "inferred":
        return "inferred", COEFFICIENTS["inferred"]
    return "user_stated", COEFFICIENTS["user_stated"]


def score_pair(requirement: dict[str, Any], evidence: dict[str, Any]) -> tuple[int, str]:
    req_tokens = tokens(requirement.get("requirement_text", ""))
    evidence_tokens = tokens(evidence)
    if not req_tokens or not evidence_tokens:
        return 0, "No comparable text."
    overlap = req_tokens & evidence_tokens
    coverage = len(overlap) / len(req_tokens)
    if coverage >= 0.6 and len(overlap) >= 2:
        score = 5
    elif coverage >= 0.4 and len(overlap) >= 2:
        score = 4
    elif coverage >= 0.25:
        score = 3
    elif overlap:
        score = 2
    else:
        score = 0
    reason = (
        f"Lexical baseline: {len(overlap)}/{len(req_tokens)} requirement terms overlap"
        + (f" ({', '.join(sorted(overlap)[:8])})." if overlap else ".")
    )
    return score, reason


def match_type(score: int) -> str:
    if score >= 4:
        return "direct"
    if score == 3:
        return "adjacent"
    if score in {1, 2}:
        return "transferable"
    return "none"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    req_data = json.loads(
        Path(args.requirements).expanduser().read_text(encoding="utf-8")
    )
    evidence_data = json.loads(
        Path(args.evidence).expanduser().read_text(encoding="utf-8")
    )
    requirements = req_data.get("requirements", req_data)
    evidence_items = evidence_data.get("evidence", evidence_data)
    if not isinstance(requirements, list) or not isinstance(evidence_items, list):
        raise ValueError("Requirements and evidence inputs must contain lists.")

    matrix = []
    for requirement in requirements:
        if not isinstance(requirement, dict):
            continue
        req_weight = weight(requirement)
        for evidence in evidence_items:
            if not isinstance(evidence, dict) or not evidence.get("resume_usable", True):
                continue
            credibility_level, coefficient = credibility(evidence)
            pair_score, reason = score_pair(requirement, evidence)
            matrix.append(
                {
                    "requirement_id": requirement.get("requirement_id", ""),
                    "evidence_id": evidence.get("evidence_id", ""),
                    "match_score": pair_score,
                    "requirement_weight": req_weight,
                    "source_credibility": requirement.get("source_credibility", ""),
                    "credibility_level": credibility_level,
                    "credibility_coefficient": coefficient,
                    "composite_score": round(pair_score * req_weight * coefficient, 3),
                    "match_type": match_type(pair_score),
                    "reason": reason,
                    "needs_review": True,
                }
            )

    output = Path(args.out).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"matches": matrix}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

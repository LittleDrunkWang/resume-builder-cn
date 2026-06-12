#!/usr/bin/env python3
"""Join final resume bullets to requirements, sources, evidence, and scores."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def by_id(items: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    return {str(item.get(key) or ""): item for item in items if isinstance(item, dict)}


def load_list(path: str, key: str) -> list[dict[str, Any]]:
    data = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    value = data.get(key, data) if isinstance(data, dict) else data
    if not isinstance(value, list):
        raise ValueError(f"{path} must contain a list or '{key}' list.")
    return [item for item in value if isinstance(item, dict)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bullets", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--matrix", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    bullets = load_list(args.bullets, "bullets")
    sources = load_list(args.sources, "sources")
    requirements = load_list(args.requirements, "requirements")
    evidence_items = load_list(args.evidence, "evidence")
    matches = load_list(args.matrix, "matches")

    source_map = by_id(sources, "source_id")
    requirement_map = by_id(requirements, "requirement_id")
    evidence_map = by_id(evidence_items, "evidence_id")
    match_map = {
        (str(item.get("requirement_id") or ""), str(item.get("evidence_id") or "")): item
        for item in matches
    }

    rows = []
    for index, bullet in enumerate(bullets, start=1):
        bullet_id = str(bullet.get("bullet_id") or f"BL-{index:03d}")
        content = str(bullet.get("resume_content") or bullet.get("bullet") or "")
        req_ids = bullet.get("requirement_ids") or [bullet.get("requirement_id")]
        evid_ids = bullet.get("evidence_ids") or [bullet.get("evidence_id")]
        req_ids = [str(item) for item in req_ids if item]
        evid_ids = [str(item) for item in evid_ids if item]
        if not req_ids or not evid_ids:
            rows.append(
                {
                    "bullet_id": bullet_id,
                    "resume_content": content,
                    "verification_status": "unlinked",
                    "notes": "Missing requirement or evidence link.",
                }
            )
            continue

        for req_id in req_ids:
            requirement = requirement_map.get(req_id, {})
            source = source_map.get(str(requirement.get("source_id") or ""), {})
            source_id = str(source.get("source_id", ""))
            for evid_id in evid_ids:
                evidence = evidence_map.get(evid_id, {})
                match = match_map.get((req_id, evid_id), {})
                trace_path = f"{bullet_id} -> {evid_id} -> {req_id}"
                if source_id:
                    trace_path = f"{trace_path} -> {source_id}"
                rows.append(
                    {
                        "bullet_id": bullet_id,
                        "resume_content": content,
                        "trace_path": trace_path,
                        "requirement_id": req_id,
                        "requirement_type": requirement.get("requirement_type", ""),
                        "source_id": source_id,
                        "job_source": source.get("url_or_description", ""),
                        "access_date": source.get("access_date", ""),
                        "source_credibility": source.get("credibility", ""),
                        "evidence_id": evid_id,
                        "candidate_proof_source": evidence.get("proof_source", ""),
                        "candidate_proof_reference": evidence.get(
                            "proof_reference", ""
                        ),
                        "match_score": match.get("match_score", ""),
                        "requirement_weight": match.get("requirement_weight", ""),
                        "composite_score": match.get("composite_score", ""),
                        "adoption_decision": bullet.get("adoption_decision", ""),
                        "rewrite_reason": bullet.get("rewrite_reason", ""),
                        "verification_status": evidence.get(
                            "verification_status", "needs_confirmation"
                        ),
                    }
                )

    output = Path(args.out).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"traceability": rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

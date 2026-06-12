#!/usr/bin/env python3
"""Block likely personal data, credentials, and resume artifacts from the repository."""

from __future__ import annotations

import argparse
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


BLOCKED_EXTENSIONS = {
    ".7z",
    ".doc",
    ".docx",
    ".key",
    ".numbers",
    ".odt",
    ".pages",
    ".pdf",
    ".ppt",
    ".pptx",
    ".rar",
    ".rtf",
    ".xls",
    ".xlsx",
    ".zip",
}
BLOCKED_NAME_TERMS = (
    "candidate-profile",
    "career-master-profile",
    "certificate",
    "generated-resume",
    "job-application-record",
    "personal-profile",
    "real-resume",
    "targeted-resume",
    "transcript",
    "个人档案",
    "真实简历",
    "求职记录",
    "成绩单",
    "证书",
)
EXCLUDED_PARTS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
EXCLUDED_NAMES = {".DS_Store", "Thumbs.db"}
TEXT_SUFFIXES = {
    "",
    ".css",
    ".html",
    ".json",
    ".md",
    ".ps1",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}


@dataclass(frozen=True)
class Rule:
    name: str
    pattern: re.Pattern[str]


RULES = (
    Rule(
        "private-email",
        re.compile(
            r"(?<![\w.+-])[A-Za-z0-9._%+-]+@"
            r"(?!example\.(?:com|org|net)\b)"
            r"(?!users\.noreply\.github\.com\b)"
            r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
        ),
    ),
    Rule("cn-mobile", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    Rule(
        "labelled-phone",
        re.compile(
            r"(?i)(?:phone|mobile|tel|电话|手机)\s*[:：]\s*"
            r"(?:\+?\d[\d ()-]{7,}\d)"
        ),
    ),
    Rule(
        "prc-id",
        re.compile(r"(?<!\d)\d{6}(?:18|19|20)\d{2}[01]\d[0-3]\d\d{3}[\dXx](?!\d)"),
    ),
    Rule(
        "labelled-student-id",
        re.compile(r"(?i)(?:student\s*id|学号)\s*[:：]\s*[A-Za-z0-9-]{5,}"),
    ),
    Rule(
        "labelled-person-name",
        re.compile(
            r"(?im)^\s*(?:full\s+name|legal\s+name|姓名)\s*[:：]\s*"
            r"(?!\{\{|<|待补充|需用户确认)[A-Za-z\u4e00-\u9fff][^\n]{1,48}$"
        ),
    ),
    Rule(
        "date-of-birth",
        re.compile(
            r"(?i)(?:date\s+of\s+birth|birth\s+date|出生日期|出生年月)"
            r"\s*[:：]\s*(?:19|20)\d{2}[-/.年]\d{1,2}"
        ),
    ),
    Rule(
        "wechat-id",
        re.compile(r"(?i)(?:wechat|微信)\s*[:：]\s*[A-Za-z][A-Za-z0-9_-]{5,}"),
    ),
    Rule(
        "orcid",
        re.compile(r"(?i)(?:orcid\s*[:：]?\s*)?\b\d{4}-\d{4}-\d{4}-[\dX]{4}\b"),
    ),
    Rule(
        "detailed-address",
        re.compile(
            r"(?i)(?:full\s+address|home\s+address|详细住址|家庭住址|现住址)"
            r"\s*[:：]\s*\S.{5,}"
        ),
    ),
    Rule(
        "local-user-path",
        re.compile(r"(?:/Users/[^/\s]+|/home/[^/\s]+|[A-Za-z]:\\Users\\[^\\\s]+)"),
    ),
    Rule(
        "private-key",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
    Rule(
        "credential-assignment",
        re.compile(
            r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)"
            r"\s*[:=]\s*[\"']?[A-Za-z0-9_./+=-]{16,}"
        ),
    ),
    Rule(
        "github-token",
        re.compile(r"\b(?:ghp|github_pat)_[A-Za-z0-9_]{20,}\b"),
    ),
    Rule(
        "aws-access-key",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ),
)


def repository_files(root: Path) -> list[Path]:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard"],
            check=True,
            capture_output=True,
            text=True,
        )
        paths = [root / line for line in result.stdout.splitlines() if line]
    except (subprocess.CalledProcessError, FileNotFoundError):
        paths = [path for path in root.rglob("*") if path.is_file()]
    return sorted(
        path
        for path in paths
        if path.is_file()
        and path.name not in EXCLUDED_NAMES
        and not (set(path.relative_to(root).parts) & EXCLUDED_PARTS)
    )


def has_fictional_marker(path: Path) -> bool:
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:8])
    except UnicodeDecodeError:
        return False
    return "fictional-data:" in head


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    findings: list[tuple[str, str, int | None]] = []

    for path in repository_files(root):
        relative = path.relative_to(root)
        lower_name = relative.as_posix().lower()

        if path.suffix.lower() in BLOCKED_EXTENSIONS:
            findings.append((relative.as_posix(), "blocked-document-extension", None))
            continue
        if any(term in lower_name for term in BLOCKED_NAME_TERMS):
            findings.append((relative.as_posix(), "candidate-artifact-filename", None))

        if relative.parts and relative.parts[0] == "examples":
            if path.suffix.lower() == ".md" and not has_fictional_marker(path):
                findings.append((relative.as_posix(), "missing-fictional-data-marker", 1))

        # The scanner necessarily contains literal forms of its own signatures.
        if relative.as_posix() == "scripts/scan_sensitive_data.py":
            continue

        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append((relative.as_posix(), "unexpected-binary-file", None))
            continue

        for line_number, line in enumerate(text.splitlines(), start=1):
            for rule in RULES:
                if rule.pattern.search(line):
                    findings.append((relative.as_posix(), rule.name, line_number))

    if findings:
        print("Sensitive-data scan failed. Matched values are intentionally redacted.")
        for filename, rule, line_number in findings:
            location = f"{filename}:{line_number}" if line_number else filename
            print(f"ERROR: {location}: {rule}")
        return 1

    print(f"OK: no unapproved sensitive data found under {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

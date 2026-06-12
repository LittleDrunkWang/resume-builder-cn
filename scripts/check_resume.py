#!/usr/bin/env python3
"""Run lightweight structural and content checks on an HTML resume."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class ResumeParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: dict[str, int] = {}
        self.links: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True)
    args = parser.parse_args()

    path = Path(args.html).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)

    source = path.read_text(encoding="utf-8")
    parsed = ResumeParser()
    parsed.feed(source)
    visible_text = " ".join(part.strip() for part in parsed.text_parts if part.strip())

    errors: list[str] = []
    warnings: list[str] = []

    if re.search(r"\{\{[^{}]+\}\}", source):
        errors.append("Unresolved {{...}} template placeholders remain.")
    if parsed.tags.get("h1", 0) != 1:
        errors.append("The resume must contain exactly one h1.")
    if parsed.tags.get("section", 0) < 3:
        warnings.append("Fewer than three resume sections were found.")
    if parsed.tags.get("li", 0) < 2:
        warnings.append("Very few achievement bullets were found.")
    if "@media print" not in source or "@page" not in source:
        errors.append("Print CSS must include both @media print and @page.")
    if "keep-token" not in source and "nowrap" not in source:
        warnings.append(
            "No no-break token class found; protect short education/profile fields from mid-token line breaks."
        )
    if re.search(r"word-break\s*:\s*break-all", source, flags=re.IGNORECASE):
        errors.append("Avoid word-break: break-all; it can split Chinese majors or technical terms.")
    if "<li" in source.lower() and "text-align-last" not in source:
        warnings.append(
            "List items do not define text-align-last; mixed Chinese/English bullets may have uneven right edges."
        )
    if re.search(r"<li\b[^>]*>.*?<br\b", source, flags=re.IGNORECASE | re.DOTALL):
        warnings.append(
            "A bullet contains a manual <br>; avoid hard line breaks used only for visual alignment."
        )
    if "<script" in source.lower():
        warnings.append("Runtime JavaScript is unnecessary for a printable resume.")
    if re.search(r"https?://fonts\.", source, flags=re.IGNORECASE):
        warnings.append("Remote font dependency found; prefer a self-contained font stack.")
    if len(visible_text) < 500:
        warnings.append("The resume contains little visible text; verify completeness.")
    if len(visible_text) > 9000:
        warnings.append("The resume is unusually dense; verify page count and readability.")

    for href in parsed.links:
        if href.startswith(("http://", "https://", "mailto:", "tel:")):
            continue
        if href.startswith("#"):
            continue
        warnings.append(f"Review nonstandard or relative link: {href}")

    print(f"Checked: {path}")
    for item in errors:
        print(f"ERROR: {item}")
    for item in warnings:
        print(f"WARNING: {item}")
    if not errors and not warnings:
        print("OK: no structural issues found.")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Render a self-contained HTML resume to PDF with a Chromium-family browser."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_browser(explicit: str = "") -> Path:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())

    if sys.platform == "darwin":
        candidates.extend(
            [
                Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
                Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
            ]
        )
    elif os.name == "nt":
        for root_name in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            root = os.environ.get(root_name)
            if root:
                candidates.extend(
                    [
                        Path(root) / "Google/Chrome/Application/chrome.exe",
                        Path(root) / "Microsoft/Edge/Application/msedge.exe",
                    ]
                )
    else:
        for command in (
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
            "microsoft-edge",
        ):
            found = shutil.which(command)
            if found:
                candidates.append(Path(found))

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()

    raise FileNotFoundError(
        "No compatible Chrome, Edge, or Chromium executable was found. "
        "Pass its path with --browser."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="input_html", required=True)
    parser.add_argument("--out", dest="output_pdf", required=True)
    parser.add_argument("--paper", choices=("A4", "Letter"), default="A4")
    parser.add_argument("--browser", default="")
    args = parser.parse_args()

    input_html = Path(args.input_html).expanduser().resolve()
    output_pdf = Path(args.output_pdf).expanduser().resolve()
    if not input_html.is_file() or input_html.suffix.lower() not in {".html", ".htm"}:
        raise ValueError(f"Input must be an existing HTML file: {input_html}")

    content = input_html.read_text(encoding="utf-8")
    if "{{" in content or "}}" in content:
        raise ValueError("The HTML still contains unresolved {{...}} placeholders.")
    if "@page" not in content:
        raise ValueError("The HTML must define @page print CSS before PDF export.")
    if args.paper == "Letter" and "size: A4" in content:
        print(
            "Warning: template CSS specifies A4. Update @page to Letter for exact output.",
            file=sys.stderr,
        )

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser(args.browser)
    command = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--hide-scrollbars",
        "--no-pdf-header-footer",
        f"--print-to-pdf={output_pdf}",
        input_html.as_uri(),
    ]
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0 or not output_pdf.is_file():
        raise RuntimeError(
            f"Browser PDF export failed with code {result.returncode}:\n{result.stdout}"
        )

    print(output_pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

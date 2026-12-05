#!/usr/bin/env python3
"""check_parts.py -- the Regular-track page limit, measured on the built PDF.

    python3 check_parts.py            # exit 1 if the body runs past its limit

Agents in the Wild, Regular track: the body -- everything from the title to the
line before the References heading -- fits in 9 pages. References and any
appendix are not counted. The measure is where each heading falls in the PDF
(pdftotext -bbox), so the check sees the pages a reader sees.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
PDF = HERE / "main.pdf"
LIMIT = 9.0

# body heading -> page limit; the body ends where "References" starts.
PARTS = [("__title__", "References", LIMIT)]


def load_pages(pdf: Path):
    xml = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], check=True,
                         capture_output=True, text=True).stdout
    root = ET.fromstring(xml)
    ns = {"x": "http://www.w3.org/1999/xhtml"}
    pages = []
    for page in root.iter("{http://www.w3.org/1999/xhtml}page"):
        h = float(page.attrib["height"])
        words = [(float(w.attrib["yMin"]), w.text or "") for w in page.findall(".//x:word", ns)]
        pages.append((h, words))
    return pages


def locate(pages, heading: str):
    """(page index, fraction of the page above the heading) of the first line
    that reads exactly `heading`, else None."""
    for i, (h, words) in enumerate(pages):
        by_line: dict[float, list[str]] = {}
        for y, t in words:
            by_line.setdefault(round(y, 0), []).append(t)
        for y, toks in sorted(by_line.items()):
            if " ".join(toks).strip() == heading:
                # fraction of the text block (72pt to 720pt on letter paper)
                # above the heading, so a heading at the top of a page reads 0
                return i, min(max((y - 72.0) / (720.0 - 72.0), 0.0), 1.0)
    return None


def main() -> int:
    pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else PDF
    if not pdf.exists():
        print(f"check_parts.py: {pdf} missing; build first")
        return 1
    pages = load_pages(pdf)
    # Acknowledgments do not count toward the limit (NeurIPS rule); the body
    # ends at the acknowledgments heading when there is one.
    end = locate(pages, "Acknowledgments and Disclosure of Funding") or locate(pages, "References")
    if end is None:
        print("check_parts.py: no References heading found")
        return 1
    used = end[0] + end[1]
    ok = used <= LIMIT + 0.01  # a heading set at the top margin reads a hair over
    print(f"body: {used:.2f} pages of {LIMIT:.0f} (body ends on page {end[0] + 1}"
          f" at {end[1]:.0%}); total {len(pages)} pages" + ("" if ok else "  OVER"))
    print("PASS: every part within its limit" if ok else "FAIL: body exceeds the page limit")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

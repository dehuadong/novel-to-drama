#!/usr/bin/env python3
"""Inventory suspicious placeholder and private-use glyphs without correcting them."""
from __future__ import annotations

import argparse
import json
import stat
from pathlib import Path

SUSPICIOUS = {"?": "ASCII_QUESTION_MARK", "\ufffd": "REPLACEMENT_CHARACTER"}


def scan_text(text: str) -> list[dict]:
    findings = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for column, char in enumerate(line, 1):
            codepoint = ord(char)
            kind = SUSPICIOUS.get(char)
            if kind is None and 0xE000 <= codepoint <= 0xF8FF:
                kind = "PRIVATE_USE_AREA"
            if kind:
                findings.append({
                    "line": line_no,
                    "column": column,
                    "character": char,
                    "codepoint": f"U+{codepoint:04X}",
                    "kind": kind,
                    "context": line[max(0, column - 26):column + 25],
                })
    return findings


def scan_project(project_root: Path, edition_dir: str) -> dict:
    chapters_dir = project_root / edition_dir / "chapters"
    try:
        chapters_stat = chapters_dir.stat()
    except FileNotFoundError:
        return {
            "check": "P1_SUSPECT_GLYPH_INVENTORY",
            "interpretation": "Inventory only. Each hit requires human/source review; no character is automatically replaced.",
            "edition_dir": edition_dir,
            "chapter_files": 0,
            "occurrence_count": 0,
            "status": "not_scanned",
            "reason": "chapters_directory_missing",
            "chapters": [],
        }
    if not stat.S_ISDIR(chapters_stat.st_mode):
        return {
            "check": "P1_SUSPECT_GLYPH_INVENTORY",
            "interpretation": "Inventory only. Each hit requires human/source review; no character is automatically replaced.",
            "edition_dir": edition_dir,
            "chapter_files": 0,
            "occurrence_count": 0,
            "status": "not_scanned",
            "reason": "chapters_path_not_directory",
            "chapters": [],
        }

    chapter_paths = sorted(path for path in chapters_dir.iterdir()
                           if path.is_file() and path.suffix == ".txt")
    if not chapter_paths:
        return {
            "check": "P1_SUSPECT_GLYPH_INVENTORY",
            "interpretation": "Inventory only. Each hit requires human/source review; no character is automatically replaced.",
            "edition_dir": edition_dir,
            "chapter_files": 0,
            "occurrence_count": 0,
            "status": "not_scanned",
            "reason": "no_txt_chapters",
            "chapters": [],
        }

    chapters = []
    for path in chapter_paths:
        findings = scan_text(path.read_text(encoding="utf-8"))
        chapters.append({
            "file": path.name,
            "occurrence_count": len(findings),
            "counts_by_kind": {
                kind: sum(item["kind"] == kind for item in findings)
                for kind in ("ASCII_QUESTION_MARK", "REPLACEMENT_CHARACTER", "PRIVATE_USE_AREA")
            },
            "findings": findings,
        })
    total = sum(item["occurrence_count"] for item in chapters)
    return {
        "check": "P1_SUSPECT_GLYPH_INVENTORY",
        "interpretation": "Inventory only. Each hit requires human/source review; no character is automatically replaced.",
        "edition_dir": edition_dir,
        "chapter_files": len(chapters),
        "occurrence_count": total,
        "status": "review_required" if total else "no_hits",
        "chapters": chapters,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--edition-dir", default="01-original-research/authoritative-text/san-sui-ping-yao-40-wuguo-v0.1")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--strict", action="store_true", help="Return non-zero when suspicious glyphs are found")
    args = parser.parse_args()
    report = scan_project(args.project.resolve(), args.edition_dir)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k != "chapters"}, ensure_ascii=False, indent=2))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    if report["status"] == "not_scanned":
        return 2
    return 1 if args.strict and report["occurrence_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

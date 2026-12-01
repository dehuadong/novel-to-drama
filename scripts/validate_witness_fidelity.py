#!/usr/bin/env python3
"""Check candidate text against its declared digital witness plus exact approved edits.

This is a transfer-fidelity check only. It does not proofread the witness, collate
independent editions, or certify historical edition identity.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHAPTERS = [
    "第一", "第二", "第三", "第四", "第五", "第六", "第七", "第八", "第九", "第十",
    "第十一", "第十二", "第十三", "第十四", "第十五", "第十六", "第十七", "第十八", "第十九", "第二十",
    "第二十一", "第二十二", "第二十三", "第二十四", "第二十五", "第二十六", "第二十七", "第二十八", "第二十九", "第三十",
    "第三十一", "第三十二", "第三十三", "第三十四", "第三十五", "第三十六", "第三十七", "第三十八", "第三十九", "第四十",
]
METADATA_PREFIXES = (
    "来源：", "来源页面：", "页面：", "目录：", "获取日期：", "状态：", "文本层：",
    "版本身份：", "版本边界：", "使用边界：", "平台元数据：", "回目：", "完整性：",
    "原文疑字说明：", "标题：", "来源关系：", "性质：",
)


def normalize_witness_body(text: str) -> str:
    """Remove only documented acquisition metadata and generated navigation headings."""
    lines = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    kept = []
    for line in lines:
        if line.startswith("## "):
            continue
        if line.startswith(METADATA_PREFIXES):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def compare_chapter(source_text: str, edited_text: str) -> dict:
    source_body = normalize_witness_body(source_text)
    edited_body = normalize_witness_body(edited_text)
    if source_body == edited_body:
        return {"identical": True, "source_chars": len(source_body), "edited_chars": len(edited_body), "first_difference": None}
    limit = min(len(source_body), len(edited_body))
    offset = 0
    while offset < limit and source_body[offset] == edited_body[offset]:
        offset += 1
    return {
        "identical": False,
        "source_chars": len(source_body),
        "edited_chars": len(edited_body),
        "first_difference": {
            "offset": offset,
            "source_excerpt": source_body[max(0, offset - 60):offset + 180],
            "edited_excerpt": edited_body[max(0, offset - 60):offset + 180],
        },
    }


def load_approved_edits(project_root: Path, approved_edits_file: str | None = None) -> dict[str, list[dict]]:
    path = Path(approved_edits_file) if approved_edits_file else project_root / "00-project" / "approved-text-edits.json"
    if not path.is_absolute():
        path = project_root / path
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0" or not isinstance(data.get("approved_edits"), list):
        raise ValueError("approved-text-edits.json schema is invalid")
    grouped: dict[str, list[dict]] = {}
    seen_ids = set()
    for item in data["approved_edits"]:
        required = ("decision_id", "chapter", "source_text", "edited_text", "occurrences")
        if not all(item.get(key) for key in required):
            raise ValueError("approved edit is missing required fields")
        if item["decision_id"] in seen_ids:
            raise ValueError(f"duplicate approved edit decision_id: {item['decision_id']}")
        if item["chapter"] not in CHAPTERS:
            raise ValueError(f"approved edit has unknown chapter: {item['chapter']}")
        if not isinstance(item["occurrences"], int) or item["occurrences"] < 1:
            raise ValueError(f"approved edit has invalid occurrences: {item['decision_id']}")
        if item["source_text"] == item["edited_text"]:
            raise ValueError(f"approved edit does not change text: {item['decision_id']}")
        seen_ids.add(item["decision_id"])
        grouped.setdefault(item["chapter"], []).append(item)
    return grouped


def validate(project_root: Path, source_dir: str, edition_dir: str, approved_edits_file: str | None = None) -> dict:
    source_root = project_root / source_dir
    edited_root = project_root / edition_dir / "chapters"
    try:
        approved_by_chapter = load_approved_edits(project_root, approved_edits_file)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {
            "check": "P1_WITNESS_TRANSFER_FIDELITY",
            "scope": "WUGUO source body plus exact registered author-approved edits versus candidate edited reading copy",
            "interpretation": "Transfer fidelity only; not proofreading, independent collation, or edition authentication.",
            "expected_chapters": len(CHAPTERS),
            "passed_chapters": 0,
            "failed_chapters": len(CHAPTERS),
            "status": "failed",
            "error": f"approved edits registry invalid: {exc}",
            "chapters": [],
        }

    results = []
    for number in CHAPTERS:
        source_path = source_root / f"{number}回全文WUGUO.txt"
        edited_path = edited_root / f"{number}回.txt"
        if not source_path.is_file() or not edited_path.is_file():
            results.append({
                "chapter": number,
                "identical": False,
                "error": "source or edited chapter file is missing",
                "source_exists": source_path.is_file(),
                "edited_exists": edited_path.is_file(),
            })
            continue
        source_body = normalize_witness_body(source_path.read_text(encoding="utf-8"))
        edited_body = normalize_witness_body(edited_path.read_text(encoding="utf-8"))
        expected_body = source_body
        applied = []
        edit_error = None
        for item in approved_by_chapter.get(number, []):
            actual_count = expected_body.count(item["source_text"])
            if actual_count != item["occurrences"]:
                edit_error = (
                    f"approved edit {item['decision_id']} expected {item['occurrences']} "
                    f"source occurrence(s), found {actual_count}"
                )
                break
            expected_body = expected_body.replace(item["source_text"], item["edited_text"], item["occurrences"])
            applied.append(item["decision_id"])
        if edit_error:
            result = {
                "identical": False,
                "source_chars": len(source_body),
                "edited_chars": len(edited_body),
                "approved_edits_applied": applied,
                "error": edit_error,
                "first_difference": None,
            }
        else:
            result = compare_chapter(expected_body, edited_body)
            result["approved_edits_applied"] = applied
            result["source_identical"] = source_body == edited_body
        results.append({"chapter": number, **result})
    passed = sum(item.get("identical") is True for item in results)
    return {
        "check": "P1_WITNESS_TRANSFER_FIDELITY",
        "scope": "WUGUO source body plus exact registered author-approved edits versus candidate edited reading copy",
        "interpretation": "A chapter passes only when all differences are exactly covered by the approved-edits registry; this does not certify proofreading or historical edition identity.",
        "approved_edit_count": sum(len(items) for items in approved_by_chapter.values()),
        "expected_chapters": len(CHAPTERS),
        "passed_chapters": passed,
        "failed_chapters": len(CHAPTERS) - passed,
        "status": "passed" if passed == len(CHAPTERS) else "failed",
        "chapters": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Project root")
    parser.add_argument("--source-dir", default="01-original-research/digital-witnesses/wuguo")
    parser.add_argument("--edition-dir", default="01-original-research/authoritative-text/san-sui-ping-yao-40-wuguo-v0.1")
    parser.add_argument("--approved-edits", help="Optional path to approved text edits JSON, relative to project root by default")
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    report = validate(args.project.resolve(), args.source_dir, args.edition_dir, args.approved_edits)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())

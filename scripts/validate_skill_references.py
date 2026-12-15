#!/usr/bin/env python3
"""Validate active skill-ID resource references and parallel-orchestrator boundaries."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKILL_NAME = re.compile(r"(?m)^name: ([a-z0-9-]+)$")
RELATIVE_CROSS_SKILL = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:\.\./)+(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)"
)
PHYSICAL_CROSS_SKILL = re.compile(
    r"\.agents/skills/(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)"
)
LOGICAL_REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_./-])(?P<target>[a-z0-9-]+)/references/"
    r"(?P<file>[A-Za-z0-9._-]+\.md)(?:#(?P<anchor>[A-Za-z0-9_-]+))?"
)
HISTORICAL_SOURCE_NAMESPACES = {
    "short-drama-director", "sd-combat-engine", "sd-real-engine", "sd-xuanhuan-engine"
}
ORCHESTRATORS = {
    "drama-director": "storyboard-director",
    "storyboard-director": "drama-director",
}


def skill_ids(skill_root: Path) -> set[str]:
    found = set()
    for skill_dir in skill_root.iterdir():
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            continue
        match = SKILL_NAME.search(skill_file.read_text(encoding="utf-8"))
        if match:
            found.add(match.group(1))
    return found


def anchor_count(text: str, anchor: str) -> int:
    comment = re.compile(rf"(?m)^<!--\\s*{re.escape(anchor)}\\s*-->\\s*$")
    labelled = re.compile(rf"(?m)^锚点：`{re.escape(anchor)}`\\s*$")
    return len(comment.findall(text)) + len(labelled.findall(text))


def inspect_reference_text(
    source_skill: str,
    source_path: str,
    text: str,
    known_skills: set[str],
    read_target,
) -> list[str]:
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        for match in RELATIVE_CROSS_SKILL.finditer(line):
            target = match.group("target")
            if target != source_skill:
                errors.append(
                    f"{source_path}:{number}: CROSS_SKILL_RELATIVE_PATH: {match.group(0)}"
                )
        for match in PHYSICAL_CROSS_SKILL.finditer(line):
            target = match.group("target")
            if target != source_skill:
                errors.append(
                    f"{source_path}:{number}: CROSS_SKILL_PHYSICAL_PATH: {match.group(0)}"
                )
        for match in LOGICAL_REFERENCE.finditer(line):
            target = match.group("target")
            filename = match.group("file")
            anchor = match.group("anchor") or ""
            if target not in known_skills:
                if target not in HISTORICAL_SOURCE_NAMESPACES:
                    errors.append(
                        f"{source_path}:{number}: UNKNOWN_SKILL_ID: {target}"
                    )
                continue
            if source_skill != target and not anchor:
                errors.append(
                    f"{source_path}:{number}: CROSS_SKILL_ANCHOR_REQUIRED: {target}/references/{filename}"
                )
            target_rel = f".agents/skills/{target}/references/{filename}"
            target_text = read_target(target, filename)
            if target_text is None:
                errors.append(
                    f"{source_path}:{number}: MISSING_REFERENCE_TARGET: {target_rel}"
                )
            elif anchor:
                count = anchor_count(target_text, anchor)
                if count != 1:
                    errors.append(
                        f"{source_path}:{number}: REFERENCE_ANCHOR_COUNT_{count}: {target_rel}#{anchor}"
                    )
    return errors


def validate_repository(root: Path) -> list[str]:
    root = root.resolve()
    skill_root = root / ".agents" / "skills"
    known = skill_ids(skill_root)
    errors = []
    cache = {}

    def read_target(skill: str, filename: str):
        key = (skill, filename)
        if key not in cache:
            path = skill_root / skill / "references" / filename
            try:
                cache[key] = path.read_text(encoding="utf-8") if path.is_file() else None
            except OSError:
                cache[key] = None
        return cache[key]

    # Current skills and their references are active sources. The legacy
    # orchestrator remains a migration archive until the separately scoped I-E.
    for skill_dir in sorted(skill_root.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name == "ancient-text-to-drama":
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            continue
        match = SKILL_NAME.search(skill_file.read_text(encoding="utf-8"))
        if not match or match.group(1) != skill_dir.name:
            errors.append(
                f"{skill_file.relative_to(root)}:1: SKILL_ID_DIRECTORY_MISMATCH"
            )
        sources = [skill_file]
        refs = skill_dir / "references"
        if refs.is_dir():
            sources.extend(sorted(refs.glob("*.md")))
        for source in sources:
            text = source.read_text(encoding="utf-8")
            errors.extend(
                inspect_reference_text(
                    skill_dir.name, str(source.relative_to(root)), text, known, read_target
                )
            )

    # A and B may invoke their own phase skills, but may not call or import
    # the other orchestrator. Check executable scripts, not explanatory prose.
    for owner, forbidden in ORCHESTRATORS.items():
        scripts = skill_root / owner / "scripts"
        if not scripts.is_dir():
            continue
        for source in sorted(scripts.rglob("*.py")):
            text = source.read_text(encoding="utf-8")
            for number, line in enumerate(text.splitlines(), 1):
                if forbidden in line:
                    errors.append(
                        f"{source.relative_to(root)}:{number}: CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY: {forbidden}"
                    )
                if re.search(r"sys\\.path\\.(?:insert|append)", line):
                    errors.append(
                        f"{source.relative_to(root)}:{number}: GLOBAL_SYS_PATH_MUTATION"
                    )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = validate_repository(args.repo)
    if errors:
        print("\\n".join(errors))
        print(f"FAILED: {len(errors)} skill reference/isolation violation(s)")
        return 1
    print("PASS: active skill IDs, logical resource references, anchors, and A/B runtime isolation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

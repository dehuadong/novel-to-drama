#!/usr/bin/env python3
"""Produce a reproducible final audit of the two independent orchestrators."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_skill_references as refs

SKILLS = ROOT / ".agents/skills"
A = SKILLS / "screenplay-engine"
B = SKILLS / "storyboard-director"
LOGICAL = re.compile(r"(?<![A-Za-z0-9_./-])([a-z0-9-]+)/references/([A-Za-z0-9._-]+\.md)(?:#([A-Za-z0-9_-]+))?")
RELATIVE = re.compile(r"(?<![A-Za-z0-9_.-])(?:\.\./)+([a-z0-9-]+)/(?:references/|SKILL\.md)")
PHYSICAL = re.compile(r"\.agents/skills/([a-z0-9-]+)/(?:references/|SKILL\.md)")


def read(path):
    return path.read_text(encoding="utf-8")


def json_file(path):
    return json.loads(read(path))


def registry_target(reference):
    parts = Path(reference).parts
    if Path(reference).is_absolute() or len(parts) < 2 or any(part in ("", ".", "..") for part in parts):
        return None
    owner = (SKILLS / parts[0]).resolve()
    target = (owner / Path(*parts[1:])).resolve()
    try:
        owner.relative_to(SKILLS.resolve())
        target.relative_to(owner)
    except ValueError:
        return None
    skill_file = owner / "SKILL.md"
    match = refs.SKILL_NAME.search(read(skill_file)) if skill_file.is_file() else None
    return target if match and match.group(1) == parts[0] and target.is_file() else None


def phase_enum(schema, *path):
    node = schema
    for key in path:
        node = node[key]
    return node["enum"]


ENTRIES = "SOURCE EXTERNAL CHARACTER STORY PLAN WRITE REVIEW PUBLISH".split()


def isolated_methods():
    with tempfile.TemporaryDirectory() as folder:
        skill = shutil.copytree(A, Path(folder) / A.name)
        for entry in ENTRIES:
            task = entry.lower()
            result = subprocess.run(
                [sys.executable, "-I", str(skill / "scripts/screenplay.py"), "assemble", "-"],
                input=json.dumps(dict(task=task, idea="停电时，护士交出备用电池", episode="standalone")),
                cwd=folder, capture_output=True, encoding="utf-8", timeout=30)
            methods = {} if result.returncode else json.loads(result.stdout).get("methods", {})
            if not methods.get(task, "").strip() or any(
                    not any(ref.read_text(encoding="utf-8") == body and
                            f"(references/{ref.name})" in read(skill / "SKILL.md")
                            for ref in (skill / "references").glob("*.md"))
                    for body in methods.values()):
                print(f"ASSEMBLY_ERROR | {task} | {result.stderr or result.stdout[:300]}")
                return False
    return True


def main(argv=None):
    global ROOT, SKILLS, A, B
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--skills-dir", type=Path, help="技能集合目录；默认 <repo>/.agents/skills")
    args = parser.parse_args(argv)
    ROOT = args.repo.expanduser().resolve()
    SKILLS = args.skills_dir.expanduser().resolve() if args.skills_dir else ROOT / ".agents" / "skills"
    A, B = SKILLS / "screenplay-engine", SKILLS / "storyboard-director"
    b_project = json_file(B / "references/production-project.schema.json")
    b_state = json_file(B / "references/production-state.schema.json")
    a_skill, b_skill = read(A / "SKILL.md"), read(B / "SKILL.md")
    a_cli, b_cli = read(A / "scripts/screenplay.py"), read(B / "scripts/production.py")
    b_runtime = read(B / "scripts/production_runtime.py")
    b_tasks = json_file(B / "references/task-definitions.json")
    b_registry = json_file(B / "references/resource-registry.json")
    known = refs.skill_ids(SKILLS)

    errors = refs.validate_repository(ROOT)
    b_phases = phase_enum(b_project, "properties", "scope", "properties", "enabled_phases", "items")
    b_state_phases = phase_enum(b_state, "properties", "phases", "items", "properties", "phase")

    task_rows = b_tasks if isinstance(b_tasks, list) else b_tasks.get("tasks", [])
    task_ids = {row.get("id") for row in task_rows}
    p10_t01 = next((row for row in task_rows if row.get("id") == "N2D-P10-T01"), {})
    p0b_ids = {row.get("id") for row in task_rows if str(row.get("id", "")).startswith("N2D-P0B-")}
    registry_rows = b_registry if isinstance(b_registry, list) else b_registry.get("resources", [])
    registry_missing = []
    for row in registry_rows:
        path = row.get("path")
        if path and registry_target(path) is None:
            registry_missing.append((row.get("id"), path))

    p14_skill = read(SKILLS / "ai-production-prompt-development/SKILL.md")
    production_test = read(ROOT / "tests/test_production_runtime.py")
    workflow = read(ROOT / ".github/workflows/validate.yml")

    mapping = []
    scan_files = []
    for skill_dir in sorted(SKILLS.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name == "ancient-text-to-drama":
            continue
        scan_files.extend([skill_dir / "SKILL.md"] if (skill_dir / "SKILL.md").is_file() else [])
        ref_dir = skill_dir / "references"
        if ref_dir.is_dir():
            scan_files.extend(sorted(ref_dir.glob("*.md")))
    for source in scan_files:
        owner = source.parent.parent.name
        for number, line in enumerate(read(source).splitlines(), 1):
            for match in LOGICAL.finditer(line):
                target, filename, anchor = match.groups()
                if target in known and target != owner:
                    mapping.append((str(source.relative_to(ROOT)), number,
                                    f"{target}/references/{filename}" + (f"#{anchor}" if anchor else "")))

    checks = {
        "A isolated method assembly": isolated_methods(),
        "B project phases exactly P10-P14": b_phases == [f"P{i}" for i in range(10, 15)],
        "B state phases exactly P10-P14": b_state_phases == [f"P{i}" for i in range(10, 15)],
        "B P0-B anchors": all(f"N2D-P0B-T0{i}" in b_skill for i in range(1, 6)),
        "B task registry contains P0-B and P10": p0b_ids == {f"N2D-P0B-T0{i}" for i in range(1, 6)} and all(f"N2D-P10-T0{i}" in task_ids for i in range(1, 6)),
        "P10 task depends only on B P0-B T05": p10_t01.get("dependencies") == ["N2D-P0B-T05"],
        "B registry has no missing logical skill resources": not registry_missing,
        "B P10 test proves production-only workspace": "test_full_production_entry_without_a_or_legacy" in production_test and "N2D-P10-T01" in production_test and "screenplay-state.json" in production_test and "screenplay-engine" in production_test,
        "P14 remains stage acceptance skill": "N2D-ENTRY-P14" in p14_skill and "`ai-production-prompt-development`负责`visual-asset-prompt-design`—`audio-editing-design`产物" in p14_skill and "不另建第二套路由表" in p14_skill,
        "CI retains one validation job and required gates": workflow.count("  validate:") == 1 and "validate_skill_references.py" in workflow and "unittest discover -s tests" in workflow and "validate_skills.py" in workflow and "style_library.py validate" in workflow,
        "A/B CLI entrypoints are distinct": "screenplay-engine" in a_cli and "storyboard-director" not in a_cli and "storyboard-director" in b_cli and "screenplay-engine" not in b_cli,
        "A/B runtime scripts do not reference each other": not refs.inspect_orchestrator_script("screenplay-engine", "screenplay.py", a_cli) and not refs.inspect_orchestrator_script("storyboard-director", "production.py", b_cli) and not refs.inspect_orchestrator_script("storyboard-director", "production_runtime.py", b_runtime),
        "Production registry excludes screenplay engine": all(
            not row.get("path", "").startswith(A.name + "/") for row in registry_rows),
    }

    print("I-D-08 FINAL AUDIT — MACHINE-REPRODUCIBLE SUMMARY")
    print(f"active_skill_ids={len(known)}")
    print(f"active_skill_sources_scanned={len(scan_files)}")
    print(f"cross_skill_logical_reference_occurrences={len(mapping)}")
    print(f"resource_registry_entries={len(registry_rows)}")
    print(f"unit_test_files={len(list((ROOT / 'tests').glob('test_*.py')))}")
    print(f"legacy_archive_present={(SKILLS / 'ancient-text-to-drama').is_dir()}")
    print("\nARCHITECTURE CHECKS")
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'} | {label}")
    print(f"reference_validator_errors={len(errors)}")
    for error in errors:
        print(f"REFERENCE_ERROR | {error}")
    print(f"registry_missing_paths={len(registry_missing)}")
    for ident, path in registry_missing:
        print(f"REGISTRY_MISSING | {ident} | {path}")
    print("\nCROSS-SKILL LOGICAL REFERENCE MAP")
    for source, line, target in mapping:
        print(f"{source}:{line} -> {target}")
    failed = [label for label, passed in checks.items() if not passed]
    if failed or errors or registry_missing:
        print(f"FAILED: {len(failed)} architecture check(s), {len(errors)} reference error(s), {len(registry_missing)} missing registry path(s)")
        return 1
    print("PASS: all deterministic I-D-08 audit checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

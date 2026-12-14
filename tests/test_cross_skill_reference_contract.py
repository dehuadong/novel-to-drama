import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / ".agents" / "skills"
LEGACY_ID = "ancient-text-to-drama"
TEXT_SUFFIXES = {".md", ".json", ".py", ".yaml", ".yml", ".toml"}
ROOT_RESOURCE = re.compile(
    r"(?P<path>\.agents/skills/[a-z0-9-]+/references/[A-Za-z0-9._/-]+\.md)"
    r"(?:#(?P<anchor>[A-Za-z0-9_-]+))?"
)
RELATIVE_SKILL = re.compile(
    r"(?:\.\./)+(?P<target>[a-z0-9][a-z0-9-]+)/"
    r"(?=(?:SKILL\.md|references/|scripts/))"
)


def skill_ids(root=ROOT):
    return {
        path.parent.name
        for path in (root / ".agents" / "skills").glob("*/SKILL.md")
    }


def source_files(root=ROOT):
    candidates = []
    for base in (root / ".agents" / "skills", root / "tests", root / "scripts",
                 root / ".github" / "workflows"):
        if base.exists():
            candidates.extend(path for path in base.rglob("*")
                              if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES)
    candidates.extend(path for path in (root / "AGENTS.md", root / "README.md") if path.is_file())
    return sorted(set(candidates))


def relative_skill_violations(path, text, ids):
    rel = path.relative_to(ROOT).as_posix() if path.is_absolute() else path.as_posix()
    owner = None
    parts = rel.split("/")
    if len(parts) >= 3 and parts[0:2] == [".agents", "skills"]:
        owner = parts[2]
    violations = []
    for match in RELATIVE_SKILL.finditer(text):
        target = match.group("target")
        if target in ids and target != owner:
            violations.append((target, match.start()))
    return violations


def root_resource_violations(root, text, owner=None):
    violations = []
    for match in ROOT_RESOURCE.finditer(text):
        target_skill = match.group("path").split("/")[2]
        if owner and target_skill == owner:
            continue
        path = root / match.group("path")
        anchor = match.group("anchor")
        if not path.is_file():
            violations.append((match.group("path"), "missing-file"))
            continue
        if not anchor:
            violations.append((match.group("path"), "missing-anchor"))
            continue
        if anchor not in path.read_text(encoding="utf-8"):
            violations.append((match.group("path"), f"unresolved-anchor:{anchor}"))
    return violations


def legacy_runtime_violations(path, text):
    rel = path.relative_to(ROOT).as_posix() if path.is_absolute() else path.as_posix()
    if rel.startswith(f".agents/skills/{LEGACY_ID}/"):
        return []
    if rel.startswith(".agents/skills/") and LEGACY_ID in text:
        return [LEGACY_ID]
    needle = f".agents/skills/{LEGACY_ID}/"
    return [needle] if needle in text else []


class CrossSkillReferenceContractTests(unittest.TestCase):
    def test_active_repository_has_no_cross_skill_relative_resource_paths(self):
        ids = skill_ids()
        violations = []
        for path in source_files():
            if path.resolve() == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8")
            for target, offset in relative_skill_violations(path, text, ids):
                line = text.count("\\n", 0, offset) + 1
                violations.append(f"{path.relative_to(ROOT)}:{line} -> {target}")
        self.assertEqual(violations, [], "Cross-skill calls must use skill IDs and cross-skill resources must use repository-root paths.")

    def test_active_skill_files_have_no_unresolved_repository_root_resource_links(self):
        violations = []
        for path in sorted(SKILLS_ROOT.glob("*/**/*")):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if path.relative_to(ROOT).parts[2] == LEGACY_ID:
                continue
            text = path.read_text(encoding="utf-8")
            owner = path.relative_to(ROOT).parts[2]
            for target, reason in root_resource_violations(ROOT, text, owner=owner):
                violations.append(f"{path.relative_to(ROOT)} -> {target} ({reason})")
        self.assertEqual(violations, [], "Every repository-root resource reference in an active skill must resolve to a file and a real anchor.")

    def test_active_repository_has_no_legacy_orchestrator_runtime_paths(self):
        violations = []
        for path in source_files():
            if path == Path(__file__):
                continue
            text = path.read_text(encoding="utf-8")
            for target in legacy_runtime_violations(path, text):
                violations.append(str(path.relative_to(ROOT)) + " -> " + target)
        self.assertEqual(violations, [], "The legacy orchestrator may remain only inside its own migration-source directory.")

    def test_negative_cross_skill_relative_path_is_detected(self):
        sample = Path(".agents/skills/acting-performance-design/SKILL.md")
        violations = relative_skill_violations(
            sample, "Read ../cinematography-design/SKILL.md", skill_ids()
        )
        self.assertEqual([target for target, _ in violations], ["cinematography-design"])

    def test_same_skill_relative_reference_is_not_misclassified_as_cross_skill(self):
        sample = Path(".agents/skills/acting-performance-design/SKILL.md")
        violations = relative_skill_violations(
            sample, "Read ../acting-performance-design/references/core.md", skill_ids()
        )
        self.assertEqual(violations, [])

    def test_negative_missing_resource_and_anchor_are_detected(self):
        missing_file = ".agents/skills/storyboard-director/references/not-present.md#N2D-ABSENT"
        missing_anchor = ".agents/skills/storyboard-director/references/p11-horizontal-routing.md#N2D-ABSENT"
        failures = root_resource_violations(ROOT, missing_file + " " + missing_anchor)
        self.assertEqual(len(failures), 2)
        self.assertEqual(failures[0][1], "missing-file")
        self.assertEqual(failures[1][1], "unresolved-anchor:N2D-ABSENT")

    def test_legacy_skill_directory_remains_for_the_separate_retirement_batch(self):
        self.assertTrue((SKILLS_ROOT / LEGACY_ID / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()

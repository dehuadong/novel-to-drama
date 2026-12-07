import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BARE_MODULE = re.compile(r"(?<![A-Za-z0-9_-])M0[1-9](?![A-Za-z0-9_-])")
BARE_TASK_06_07 = re.compile(r"(?<![A-Za-z0-9_-])T0[67](?![A-Za-z0-9_-])")


class ModuleReferencePolicyTests(unittest.TestCase):
    def test_research_and_skill_docs_use_full_phase_qualified_anchors(self):
        roots = (ROOT / "docs/research", ROOT / ".agents/skills")
        violations = []
        for base in roots:
            for path in sorted(base.rglob("*.md")):
                text = path.read_text(encoding="utf-8")
                for number, line in enumerate(text.splitlines(), 1):
                    if BARE_MODULE.search(line):
                        violations.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
        agents = ROOT / "AGENTS.md"
        for number, line in enumerate(agents.read_text(encoding="utf-8").splitlines(), 1):
            if BARE_MODULE.search(line):
                violations.append(f"AGENTS.md:{number}: {line.strip()}")
        self.assertEqual(violations, [], "Module references must use full phase-qualified anchors:\\n" + "\\n".join(violations))

    def test_research_and_skill_docs_do_not_use_ambiguous_t06_t07(self):
        roots = (ROOT / "docs/research", ROOT / ".agents/skills")
        violations = []
        for base in roots:
            for path in sorted(base.rglob("*.md")):
                for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if BARE_TASK_06_07.search(line):
                        violations.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
        self.assertEqual(
            violations,
            [],
            "T06/T07 references in research and skill docs must include their phase, e.g. N2D-P10-T06:\\n"
            + "\\n".join(violations),
        )

    def test_registered_task_ids_match_their_phase(self):
        import json

        registry = ROOT / ".agents/skills/ancient-text-to-drama/references/task-definitions.json"
        tasks = json.loads(registry.read_text(encoding="utf-8"))["tasks"]
        ids = [task["id"] for task in tasks]
        self.assertEqual(len(ids), len(set(ids)), "Task IDs must be unique")
        known = set(ids)
        for task in tasks:
            expected = f"N2D-{task['phase']}-T"
            self.assertRegex(task["id"], rf"^{re.escape(expected)}[0-9]{{2}}$")
            for dependency in task.get("dependencies", []):
                self.assertIn(
                    dependency,
                    known,
                    f"{task['id']} dependency must reference a full registered task ID",
                )

    def test_p10_module_anchor_definitions_are_unique(self):
        expected = {f"N2D-P10-M{i:02d}" for i in range(1, 10)}
        found = {}
        for path in (ROOT / ".agents/skills/visual-asset-prompt-design/references").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for anchor in expected:
                count = text.count(f"<!-- {anchor} -->")
                if count:
                    found.setdefault(anchor, []).append((str(path.relative_to(ROOT)), count))
        self.assertEqual(set(found), expected)
        self.assertTrue(all(sum(count for _, count in files) == 1 for files in found.values()), found)


if __name__ == "__main__":
    unittest.main()

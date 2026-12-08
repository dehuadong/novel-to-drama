import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BARE_MODULE = re.compile(r"(?<![A-Za-z0-9_-])M[0-9]{2}(?![A-Za-z0-9_-])")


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

    def test_workflow_anchor_task_ranges_are_fully_qualified(self):
        path = ROOT / ".agents/skills/ancient-text-to-drama/references/workflow-anchors.md"
        text = path.read_text(encoding="utf-8")
        abbreviated_ranges = re.findall(r"N2D-P[0-9]+-T[0-9]{2}—T[0-9]{2}", text)
        self.assertIn("N2D-P9-T01—N2D-P9-T08", text)
        self.assertEqual(
            abbreviated_ranges,
            [],
            "Workflow task ranges must qualify both endpoints with their phase",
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

    def test_registered_module_anchor_definitions_are_unique(self):
        import json
        registry = ROOT / ".agents/skills/ancient-text-to-drama/references/resource-registry.json"
        entries = json.loads(registry.read_text(encoding="utf-8"))["resources"]
        registered = {}
        for entry in entries:
            anchor = entry.get("anchor", "")
            if re.fullmatch(r"N2D-P[0-9]+-M[0-9]+", anchor):
                self.assertNotIn(anchor, registered)
                registered[anchor] = entry["path"]
        found = {}
        for path in (ROOT / ".agents/skills").rglob("*.md"):
            for anchor in re.findall(r"(?m)^<!-- (N2D-P[0-9]+-M[0-9]+) -->$", path.read_text(encoding="utf-8")):
                found.setdefault(anchor, []).append(str(path.relative_to(ROOT)))
        for anchor, path in registered.items():
            self.assertEqual(found.get(anchor), [path], anchor)
        for anchor, paths in found.items():
            self.assertEqual(len(paths), 1, anchor)
            if re.match(r"N2D-P1[0-4]-", anchor):
                self.assertIn(anchor, registered)


if __name__ == "__main__":
    unittest.main()

import re
import unittest
from pathlib import Path
from anchor_utils import heading_anchors

ROOT = Path(__file__).resolve().parents[1]
BARE_MODULE = re.compile(r"(?<![A-Za-z0-9_-])M[0-9]{2}(?![A-Za-z0-9_-])")
VERTICAL_TASK_ID = re.compile(r"^N2D-P(?:0[A-B]|[0-9]|1[0-4])-T[0-9]{2}$")
P11_HORIZONTAL_PACKS = ("ACT", "CAM", "BLOCK", "EDIT", "REAL", "MARTIAL", "FANTASY", "DIR")
P11_HORIZONTAL_TASK_ID = re.compile(
    r"^N2D-P11-(?:ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-T[0-9]{2}$"
)
VERTICAL_MODULE_ANCHOR = re.compile(r"^N2D-P(?:[0-9]|1[0-4])-M[0-9]{2}$")
P11_HORIZONTAL_MODULE_ANCHOR = re.compile(
    r"^N2D-P11-(ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-M[0-9]{2}$"
)
MODULE_DECLARATION = re.compile(
    r"(?m)^(?:<!-- (?P<comment>N2D-P(?:[0-9]|1[0-4])-M[0-9]{2}|"
    r"N2D-P11-(?:ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-M[0-9]{2}) -->"
    r"|锚点：\x60(?P<label>N2D-P(?:[0-9]|1[0-4])-M[0-9]{2}|"
    r"N2D-P11-(?:ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-M[0-9]{2})\x60)$"
)
P11_HORIZONTAL_SKILLS = {
    "ACT": "acting-performance-design",
    "CAM": "cinematography-design",
    "BLOCK": "scene-blocking-design",
    "EDIT": "editing-and-transition-design",
    "REAL": "realistic-combat-design",
    "MARTIAL": "martial-combat-design",
    "FANTASY": "fantasy-combat-design",
    "DIR": "director-narrative-design",
}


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
        screenplay = (ROOT / ".agents/skills/drama-director/references/screenplay-workflow-anchors.md").read_text(encoding="utf-8")
        production = (ROOT / ".agents/skills/storyboard-director/references/production-workflow-anchors.md").read_text(encoding="utf-8")
        p11_row = next(line for line in production.splitlines() if line.startswith("| P11 |"))
        self.assertIn("N2D-P9-T01—T08", screenplay)
        self.assertIn("N2D-P11-T01—N2D-P11-T05", p11_row)
        self.assertEqual(re.findall(r"N2D-P11-T[0-9]{2}—T[0-9]{2}", p11_row), [])


    def test_task_id_formats_distinguish_vertical_and_p11_horizontal_tasks(self):
        valid_vertical = ("N2D-P0-T01", "N2D-P11-T05", "N2D-P14-T99")
        valid_horizontal = tuple(
            f"N2D-P11-{pack}-T01" for pack in P11_HORIZONTAL_PACKS
        )
        invalid = (
            "N2D-P11-ACT-T1",
            "N2D-P10-ACT-T01",
            "N2D-ACT-T01",
            "P11-ACT-T01",
            "N2D-P11-UNKNOWN-T01",
            "N2D-P11-ACT-M01",
        )
        for task_id in valid_vertical:
            with self.subTest(task_id=task_id):
                self.assertRegex(task_id, VERTICAL_TASK_ID)
        for task_id in valid_horizontal:
            with self.subTest(task_id=task_id):
                self.assertRegex(task_id, P11_HORIZONTAL_TASK_ID)
        for task_id in invalid:
            with self.subTest(task_id=task_id):
                self.assertIsNone(VERTICAL_TASK_ID.fullmatch(task_id))
                self.assertIsNone(P11_HORIZONTAL_TASK_ID.fullmatch(task_id))

    def test_registered_task_ids_match_vertical_or_full_p11_horizontal_format(self):
        import json

        registry = ROOT / ".agents/skills/storyboard-director/references/task-definitions.json"
        tasks = json.loads(registry.read_text(encoding="utf-8"))["tasks"]
        ids = [task["id"] for task in tasks]
        self.assertEqual(len(ids), len(set(ids)), "Task IDs must be unique")
        known = set(ids)
        for task in tasks:
            task_id = task["id"]
            is_vertical = VERTICAL_TASK_ID.fullmatch(task_id) is not None
            is_horizontal = P11_HORIZONTAL_TASK_ID.fullmatch(task_id) is not None
            self.assertTrue(
                is_vertical or is_horizontal,
                f"{task_id} must use a complete vertical or P11 horizontal task ID",
            )
            if is_horizontal:
                self.assertEqual(task["phase"], "P11", task_id)
            else:
                phase = task_id.split("-")[1]
                if phase in {"P0A", "P0B"}:
                    phase = f"P0-{phase[-1]}"
                self.assertEqual(phase, task["phase"], task_id)
            for dependency in task.get("dependencies", []):
                self.assertIn(
                    dependency,
                    known,
                    f"{task_id} dependency must reference a full registered task ID",
                )

    def test_module_anchor_formats_reject_abbreviated_and_misclassified_ids(self):
        valid = (
            "N2D-P11-M07",
            "N2D-P11-ACT-M01",
            "N2D-P11-CAM-M07",
            "N2D-P11-BLOCK-M04",
            "N2D-P11-EDIT-M06",
            "N2D-P11-REAL-M03",
            "N2D-P11-MARTIAL-M05",
            "N2D-P11-FANTASY-M07",
            "N2D-P14-M05",
        )
        invalid = (
            "N2D-P11-ACT-M1",
            "N2D-P10-ACT-M01",
            "N2D-P11-UNKNOWN-M01",
            "N2D-ACT-M01",
            "P11-ACT-M01",
            "N2D-P11-MARTIAL",
            "N2D-P11-ACT-T01",
        )
        for anchor in valid:
            with self.subTest(anchor=anchor):
                self.assertTrue(
                    VERTICAL_MODULE_ANCHOR.fullmatch(anchor)
                    or P11_HORIZONTAL_MODULE_ANCHOR.fullmatch(anchor)
                )
        for anchor in invalid:
            with self.subTest(anchor=anchor):
                self.assertIsNone(VERTICAL_MODULE_ANCHOR.fullmatch(anchor))
                self.assertIsNone(P11_HORIZONTAL_MODULE_ANCHOR.fullmatch(anchor))

    def test_registered_module_anchor_definitions_are_unique(self):
        import json

        registry = ROOT / ".agents/skills/storyboard-director/references/resource-registry.json"
        entries = json.loads(registry.read_text(encoding="utf-8"))["resources"]
        registered = {}
        for entry in entries:
            anchor = entry.get("anchor", "")
            if VERTICAL_MODULE_ANCHOR.fullmatch(anchor) or P11_HORIZONTAL_MODULE_ANCHOR.fullmatch(anchor):
                self.assertNotIn(anchor, registered, f"duplicate registered module anchor: {anchor}")
                registered[anchor] = entry["path"]

        found = {}
        for path in (ROOT / ".agents/skills").rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            for match in MODULE_DECLARATION.finditer(text):
                anchor = match.group("comment") or match.group("label")
                found.setdefault(anchor, []).append(path.relative_to(ROOT / ".agents" / "skills").as_posix())
            for anchor in heading_anchors(text):
                if VERTICAL_MODULE_ANCHOR.fullmatch(anchor) or P11_HORIZONTAL_MODULE_ANCHOR.fullmatch(anchor):
                    found.setdefault(anchor, []).append(path.relative_to(ROOT / ".agents" / "skills").as_posix())

        # Registered vertical resources must resolve to their exact registered file.
        for anchor, path in registered.items():
            self.assertEqual(found.get(anchor), [path], anchor)

        # Existing vertical P10-P14 module anchors remain registry-backed.
        for anchor, paths in found.items():
            self.assertEqual(len(paths), 1, f"duplicate module anchor: {anchor}")
            if VERTICAL_MODULE_ANCHOR.fullmatch(anchor) and re.match(r"N2D-P1[0-4]-", anchor):
                self.assertIn(anchor, registered, f"unregistered vertical module anchor: {anchor}")

        # The seven horizontal packages are not yet task/resource-registered in I10-03.
        # Their existing module anchors must nevertheless be complete, unique and owned
        # by the matching package directory; this does not assert runtime availability.
        for pack, slug in P11_HORIZONTAL_SKILLS.items():
            package_anchors = [
                (anchor, paths[0])
                for anchor, paths in found.items()
                if (match := P11_HORIZONTAL_MODULE_ANCHOR.fullmatch(anchor))
                and match.group(1) == pack
            ]
            self.assertTrue(package_anchors, f"{pack} must expose at least one real module anchor")
            for anchor, path in package_anchors:
                self.assertTrue(
                    path.startswith(f"{slug}/"),
                    f"{anchor} must be owned by {slug}, found at {path}",
                )


if __name__ == "__main__":
    unittest.main()

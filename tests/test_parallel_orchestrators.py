import re
import json
import pathlib
from anchor_utils import anchor_count
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
A = SKILLS / "screenplay-engine"
B = SKILLS / "storyboard-director"

class ParallelDirectorContractTests(unittest.TestCase):
    def read_json(self, path):
        return json.loads(path.read_text(encoding="utf-8"))

    def test_skill_frontmatter_and_scope(self):
        a = (A / "SKILL.md").read_text(encoding="utf-8")
        b = (B / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(a.startswith("---\nname: screenplay-engine\n"))
        self.assertTrue(b.startswith("---\nname: storyboard-director\n"))
        self.assertNotRegex(a, r"N2D-P(?:0A|[1-9])-")
        self.assertIn("P10—P14", b)
        self.assertNotIn("ancient-text-to-drama", a + b)
        self.assertNotIn("storyboard-director", a)
        self.assertNotIn("screenplay-engine", b)
        self.assertNotIn("production-state.json", a)
        self.assertNotIn("screenplay-state.json", b)

    def test_production_schemas(self):
        bc = self.read_json(B / "references" / "production-project.schema.json")
        bst = self.read_json(B / "references" / "production-state.schema.json")
        self.assertIn("production_project_id", bc["properties"])
        self.assertNotIn("parts", bc["properties"])
        self.assertEqual(bst["properties"]["phases"]["items"]["properties"]["phase"]["enum"], ["P10","P11","P12","P13","P14"])

    def test_production_p0_task_anchors(self):
        a = (A / "SKILL.md").read_text(encoding="utf-8")
        b = (B / "SKILL.md").read_text(encoding="utf-8")
        for i in range(1, 6):
            self.assertEqual(anchor_count(a, f"N2D-P0A-T0{i}"), 0)
            self.assertEqual(anchor_count(b, f"N2D-P0B-T0{i}"), 1)

    def test_retired_packages_have_no_installable_shell(self):
        for name in ("drama-director", "original-work-research", "story-mining",
                     "drama-adaptation-development", "ai-screenplay-development"):
            self.assertFalse((SKILLS / name).exists(), name)
        for schema in ("screenplay-project.schema.json", "screenplay-state.schema.json"):
            self.assertFalse((A / "references" / schema).exists())

    def test_production_registry_and_task_dependencies(self):
        tasks = self.read_json(B / "references" / "task-definitions.json")
        registry = self.read_json(B / "references" / "resource-registry.json")
        ids = {t["id"] for t in tasks["tasks"]}
        resource_ids = {r["id"] for r in registry["resources"]}
        self.assertIn("N2D-P0B-T05", ids)
        self.assertIn("N2D-P10-T01", ids)
        p10 = next(t for t in tasks["tasks"] if t["id"] == "N2D-P10-T01")
        self.assertEqual(p10["dependencies"], ["N2D-P0B-T05"])
        self.assertFalse(any(t["id"].startswith("N2D-P0-T") for t in tasks["tasks"]))
        self.assertFalse(any("ancient-text-to-drama" in r["path"] for r in registry["resources"]))
        self.assertTrue({"p0b-entry", "production-workflow-anchors", "production-phase-validation"} <= resource_ids)
        for task in tasks["tasks"]:
            for rid in task.get("required_resources", []):
                self.assertIn(rid, resource_ids, f"{task['id']} missing {rid}")
            for item in task.get("conditional_resources", []):
                self.assertIn(item["resource_id"], resource_ids, f"{task['id']} missing {item['resource_id']}")
        for resource in registry["resources"]:
            self.assertTrue((SKILLS / resource["path"]).is_file(), resource["path"])

    def test_screenplay_entries_have_one_active_owner(self):
        owners = []
        for skill in SKILLS.glob("*/SKILL.md"):
            for entry in re.findall(r"^## N2D-ENTRY-SCREENPLAY-(\w+)$", skill.read_text(encoding="utf-8"), re.M):
                owners.append((entry, skill.parent))
        expected = "SOURCE EXTERNAL CHARACTER STORY PLAN WRITE REVIEW PUBLISH".split()
        self.assertCountEqual(owners, [(entry, A) for entry in expected])

    def test_references_are_flat(self):
        for skill in (A, B):
            refs = skill / "references"
            for path in refs.rglob("*"):
                self.assertFalse(path.is_dir(), f"nested references directory found: {path}")

if __name__ == "__main__":
    unittest.main()

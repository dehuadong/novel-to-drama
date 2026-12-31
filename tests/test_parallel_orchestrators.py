import json
import pathlib
from anchor_utils import anchor_count, has_anchor
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
A = SKILLS / "drama-director"
B = SKILLS / "storyboard-director"

class ParallelDirectorContractTests(unittest.TestCase):
    def read_json(self, path):
        return json.loads(path.read_text(encoding="utf-8"))

    def test_skill_frontmatter_and_scope(self):
        a = (A / "SKILL.md").read_text(encoding="utf-8")
        b = (B / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(a.startswith("---\nname: drama-director\n"))
        self.assertTrue(b.startswith("---\nname: storyboard-director\n"))
        self.assertIn("P1—P9", a)
        self.assertIn("P10—P14", b)
        self.assertNotIn("ancient-text-to-drama", a + b)
        self.assertNotIn(".agents/skills/storyboard-director/", a)
        self.assertNotIn(".agents/skills/drama-director/", b)
        self.assertNotIn("production-state.json", a)
        self.assertNotIn("screenplay-state.json", b)

    def test_separate_schemas(self):
        ac = self.read_json(A / "references" / "screenplay-project.schema.json")
        bc = self.read_json(B / "references" / "production-project.schema.json")
        ast = self.read_json(A / "references" / "screenplay-state.schema.json")
        bst = self.read_json(B / "references" / "production-state.schema.json")
        self.assertIn("screenplay_project_id", ac["properties"])
        self.assertIn("production_project_id", bc["properties"])
        self.assertNotIn("parts", ac["properties"])
        self.assertNotIn("parts", bc["properties"])
        self.assertIn("P9", ast["properties"]["phases"]["items"]["properties"]["phase"]["enum"])
        self.assertEqual(bst["properties"]["phases"]["items"]["properties"]["phase"]["enum"], ["P10","P11","P12","P13","P14"])

    def test_independent_p0_task_anchors(self):
        a = (A / "SKILL.md").read_text(encoding="utf-8")
        b = (B / "SKILL.md").read_text(encoding="utf-8")
        for i in range(1, 6):
            self.assertEqual(anchor_count(a, f"N2D-P0A-T0{i}"), 1)
            self.assertEqual(anchor_count(b, f"N2D-P0B-T0{i}"), 1)

    def test_p6_migration(self):
        a = (A / "SKILL.md").read_text(encoding="utf-8")
        for task in ("N2D-P6-T01", "N2D-P6-T02", "N2D-P6-T03", "N2D-P6-T04"):
            self.assertIn(task, a)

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

    def test_p6_task_anchors_have_one_active_owner(self):
        for task in ("N2D-P6-T01", "N2D-P6-T02", "N2D-P6-T03", "N2D-P6-T04"):
            owners = []
            for skill_file in SKILLS.rglob("SKILL.md"):
                if has_anchor(skill_file.read_text(encoding="utf-8"), task):
                    owners.append(skill_file)
            self.assertEqual(owners, [A / "SKILL.md"], f"{task} must be owned only by drama-director")

    def test_references_are_flat(self):
        for skill in (A, B):
            refs = skill / "references"
            for path in refs.rglob("*"):
                self.assertFalse(path.is_dir(), f"nested references directory found: {path}")

if __name__ == "__main__":
    unittest.main()

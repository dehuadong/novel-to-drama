"""I-C reference layout and live resource assembly contracts."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_resources import resource
from production_runtime import resolve_skill_resource, resolve_skill_root

# Flat resources include both independent and registered skills. Cards
# have their separate catalog/query contracts in test_style_library.
FLATTENED = {
    "fantasy-combat-design": {"arsenal.md", "presets.md", "ink-vfx.md",
                              "scale-and-domains.md", "sword-swarms-and-formations.md",
                              "ultimate-arrays.md"},
    "martial-combat-design": {"character-martial-styles.md", "martial-combat-index.md",
                              "scene-and-visual-style-presets.md"},
    "realistic-combat-design": {"realistic-combat-style-index.md"},
    "scene-blocking-design": {"crowd-behavior-direction.md"},
    "storyboard-development": {"combat-construction-and-load.md",
                               "professional-review-contract.md", "world-state-contract.md"},
    "visual-asset-prompt-design": {"style-library-catalog.json", "style-library-fit-and-selection.md",
                                  "style-library-fit-rules.json", "style-card.schema.json",
                                  "style-library-translation.md"},
}


INDEPENDENT = {"realistic-combat-design": "REAL", "martial-combat-design": "MARTIAL",
               "fantasy-combat-design": "FANTASY"}


class FlatReferenceLayoutTests(unittest.TestCase):
    def test_independent_combat_skills_resolve_alone_without_fallback(self):
        for name in INDEPENDENT:
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                source = resolve_skill_root(name, collection=SKILLS)
                self.assertFalse((ROOT / "standalone-skills" / name).exists())
                shutil.copytree(source, root / name)
                entry = resolve_skill_resource(f"{name}/SKILL.md", collection=root)
                paths = set(re.findall(r"`(references/[a-z0-9-]+[.]md)`", entry.read_text(encoding="utf-8")))
                self.assertTrue({"references/core.md", "references/templates-and-review.md"} <= paths)
                for path in paths:
                    ref = f"{name}/{path}"
                    target = resolve_skill_resource(ref, collection=root)
                    self.assertEqual(target, root / name / path)
                    self.assertEqual(target.read_bytes(), (source / path).read_bytes())
                core = root / name / "references/core.md"
                core.unlink()
                with self.assertRaisesRegex(RuntimeError, "SKILL_RESOURCE_NOT_FOUND"):
                    resolve_skill_resource(f"{name}/references/core.md", collection=root)
                shutil.copyfile(source / "references/core.md", core)
                self.assertEqual(resolve_skill_resource(f"{name}/references/core.md", collection=root), core)

    def test_independent_names_do_not_reactivate_production_tasks(self):
        refs = SKILLS / "storyboard-director/references"
        tasks = json.loads((refs / "task-definitions.json").read_text(encoding="utf-8"))["tasks"]
        ids = {row["id"] for row in tasks}
        resources = json.loads((refs / "resource-registry.json").read_text(encoding="utf-8"))["resources"]
        for name, former in INDEPENDENT.items():
            self.assertFalse(any(row["path"].startswith(name + "/") for row in resources))
            self.assertFalse(any(tid.startswith(f"N2D-P11-{former}-") for tid in ids))
        for owner in ("FIGHT", "VFX"):
            for mode in ("T01", "T02", "T03"):
                self.assertIn(f"N2D-P11-{owner}-{mode}", ids)

    def test_all_skill_reference_directories_are_flat(self):
        for skill in SKILLS.iterdir():
            refs = skill / "references"
            if refs.is_dir():
                with self.subTest(skill=skill.name):
                    self.assertFalse(any(p.is_dir() or p.is_symlink() for p in refs.iterdir()))

    def test_flattened_files_and_registered_resource_contents(self):
        registry = json.loads((SKILLS / "storyboard-director/references/resource-registry.json").read_text())
        expected = {f"{skill}/references/{name}"
                    for skill, names in FLATTENED.items() for name in names}
        for path in expected:
            self.assertTrue((SKILLS / path).is_file(), path)
        entries = [row for row in registry["resources"] if row.get("path") in expected]
        registered = {path for path in expected if path.split("/")[0] not in INDEPENDENT and path.endswith(".md")}
        self.assertEqual({row["path"] for row in entries}, registered)
        for row in entries:
            with self.subTest(resource=row["id"]):
                result = resource(row["id"], root=ROOT)
                self.assertEqual(result["path"], row["path"])
                self.assertTrue(result["content"].strip())
                if row.get("anchor"):
                    self.assertEqual(result["anchor"], row["anchor"])
                    self.assertIn(row.get("heading", row["anchor"]), result["content"])

    def test_style_catalog_references_match_flat_card_files(self):
        refs = SKILLS / "visual-asset-prompt-design/references"
        catalog = json.loads((refs / "style-library-catalog.json").read_text())
        cards = {p.name for p in refs.glob("style-card-*.json")}
        self.assertEqual(cards, {f"style-card-{i:02d}.json" for i in range(1,77) if i not in (67,70)})
        self.assertEqual(cards, {row["path"] for row in catalog["cards"]})
        for row in catalog["cards"]:
            payload = json.loads((refs / row["path"]).read_text())
            self.assertEqual(row["id"], payload["id"])
            self.assertEqual(row["anchor"], payload["anchor"])
            self.assertEqual(row["version"], payload["version"])

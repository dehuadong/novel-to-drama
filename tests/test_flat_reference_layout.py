"""I-C reference layout and live resource assembly contracts."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_resources import resource

# Flattened Markdown resources with registered professional content. Cards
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


class FlatReferenceLayoutTests(unittest.TestCase):
    def test_all_skill_reference_directories_are_flat(self):
        for skill in SKILLS.iterdir():
            refs = skill / "references"
            if refs.is_dir():
                with self.subTest(skill=skill.name):
                    self.assertFalse(any(p.is_dir() or p.is_symlink() for p in refs.iterdir()))

    def test_flattened_resources_are_available_through_production_registry(self):
        registry = json.loads((SKILLS / "storyboard-director/references/resource-registry.json").read_text())
        expected = {f"{skill}/references/{name}"
                    for skill, names in FLATTENED.items() for name in names}
        for path in expected:
            base = ROOT / "standalone-skills" if "-combat-design/" in path else SKILLS
            self.assertTrue((base / path).is_file(), path)
        entries = [row for row in registry["resources"] if row.get("path") in expected]
        # The shared review contract has a full resource and a narrow evidence-only anchor resource.\n        self.assertEqual(len(entries), 23)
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

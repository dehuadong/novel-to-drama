import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BARE_MODULE = re.compile(r"(?<![A-Za-z0-9_-])M0[1-9](?![A-Za-z0-9_-])")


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

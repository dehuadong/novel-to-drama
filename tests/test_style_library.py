import importlib.util
import json
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/visual-asset-prompt-design/scripts/style_library.py"
spec = importlib.util.spec_from_file_location("style_library", SCRIPT)
style = importlib.util.module_from_spec(spec)
spec.loader.exec_module(style)


class StyleLibraryTests(unittest.TestCase):
    def test_baseline(self):
        cards = style.load_cards()
        self.assertEqual(set(cards), {f"{i:02d}" for i in range(1, 77)} - {"67", "70"})
        full = {"01", "06", "07", "09", "10", "12", "33", "39", "52", "64", "65", "66", "71", "72"}
        self.assertEqual({k for k, v in cards.items() if v["source_type"] == "researched_full_card"}, full)
        self.assertEqual(Counter(c["medium"] for c in cards.values()), {"真人": 56, "二维": 10, "三维": 5, "混合": 2, "分支": 1})
        self.assertEqual(sum(len(c["parameters"]) for c in cards.values()), 814)
        self.assertEqual(style.derive(cards), style.derive(dict(reversed(list(cards.items())))))

    def test_extension_and_invalid_cards(self):
        with tempfile.TemporaryDirectory() as d:
            lib = Path(d) / "lib"
            shutil.copytree(style.LIB, lib)
            card = style.load_cards(lib)["01"]
            card.update(id="77", anchor="N2D-STYLE-CARD-77")
            path = lib / "cards/77.json"
            path.write_text(style.encode(card), encoding="utf-8")
            self.assertEqual(len(style.load_cards(lib)), 75)
            del card["parameters"]["imaging"]
            path.write_text(style.encode(card), encoding="utf-8")
            with self.assertRaises(ValueError):
                style.load_cards(lib)
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                style.load_cards(lib)

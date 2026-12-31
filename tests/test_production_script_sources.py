"""Synthetic, isolated production inputs. No creative project is mounted."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_production_layout_v2 import CLI, OUTPUTS

sys.path.insert(0, str(CLI.parent))
import production
import production_state as state
from production_project import script_projection


class Inputs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "project"
        self.config = self.root / "production-project.json"
        self.status = self.root / "production-state.json"
        self.files = []

    def source(self, name, text, **options):
        path = self.base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        self.files.append(path)
        return dict(path=str(path), revision="v1", **options)

    def inspect(self, sources, revision="rev1", **kw):
        return state.inspect_sources(dict(sources=sources, scope="all", revision=revision, **kw), self.base)

    def chosen(self, result, value="use"):
        return dict(result["script_input"], choice=dict(source="user", project="demo", value=value,
                    evidence="合成用户指定本次版本", decision_id=result["script_input"]["revision"],
                    selection_sha256=result["selection_sha256"]))

    def data(self, ref):
        return dict(schema_version=2, production_project_id="demo", production_root=".", title="临时作品",
                    scope=dict(enabled_phases=["P10"], workline="line-a"), script_input=ref,
                    production_spec={}, output_paths=OUTPUTS, records_root="records",
                    state_file="production-state.json")

    def start(self, ref):
        return state.initialize(self.config, self.data(ref), apply=True)

    def cli(self, action, request, *flags, code=0):
        proc = subprocess.run([sys.executable, "-E", str(CLI), "script", action, "--input", "-",
                               "--config", str(self.config), "--workline", "line-a", *flags],
                              cwd=self.base, input=json.dumps(request), encoding="utf-8", capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stdout[:600] + proc.stderr[:600])
        return json.loads(proc.stdout)


class Sources(Inputs):
    def test_collection_files_messages_and_excerpt(self):
        a = "第一集\nSC000001 站内\n甲：等我。"
        b = "第二集\nSC000002 车上\n乙收起车票。"
        original = self.source("合集.md", a + "\r\n" + b + "\n附录", lines=[1, 6])
        one = self.inspect([original])
        split = self.inspect([dict(message="m2", text=b, revision="v1"), self.source("一.md", a)])
        self.assertEqual(one["units"], split["units"])
        self.assertEqual(one["script_input"]["sha256"], split["script_input"]["sha256"])
        self.assertEqual(one["script_input"]["sources"][1]["first"], 4)
        self.start(self.chosen(split))
        data, root = state.load_config(self.config)
        script = state.read_script(root, data)
        self.assertEqual(script["content"], a + "\n" + b)
        view = script_projection(data, state.read(self.status), "line-a", script)
        self.assertEqual([s["unit"] for s in view["scenes"]], ["EP0001", "EP0002"])
        self.assertEqual(view["scenes"][1]["origins"][0]["path"], "message:m2")
        self.assertEqual(set(root.iterdir()), {self.config, self.status})

    def test_conflicts_duplicates_missing_and_unreadable(self):
        a = self.source("a.md", "第一集\n雨停。")
        dup = self.source("b.md", "第一集\n雨停。")
        other = self.source("c.md", "第一集\n起风。")
        bad = self.source("d.md", "坏")
        self.files[-1].write_bytes(b"\xff")
        result = self.inspect([a, dup, other, bad, self.source("empty", "")], select=[1, 2])
        self.assertEqual({d["code"] for d in result["diagnostics"]},
                         {"SCRIPT_DUPLICATE", "SCRIPT_CONFLICT", "SCRIPT_MISSING", "SCRIPT_UNREADABLE", "SCRIPT_EMPTY"})
        self.assertNotIn("script_input", result)
        self.assertEqual(len(self.inspect([dup, a])["units"]), 1)

    def test_unnumbered_movie_and_split_parts(self):
        a = self.source("片头", "内景 车站", part=1, unit="film")
        b = self.source("片尾", "他跑出站。", part=2, unit="film")
        self.assertEqual(self.inspect([b, a])["units"], [dict(unit="film", text="内景 车站\n他跑出站。")])
        self.assertNotIn("script_input", self.inspect([b]))

    def test_index_once_read_only_third_episode(self):
        source = self.source("合集", "".join(f"EP{i:04d}\n车站{i}。\n" for i in range(1, 61)))
        full = self.inspect([source])
        self.assertEqual(full["scanned_bytes"], self.files[0].stat().st_size)
        subset = self.inspect([source], select=[1, 2, 3])
        self.assertEqual(len(subset["units"]), 3)
        self.start(self.chosen(full))
        third = self.cli("read", dict(select=[3]))["result"]
        self.assertEqual(third["content"], "EP0003\n车站3。")
        self.assertEqual(third["loaded_bytes"], len((third["content"] + "\n").encode()))
        self.assertEqual(third["returned_chars"], len(third["content"]))
        self.assertNotIn("车站4。", str(third))

    def test_inspection_without_choice_cannot_initialize(self):
        source = self.source("a", "第一集\n站台")
        result = self.cli("inspect", dict(sources=[source], revision="rev1", scope="all"))["result"]
        with self.assertRaises(state.Error):
            self.start(result["script_input"])
        self.assertFalse(self.root.exists())

    def test_restricted_scope_cannot_read_other_indexed_units(self):
        scenes = self.source("合集", "第一集\n车站。\n第二集\n渡口。")
        inspected = state.inspect_sources(dict(scope="EP0002", revision="r2", sources=[scenes]), self.base)
        self.start(self.chosen(inspected))
        self.cli("read", dict(select=[1]), code=1)
        self.assertEqual(self.cli("read", dict(select=[2]))["result"]["content"], "第二集\n渡口。")

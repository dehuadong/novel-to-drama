import unittest
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register explicit production specialist module paths.
from production_state import ConfigError
from production_video import render_section


class C02NodeTests(unittest.TestCase):
    def test_explicit_sources_and_intervals(self):
        ref = {"scope": {"project": "demo", "workline": "a"}, "artifact_id": "board", "revision": "r1"}
        interval = {"domain": "segment", "start_ms": 0, "end_ms": 3000}
        segment = {"entry_state_ref": ref, "ordered_spans": [{"local_interval": interval}]}
        node = {"kind": "text", "text": "甲放杯。", "source_refs": [ref], "local_interval": interval}
        section = {"key": "时间轴分镜", "ordered_nodes": [node]}
        self.assertEqual(render_section(section, "时间轴分镜", segment), "甲放杯。")
        node["source_refs"] = [{**ref, "revision": "old"}]
        with self.assertRaises(ConfigError):
            render_section(section, "时间轴分镜", segment)
        node["source_refs"] = [ref]
        node["local_interval"] = {**interval, "end_ms": 4000}
        with self.assertRaises(ConfigError):
            render_section(section, "时间轴分镜", segment)

    def test_planned_reference_not_excluded(self):
        ref = {"scope": {"project": "demo", "workline": "a"},
               "artifact_id": "planned-image", "revision": "r1"}
        segment = {"reference_plan": [{"ref": ref, "status": "planned"}]}
        node = {"kind": "conditional", "condition_status": "exclude",
                "text": "本段预留该构图参考。", "source_refs": [ref]}
        with self.assertRaises(ConfigError) as error:
            render_section({"ordered_nodes": [node]}, "场景资产", segment)
        self.assertEqual(error.exception.code, "EXCLUDED_PLANNED_REFERENCE")

    def test_exclusion_guards_each_alias_even_when_another_use_survives(self):
        for token in ("@图片1", "@图片12", "@图1", "@视频1", "@音频1"):
            use = {"kind": "conditional", "condition_status": "exclude",
                   "text": f"服饰参考{token}。"}
            for prefix in ([], [{"kind": "text", "text": f"外观参考{token}。"}]):
                with self.subTest(token=token, prefix=prefix), self.assertRaises(ConfigError) as error:
                    render_section({"ordered_nodes": prefix + [use]}, "核心人物")
                self.assertEqual(error.exception.code, "EXCLUDED_PLANNED_REFERENCE")
            use["condition_status"] = "include"
            self.assertEqual(render_section({"ordered_nodes": [use]}, "核心人物"), use["text"])

    def test_reference_token_exclusion_is_an_independent_guard(self):
        node = {"kind": "conditional", "condition_status": "exclude", "text": "参考@图1。"}
        with self.assertRaises(ConfigError) as error:
            render_section({"ordered_nodes": [node]}, "场景资产")
        self.assertEqual(error.exception.code, "EXCLUDED_PLANNED_REFERENCE")

    def test_non_planned_reference_can_be_excluded_without_false_positive(self):
        ref = {"scope": {"project": "demo", "workline": "a"},
               "artifact_id": "existing-image", "revision": "r1"}
        segment = {"reference_plan": [{"ref": ref, "status": "verified"}]}
        node = {"kind": "conditional", "condition_status": "exclude",
                "text": "本段不使用该已核实参考。", "source_refs": [ref]}
        self.assertEqual(render_section({"ordered_nodes": [node]}, "场景资产", segment), "")

    def test_planned_reference_include_retains_text(self):
        ref = {"scope": {"project": "demo", "workline": "a"},
               "artifact_id": "planned-image", "revision": "r1"}
        segment = {"reference_plan": [{"ref": ref, "status": "planned"}]}
        text = "按计划保留构图参考说明。"
        node = {"kind": "conditional", "condition_status": "include",
                "text": text, "source_refs": [ref]}
        self.assertEqual(render_section({"ordered_nodes": [node]}, "场景资产", segment), text)

    def test_unresolved_reference_is_not_mistaken_for_planned_reference(self):
        ref = {"scope": {"project": "demo", "workline": "a"},
               "artifact_id": "planned-image", "revision": "r1"}
        stale_ref = {**ref, "revision": "r2"}
        segment = {"reference_plan": [{"ref": ref, "status": "planned"}]}
        node = {"kind": "conditional", "condition_status": "exclude",
                "text": "本段预留该构图参考。", "source_refs": [stale_ref]}
        with self.assertRaises(ConfigError) as error:
            render_section({"ordered_nodes": [node]}, "场景资产", segment)
        self.assertEqual(error.exception.code, "UNRESOLVED_SECTION_SOURCE")

    def test_duplicate_report_without_rewrite(self):
        node = {"kind": "text", "text": "甲说话。"}
        diagnostics = []
        self.assertEqual(render_section({"ordered_nodes": [node, node]}, "核心人物", diagnostics=diagnostics),
                         "甲说话。甲说话。")
        self.assertEqual(diagnostics[0]["code"], "DUPLICATE_SECTION_NODE")

    def test_contiguous_spans_and_literal_text(self):
        interval = {"domain": "segment", "start_ms": 0, "end_ms": 6000}
        segment = {"ordered_spans": [
            {"local_interval": {**interval, "end_ms": 3000}},
            {"local_interval": {**interval, "start_ms": 3000}}]}
        node = {"kind": "text", "text": "甲说：〔原文〕与{{字面}}。", "local_interval": interval}
        section = {"key": "时间轴分镜", "ordered_nodes": [node]}
        self.assertEqual(render_section(section, "时间轴分镜", segment), node["text"])
        segment["ordered_spans"][1]["local_interval"]["start_ms"] = 3100
        with self.assertRaises(ConfigError):
            render_section(section, "时间轴分镜", segment)
        node["unresolved_slots"] = ["动作"]
        with self.assertRaises(ConfigError):
            render_section(section, "时间轴分镜", segment)

    def test_cli_duplicate_warning_envelope(self):
        import json
        import subprocess
        import sys
        from pathlib import Path
        from test_n2d_p12_integration import segment_payload
        payload = segment_payload()
        sections = payload["sections"]
        node = {"kind": "text", "text": "甲说话。"}
        sections["核心人物"] = {"ordered_nodes": [node, node]}
        run = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts/production.py"),
                              "compile", "video", "--input", "-"],
                             input=json.dumps(payload, ensure_ascii=False),
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        envelope = json.loads(run.stdout)
        self.assertEqual(envelope["status"], "PARTIAL")
        self.assertIn("DUPLICATE_SECTION_NODE", [d["code"] for d in envelope["diagnostics"]])
        self.assertIn("甲说话。甲说话。", envelope["result"]["prompt"])

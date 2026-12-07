import unittest
from n2d_core import ConfigError
from n2d_video import render_section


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
        node = {"kind": "conditional", "condition_status": "exclude", "text": "参考@图1。"}
        with self.assertRaises(ConfigError):
            render_section({"ordered_nodes": [node]}, "场景资产")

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
        run = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "scripts/n2d.py"),
                              "compile", "video", "--input", "-"],
                             input=json.dumps(payload, ensure_ascii=False),
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        envelope = json.loads(run.stdout)
        self.assertEqual(envelope["status"], "PARTIAL")
        self.assertIn("DUPLICATE_SECTION_NODE", [d["code"] for d in envelope["diagnostics"]])
        self.assertIn("甲说话。甲说话。", envelope["result"]["prompt"])

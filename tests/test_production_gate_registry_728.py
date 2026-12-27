import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs/implementation/production-gate-registry-728.json"
RUNTIME = ROOT / ".agents/skills/storyboard-director/references/mechanical-gate-contract.json"

class ProductionGateRegistryTests(unittest.TestCase):
    def test_registry_entries_are_complete_and_trace_to_tests(self):
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(data["working_issue"], 728)
        ids = [g["gate_id"] for g in data["gates"]]
        self.assertEqual(len(ids), len(set(ids)))
        required = {"gate_id", "audit_id", "codes", "requirement_source", "implementation", "tests", "judgement", "responsible_owner", "required_method"}
        for gate in data["gates"]:
            self.assertEqual(set(gate), required, gate.get("gate_id"))
            self.assertTrue(gate["gate_id"].strip())
            self.assertTrue(gate["audit_id"].strip())
            self.assertTrue(gate["codes"])
            for spec in gate["tests"].split("; "):
                path, name = spec.split("::")
                source = (ROOT / path).read_text(encoding="utf-8")
                self.assertIn("def " + name + "(", source, spec)

    def test_every_audit_matrix_id_maps_to_a_registered_gate(self):
        import re
        audit = (ROOT / "docs/implementation/production-mechanical-gates-audit-728.md").read_text(encoding="utf-8")
        expected = set(re.findall(r"^\| ((?:G|V|R)-\d{2}) \|", audit, re.M))
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        covered = set()
        for gate in data["gates"]:
            covered.update(re.findall(r"(?:G|V|R)-\d{2}", gate["audit_id"]))
        self.assertEqual(len(expected), 30)
        self.assertEqual(expected, covered)

class RuntimeContractSeparationTests(unittest.TestCase):
    def test_recommend_gates_are_unique_and_actionable(self):
        gates = json.loads(RUNTIME.read_text(encoding="utf-8"))["gates"]
        for code, status in (("NO_EXPLICIT_METADATA_MATCH", "PARTIAL"),
                             ("NO_MEDIA_COMPATIBLE_CANDIDATES", "PARTIAL"),
                             ("SELECTED_MEDIA_CONFLICT", "NEEDS_DECISION")):
            gate, = [g for g in gates if code in g["codes"]]
            self.assertEqual(gate["judgement"], status)
            self.assertEqual(gate["responsible_owner"], "visual-asset-prompt-design")
            method = ROOT / ".agents/skills" / gate["requirement_source"]
            self.assertIn(code, method.read_text(encoding="utf-8"))
            self.assertIn("style-library-fit-and-selection", gate["required_method"])

    def test_runtime_contract_has_no_development_metadata(self):
        runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))
        dev = json.loads(REGISTRY.read_text(encoding="utf-8"))
        allowed = {"gate_id", "codes", "requirement_source", "responsible_owner", "required_method", "judgement"}
        for gate in runtime["gates"]:
            self.assertEqual(set(gate), allowed)
            blob = json.dumps(gate, ensure_ascii=False)
            for marker in ("docs/implementation", "tests/", "audit", "#728", "G728-"):
                self.assertNotIn(marker, blob)
        self.assertEqual({g["gate_id"] for g in runtime["gates"]},
                         {g["gate_id"] for g in dev["gates"]})


class ProductionGateContractOutputTests(unittest.TestCase):
    def test_video_diagnostics_resolve_the_responsible_method(self):
        import sys
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        import production
        from production_gate_contract import enrich_envelope, registry
        from production_resources import extract, resource

        skills = RUNTIME.parents[2]
        for gate in registry()["gates"]:
            source = gate["requirement_source"]
            if source.startswith("shot-prompt-design/"):
                with self.subTest(gate=gate["gate_id"]):
                    path, anchor = source.split("#")
                    text = (skills / path).read_text(encoding="utf-8")
                    self.assertTrue(extract(text, anchor, include_nested_anchors=True).strip())

        # A valid anchor for an unrelated module must not pass this check.
        for code, method in (
            ("VIDEO_SOURCE_INVALID", "n2d-p12-m02"),
            ("P12_VOICE_REFS_COVERAGE", "n2d-p12-m07"),
            ("P12_DIALOGUE_BUDGET_EXCEEDED", "n2d-p12-m07"),
            ("P12_DIALOGUE_BUDGET_RATE", "n2d-p12-m07"),
            ("P12_SHOT_CAMERA_MISMATCH", "n2d-p12-m05"),
        ):
            with self.subTest(code=code):
                diag = {"code": code}
                enrich_envelope([diag])
                target = resource(method)
                self.assertEqual(diag["requirement_source"], target["path"] + "#" + target["anchor"])
                self.assertEqual(diag["responsible_owner"], "shot-prompt-design")
                self.assertIn(target["anchor"], diag["required_method"])

    def test_cli_diagnostic_carries_registered_contract_fields(self):
        import subprocess
        import sys
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        proc = subprocess.run([sys.executable, str(cli), "task", "N2D-P10-T01"],
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        diagnostic = json.loads(proc.stdout)["diagnostics"][0]
        self.assertEqual(diagnostic["code"], "CONTEXT_REQUIRED")
        self.assertEqual(diagnostic["gate_id"], "TASK-CONTEXT-REQUIRED")
        for key in ("field", "actual", "limit", "requirement_source", "evidence",
                    "reason", "status", "responsible_owner", "required_method"):
            self.assertIn(key, diagnostic)

    def test_image_repair_is_scoped_and_template_damage_is_not_a_slot_error(self):
        import sys
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        import production
        from production_gate_contract import error_diagnostic
        from production_state import ConfigError
        from production_templates import compile_template
        payload = {"template_id": "WHITE-BLOCK"}
        for content, code in (("broken", "INVALID_TEMPLATE"),
                              ("```text\nmissing control\n```", "TEMPLATE_CONTRACT_DRIFT")):
            with patch("production_templates.resource", return_value={"content": content}):
                with self.assertRaises(ConfigError) as caught:
                    compile_template("WHITE-BLOCK", {})
            diag = error_diagnostic("compile.image", caught.exception, payload)
            self.assertEqual(diag["code"], code)
            self.assertIn("模板维护", diag["required_method"])
            self.assertNotIn("M08", diag["required_method"])
        for op in ("compile.preview", "compile.video"):
            exc = ConfigError("STYLE_TRANSLATION_NOT_IN_PROMPT", "form")
            self.assertEqual(error_diagnostic(op, exc, payload), {"code": exc.code, "message": "form"})

    def test_early_returns_and_list_validators_enforce_the_same_diagnostic_contract(self):
        import sys
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        sys.path.insert(0, str(ROOT / ".agents/skills/shot-prompt-design/scripts"))
        sys.path.insert(0, str(ROOT / ".agents/skills/ai-production-prompt-development/scripts"))
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-development/scripts"))
        sys.path.insert(0, str(ROOT / ".agents/skills/audio-editing-design/scripts"))
        from production_video import validate_segment, validate_video, validate_segment_sources
        from production_package import validate_continuity_review
        results = [validate_segment({"schema_version": 2}), validate_video(None),
                   validate_segment_sources({"scope": {}}, []),
                   validate_continuity_review(None, [], {})]
        seen = 0
        for result in results:
            diagnostics = result["diagnostics"] if isinstance(result, dict) else result
            self.assertTrue(diagnostics)
            for diagnostic in diagnostics:
                seen += 1
                for key in ("gate_id", "field", "actual", "limit", "requirement_source",
                            "evidence", "reason", "status", "responsible_owner", "required_method"):
                    self.assertIn(key, diagnostic, diagnostic.get("code"))
                self.assertNotIn(diagnostic["gate_id"], (None, ""))
                self.assertNotIn(diagnostic["status"], (None, ""))
        self.assertGreaterEqual(seen, 4)


class UserDecisionEnforcementTests(unittest.TestCase):
    def test_p11_t04_project_mode_requires_matching_user_decision(self):
        import sys
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        from production_resources import task
        from production_state import ConfigError
        context = {"storyboard_artifact": True}
        project = {"production_project_id": "demo"}
        decision = {"decision_id": "D-1", "key": "storyboard_artifact", "value": True,
                    "scope": {"project": "demo", "phase": "P11", "workline": "line-a"}, "source": "user",
                    "evidence": "用户原话：本次交付生产故事板", "decided_at": "2026-12-20T00:00:00Z",
                    "revision": "1"}
        with self.assertRaises(ConfigError) as error:
            task("N2D-P11-T04", context=context, project_config=project)
        self.assertEqual(error.exception.code, "NEEDS_DECISION")
        scope = {"phase": "P11", "workline": "line-a"}
        result = task("N2D-P11-T04", context=context, project_config=project, decisions=[decision],
                      decision_scope=scope)
        self.assertIn("n2d-p11-m08", {r["id"] for r in result["resources"]})
        with self.assertRaises(ConfigError):
            task("N2D-P11-T04", context=context, project_config=project, decisions=[decision],
                 decision_scope={"phase": "P11", "workline": "line-b"})
        with self.assertRaises(ConfigError):
            task("N2D-P11-T04", context={"storyboard_artifact": False},
                 project_config=project, decisions=[decision])



class DiagnosticMetadataRoutingTests(unittest.TestCase):
    def test_needs_decision_routes_by_message_and_sound_bridge_is_unique(self):
        import sys
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        from production_gate_contract import metadata_for_code, metadata_for_diag
        self.assertEqual(metadata_for_diag({"code": "NEEDS_DECISION", "message": "storyboard_artifact: recorded source=user decision required"})["gate_id"], "P11-STORYBOARD-DECISION")
        self.assertEqual(metadata_for_diag({"code": "NEEDS_DECISION", "message": "video_model: confirm and register a video model before this task"})["gate_id"], "P12-PROJECT-MODEL")
        self.assertEqual(metadata_for_diag({"code": "NEEDS_DECISION", "message": "identity_master_state"})["gate_id"], "TASK-CONTEXT-REQUIRED")
        self.assertEqual(metadata_for_code("SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS")["gate_id"], "SOUND-BRIDGE-ENDPOINTS")

if __name__ == "__main__":
    unittest.main()

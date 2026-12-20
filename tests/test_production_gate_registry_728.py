import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs/implementation/production-gate-registry-728.json"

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

if __name__ == "__main__":
    unittest.main()

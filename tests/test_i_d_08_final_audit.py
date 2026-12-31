import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "scripts/audit_parallel_orchestrators.py"


class I_D_08FinalAuditTests(unittest.TestCase):
    def test_deterministic_parallel_orchestrator_audit_passes(self):
        result = subprocess.run(
            [sys.executable, str(AUDIT)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("A eight independent screenplay entries", result.stdout)
        self.assertIn("PASS | A isolated method assembly", result.stdout)
        self.assertIn("B project phases exactly P10-P14", result.stdout)
        self.assertIn("P10 task depends only on B P0-B T05", result.stdout)
        self.assertIn("P14 remains stage acceptance skill", result.stdout)
        self.assertIn("CROSS-SKILL LOGICAL REFERENCE MAP", result.stdout)
        self.assertIn("PASS: all deterministic I-D-08 audit checks", result.stdout)


if __name__ == "__main__":
    unittest.main()

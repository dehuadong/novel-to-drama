import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register explicit production specialist module paths.
from production_validation import scoped_artifacts, dependency_checks


class ScopeTests(unittest.TestCase):
    def test_explicit_scope_and_dependencies(self):
        records = [
            {"artifact_id": "a", "version": "1", "status": "accepted"},
            {"artifact_id": "b", "version": "1", "status": "accepted"},
            {"artifact_id": "c", "depends_on": [{"artifact_id": "a", "version": "1"},
                                                {"artifact_id": "b", "version": "1"},
                                                {"artifact_id": "d", "version": "1"}]},
            {"artifact_id": "d"}]
        ownership = {"a": "shared", "b": "other", "c": "current"}
        view = scoped_artifacts(records, "current", ownership)
        self.assertEqual([a["artifact_id"] for a in view["artifacts"]], ["a", "c"])
        self.assertEqual(view["unresolved"], ["d"])
        self.assertEqual(view["excluded"], ["b"])
        self.assertEqual([c["status"] for c in dependency_checks(records, "current", ownership)],
                         ["PASS", "FAIL", "UNVERIFIED"])

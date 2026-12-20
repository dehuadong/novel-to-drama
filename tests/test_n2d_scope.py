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


class StringDependencyTests(unittest.TestCase):
    def test_string_dependency_resolves_accepted_target_version(self):
        records = [{"artifact_id": "a", "workline": "w", "version": "1", "status": "accepted"},
                   {"artifact_id": "b", "workline": "w", "depends_on": ["a"]}]
        check = dependency_checks(records, "w", {})[0]
        self.assertEqual(check["status"], "PASS")
        self.assertTrue(check["version_unpinned"])
        self.assertEqual(check["reason"], "UNPINNED_VERSION_RESOLVED_TO_ACCEPTED")
        records[0]["status"] = "ready_for_review"
        self.assertEqual(dependency_checks(records, "w", {})[0]["status"], "FAIL")
        records[0]["status"] = "accepted"
        records[1]["depends_on"] = [{"artifact_id": "a", "version": "0"}]
        self.assertEqual(dependency_checks(records, "w", {})[0]["status"], "FAIL")

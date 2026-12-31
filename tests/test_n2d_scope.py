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
    def test_unrelated_units_are_not_read_for_local_excerpt(self):
        from production_state import inspect_sources, selected_script
        rows = [dict(message=str(i), revision="r1", unit=str(i), text=f"场次 {i}") for i in range(1, 5)]
        result = inspect_sources(dict(sources=rows, revision="v", scope="all"), Path.cwd())
        data = dict(script_input=result["script_input"])
        selected = selected_script(Path.cwd(), data, ["3"])
        self.assertEqual(selected["content"], "场次 3")
        self.assertEqual(selected["loaded_bytes"], 0)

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


class ReadScopeTests(unittest.TestCase):
    def test_selection_is_ordered_not_a_grant(self):
        from production_project import _selection, ConfigError
        roster = ["EP0001", "EP0002", "EP0003"]
        self.assertEqual(_selection(roster, "EP0001,EP0003"), roster[::2])
        for bad in ("", "EP0003,EP0001", "EP0001,EP0001", "EP0004", "EP0001,"):
            with self.subTest(bad=bad), self.assertRaises(ConfigError):
                _selection(roster, bad)

    def test_versioned_dependencies_and_required_neighbors(self):
        from production_project import _dependencies, ConfigError, reference_targets

        def board(uid, wl="w"):
            return dict(id=uid, scope=dict(project="p", workline=wl), kind="storyboard",
                        version=dict(revision="1"), payload=dict(unit=uid),
                        source_locator=dict(path=f"P11-storyboards/{wl}/{uid}/scene.md", artifact_id=uid))

        def ref(row):
            return dict(scope=row["scope"], record_id=row["id"], artifact_id=row["id"], revision="1")

        units = ["EP0001", "EP0002", "EP0003"]
        first, second, third = map(board, units)
        other = board("EP0004", "foreign")
        rows = [first, second, third, other]

        def walk():
            return _dependencies([first], lambda r: reference_targets(r, "p", rows), "p", units, {})

        first["payload"]["uses"] = [ref(second), ref(second)]
        second["payload"]["uses"] = [ref(third)]
        self.assertEqual(walk(), (rows[:3], []))
        third["payload"]["uses"] = [ref(first)]
        with self.assertRaises(ConfigError) as failure:
            walk()
        self.assertEqual(failure.exception.code, "BUILD_DEPENDENCY_CYCLE")
        third["payload"].clear()
        for target, code in [(ref(other), "CROSS_WORKLINE_REFERENCE"),
                             (dict(ref(second), revision="0"), "STALE_REFERENCE"),
                             (dict(ref(second), record_id="gone"), "UNRESOLVED_REFERENCE")]:
            first["payload"]["uses"] = [target]
            self.assertEqual(walk()[1][0]["code"], code)
        first["payload"] = dict(unit=units[0], relations=[dict(role="narrative_continuity", to=ref(third))])
        self.assertEqual(walk()[1][0]["code"], "INVALID_NEIGHBOR")

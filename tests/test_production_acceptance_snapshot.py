"""Isolated publisher fixtures. Only the registry location and editor UID are simulated."""
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"
sys.path.insert(0, str(SCRIPTS))
import production  # register production modules
import production_acceptance as vault


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Publisher:
    def __init__(self, test, config):
        self.test = test
        self.config = Path(config).absolute()
        self.root = self.config.parent
        self.state = self.root / "production-state.json"
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name)
        self.home = self.registry / hashlib.sha256(os.fsencode(self.config)).hexdigest()
        self.home.mkdir(mode=0o700)
        self.binding = dict(config=str(self.config), project=load(config)["production_project_id"],
                            publisher_uid=os.geteuid(), editor_uid=os.geteuid() + 1)
        save(self.home / "registration.json", self.binding)
        self.request = self.registry / "input.json"

    def installed(self):
        return patch.object(vault, "REGISTRY", self.registry)

    def approve(self, intent):
        token = intent["transaction_id"]
        grant = dict(decision_id="approval-" + token, source="user", subject="fixture owner",
                     key=intent["action"], value=token, revision=str(intent["expected_generation"]),
                     scope=intent["scope"], evidence="explicit fixture confirmation",
                     review="reviewed the exact fixture snapshot", decided_at="2026-12-22T10:00:00Z")
        save(self.home / ("approval-" + token + ".json"), grant)
        return token

    def command(self, *args, crash=""):
        bootstrap = """
import sys, os
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
import production
import production_acceptance as vault
vault.REGISTRY = Path(sys.argv.pop(1))
crash = sys.argv.pop(1)
if crash:
    flush = vault._barrier
    def stop(name, directory):
        flush(name, directory)
        if name == crash:
            os._exit(77)
    vault._barrier = stop
raise SystemExit(production.main())
"""
        return [sys.executable, "-c", bootstrap, str(SCRIPTS), str(self.registry), crash, *map(str, args)]

    def run(self, *args, authorize=False, crash=""):
        if authorize and "--apply" in args:
            preview = self.run(*(x for x in args if x != "--apply"))
            if not preview.returncode:
                intent = json.loads(preview.stdout)["result"].get("intent")
                if intent:
                    self.approve(intent)
        proc = subprocess.run(self.command(*args, crash=crash), capture_output=True, text=True, encoding="utf-8")
        if proc.returncode != 77:
            self.test.assertTrue(proc.stdout, proc.stderr)
        return proc

    def update(self, state, *args, **kw):
        save(self.request, state)
        return self.run("update-state", "--config", self.config, "--input", self.request, *args, **kw)

    def adopt(self, state):
        proc = self.update(state, "--backfill", "--apply", authorize=True)
        self.test.assertEqual(proc.returncode, 0, proc.stdout)
        state["acceptance_ref"] = load(self.state)["acceptance_ref"]

    def entry(self, number):
        with self.installed():
            return vault.history(self.config, number)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        from test_p10_p12_artifact_routing_acceptance import P10P12ArtifactRoutingAcceptanceTests
        self.sample = P10P12ArtifactRoutingAcceptanceTests()
        self.addCleanup(self.sample.doCleanups)

    def project(self, signed=False):
        f, _, _ = self.sample.signed_project(sign=signed)
        return f, f.publisher

    def ok(self, proc):
        self.assertEqual(proc.returncode, 0, proc.stdout[:500])
        return json.loads(proc.stdout)["result"]

    def denied(self, proc, code=None):
        self.assertEqual(proc.returncode, 1, proc.stdout[:200])
        if code:
            self.assertEqual(json.loads(proc.stdout)["code"], code, proc.stdout[:300])

    def test_previews_require_independent_approval_and_reread(self):
        for staged in (False, True):
            f, p = self.project()
            args = ("--staging-dir", f.root) if staged else ()
            before = p.state.read_bytes()
            intent = self.ok(p.update(f.state, *args))["intent"]
            self.assertEqual(intent["expected_generation"], 0)
            self.assertEqual(len(intent["coverage"]), 3)
            self.denied(p.update(f.state, *args, "--apply"), "ACCEPTANCE_APPROVAL_REQUIRED")
            token = p.approve(intent)
            grant = p.home / ("approval-" + token + ".json")
            save(grant, dict(load(grant), scope=dict(intent["scope"], workline="line-b")))
            self.denied(p.update(f.state, *args, "--apply"), "ACCEPTANCE_APPROVAL_REQUIRED")
            grant.unlink()
            self.denied(p.update(f.state, *args, "--apply"), "ACCEPTANCE_APPROVAL_REQUIRED")
            self.assertEqual(p.state.read_bytes(), before)
            self.assertEqual(vault._generation(p.home), 0)
            p.approve(intent)
            self.ok(p.update(f.state, *args, "--apply", "--transaction-id", token))
            self.assertEqual(p.entry(1)["approval"]["value"], token)
            self.assertTrue(self.ok(p.update(load(p.state), *args))["unchanged"])
            self.assertEqual(vault._generation(p.home), 1)

    def test_legacy_missing_store_same_uid_and_explicit_backfill(self):
        f, p = self.project()
        save(p.state, f.state)
        before = p.state.read_bytes()
        registration = p.home / "registration.json"
        save(registration, dict(p.binding, editor_uid=os.geteuid()))
        self.denied(p.update(f.state, "--backfill", "--apply"))
        save(registration, p.binding)
        other = p.home.rename(p.registry / "other")
        check = p.run("state", "--config", p.config)
        self.assertEqual(json.loads(check.stdout)["acceptance"]["status"], "UNVERIFIED")
        self.denied(p.update(f.state, "--apply"))
        p.home.symlink_to(other, target_is_directory=True)
        self.denied(p.update(f.state, "--backfill", "--apply"))
        p.home.unlink()
        other.rename(p.home)
        self.denied(p.update(f.state, "--apply"))
        self.denied(p.update(f.state, "--backfill", "--apply"), "ACCEPTANCE_APPROVAL_REQUIRED")
        self.assertEqual(before, p.state.read_bytes())
        original = deepcopy(f.state)
        p.adopt(f.state)
        token = f.state["acceptance_ref"]["acceptance_id"]
        retry = self.ok(p.update(original, "--backfill", "--apply", "--transaction-id", token))
        self.assertTrue(retry["replayed"])
        self.assertEqual(vault._generation(p.home), 1)
        self.assertEqual(p.entry(1)["action"], "backfill")
        self.denied(p.update(f.state, "--backfill", "--apply"))

    def test_forgery_and_rewind(self):
        f, p = self.project(True)
        first = load(p.state)
        self.sample.reopen(f, "P10")
        self.sample.update_project(f, p.root, staged=False)
        for change in ("missing", "fake", "line", "old", "decision", "project", "bool"):
            state = load(p.state) if change == "old" else deepcopy(f.state)
            if change == "missing":
                del state["acceptance_ref"]
            elif change == "fake":
                state["acceptance_ref"]["acceptance_id"] = "0" * 64
            elif change == "line":
                state["workline"] = "line-b"
            elif change == "decision":
                state["decisions"][0]["evidence"] = "replacement"
            elif change == "project":
                state["production_project_id"] = "other"
            elif change == "bool":
                state["acceptance_ref"]["generation"] = True
            else:
                state = first
            save(p.state, state)
            for args in ((), ("--staging-dir", f.root)):
                self.denied(p.update(state, *args, "--apply"))
            self.assertEqual(vault._generation(p.home), 2)
        self.assertEqual(p.entry(2)["previous"], first["acceptance_ref"])
        self.assertEqual(p.entry(2)["phase_receipts"]["P11"], p.entry(1)["transaction_id"])

    def test_external_rewrite_both_writers(self):
        import base64
        f, p = self.project(True)
        f.root = p.root
        aid = "p10-protagonists"
        path = f.artifact(aid)["path"]
        original = (p.root / path).read_bytes()
        md = f.md_text(aid).replace("窄颌", "圆颌", 1)
        self.assertNotEqual(original, md.encode())
        (p.root / path).write_text(md, encoding="utf-8")
        def sync(pair):
            for figure in pair["records"][0]["data"]["image_figures"]:
                ref = figure["image_target_ref"]
                if ref["artifact_id"] == aid:
                    ref["sha256"] = f.artifact(aid)["sha256"]
        for step in range(4):
            if step == 1:
                f.rewrite(aid, md_text=md)
            if step == 2:
                f.rewrite("p10-inventory", mutate=sync)
            if step == 3:
                f.rewrite(aid, mutate=lambda pair: pair["records"][1]["locator"].update(block=2))
            save(p.state, f.state)
            for args in ((), ("--staging-dir", p.root.parent)):
                for apply in ((), ("--apply",)):
                    self.denied(p.update(f.state, *args, *apply),
                                ("ARTIFACT_DIGEST_MISMATCH", "ACCEPTANCE_UNVERIFIED",
                                 "ACCEPTANCE_UNVERIFIED", "INVALID_LOCATOR")[step])
            self.assertEqual(vault._generation(p.home), 1)
            self.assertEqual(base64.b64decode(p.entry(1)["snapshot"]["files"][path]), original)

    def test_concurrent_generation_and_exact_retry(self):
        f, p = self.project()
        commands = []
        for staged in (False, True):
            args = ("--staging-dir", f.root) if staged else ()
            token = p.approve(self.ok(p.update(f.state, *args))["intent"])
            commands.append(p.command("update-state", "--config", p.config, "--input", p.request,
                                      *args, "--transaction-id", token, "--apply"))
        writers = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for cmd in commands]
        results = [child.communicate(timeout=30) for child in writers]
        self.assertEqual(sorted(child.returncode for child in writers), [0, 1], str(results)[:300])
        cmd = commands[next(i for i, child in enumerate(writers) if not child.returncode)]
        self.assertTrue(self.ok(subprocess.run(cmd, capture_output=True))["replayed"])
        save(p.request, load(p.state))
        self.denied(subprocess.run(cmd, capture_output=True), "ACCEPTANCE_GENERATION_CONFLICT")
        self.assertEqual(vault._generation(p.home), 1)

    def test_restart_before_and_after_commit(self):
        for staged in (False, True):
            for cut in ("prepared", "original_moved", "installed", "verified", "activated", "acknowledging"):
                if not staged and cut == "original_moved":
                    continue
                with self.subTest(staged=staged, cut=cut):
                    f, p = self.project()
                    args = ("--staging-dir", f.root) if staged else ()
                    before = p.state.read_bytes()
                    token = p.approve(self.ok(p.update(f.state, *args))["intent"])
                    proc = p.update(f.state, *args, "--apply", crash=cut)
                    self.assertEqual(proc.returncode, 77, proc.stdout[:300])
                    if cut == "original_moved":
                        self.assertFalse(p.root.exists())
                    expected = int(cut in ("activated", "acknowledging"))
                    result = self.ok(p.run("recover", "--config", p.config, "--transaction"))
                    self.assertEqual(result["generation"], expected)
                    if not expected:
                        self.assertEqual(p.state.read_bytes(), before)
                    self.assertFalse((p.home / "pending.json").exists())
                    retry = self.ok(p.update(f.state, *args, "--apply", "--transaction-id", token))
                    self.assertEqual(bool(retry.get("replayed")), bool(expected))
                    self.assertEqual(vault._generation(p.home), 1)
                    self.assertEqual(load(p.state)["acceptance_ref"]["acceptance_id"], token)

    def test_conflicting_recovery_is_quarantined(self):
        f, p = self.project()
        proc = p.update(f.state, "--staging-dir", f.root, "--apply", authorize=True, crash="installed")
        self.assertEqual(proc.returncode, 77)
        journal = p.home / "pending.json"
        backup = Path(load(journal)["backup"])
        save(p.state, {})
        self.denied(p.run("recover", "--config", p.config, "--transaction"))
        self.assertTrue(backup.exists() and journal.exists())
        self.assertEqual(vault._generation(p.home), 0)

    def test_strict_json_and_order(self):
        f, p = self.project()
        for raw in ('{"a":1,"a":2}', '{"a":1e999}', '{"a":NaN}'):
            p.request.write_text(raw, encoding="utf-8")
            with self.assertRaises(ValueError):
                vault._read(p.request)
        self.assertEqual(vault._hash(dict(a=1, b=None)), vault._hash(dict(b=None, a=1)))
        self.assertNotEqual(vault._hash(["a", None]), vault._hash([None, "a"]))

    def test_restore_requires_a_fresh_decision_and_advances_history(self):
        f, p = self.project(True)
        path = p.root / f.artifact("p10-protagonists")["path"]
        original = path.read_bytes()
        path.write_bytes(b"corrupt")
        args = ("recover", "--config", p.config, "--restore-latest")
        intent = self.ok(p.run(*args))["intent"]
        self.denied(p.run(*args, "--apply"), "ACCEPTANCE_APPROVAL_REQUIRED")
        token = p.approve(intent)
        path.write_bytes(b"changed again")
        self.denied(p.run(*args, "--apply", "--transaction-id", token), "ACCEPTANCE_GENERATION_CONFLICT")
        path.write_bytes(b"corrupt")
        self.ok(p.run(*args, "--apply", "--transaction-id", token))
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(p.entry(2)["phase_receipts"], p.entry(1)["phase_receipts"])
        self.assertEqual(p.entry(2)["previous"], f.state["acceptance_ref"])
        self.assertEqual(p.entry(2)["action"], "restore")
        self.assertTrue(self.ok(p.run(*args, "--apply", "--transaction-id", token))["replayed"])
        self.assertEqual(vault._generation(p.home), 2)

    def test_signed_decisions_are_append_only_and_revocation_is_sticky(self):
        f, p = self.project(True)
        candidate = deepcopy(f.state)
        candidate["decisions"][0]["evidence"] = "changed"
        self.denied(p.update(candidate, "--apply"), "ACCEPTANCE_UNVERIFIED")
        grant = next(d for d in f.state["decisions"] if d["decision_id"] == "A")
        f.state["decisions"].append(dict(grant, decision_id="withdraw", value="withdrawn",
                                         decided_at="2026-12-21T00:00:00Z"))
        self.ok(p.update(f.state, "--apply", authorize=True))
        result = json.loads(p.run("state", "--config", p.config).stdout)
        self.assertEqual(result["acceptance"], dict(status="UNVERIFIED", invalidated=["P10", "P11", "P12"]))
        self.assertEqual(p.entry(1)["snapshot"]["selected"]["P10"]["line-a"]["authorization"], "A")
        self.assertEqual(p.entry(2)["snapshot"]["selected"]["P10"]["line-a"]["authorization"], "withdraw")

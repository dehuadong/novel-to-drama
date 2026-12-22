"""Frozen phase checks shared by the two locked state writers."""
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

from production_state import Error
from production_decisions import decision_for, project_readiness


def _reject(reason, evidence):
    raise Error("ACCEPTED_STATE_CHANGED", reason, diagnostic={
        "code": "ACCEPTED_STATE_CHANGED", "field": "phases",
        "actual": evidence, "limit": "separate authorized reopen before revision",
        "reason": reason, "evidence": evidence,
    })


def _check_reopen(old, new, frozen):
    after = {p["phase"]: p for p in new["phases"]}
    previous = {d["decision_id"]: d for d in old.get("decisions", [])}
    decisions = new.get("decisions", [])
    current = {d["decision_id"]: d for d in decisions}
    # Removing an earlier withdrawal or consumed grant must not make its ID reusable.
    for key, record in previous.items():
        if record["key"].startswith("reopen_") and current.get(key) != record:
            _reject("retain reopen history and append any withdrawal", {"decision_id": key})
    reopened = []
    for phase, before in frozen.items():
        target = after.get(phase)
        if target == before:
            continue
        scope = {"project": old["production_project_id"], "phase": phase,
                 "workline": old.get("workline"), "revision": before.get("revision")}
        grant = decision_for(decisions, "reopen_" + phase, scope)
        if (not target or target.get("lifecycle") == "accepted" or not grant
                or grant["decision_id"] in previous or grant["source"] != "user"
                or any(scope[axis] and grant["scope"].get(axis) != scope[axis]
                       for axis in ("workline", "revision"))
                or grant["value"] != {"phase": phase, "from": before, "to": target}):
            _reject("explicit user reopen decision required for " + phase, scope)
        reopened.append(phase)
    return sorted(reopened)


def _check_write_authority(data, old, state, phase, line):
    # Re-evaluate current decisions even after a successful earlier reopen.
    readiness = project_readiness(data, state, phase, line)
    if readiness["missing"]:
        _reject("current scope and authorization required for " + phase, readiness["scope"])
    key = "reopen_" + phase
    decisions = state.get("decisions", [])
    # Repeated reopen cycles may have different from/to states. Only the
    # latest live decision in the original domain authorizes this write.
    for record in old.get("decisions", []):
        if record["key"] != key:
            continue
        value = record["value"]
        if not isinstance(value, dict) or not isinstance(value.get("from"), dict):
            continue
        scope = dict(readiness["scope"], revision=value["from"].get("revision"))
        if any(scope.get(axis) != expected for axis, expected in record["scope"].items()):
            continue
        grant = decision_for(decisions, key, scope)
        if (not grant or not isinstance(grant["value"], dict)
                or grant["value"].get("phase") != phase
                or not isinstance(grant["value"].get("from"), dict)
                or not isinstance(grant["value"].get("to"), dict)):
            _reject("reopen authorization withdrawn or unresolved for " + phase, scope)


def plan_change(old, new, *, data=None, old_config=None, candidate_config=None):
    """Compare two validated snapshots. Call under the project lock, also for previews."""
    frozen = {p["phase"]: p for p in old["phases"] if p["lifecycle"] == "accepted"}
    has_history = any(d["key"].startswith("reopen_") for d in old.get("decisions", []))
    if frozen or has_history:
        for field in ("production_project_id", "workline", "range", "script_input"):
            if old.get(field) != new.get(field):
                _reject("frozen project scope changed: " + field, {"field": field})
    reopened = _check_reopen(old, new, frozen)
    plan = {"reopened": reopened, "changed": [], "affected": []}
    if old.get("artifacts") == new.get("artifacts"):
        return plan

    def index(state):
        return {(a["workline"], a["artifact_id"]): a for a in state.get("artifacts", [])}

    before, after = index(old), index(new)
    changed = {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
    if not changed:
        return plan
    for key in sorted(changed):
        plan["changed"].append({"workline": key[0], "artifact_id": key[1],
                                "from": before.get(key, {}).get("revision"),
                                "to": after.get(key, {}).get("revision")})

    if not frozen and not has_history:
        return plan

    # A phase flag covers its governed line(s), including additions to that scope.
    # Evaluate both snapshots so a removed edge cannot hide an old consumer.
    from production_project import publication_impact
    if not old_config or not candidate_config:
        _reject("registered snapshots required for revision review", plan)
    affected = publication_impact(old_config, old, candidate_config, new, changed)
    blocked = set()
    for key in sorted(affected):
        for snapshot in (before, after):
            item = snapshot.get(key)
            if not item:
                continue
            phase = item["phase_anchor"].removeprefix("N2D-")
            if phase in frozen and old.get("workline") in (None, key[0]):
                blocked.add(phase)
        plan["affected"].append({"workline": key[0], "artifact_id": key[1]})
    if blocked or reopened:
        phases = sorted(blocked.union(reopened))
        delta = ", ".join(f"{d['workline']}/{d['artifact_id']} {d['from']} -> {d['to']}"
                          for d in plan["changed"])
        _reject(f"reopen {', '.join(phases)} separately before publishing: {delta}",
                dict(plan, protected_phases=phases))
    for phase, line in sorted({(after[k]["phase_anchor"].removeprefix("N2D-"), k[0])
                               for k in changed if k in after}):
        _check_write_authority(data, old, new, phase, line)
    return plan


# Only the publisher account has access. The project, CLI and environment
# cannot select another authority. Registration is an administrative action.
REGISTRY = Path("/var/lib/storyboard-director")
CONFIG = "production-project.json"
STATE = "production-state.json"
POINTER = "acceptance_ref"


def _fail(reason, code="ACCEPTANCE_UNVERIFIED"):
    raise Error(code, reason, diagnostic={
        "code": code, "field": POINTER, "status": "UNVERIFIED", "actual": reason,
        "reason": reason, "limit": "current independent publication evidence",
        "evidence": {"reason": reason}, "responsible_owner": "storyboard-director",
        "required_method": "核对独立签收版本与授权，恢复原版或由用户明确补签",
        "requirement_source": "storyboard-director/references/p0-production-contract.md",
    })


def _encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _hash(value):
    return sha256(_encode(value)).hexdigest()


def _read(path):
    from production_state import read_json
    if path.is_symlink() or not path.is_file() or (path.stat().st_nlink != 1 and
            path.name != "pending.json" and not path.name.startswith("generation-")):
        _fail("unexpected link: " + path.name)
    return read_json(path)


def _private(path):
    info = path.lstat()
    if info.st_uid != os.geteuid() or info.st_mode & 0o077 or not stat.S_ISDIR(info.st_mode):
        _fail("publisher-only directory required")


def _authority(config):
    config = Path(config).absolute()
    if config.name != CONFIG or config.resolve() != config:
        _fail("noncanonical project identity")
    if os.name != "posix" or not REGISTRY.exists():
        return None
    if REGISTRY.resolve() != REGISTRY or REGISTRY.is_relative_to(config.parent):
        _fail("registry must be outside the worktree")
    home = REGISTRY / sha256(os.fsencode(config)).hexdigest()
    if not home.exists() and not home.is_symlink():
        return None
    _private(REGISTRY)
    _private(home)
    binding = _read(home / "registration.json")
    editor = binding.get("editor_uid")
    if (binding.get("config") != str(config) or not binding.get("project")
            or type(editor) is not int or editor <= 0 or editor == os.geteuid()
            or type(binding.get("publisher_uid")) is not int or binding["publisher_uid"] != os.geteuid()):
        _fail("invalid project or publisher separation")
    return home


@contextmanager
def publisher_lock(home):
    """A dead writer releases its kernel lock, including during a directory swap."""
    import fcntl
    fd = os.open(home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Error("LOCKED", "active publication") from exc
        yield
    finally:
        os.close(fd)


def _sync(directory):
    fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _put(path, raw):
    """Never overwrite an existing journal or generation."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
            os.link(temp, path)
            _sync(path.parent)
        finally:
            temp.unlink(missing_ok=True)


def _event_path(home, generation):
    return home / f"generation-{generation:020d}.json"


def _generation(home):
    generations = sorted(int(p.stem.split("-")[1]) for p in home.glob("generation-*.json"))
    if generations != list(range(1, len(generations) + 1)):
        _fail("discontinuous acceptance history")
    return len(generations)


def _event(home, generation):
    event = _read(_event_path(home, generation))
    if (event.get("generation") != generation or event.get("seal") != _hash(
            {k: v for k, v in event.items() if k != "seal"})):
        _fail("damaged generation " + str(generation))
    return event


def history(config, generation):
    """Read an immutable receipt and its original registered byte streams."""
    home = _authority(config)
    if not home or type(generation) is not int or generation < 1 or generation > _generation(home):
        _fail("unknown generation")
    entry = _event(home, generation)
    if (entry["config"] != str(Path(config).absolute())
            or entry["scope"]["project"] != _read(home / "registration.json")["project"]):
        _fail("history scope mismatch")
    return entry


def _original(root, relative):
    from production_state import inside
    source = inside(root, relative)
    if Path(relative).is_absolute() or source != root / relative or source.stat().st_nlink != 1:
        _fail("non-independent source " + relative)
    return source.read_bytes()


def capture(root, data, state, project_root=None):
    """Capture the registered pairs only. Never enumerate the project directory."""
    from production_records import read_pair, locator_text
    from production_project import _declared_refs
    from production_state import script_path
    from production_decisions import receipt_decisions
    from production_validation import acceptance_worklines
    files, entries = {}, []
    for artifact in sorted(state["artifacts"], key=lambda a: (a["workline"], a["artifact_id"])):
        source, pair = read_pair(root, artifact)
        for field, digest in (("path", "sha256"), ("record_path", "record_sha256")):
            path = artifact[field]
            raw = _original(root, path)
            if sha256(raw).hexdigest() != artifact[digest]:
                _fail("source changed during capture: " + path)
            files[path] = base64.b64encode(raw).decode("ascii")
        for row in sorted(pair["records"], key=lambda r: r["id"]):
            text, _ = locator_text(source, row["locator"])
            payload = dict(row["data"], uses=row["uses"])
            refs = _declared_refs(dict(row, payload=payload))
            entries.append({"artifact": artifact["artifact_id"], "line": artifact["workline"],
                            "id": row["id"], "kind": row["kind"], "locator": row["locator"],
                            "text_sha256": sha256(text.encode()).hexdigest(), "record_sha256": _hash(row),
                            "dependencies": [ref for ref, _ in refs]})
    # Raw pairs also preserve selected branches, exclusions, selectors and review evidence.
    facts = {k: v for k, v in state.items() if k != POINTER}
    ref = Path(data["script_input"]["path"])
    if project_root and ref.is_relative_to(project_root):
        ref = ref.relative_to(project_root)
    script = script_path(root, dict(data, script_input=dict(data["script_input"], path=str(ref))))
    if script != root / ref or script.stat().st_nlink != 1:
        _fail("noncanonical script source")
    facts["artifacts"] = sorted(facts["artifacts"], key=lambda a: (a["workline"], a["artifact_id"]))
    selected = {phase: {line: receipt_decisions(data, state, phase, line)
                        for line in acceptance_worklines(data, state, phase)}
                for phase in sorted(_accepted(state))}
    return {"selected": selected, "state": facts, "configuration": data, "script_sha256": sha256(script.read_bytes()).hexdigest(),
            "decisions": [{"id": d["decision_id"], "sha256": _hash(d)} for d in state.get("decisions", [])],
            "records": entries, "files": files}


def _ref(entry):
    return {"acceptance_id": entry["transaction_id"], "generation": entry["generation"]}


def _accepted(state):
    return {p["phase"] for p in state["phases"] if p["lifecycle"] == "accepted"}


def _matches(root, snapshot, pointer, project_root=None):
    if not root.is_dir() or root.is_symlink():
        return False
    if "damaged" in snapshot:
        return _damage(root, snapshot["damaged"]) == snapshot
    state = _read(root / STATE)
    data = _read(root / CONFIG)
    return (state.get(POINTER) == pointer and data == snapshot["configuration"]
            and _hash(capture(root, data, state, project_root)) == _hash(snapshot))


def verify(config, data, state, *, backfill=False):
    """Verify against the publisher's latest committed generation, not a supplied ID."""
    home = _authority(config)
    if not home:
        if POINTER in state or _accepted(state) or backfill:
            _fail("independent registry required")
        return None
    binding = _read(home / "registration.json")
    if binding["project"] != data["production_project_id"] or state["production_project_id"] != binding["project"]:
        _fail("project identity mismatch")
    if (home / "pending.json").exists() or (home / "pending.json").is_symlink():
        _fail("unfinished publication: recover --transaction")
    generation = _generation(home)
    if not generation:
        if POINTER in state or (_accepted(state) and not backfill):
            _fail("legacy acceptance requires explicit backfill")
        return None
    event = history(config, generation)
    if backfill or state.get(POINTER) != _ref(event):
        _fail("missing or stale generation", "ACCEPTANCE_GENERATION_CONFLICT")
    if event["registration"] != binding:
        _fail("publisher registration changed")
    if _hash(data) != _hash(event["snapshot"]["configuration"]):
        _fail("project configuration differs from signed generation " + str(generation))
    if not _matches(Path(config).absolute().parent, event["snapshot"], _ref(event)):
        _fail(f"{binding['project']}/{state.get('workline')}: workspace differs from signed generation {generation}")
    return event


def _barrier(name, directory):
    """Flush the directory at each named journal transition."""
    _sync(directory)


def _sync_snapshot(root, snapshot):
    directories = {root}
    for relative in (CONFIG, STATE, *snapshot["files"]):
        path = root / relative
        with path.open("rb") as stream:
            os.fsync(stream.fileno())
        while path.parent != root:
            path = path.parent
            directories.add(path)
    for directory in sorted(directories, key=lambda p: len(p.parts), reverse=True):
        _sync(directory)


def _finish(home, backup):
    (home / "pending.json").unlink()
    _sync(home)
    if backup is not None and backup.exists():
        shutil.rmtree(backup)


def recover_transaction(config):
    """Under the registry lock, resolve an interrupted swap without guessing from filenames."""
    config = Path(config).absolute()
    home = _authority(config)
    if not home:
        _fail("no publisher registration")
    root = config.parent
    pending = home / "pending.json"
    if not pending.exists() and not pending.is_symlink():
        data, state = _read(config), _read(root / STATE)
        current = verify(config, data, state)
        return {"generation": current["generation"] if current else 0, "recovered": False}
    event = _read(pending)
    if (event.pop("seal", None) != _hash(event) or event["config"] != str(config)
            or event["registration"] != _read(home / "registration.json")):
        _fail("ambiguous transaction journal")
    number = event["generation"]
    backup = Path(event["backup"]) if event["backup"] else None
    latest = _generation(home)
    cleanup = None
    if latest == number:
        if backup and backup.exists() and not _matches(backup, event["before"], event["previous"], root):
            _fail("ambiguous backup; isolate both versions")
        cleanup = backup
        if (_event(home, number)["transaction_id"] != event["transaction_id"]
                or not _matches(root, event["snapshot"], _ref(event))):
            _fail("activated generation damaged; isolate both versions")
    elif latest == number - 1:
        old = event["before"]
        if backup is not None and backup.exists():
            if backup.is_symlink() or not _matches(backup, old, event["previous"], root):
                _fail("original directory cannot be verified")
            if root.exists():
                if not _matches(root, event["snapshot"], _ref(event)):
                    _fail("unrecognized candidate; isolate both versions")
                displaced = backup.with_name(backup.name + ".candidate")
                if displaced.exists():
                    _fail("ambiguous recovery target")
                root.rename(displaced)
                cleanup = displaced
            backup.rename(root)
            _sync(root.parent)
        elif backup is None and _matches(root, event["snapshot"], _ref(event)):
            with tempfile.NamedTemporaryFile(dir=root, delete=False) as stream:
                stream.write(base64.b64decode(event["state_bytes"], validate=True))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(stream.name, root / STATE)
        if not _matches(root, old, event["previous"]):
            _fail("previous generation cannot be verified")
        _sync(root)
    else:
        _fail("ambiguous generation")
    _finish(home, cleanup)
    return {"generation": latest, "recovered": True, "transaction_id": event["transaction_id"]}


def replay(config, data, old, requested, transaction_id, *, staging=None, backfill=False):
    """Retry only the same committed request, never re-apply an older generation."""
    if not transaction_id or old.get(POINTER, {}).get("acceptance_id") != transaction_id:
        return None
    current = verify(config, data, old)
    if (current["request"] != _hash(requested) or current["staged"] != (staging is not None)
            or (current["action"] == "backfill") != backfill):
        _fail("transaction already used for different inputs", "ACCEPTANCE_GENERATION_CONFLICT")
    if current["action"] == "restore":
        _fail("use recover for restoration")
    if staging is not None:
        from production_records import read_pair
        for artifact in requested["artifacts"]:
            if artifact not in current["before"]["state"]["artifacts"]:
                read_pair(staging, artifact)
    return {"state": old, "applied": True, "replayed": True, "transaction_id": transaction_id}


def _coverage(config, data, state, phases):
    from production_validation import acceptance_worklines, validate_configured
    coverage = []
    for phase in sorted(phases):
        lines = acceptance_worklines(data, state, phase)
        if not lines:
            _fail("missing workline for " + phase)
        for line in lines:
            result = validate_configured(config, "production", phase, line, state_override=state)
            checks = result["checks"]
            if not checks or any(item["status"] != "PASS" for item in checks):
                raise Error("ACCEPTANCE_GATE_FAILED", f"{phase}/{line} requires full review")
            coverage.append({"phase": phase, "workline": line,
                             "checks": [{"id": c["id"], "status": c["status"]} for c in checks]})
    return coverage


def commit_change(config, data, old, new, plan, apply, *, stage=None, backfill=False,
                  transaction_id=None, request=None, coverage=None):
    """Both callers hold the project lock and have already run the ordinary phase gates.

    Return None only for projects that have never been signed. The sole commit
    point is the exclusive link of the durable journal into the generation log.
    """
    config = Path(config).absolute()
    root = config.parent
    prior = verify(config, data, old, backfill=backfill)
    if new.get(POINTER) != old.get(POINTER) or (not prior and POINTER in new):
        _fail("candidate cannot select a signing generation", "ACCEPTANCE_GENERATION_CONFLICT")
    accepted = _accepted(new)
    if backfill and (not accepted or _hash(old) != _hash(new) or stage is not None):
        _fail("backfill requires the unchanged legacy state")
    if not prior and not accepted:
        if transaction_id:
            _fail("no signed generation")
        return None
    home = _authority(config)
    if not home:
        _fail("no independent publisher store")
    if prior and _hash(old) == _hash(new):
        if transaction_id:
            _fail("unexpected transaction ID", "ACCEPTANCE_GENERATION_CONFLICT")
        return {"state": old, "applied": False, "unchanged": True}
    generation = prior["generation"] if prior else 0
    action = "backfill" if backfill else "publish"
    before = capture(root, data, old)
    candidate = capture(stage or root, data, new, root)
    previous = old.get("decisions", [])
    if prior and _hash(new.get("decisions", [])[:len(previous)]) != _hash(previous):
        _fail("retain signed decisions and append withdrawals or replacements")
    if prior and _hash(before) != _hash(prior["snapshot"]):
        _fail("input changed before publication")
    signed = accepted if backfill else accepted - _accepted(old)
    if coverage is None:
        coverage = _coverage(config, data, new, signed)
    invalid = set()
    if prior:
        invalid.update(accepted.intersection(prior["scope"]["invalidated"]))
        for phase in accepted - signed:
            if candidate["selected"][phase] != before["selected"][phase]:
                invalid.add(phase)
    if invalid and (signed or plan["changed"]):
        _fail("reopen invalidated phases before publishing: " + ", ".join(sorted(invalid)))
    scope = {"project": data["production_project_id"], "invalidated": sorted(invalid), "config": str(config),
             "workline": new.get("workline"), "range": new["range"],
             "accepted": sorted(accepted), "newly_signed": sorted(signed),
             "reopened": plan["reopened"]}
    references = Path(__file__).resolve().parents[1] / "references"
    contracts = {name: sha256((references / name).read_bytes()).hexdigest()
                 for name in ("mechanical-gate-contract.json", "resource-registry.json")}
    intent = {"contracts": contracts, "action": action, "scope": scope, "expected_generation": generation,
              "previous": old.get(POINTER), "staged": stage is not None,
              "before_digest": _hash(before), "candidate_digest": _hash(candidate),
              "coverage": coverage, "request": request or _hash(new)}
    token = _hash(intent)
    if transaction_id is not None and token != transaction_id:
        _fail("changed request or generation", "ACCEPTANCE_GENERATION_CONFLICT")
    intent["transaction_id"] = token
    if not apply:
        return {"state": new, "applied": False, "intent": intent}
    return _publish(home, config, intent, before, candidate, new, plan, prior, stage)


def _publish(home, config, intent, before, candidate, new, plan, prior, stage):
    from production_decisions import publication_decision
    from production_state import atomic
    root = config.parent
    token = intent["transaction_id"]
    generation = intent["expected_generation"]
    signed = intent["scope"]["newly_signed"]
    accepted = intent["scope"]["accepted"]
    approval_path = home / ("approval-" + token + ".json")
    if not approval_path.is_file():
        _fail("obtain approval for preview " + token, "ACCEPTANCE_APPROVAL_REQUIRED")
    decision = publication_decision(_read(approval_path), intent)
    for i in range(1, generation + 1):
        if _event(home, i)["approval"]["decision_id"] == decision["decision_id"]:
            _fail("approval ID already consumed")
    # Keep the original outside the temporary staging directory. A process
    # exit must not let automatic cleanup destroy the only rollback copy.
    backup = root.parent / (".production-original-" + token) if stage else None
    if backup and (backup.exists() or backup.is_symlink()):
        _fail("unexpected backup path")
    event = {**intent, "generation": generation + 1, "schema_version": 1,
             "config": str(config), "approval": decision, "registration": _read(home / "registration.json"),
             "created_at": datetime.now(timezone.utc).isoformat(),
             "backup": str(backup) if backup else None, "before": before,
             "state_bytes": None if stage else base64.b64encode(_original(root, STATE)).decode("ascii"),
             "snapshot": candidate, "plan": plan,
             "phase_receipts": {phase: token if phase in signed else prior["phase_receipts"][phase]
                                for phase in sorted(accepted)}}
    event["seal"] = _hash(event)
    state = dict(new, acceptance_ref=_ref(event))
    if stage:
        atomic(stage / STATE, state, replace=True)
        _sync_snapshot(stage, candidate)
    journal = home / "pending.json"
    _put(journal, _encode(event))
    try:
        _barrier("prepared", home)
        if (not _matches(root, before, event["previous"]) or _generation(home) != generation
                or _read(approval_path) != decision):
            _fail("authority or source changed during publication")
        if stage:
            root.rename(backup)
            _barrier("original_moved", root.parent)
            stage.rename(root)
        else:
            atomic(root / STATE, state, replace=True)
        _barrier("installed", root.parent if stage else root)
        if not _matches(root, candidate, _ref(event)):
            _fail("installed snapshot mismatch")
        _barrier("verified", root)
        if stage and not _matches(backup, before, event["previous"], root):
            _fail("original changed during directory exchange")
        if (_read(approval_path) != decision or _generation(home) != generation
                or _authority(config) != home or _read(home / "registration.json") != event["registration"]):
            _fail("approval withdrawn or generation superseded")
        os.link(journal, _event_path(home, generation + 1))
        _barrier("activated", home)
    except BaseException:
        recover_transaction(config)
        raise
    _finish(home, backup)
    _barrier("acknowledging", home)
    return {"state": state, "applied": True, "transaction_id": token}


def _damage(root, paths):
    """Preserve untrusted bytes separately. Never follow a damaged registration."""
    from production_state import inside
    files = {}
    for relative in paths:
        path = inside(root, relative)
        if path != root / relative:
            _fail("restore target alias")
        files[relative] = (base64.b64encode(_original(root, relative)).decode("ascii")
                           if path.exists() else None)
    return {"damaged": files}


def restore_latest(config, apply, transaction_id):
    """Restore only the active generation to the registered location, under lock."""
    from production_state import load_config, inside, atomic
    home = _authority(config)
    if not home or (home / "pending.json").exists() or (home / "pending.json").is_symlink():
        _fail("registered, settled history required")
    generation = _generation(home)
    prior = history(config, generation)
    if prior["registration"] != _read(home / "registration.json"):
        _fail("publisher registration changed")
    snapshot = prior["snapshot"]
    data, root = load_config(config)
    if _hash(data) != _hash(snapshot["configuration"]):
        _fail("restore the authorized configuration first")
    if apply and transaction_id == prior["transaction_id"] and prior["action"] == "restore":
        verify(config, data, _read(root / STATE))
        return {"applied": True, "replayed": True, "transaction_id": transaction_id}
    before = _damage(root, [CONFIG, STATE, *snapshot["files"]])
    state = snapshot["state"]
    plan = {"restored_generation": generation}
    scope = dict(prior["scope"], newly_signed=[], reopened=[])
    intent = {"action": "restore", "scope": scope, "expected_generation": generation,
              "previous": _ref(prior), "staged": True, "before_digest": _hash(before),
              "candidate_digest": _hash(snapshot), "request": _hash(plan)}
    token = _hash(intent)
    if transaction_id and token != transaction_id:
        _fail("restore inputs changed", "ACCEPTANCE_GENERATION_CONFLICT")
    intent["transaction_id"] = token
    with tempfile.TemporaryDirectory(prefix=".production-restore-", dir=root.parent) as temp:
        stage = Path(temp) / root.name
        shutil.copytree(root, stage, symlinks=True)
        for relative, encoded in snapshot["files"].items():
            path = inside(stage, relative)
            if path != stage / relative:
                _fail("restore path mismatch")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(base64.b64decode(encoded, validate=True))
        atomic(stage / STATE, state, replace=True)
        if not _matches(stage, snapshot, None, root):
            _fail("cannot reconstruct active generation")
        if not apply:
            return {"applied": False, "intent": intent, "state": state}
        return _publish(home, config, intent, before, snapshot, state, plan, prior, stage)

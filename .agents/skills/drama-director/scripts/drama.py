"""Independent screenplay project initialization and state operations."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import tempfile
from contextlib import contextmanager


class Error(ValueError):
    def __init__(self, code, detail):
        super().__init__(detail)
        self.code = code


def read(path):
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise Error("DUPLICATE_JSON_KEY", key)
            result[key] = value
        return result
    def invalid(value):
        raise Error("INVALID_JSON_CONSTANT", value)
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique, parse_constant=invalid)


def validate(value, schema, path="$"):
    """Validate the keywords used by the screenplay schemas."""
    typ = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    if typ and not isinstance(value, types[typ]):
        raise Error("SCHEMA_INVALID", path)
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        raise Error("SCHEMA_INVALID", path)
    if "enum" in schema and value not in schema["enum"]:
        raise Error("SCHEMA_INVALID", path)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        if set(schema.get("required", [])) - value.keys():
            raise Error("SCHEMA_INVALID", path)
        for key, val in value.items():
            sub = props.get(key, schema.get("additionalProperties", True))
            if sub is False:
                raise Error("SCHEMA_INVALID", path + "." + key)
            if isinstance(sub, dict):
                validate(val, sub, path + "." + key)
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise Error("SCHEMA_INVALID", path)
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise Error("SCHEMA_INVALID", path)
        for item in value:
            validate(item, schema.get("items", {}), path + "[]")
    elif isinstance(value, str) and len(value) < schema.get("minLength", 0):
        raise Error("SCHEMA_INVALID", path)


def schema(value, kind):
    validate(value, read(Path(__file__).resolve().parent.parent / "references" /
                         ("screenplay-" + kind + ".schema.json")))


def inside(root, value):
    target = (root / value).resolve()
    if not target.is_relative_to(root) or target == root:
        raise Error("PATH_ESCAPE", str(target))
    return target


def config(path, data):
    path = Path(path).absolute()
    schema(data, "project")
    root = (path.parent / data["project_root"]).resolve()
    if path != root / "screenplay-project.json" or path.is_symlink():
        raise Error("CONFIG_LOCATION", str(path))
    state = inside(root, data["state_file"])
    if state != root / "screenplay-state.json" or state == path:
        raise Error("STATE_LOCATION", str(state))
    for value in data["output_paths"].values():
        target = inside(root, value)
        if target in (state, path) or target.is_relative_to(state) or target.is_relative_to(path):
            raise Error("PATH_COLLISION", str(target))
    ref = data["inputs"].get("existing_screenplay")
    if ref:
        src = (root / ref["path"]).resolve()
        if not src.is_relative_to(root) and ref.get("read_only") is not True:
            raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(src))
        if src in (path, state) or not src.is_file():
            raise Error("INPUT_INVALID", str(src))
        src.read_text(encoding="utf-8")
    return root, state


@contextmanager
def lock(path):
    digest = hashlib.sha256(os.fsencode(path.resolve())).hexdigest()
    file = Path(tempfile.gettempdir()) / ("drama-director-" + digest + ".lock")
    try:
        stream = file.open("x")
    except FileExistsError as exc:
        raise Error("LOCKED", str(file)) from exc
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        file.unlink()


def atomic(path, data, *, replace=False):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if replace:
            os.replace(temp, path)
        else:
            os.link(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def initialize(path, data, apply=False):
    path = Path(path).absolute()
    root, state = config(path, data)
    initial = {"schema_version": 1, "screenplay_project_id": data["screenplay_project_id"],
               "phases": [{"phase": phase, "lifecycle": "pending", "review_status": "not_started"}
                          for phase in data["scope"]["enabled_phases"]]}
    schema(initial, "state")
    def plan():
        for target in (path, state):
            if target.exists() or target.is_symlink():
                raise Error("TARGET_EXISTS", str(target))
        for parent in (root, *root.parents):
            if parent.exists() and not parent.is_dir():
                raise Error("INVALID_PARENT", str(parent))
        return {"config": str(path), "state": str(state), "configuration": data,
                "initial_state": initial, "applied": False}
    if not apply:
        return plan()
    with lock(path):
        result = plan()
        directories = []
        current = root
        while not current.exists():
            directories.append(current)
            current = current.parent
        created = []
        try:
            for directory in reversed(directories):
                directory.mkdir()
            atomic(state, initial)
            created.append(state)
            atomic(path, data)
            created.append(path)
        except BaseException:
            for target in reversed(created):
                target.unlink(missing_ok=True)
            for directory in directories:
                if directory.exists():
                    try:
                        directory.rmdir()
                    except OSError:
                        pass
            raise
        result["applied"] = True
        return result


def validate_decisions(decisions, project_id):
    """Validate screenplay user decisions without importing the other orchestrator."""
    if not isinstance(decisions, list):
        raise Error("DECISIONS_INVALID", "decisions must be a list")
    seen = set()
    for index, decision in enumerate(decisions):
        if not isinstance(decision, dict):
            raise Error("DECISIONS_INVALID", f"decisions[{index}]")
        decision_id = decision.get("decision_id")
        if not isinstance(decision_id, str) or not decision_id.strip():
            raise Error("DECISION_ID_REQUIRED", f"decisions[{index}]")
        if decision_id in seen:
            raise Error("DECISION_ID_DUPLICATE", decision_id)
        seen.add(decision_id)
        if decision.get("source") != "user":
            raise Error("DECISION_SOURCE_NOT_USER", decision_id)
        if not isinstance(decision.get("key"), str) or not decision["key"].strip():
            raise Error("DECISION_KEY_REQUIRED", decision_id)
        scope = decision.get("scope")
        if not isinstance(scope, dict) or not scope:
            raise Error("DECISION_SCOPE_REQUIRED", decision_id)
        if scope.get("project") not in (None, project_id):
            raise Error("DECISION_SCOPE_MISMATCH", decision_id)
        if not isinstance(decision.get("evidence"), str) or not decision["evidence"].strip():
            raise Error("DECISION_EVIDENCE_REQUIRED", decision_id)
        try:
            stamp = datetime.fromisoformat(str(decision.get("decided_at", "")).replace("Z", "+00:00"))
        except ValueError:
            raise Error("DECISION_TIME_INVALID", decision_id) from None
        if stamp.tzinfo is None:
            raise Error("DECISION_TIME_INVALID", decision_id)
        if not isinstance(decision.get("revision"), str) or not decision["revision"].strip():
            raise Error("DECISION_REVISION_REQUIRED", decision_id)
    return decisions


def authorize_accepted_changes(old, new):
    """Only a fresh source=user reopen decision may change an accepted phase."""
    old_phases = {x["phase"]: x for x in old.get("phases", [])}
    new_phases = {x["phase"]: x for x in new.get("phases", [])}
    old_ids = {d.get("decision_id") for d in old.get("decisions", []) if isinstance(d, dict)}
    for phase, before in old_phases.items():
        if before.get("lifecycle") != "accepted":
            continue
        after = new_phases.get(phase)
        if after == before:
            continue
        allowed = False
        if isinstance(after, dict):
            for decision in new.get("decisions", []):
                if not isinstance(decision, dict) or decision.get("decision_id") in old_ids:
                    continue
                scope = decision.get("scope")
                if (decision.get("key") == "reopen_" + phase
                        and isinstance(scope, dict)
                        and scope.get("project") == new.get("screenplay_project_id")
                        and scope.get("phase") == phase
                        and decision.get("source") == "user"
                        and decision.get("value") == {"phase": phase, "from": before, "to": after}):
                    allowed = True
                    break
        if not allowed:
            raise Error("ACCEPTED_STATE_CHANGED", "explicit user reopen decision required for " + phase)
    return new


def _latest_decision(decisions, key, scope):
    matches = [(index, item) for index, item in enumerate(decisions or [])
               if isinstance(item, dict) and item.get("key") == key
               and all(item.get("scope", {}).get(k) == v for k, v in scope.items())]
    if not matches:
        return None
    def stamp(decision):
        try:
            return datetime.fromisoformat(str(decision.get("decided_at", "")).replace("Z", "+00:00")).timestamp()
        except (TypeError, ValueError):
            return float("-inf")
    return max(matches, key=lambda pair: (stamp(pair[1]), pair[0]))[1]


def phase_gate(data, root, state, phase):
    """Recompute the mechanical facts behind an accepted screenplay phase.

    Drama has no stage-content validator: content review stays a professional
    judgement.  This gate verifies only registered paths, nonempty files,
    revision/blocker facts and a matching source=user acceptance decision.
    """
    item = next((entry for entry in state.get("phases", []) if entry.get("phase") == phase), None)
    checks = []

    def add(check_id, status, code=None, detail=""):
        value = {"id": check_id, "status": status}
        if code:
            value["diagnostic"] = {"code": code, "detail": detail}
        checks.append(value)

    if item is None:
        add("PHASE_STATE", "FAIL", "PHASE_NOT_FOUND", phase)
        return {"phase": phase, "status": "FAIL", "checks": checks}
    if (item.get("lifecycle") == "accepted") != (item.get("review_status") == "accepted"):
        add("ACCEPTED_PAIR", "FAIL", "ACCEPTED_REVIEW_STATUS_MISMATCH", phase)
    else:
        add("ACCEPTED_PAIR", "PASS")
    revision = item.get("revision")
    if not isinstance(revision, str) or not revision.strip():
        add("PHASE_REVISION", "FAIL", "PHASE_REVISION_REQUIRED", phase)
    else:
        add("PHASE_REVISION", "PASS")
    if item.get("blockers"):
        add("PHASE_BLOCKERS", "FAIL", "PHASE_BLOCKERS_PRESENT", phase)
    else:
        add("PHASE_BLOCKERS", "PASS")
    refs = item.get("artifact_refs")
    if not isinstance(refs, list) or not refs:
        add("PHASE_ARTIFACTS", "FAIL", "ACCEPTED_WITHOUT_ARTIFACTS", phase)
    else:
        seen, broken = set(), []
        for ref in refs:
            if not isinstance(ref, str) or not ref.strip() or ref in seen:
                broken.append(str(ref))
                continue
            seen.add(ref)
            try:
                path = inside(root, ref)
            except Error:
                broken.append(ref)
                continue
            if not path.is_file() or path.stat().st_size == 0:
                broken.append(ref)
        if broken:
            add("PHASE_ARTIFACTS", "FAIL", "ACCEPTED_ARTIFACT_MISSING", ", ".join(broken[:8]))
        else:
            add("PHASE_ARTIFACTS", "PASS")
    expected = {"phase": phase, "revision": revision, "artifact_refs": refs}
    decision = _latest_decision(state.get("decisions", []), "accept_" + phase,
                                {"project": data["screenplay_project_id"], "phase": phase})
    if decision is None:
        add("PHASE_ACCEPTANCE_DECISION", "FAIL", "PHASE_ACCEPTANCE_DECISION_REQUIRED", phase)
    elif decision.get("value") != expected:
        add("PHASE_ACCEPTANCE_DECISION", "FAIL", "PHASE_ACCEPTANCE_DECISION_MISMATCH", phase)
    else:
        add("PHASE_ACCEPTANCE_DECISION", "PASS")
    failed = [check for check in checks if check["status"] != "PASS"]
    return {"phase": phase, "status": "FAIL" if failed else "PASS", "checks": checks}


def acceptance_failures(data, root, state, old):
    before = {item.get("phase"): item for item in old.get("phases", [])}
    failures = []
    for item in state.get("phases", []):
        if item.get("lifecycle") != "accepted":
            continue
        if before.get(item.get("phase"), {}).get("lifecycle") == "accepted":
            continue
        gate = phase_gate(data, root, state, item["phase"])
        if gate["status"] != "PASS":
            failures.append(gate)
    return failures



def checked_state(data, state):
    schema(state, "state")
    validate_decisions(state.get("decisions", []), state["screenplay_project_id"])
    if state["screenplay_project_id"] != data["screenplay_project_id"]:
        raise Error("STATE_SCOPE_MISMATCH", "project")
    phases = [item["phase"] for item in state["phases"]]
    for item in state["phases"]:
        if (item["lifecycle"] == "accepted") != (item["review_status"] == "accepted"):
            raise Error("ACCEPTED_REVIEW_STATUS_MISMATCH", item["phase"])
        if item["lifecycle"] == "accepted" and not item.get("artifact_refs"):
            raise Error("ACCEPTED_WITHOUT_ARTIFACTS", item["phase"])
    if sorted(phases) != sorted(data["scope"]["enabled_phases"]):
        raise Error("STATE_SCOPE_MISMATCH", "phases")
    return state


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise Error("INVALID_ARGUMENTS", message)


def main(argv=None):
    parser = JsonParser()
    sub = parser.add_subparsers(dest="operation", required=True)
    for name in ("init", "config", "state", "update-state", "recover"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--config", required=True)
        if name in ("init", "update-state"):
            cmd.add_argument("--input", required=True)
            cmd.add_argument("--apply", action="store_true")
    check_cmd = sub.add_parser("check")
    check_cmd.add_argument("--config", required=True)
    check_cmd.add_argument("--phase")
    try:
        args = parser.parse_args(argv)
        path = Path(args.config).absolute()
        if args.operation == "init":
            result = initialize(path, read(args.input), args.apply)
        else:
            data = read(path)
            root, state_path = config(path, data)
            if args.operation == "config":
                result = data
            elif args.operation == "update-state":
                with lock(path):
                    old = checked_state(data, read(state_path))
                    new = checked_state(data, read(args.input))
                    # Accepted findings stay frozen unless a fresh user reopen
                    # decision names this exact before/after phase state.
                    authorize_accepted_changes(old, new)
                    failures = acceptance_failures(data, root, new, old)
                    if failures:
                        raise Error("ACCEPTANCE_GATE_FAILED", json.dumps(failures, ensure_ascii=False))
                    if args.apply:
                        atomic(state_path, new, replace=True)
                    result = {"state": new, "applied": args.apply}
            elif args.operation == "check":
                state = checked_state(data, read(state_path))
                phases = [args.phase] if args.phase else [item["phase"] for item in state["phases"]]
                if any(phase not in data["scope"]["enabled_phases"] for phase in phases):
                    raise Error("PHASE_OUTSIDE_PROJECT", str(args.phase))
                gates = [phase_gate(data, root, state, phase) for phase in phases]
                failed = any(gate["status"] != "PASS" for gate in gates)
                print(json.dumps({"status": "ERROR" if failed else "OK",
                                  "result": {"gates": gates}}, ensure_ascii=False))
                return 1 if failed else 0
            else:
                state = checked_state(data, read(state_path))
                result = state if args.operation == "state" else {"configuration": data, "state": state}
        print(json.dumps({"status": "OK", "result": result}, ensure_ascii=False))
        return 0
    except (Error, OSError, ValueError) as exc:
        print(json.dumps({"status": "ERROR", "code": getattr(exc, "code", "INVALID_INPUT"),
                          "message": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

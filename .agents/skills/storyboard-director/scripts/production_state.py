"""Independent production project initialization and state operations."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import tempfile
from contextlib import contextmanager
from contextvars import ContextVar


def _script_quote_spans(text):
    """Find outer quoted spans, allowing nested quoted speech inside a line."""
    pairs = {"“": "”", "「": "」", "『": "』"}
    opened, spans, ascii_start = [], [], None
    for index, char in enumerate(text):
        if char in pairs:
            opened.append((char, pairs[char], index))
        elif opened and char == opened[-1][1]:
            _, _, start = opened.pop()
            if not opened:
                spans.append((start, index))
        elif char == '"' and not opened:
            if ascii_start is None:
                ascii_start = index
            else:
                spans.append((ascii_start, index))
                ascii_start = None
    return spans


class Error(ValueError):
    def __init__(self, code, detail, *, diagnostic=None):
        super().__init__(detail)
        self.code = code
        self.diagnostic = diagnostic or {}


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
    """Validate the keywords used by the production schemas."""
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            try:
                validate(value, option, path)
            except Error:
                continue
            break
        else:
            raise Error("SCHEMA_INVALID", path)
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
    elif isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            raise Error("SCHEMA_INVALID", path)
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise Error("SCHEMA_INVALID", path)


def schema(value, kind):
    references = Path(__file__).resolve().parent.parent / "references"
    if kind == "project":
        definition = read(references / "production-project.schema.json")
    elif kind == "state":
        definition = read(references / "production-state.schema.json")
    else:
        raise Error("SCHEMA_INVALID", kind)
    validate(value, definition)


def inside(root, value):
    root = Path(root).resolve()
    if not isinstance(value, str) or not value.strip():
        raise Error("INVALID_PATH", "Expected a nonempty path")
    target = (root / value).resolve()
    if not target.is_relative_to(root) or target == root:
        raise Error("PATH_ESCAPE", str(target))
    return target


# Only the publisher can bind a temporary filesystem view. Keep logical config
# bytes intact for decisions, method fingerprints and all nested readers.
_publication = ContextVar("production_publication", default=None)


@contextmanager
def _publication_view(root, stage, data):
    source = script_path(root, data)
    if source.is_relative_to(root):
        source = stage / source.relative_to(root)
    token = _publication.set((stage, data, source))
    try:
        yield
    finally:
        _publication.reset(token)


def _view(root, data):
    view = _publication.get()
    if view is not None and root == view[0]:
        if data != view[1]:
            raise Error("PUBLICATION_CHANGED", "production-project.json")
        return view
    return None


def _script_location(root, data):
    view = _view(root, data)
    if view:
        return view[2]
    source = root / data["script_input"]["path"]
    if source.is_symlink() or any(parent.is_symlink() for parent in source.parents):
        raise Error("PUBLICATION_ALIAS", str(source))
    return source.resolve()


def config(path, data):
    path = Path(path).absolute()
    schema(data, "project")
    declared = Path(data["production_root"])
    root = path.parent if _view(path.parent, data) else path.parent / declared
    if ".." in declared.parts or path.parent != root or root.resolve() != root:
        raise Error("CONFIG_LOCATION", str(path))
    if path != root / "production-project.json" or path.is_symlink():
        raise Error("CONFIG_LOCATION", str(path))
    state = inside(root, data["state_file"])
    if state != root / "production-state.json" or state == path:
        raise Error("STATE_LOCATION", str(state))
    for value in data["output_paths"].values():
        target = inside(root, value)
        if target in (state, path) or target.is_relative_to(state) or target.is_relative_to(path):
            raise Error("PATH_COLLISION", str(target))
    from production_records import workline
    if "workline" in data["scope"]:
        workline(data["scope"]["workline"])
    ref = data["script_input"]
    src = _script_location(root, data)
    if not src.is_relative_to(root) and ref.get("external_read_only") is not True:
        raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(src))
    if src in (path, state) or not src.is_file():
        raise Error("INPUT_INVALID", str(src))
    raw = src.read_bytes()
    if not raw.decode("utf-8").strip():
        raise Error("SCRIPT_EMPTY", str(src))
    if ref.get("sha256") and hashlib.sha256(raw).hexdigest() != ref["sha256"].lower():
        raise Error("SCRIPT_CHANGED", str(src))
    if any(inside(root, value) == src for value in data["output_paths"].values()):
        raise Error("PATH_COLLISION", str(src))
    return root, state


@contextmanager
def lock(path):
    digest = hashlib.sha256(os.fsencode(path.resolve())).hexdigest()
    file = Path(tempfile.gettempdir()) / ("storyboard-director-" + digest + ".lock")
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


def atomic(path, data, *, replace=False, markdown=False, expected=None):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False,
                                         newline="" if markdown else None) as f:
            temp = Path(f.name)
            if markdown:
                f.write(data)
            else:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if replace:
            if expected is not None and path.read_bytes() != expected:
                raise Error("STALE_REPAIR", "state")
            os.replace(temp, path)
        else:
            os.link(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def _refresh_questions(data, state):
    from production_decisions import project_readiness
    facts = project_readiness(data, state, state["current_phase"])
    managed = {"P0-B:" + key for key in ("scope", "authorization", "aspect_ratio", "medium",
                                          *data["production_spec"])}
    questions = [q for q in state["open_questions"] if q not in managed]
    state["open_questions"] = questions + ["P0-B:" + key for key in
                                          facts["missing"] + facts["unconfirmed_spec"]]
    if "P11" in data["scope"]["enabled_phases"]:
        from production_decisions import board_scope
        facts["boards"] = board_scope(data, state, state.get("workline"))
        question = "P0-B:storyboard_artifact"
        state["open_questions"] = [q for q in state["open_questions"] if q != question]
        if facts["boards"]["status"] == "INVALID" and facts["status"] == "READY":
            facts["status"] = "UNVERIFIED"
        if facts["boards"]["status"] == "NEEDS_DECISION":
            state["open_questions"].append(question)
    return facts


def _fill_confirmed(data, state):
    """Only unrestricted project evidence can supply absent configuration values."""
    from production_decisions import VISUAL_FIELDS, confirmed_spec, decision_for
    target = {"project": data["production_project_id"]}
    records = state.get("decisions", [])
    spec = dict(data["production_spec"])
    for key, value in confirmed_spec(records, target, VISUAL_FIELDS).items():
        spec.setdefault(key, value)
    scope = dict(data["scope"])
    authorization = decision_for(records, "authorization", target)
    if authorization and isinstance(authorization["value"], str) and authorization["value"] != "withdrawn":
        scope.setdefault("authorization_note", authorization["value"])
    return dict(data, production_spec=spec, scope=scope)


def _snapshot(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _preview(plan, expected, required):
    token = _snapshot(plan)
    if required and not expected:
        raise Error("PREVIEW_REQUIRED", "preview the proposed configuration and evidence before apply")
    if expected is not None and token != expected:
        raise Error("PREVIEW_CHANGED", "review the updated script, scope and decisions")
    plan["preview_id"] = token
    return plan


def initialize(path, data, apply=False, *, decisions=None, preview_id=None):
    from production_decisions import NON_CREATIVE
    # Do not carry retired planning fields into a new project or change the caller's object.
    if isinstance(data, dict) and isinstance(data.get("production_spec"), dict):
        spec = {k: v for k, v in data["production_spec"].items() if k == "video_model" or k not in NON_CREATIVE}
        if spec.get("medium") == "live-action":
            spec["medium"] = "live_action"
        data = dict(data, production_spec=spec)
    path = Path(path).absolute()
    root, state = config(path, data)
    initial = {"schema_version": 2, "production_project_id": data["production_project_id"],
               "script_input": {"path": data["script_input"]["path"],
                                "revision": data["script_input"]["revision"],
                                "read_only": True},
               "phases": [{"phase": phase, "lifecycle": "pending", "review_status": "not_started"}
                          for phase in data["scope"]["enabled_phases"]]}
    initial.update(range=data["script_input"]["scope"],
                   current_phase=min(data["scope"]["enabled_phases"], key=lambda p: int(p[1:])),
                   status="pending", artifacts=[], open_questions=[])
    if data["scope"].get("workline"):
        initial["workline"] = data["scope"]["workline"]
    source = script_path(root, data)
    initial["script_input"]["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    if decisions is not None:
        from production_decisions import STYLE_KEYS
        if any(isinstance(d, dict) and d.get("key") in STYLE_KEYS for d in decisions):
            raise Error("DECISIONS_INVALID", "在 P10 核同版风格正本后单独登记 visual_style")
        initial["decisions"] = decisions
    checked_state(data, initial)
    data = _fill_confirmed(data, initial)
    config(path, data)
    facts = _refresh_questions(data, initial)
    from production_project import source_preview
    source_preview(data, initial, read_script(root, data), facts)
    def plan():
        for target in (path, state):
            if target.exists() or target.is_symlink():
                raise Error("TARGET_EXISTS", str(target))
        for parent in (root, *root.parents):
            if parent.exists() and not parent.is_dir():
                raise Error("INVALID_PARENT", str(parent))
        result = {"config": str(path), "state": str(state), "configuration": data,
                  "initial_state": initial, "readiness": facts, "applied": False}
        return _preview(result, preview_id, apply and decisions is not None)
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
            if hashlib.sha256(source.read_bytes()).hexdigest() != initial["script_input"]["sha256"]:
                raise Error("SCRIPT_CHANGED", str(source))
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


def register_style(path, data, root, old, addition, apply, preview_id):
    """Append only the reviewed decision. Never rewrite the project or phase status."""
    from production_decisions import visual_style, style_error
    from production_project import records
    from production_records import confirmed_style_medium
    scope = addition.get("scope")
    wl = old.get("workline") or (scope.get("workline") if isinstance(scope, dict) else None)
    if not isinstance(wl, str) or not wl.strip():
        style_error("缺工作线", addition.get("scope"), "workline", data["production_project_id"])
    if _managed(old) or any(p["lifecycle"] == "accepted" for p in old["phases"]):
        raise Error("PROJECT_ALREADY_ACTIVE", "先处理在途交接或按原阶段重开")
    new = dict(old, decisions=old.get("decisions", []) + [addition])
    _, _, rows, diagnostics = records(path, wl)
    styles = [r for r in rows if r["kind"] == "style" and r["scope"]["workline"] == wl]
    if len(styles) != 1:
        style_error("须先核唯一同线风格配对", len(styles), 1, wl)
    style = styles[0]
    stale = [d for d in diagnostics if d.get("id") == style["id"] and d["code"] in
             ("STALE_REFERENCE", "CROSS_WORKLINE_REFERENCE", "AMBIGUOUS_REFERENCE",
              "UNRESOLVED_REFERENCE", "REFERENCE_ARTIFACT_MISMATCH")]
    if stale:
        style_error("先恢复风格正本的实际依赖", stale, "同版有效引用", style["source_locator"])
    medium = confirmed_style_medium(style["payload"])
    if medium != data["production_spec"].get("medium"):
        style_error("风格与项目媒介不符", medium, data["production_spec"], style["source_locator"])
    proof = visual_style(data, new, wl, style, writing=addition)
    checked_state(data, new, root)
    target = root / data["state_file"]
    plan = _preview(dict(state=new, applied=False, previous=_snapshot([data, old]),
                         script=read_script(root, data)["sha256"], style_decision=proof), preview_id, apply)
    if apply:
        if read(path) != data or read(target) != old:
            raise Error("PREVIEW_CHANGED", "project changed")
        atomic(target, new, replace=True)
        plan["applied"] = True
    return plan


def complete_spec(path, additions, apply, preview_id):
    """Append genuine answers and fill only absent project fields, preserving historical facts."""
    with lock(path):
        data, root = load_config(path)
        state_path = root / data["state_file"]
        old = checked_state(data, read(state_path), root)
        if (isinstance(additions, list) and len(additions) == 1 and isinstance(additions[0], dict)
                and additions[0].get("key") == "visual_style"):
            return register_style(path, data, root, old, additions[0], apply, preview_id)
        correction = isinstance(additions, dict) and "repair_board_selection" in additions
        if correction:
            from production_decisions import correct_board_selection
            new, original = correct_board_selection(data, old, additions)
            if any(p["phase"] >= "P11" and p["lifecycle"] == "accepted" for p in old["phases"]):
                raise Error("PROJECT_ALREADY_ACTIVE", "先按原阶段重开")
        else:
            if not isinstance(additions, list) or not additions:
                raise Error("DECISIONS_INVALID", "expected new decision records")
            new = dict(old, decisions=old.get("decisions", []) + additions)
            checked_state(data, new)
            if any(d["key"] not in ("authorization", "scope", "production_requirements", "delivery_units",
                                     "storyboard_artifact") for d in additions):
                raise Error("DECISIONS_INVALID", "only initialization answers are accepted")
        updated = data if correction else _fill_confirmed(data, new)
        config(path, updated)
        facts = _refresh_questions(updated, dict(new) if correction else new)
        if correction:
            facts["previous_board_decision"] = original
        from production_project import source_preview
        source_preview(updated, new, read_script(root, updated), facts)
        result = _preview({"config": str(path), "configuration": updated, "state": new,
                           "readiness": facts, "applied": False, "previous": _snapshot([data, old])},
                          preview_id, apply)
        if apply:
            if not correction and (old["artifacts"] or any(p["lifecycle"] != "pending" for p in old["phases"])):
                raise Error("PROJECT_ALREADY_ACTIVE", "use authorized project revision")
            if read(path) != data or read(state_path) != old:
                raise Error("PREVIEW_CHANGED", "project changed")
            checked_state(updated, new, root)
            atomic(state_path, new, replace=True)
            try:
                if updated != data:
                    atomic(path, updated, replace=True)
            except BaseException:
                atomic(state_path, old, replace=True)
                raise
            result["applied"] = True
        return result


def require_no_rebind(state):
    pending = _managed(state).get(RECOVERY_KIND, (None, {}))[1]
    if pending.get("mode") == "rebind_entry":
        raise Error("ENTRY_REBIND_REQUIRED", pending["recovery_id"], diagnostic=dict(
            field="pending", actual=pending["pending"], limit="完成受管重绑",
            evidence={"workline":pending["workline"], "recovery_id":pending["recovery_id"]}))


def audit_registration(state):
    require_no_rebind(state)
    item = _managed(state).get(RECOVERY_KIND, (None, {}))[1]
    if item.get("mode") == "first_entry":
        from production_blocking import guard_registration
        return guard_registration(state, item)


def checked_state(data, state, root=None, requested_workline=None):
    schema(state, "state")
    from production_decisions import validate_decisions
    validate_decisions(state.get("decisions", []), state["production_project_id"])
    if state["production_project_id"] != data["production_project_id"]:
        raise Error("STATE_SCOPE_MISMATCH", "project")
    if any(state["script_input"][key] != data["script_input"][key] for key in ("path", "revision")):
        raise Error("STATE_SCOPE_MISMATCH", "script")
    phases = [item["phase"] for item in state["phases"]]
    for item in state["phases"]:
        if (item["lifecycle"] == "accepted") != (item["review_status"] == "accepted"):
            raise Error("ACCEPTED_REVIEW_STATUS_MISMATCH", item["phase"])
        if item["lifecycle"] == "accepted" and not any(
                artifact.get("phase_anchor") == "N2D-" + item["phase"] for artifact in state["artifacts"]):
            raise Error("ACCEPTED_WITHOUT_ARTIFACTS", item["phase"])
    if sorted(phases) != sorted(data["scope"]["enabled_phases"]):
        raise Error("STATE_SCOPE_MISMATCH", "phases")
    if state["current_phase"] not in phases:
        raise Error("STATE_SCOPE_MISMATCH", "current_phase")
    if state.get("current_task") and not state["current_task"].startswith("N2D-" + state["current_phase"] + "-"):
        raise Error("STATE_SCOPE_MISMATCH", "current_task")
    if state["range"] != data["script_input"]["scope"]:
        raise Error("STATE_SCOPE_MISMATCH", "range")
    if data["scope"].get("workline") and state.get("workline") != data["scope"]["workline"]:
        raise Error("STATE_SCOPE_MISMATCH", "workline")
    if root is not None:
        require_no_rebind(state)
        from production_records import AuditView
        if type(state) is AuditView:
            state.verify(data, root, requested_workline)
        recorded_script_sha = state["script_input"].get("sha256")
        if recorded_script_sha:
            actual_script = _script_location(root, data)
            if actual_script.is_file() and hashlib.sha256(actual_script.read_bytes()).hexdigest() != recorded_script_sha:
                raise Error("SCRIPT_CHANGED", str(actual_script))
        protected = {root / "production-project.json", root / "production-state.json",
                     _script_location(root, data)}
        for artifact in state["artifacts"]:
            for field in ("path","record_path"):
                target = inside(root, artifact[field])
                if target in protected:
                    raise Error("PATH_COLLISION", str(target))
        from production_records import validate_state_pairs
        context = _managed(state).get(RECOVERY_KIND, (None, {}))[1]
        if context.get("mode") == "first_entry":
            from production_blocking import guard_draft
            if type(state) is not AuditView:
                # A serialized P10 projection can omit only the optional draft
                # and still match the original protected digest.
                saved = read_json(inside(root, data["state_file"]))
                registered = audit_registration(saved)
                if registered and registered not in state["artifacts"]:
                    raise Error("BLOCKING_DRAFT_ONLY", registered["path"])
            guard_draft(state, root, context)
        validate_state_pairs(root, state["artifacts"], state, requested_workline)
    return state



def authorize_accepted_changes(old, new):
    """Only a fresh source=user reopen decision may change accepted phase state.

    Accepted phases are part of the frozen approval record.  Withdrawal/reopen
    is permitted only when the new state adds a decision whose key is
    reopen_<PHASE>, whose scope names the project and phase, and whose value
    exactly names both the previous accepted phase object and the new phase
    object.  Reusing an old decision id is not a new authorization.
    """
    from production_decisions import decision_for
    old_phases = {x["phase"]: x for x in old.get("phases", [])}
    new_phases = {x["phase"]: x for x in new.get("phases", [])}
    old_ids = {d.get("decision_id") for d in old.get("decisions", []) if isinstance(d, dict)}
    for phase, before in old_phases.items():
        if before.get("lifecycle") != "accepted":
            continue
        after = new_phases.get(phase)
        if after == before:
            continue
        target = {"project": old["production_project_id"], "phase": phase,
                  "workline": old.get("workline"), "revision": before.get("revision")}
        if old.get("workline") != new.get("workline"):
            target["workline"] = None  # a local grant cannot move a frozen phase
        decision = decision_for(new.get("decisions", []), "reopen_" + phase, target)
        if (not isinstance(after, dict) or not decision or decision["decision_id"] in old_ids
                or decision["source"] != "user"
                or decision["value"] != {"phase": phase, "from": before, "to": after}):
            raise Error("ACCEPTED_STATE_CHANGED", "explicit user reopen decision required for " + phase)
    return new


# B-only helpers consumed by production query and compiler modules.
ConfigError = Error


def read_json(path):
    try:
        data = read(path)
    except Error:
        raise
    except (OSError, ValueError) as exc:
        raise Error("INVALID_JSON", str(exc)) from exc
    if not isinstance(data, dict):
        raise Error("INVALID_JSON", "Expected a JSON object")
    return data


def load_config(path):
    data = read_json(path)
    root, _ = config(path, data)
    return data, root


def script_path(root, data):
    ref = data.get("script_input", {})
    if any(not isinstance(ref.get(k), str) or not ref[k].strip() for k in ("path", "revision")):
        raise Error("SCRIPT_REQUIRED", "path and revision")
    root = Path(root).resolve()
    path = _script_location(root, data)
    if not path.is_relative_to(root) and ref.get("external_read_only") is not True:
        raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(path))
    if not path.is_file():
        raise Error("SCRIPT_NOT_FOUND", str(path))
    return path


def read_script(root, data):
    path = script_path(root, data)
    try:
        raw = path.read_bytes()
        content = raw.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise Error("SCRIPT_UNREADABLE", str(path)) from exc
    if not content.strip():
        raise Error("SCRIPT_EMPTY", str(path))
    return {"path": str(path), "revision": data["script_input"]["revision"],
            "sha256": hashlib.sha256(raw).hexdigest(), "content": content}


def verify_source_guards(source_guards):
    """Fail closed when any indexed project source changes during compilation."""
    for guard in source_guards or []:
        path = Path(guard["path"])
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise ConfigError("PROJECT_SOURCE_CHANGED_DURING_COMPILE", str(path)) from exc
        if digest != guard["sha256"]:
            raise ConfigError("PROJECT_SOURCE_CHANGED_DURING_COMPILE", str(path))


# One live horizontal execution context in existing open_questions, not a ledger.
HORIZONTAL_KIND = "p11_horizontal_task"
RECOVERY_KIND = "p11_task_recovery"
HORIZONTAL_ID = re.compile(r"^N2D-P11-[A-Z]+-T[0-9]+$")


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _managed(state):
    found = {}
    for raw in state["open_questions"]:
        try:
            item = json.loads(raw)
        except ValueError:
            continue
        if isinstance(item, dict) and item.get("kind") in (HORIZONTAL_KIND, RECOVERY_KIND):
            kind = item["kind"]
            if kind in found:
                raise Error("RECOVERY_CONTEXT_NOT_UNIQUE", kind)
            found[kind] = (raw, item)
    if len(found) > 1:
        raise Error("RECOVERY_ALREADY_PENDING", "horizontal and P12 recovery cannot coexist")
    return found


def active_horizontal(state):
    managed = _managed(state)
    if HORIZONTAL_KIND in managed:
        return managed[HORIZONTAL_KIND]
    raw, item = managed.get(RECOVERY_KIND, (None, {}))
    if item.get("mode") == "first_entry" and item.get("active"):
        return raw, item["active"]


def _horizontal_definition(task_id, context):
    if not _nonempty(task_id) or not HORIZONTAL_ID.fullmatch(task_id):
        raise Error("INVALID_HORIZONTAL_TASK", str(task_id))
    if not isinstance(context, dict):
        raise Error("INVALID_TASK_CONTEXT", "context")
    from production_resources import task
    result = task(task_id, context=context)
    if result["phase"] != "P11" or result["dependencies"]:
        raise Error("INVALID_HORIZONTAL_TASK", task_id)
    choices = set(result.get("context_choices", {})) | set(result.get("optional_context_choices", {}))
    if set(context) - choices:
        raise Error("INVALID_TASK_CONTEXT", "unregistered context keys")
    return result


def _refs(root, state, refs, *, require=True):
    if not isinstance(refs, list) or (require and not refs):
        raise Error("TASK_SOURCE_REQUIRED", "registered artifact revisions and hashes")
    result = []
    seen = set()
    for ref in refs:
        if not isinstance(ref, dict) or set(ref) != {"artifact_id", "revision", "sha256"}:
            raise Error("INVALID_TASK_SOURCE", str(ref))
        ident = ref["artifact_id"]
        if not _nonempty(ident) or ident in seen or not _nonempty(ref["revision"]):
            raise Error("INVALID_TASK_SOURCE", str(ref))
        seen.add(ident)
        matches = [a for a in state["artifacts"] if a["artifact_id"] == ident
                   and a["workline"] == state.get("workline")]
        if len(matches) != 1 or matches[0].get("revision") != ref["revision"]:
            raise Error("TASK_SOURCE_VERSION_MISMATCH", ident)
        source = inside(root, matches[0]["path"])
        if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != ref["sha256"]:
            raise Error("TASK_SOURCE_VERSION_MISMATCH", ident)
        result.append(dict(ref))
    return result


def _same_sources(before, after):
    return {r["artifact_id"] for r in before} == {r["artifact_id"] for r in after}


def _context_identity(data, root, state, item):
    if (item.get("project") != state["production_project_id"]
            or item.get("workline") != state.get("workline")
            or item.get("range") != state["range"]):
        raise Error("TASK_SCOPE_MISMATCH", "project/workline/range")
    script = read_script(root, data)
    if (item.get("script_revision") != script["revision"]
            or item.get("script_sha256") != script["sha256"]
            or state["script_input"].get("sha256") != script["sha256"]):
        raise Error("TASK_SCRIPT_VERSION_MISMATCH", "actual script")
    definition = _horizontal_definition(item.get("task_id"), item.get("context"))
    if item.get("definition_version") != definition["definition_version"]:
        raise Error("TASK_DEFINITION_VERSION_MISMATCH", item["task_id"])


def _new_horizontal(data, root, state, request):
    fields = ("instance_id", "task_id", "mode", "project", "workline", "range",
              "locator", "completed_boundary", "return_condition", "script_revision",
              "script_sha256", "definition_version", "authorization")
    if any(not _nonempty(request.get(k)) for k in fields):
        raise Error("TASK_CONTEXT_INCOMPLETE", "identity, locator, boundary, return condition and authorization required")
    item = {k: request[k] for k in fields}
    item.update(kind=HORIZONTAL_KIND, schema_version=1, context=request.get("context"),
                source_refs=request.get("source_refs"), lifecycle="in_progress")
    _context_identity(data, root, state, item)
    modes = {"T01": {"design"}, "T02": {"diagnosis", "revision"}, "T03": {"review"}}
    if item["mode"] not in modes.get(item["task_id"].rsplit("-", 1)[-1], set()):
        raise Error("TASK_MODE_MISMATCH", item["task_id"])
    if item["mode"] == "revision" and request.get("revision_authorized") is not True:
        raise Error("TASK_REVISION_AUTHORIZATION_REQUIRED", item["task_id"])
    item["revision_authorized"] = item["mode"] == "revision"
    item["source_refs"] = _refs(root, state, item["source_refs"], require=item["mode"] != "design")
    if item["mode"] == "revision":
        for ref in item["source_refs"]:
            artifact = next(a for a in state["artifacts"] if a["artifact_id"] == ref["artifact_id"]
                            and a["workline"] == item["workline"])
            if artifact.get("phase_anchor") != "N2D-P11":
                raise Error("TASK_REVISION_SOURCE_NOT_P11", ref["artifact_id"])
    return item


def _replace_context(state, previous, item):
    if previous is not None:
        state["open_questions"].remove(previous)
    if item is not None:
        state["open_questions"].append(json.dumps(item, ensure_ascii=False, sort_keys=True))
        state["current_phase"] = "P11"
        state["current_task"] = item["task_id"]
        state["status"] = "in_progress" if item["lifecycle"] == "in_progress" else "blocked"


def horizontal_transition(data, root, state, action, request):
    """Explicit state-only transition. Professional execution/approval stays with caller."""
    if not isinstance(request, dict):
        raise Error("INVALID_TASK_CONTEXT", "request must be object")
    for key, field in (("project", "production_project_id"), ("workline", "workline"), ("range", "range")):
        if key in request and request[key] != state.get(field):
            raise Error("TASK_SCOPE_MISMATCH", key)
    if isinstance(request.get("repair"), dict) and {"mapping_revision","defer_publication"}.intersection(request["repair"]):
        raise Error("INVALID_TASK_CONTEXT", "checkpoint only")
    managed = _managed(state)
    if RECOVERY_KIND in managed:
        if managed[RECOVERY_KIND][1].get("mode") == "first_entry":
            from production_blocking import transition
            return transition(data, root, state, managed[RECOVERY_KIND], action, request)
        raise Error("RECOVERY_ALREADY_PENDING", RECOVERY_KIND)
    if {"submit_for_review", "mapping_revision", "defer_publication"}.intersection(request):
        raise Error("INVALID_TASK_CONTEXT", "first_entry checkpoint only")
    previous, item = managed.get(HORIZONTAL_KIND, (None, None))
    if action == "start":
        if item is not None:
            raise Error("HORIZONTAL_TASK_ACTIVE", item["instance_id"])
        if HORIZONTAL_ID.fullmatch(state.get("current_task", "")):
            raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "untracked horizontal pointer")
        if "P11" not in data["scope"]["enabled_phases"] or not _nonempty(state.get("workline")):
            raise Error("TASK_SCOPE_MISMATCH", "P11 and explicit workline required")
        item = _new_horizontal(data, root, state, request)
        origin = {k: state[k] for k in ("current_phase", "current_task", "status") if k in state}
        if origin.get("current_task"):
            if not _nonempty(request.get("origin_locator")):
                raise Error("TASK_CONTEXT_INCOMPLETE", "origin_locator")
            origin["locator"] = request["origin_locator"]
        item["origin"] = origin
    else:
        if item is None or request.get("instance_id") != item.get("instance_id"):
            raise Error("HORIZONTAL_INSTANCE_MISMATCH", str(request.get("instance_id")))
        if state.get("current_task") != item.get("task_id"):
            raise Error("ACTIVE_TASK_MISMATCH", item["task_id"])
        _context_identity(data, root, state, item)
        if action in ("checkpoint", "pause"):
            if item["lifecycle"] != "in_progress":
                raise Error("TASK_NOT_ACTIVE", item["instance_id"])
            if not _nonempty(request.get("completed_boundary")):
                raise Error("TASK_CONTEXT_INCOMPLETE", "completed_boundary")
            item["completed_boundary"] = request["completed_boundary"]
            if action == "pause":
                if not _nonempty(request.get("question")):
                    raise Error("TASK_CONTEXT_INCOMPLETE", "question")
                item.update(lifecycle="blocked", question=request["question"])
        elif action == "repair":
            if item["lifecycle"] != "blocked" or "parent" in item or item["mode"] == "revision":
                raise Error("TASK_REPAIR_NOT_ALLOWED", "requires blocked parent; no nested repair")
            if not isinstance(request.get("repair"), dict):
                raise Error("INVALID_TASK_CONTEXT", "repair")
            child = _new_horizontal(data, root, state, request["repair"])
            if child["mode"] != "revision" or child["instance_id"] == item["instance_id"]:
                raise Error("TASK_REPAIR_NOT_ALLOWED", "distinct authorized revision")
            if child["locator"] != item["locator"] and not child["locator"].startswith(item["locator"].rstrip("/") + "/"):
                raise Error("TASK_REPAIR_SCOPE_MISMATCH", "repair locator outside parent")
            if not {r["artifact_id"] for r in child["source_refs"]} <= {r["artifact_id"] for r in item["source_refs"]}:
                raise Error("TASK_REPAIR_SCOPE_MISMATCH", "repair target outside parent source")
            child["parent"] = item
            item = child
        elif action == "resume":
            if item["lifecycle"] != "blocked":
                raise Error("TASK_NOT_BLOCKED", item["instance_id"])
            if item.get("needs_recheck"):
                if request.get("reviewed") is not True or request.get("impact_reviewed") is not True:
                    raise Error("TASK_RECHECK_REQUIRED", item["instance_id"])
                refreshed = _refs(root, state, request.get("source_refs"))
                if refreshed != item["source_refs"]:
                    raise Error("TASK_REPAIR_SCOPE_MISMATCH", "parent sources")
                item["source_refs"] = refreshed
                item.pop("needs_recheck")
            elif item["mode"] == "revision" and "source_refs" in request:
                if request.get("reviewed") is not True:
                    raise Error("TASK_RECHECK_REQUIRED", item["instance_id"])
                current = _refs(root, state, request["source_refs"])
                if not _same_sources(item["source_refs"], current):
                    raise Error("TASK_REPAIR_SCOPE_MISMATCH", "revision sources")
                # Keep the pre-revision versions until completion.
            else:
                _refs(root, state, item["source_refs"], require=item["mode"] != "design")
            if request.get("resolved") is not True:
                raise Error("TASK_BLOCKER_UNRESOLVED", item["instance_id"])
            item["lifecycle"] = "in_progress"
            item.pop("question", None)
        elif action == "complete":
            if item["lifecycle"] != "in_progress" or request.get("reviewed") is not True:
                raise Error("TASK_RECHECK_REQUIRED", item["instance_id"])
            evidence = _refs(root, state, request.get("evidence"))
            if item["mode"] == "revision":
                updated = _refs(root, state, request.get("source_refs"))
                if (not _same_sources(item["source_refs"], updated)
                        or any(old["revision"] == new["revision"] or old["sha256"] == new["sha256"]
                               for old in item["source_refs"] for new in updated if old["artifact_id"] == new["artifact_id"])
                        or request.get("impact_reviewed") is not True):
                    raise Error("TASK_REVISION_NOT_VERIFIED", item["instance_id"])
            else:
                _refs(root, state, item["source_refs"], require=item["mode"] != "design")
                if item["mode"] in ("diagnosis", "review") and (
                    {e["artifact_id"] for e in evidence} & {r["artifact_id"] for r in item["source_refs"]}):
                    raise Error("TASK_READONLY_EVIDENCE_REQUIRED", item["instance_id"])
                if item["mode"] in ("diagnosis", "review"):
                    def paths(refs):
                        return {inside(root, a["path"]) for a in state["artifacts"]
                                if a["workline"] == item["workline"]
                                and a["artifact_id"] in {r["artifact_id"] for r in refs}}
                    if paths(evidence) & paths(item["source_refs"]):
                        raise Error("TASK_READONLY_EVIDENCE_REQUIRED", item["instance_id"])
                    from production_project import read_review_evidence
                    for ref in evidence:
                        artifact = next(a for a in state["artifacts"]
                                        if a["workline"] == item["workline"]
                                        and a["artifact_id"] == ref["artifact_id"])
                        try:
                            payloads, raw, _ = read_review_evidence(root, artifact)
                            matches = [p for p in payloads if p["instance_id"] == item["instance_id"]]
                            if len(matches) != 1:
                                raise Error("INVALID_REVIEW_EVIDENCE", item["instance_id"])
                            payload = matches[0]
                        except (ValueError, OSError, Error) as exc:
                            raise Error("INVALID_REVIEW_EVIDENCE", str(exc)) from exc
                        fields = ("instance_id", "task_id", "definition_version", "mode", "range",
                                  "script_revision", "script_sha256")
                        if (any(payload[k] != item[k] for k in fields)
                                or payload["target_locator"] != item["locator"]
                                or hashlib.sha256(raw).hexdigest() != ref["sha256"]
                                or {r["artifact_id"]: r for r in payload["source_refs"]}
                                != {r["artifact_id"]: r for r in item["source_refs"]}):
                            raise Error("TASK_REVIEW_EVIDENCE_MISMATCH", item["instance_id"])
            if "parent" in item:
                parent = item["parent"]
                updated_by_id = {r["artifact_id"]: r for r in updated}
                parent["source_refs"] = [updated_by_id.get(r["artifact_id"], r) for r in parent["source_refs"]]
                parent["needs_recheck"] = True
                item = parent
            else:
                origin = item["origin"]
                state["current_phase"] = origin["current_phase"]
                state["status"] = origin["status"]
                state.pop("current_task", None)
                if "current_task" in origin:
                    state["current_task"] = origin["current_task"]
                item = None
        else:
            raise Error("INVALID_ARGUMENTS", action)
    _replace_context(state, previous, item)
    return checked_state(data, state, root)


def protect_managed_context(old, new):
    """Full-state replacement may register artifacts, not bypass managed transitions."""
    from production_decisions import STYLE_KEYS
    def styles(state):
        return [d for d in state.get("decisions", []) if d["key"] in STYLE_KEYS]
    if styles(old) != styles(new):
        raise Error("DECISIONS_INVALID", "visual_style 须单独使用 update-state --complete-spec 预览和登记")
    before, after = _managed(old), _managed(new)
    def incomplete_notes(state):
        for raw in state["open_questions"]:
            try:
                note = json.loads(raw)
            except ValueError:
                continue
            if isinstance(note, dict) and note.get("kind") == "first_entry_incomplete":
                yield raw
    if list(incomplete_notes(old)) != list(incomplete_notes(new)):
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "first_entry_incomplete")
    if before != after:
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "use explicit lifecycle or recovery operation")
    if before and any(old.get(k) != new.get(k) for k in
                      ("current_phase", "current_task", "status", "workline", "range", "script_input", "phases")):
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "active pointer or scope")
    if before.get(RECOVERY_KIND, (None, {}))[1].get("mode") == "first_entry":
        from production_blocking import protect_entry
        protect_entry(old, new)
    receipts = {a["path"]:a["entry_return"] for a in old["artifacts"] if "entry_return" in a}
    for a in new["artifacts"]:
        if "entry_return" in a and receipts.get(a["path"]) != a["entry_return"]:
            raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "only project resume can record entry evidence")
    if HORIZONTAL_KIND in before:
        item = before[HORIZONTAL_KIND][1]
        # Artifact registration remains available, but an in-flight professional
        # task cannot revise unrelated records or move a registered responsibility source.
        def artifact_map(state):
            rows = {(a["workline"], a["artifact_id"]): a for a in state["artifacts"]}
            if len(rows) != len(state["artifacts"]):
                raise Error("ARTIFACT_NOT_UNIQUE", item["instance_id"])
            return rows
        old_rows, new_rows = artifact_map(old), artifact_map(new)
        writable = {(item["workline"], r["artifact_id"]) for r in item["source_refs"]} if item["mode"] == "revision" else set()
        for key, row in old_rows.items():
            candidate = new_rows.get(key)
            append_review = (candidate is not None and key[0] == item["workline"]
                             and row.get("kind") == candidate.get("kind") == "professional_review"
                             and item["mode"] in ("diagnosis", "review")
                             and key[1] not in {r["artifact_id"] for r in item["source_refs"]})
            if candidate != row and ((key not in writable and not append_review) or candidate is None
                                     or candidate["path"] != row["path"]
                                     or candidate.get("phase_anchor") != row.get("phase_anchor")):
                raise Error("TASK_ARTIFACT_SCOPE_MISMATCH", str(key))
        for key in new_rows.keys() - old_rows.keys():
            if key[0] != item["workline"] or new_rows[key].get("phase_anchor") != "N2D-P11":
                raise Error("TASK_ARTIFACT_SCOPE_MISMATCH", str(key))
    if HORIZONTAL_ID.fullmatch(new.get("current_task", "")) and not active_horizontal(new):
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "horizontal start required")


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise Error("INVALID_ARGUMENTS", message)


def _inventory_preview(path, args):
    """Build the sole candidate without reading the misdirected document."""
    from production_records import ROOTS, digest, workline
    from production_project import records
    config_bytes = path.read_bytes()
    data, root = load_config(path)
    state_path = root / data["state_file"]
    raw = state_path.read_bytes()
    state = checked_state(data, read(state_path))
    wl = workline(args.workline)
    if (state.get("workline") != wl or data["scope"].get("workline", wl) != wl
            or state["current_phase"] != "P10" or _managed(state)
            or any(p["lifecycle"] == "accepted" for p in state["phases"])):
        raise Error("REPAIR_SCOPE_BLOCKED", wl)
    inventories = [a for a in state["artifacts"]
                   if a["workline"] == wl and a["kind"] == "asset_inventory"]
    if len(inventories) != 1 or inventories[0]["artifact_id"] != args.artifact:
        raise Error("REPAIR_TARGET_NOT_UNIQUE", args.artifact)
    item = inventories[0]
    prefix = f"{ROOTS['P10']}/{wl}/"
    old = item["path"]
    target = prefix + "inventory.md"
    if (item["phase_anchor"] != "N2D-P10" or old == target
            or not old.startswith(prefix)
            or not re.fullmatch(r'[^/\\:\x00-\x1f]+', old[len(prefix):])
            or old[len(prefix):] in (".", "..")
            or (root / old).is_symlink() or inside(root, old) != root / old
            or any(a is not item and old in (a["path"], a["record_path"]) for a in state["artifacts"])):
        raise Error("REPAIR_PATH_NOT_ELIGIBLE", old)
    item["path"] = target
    checked_state(data, state, root)
    _, _, rows, problems = records(path, wl, state_override=state)
    if problems or not any(r["kind"] == "inventory" and r["source_locator"]["artifact_id"] == args.artifact
                           and r["scope"]["workline"] == wl for r in rows):
        raise Error("REPAIR_INDEX_BLOCKED", str(problems or args.artifact))
    if state_path.read_bytes() != raw:
        raise Error("STALE_REPAIR", "state")
    if path.read_bytes() != config_bytes:
        raise Error("STALE_REPAIR", "config")
    scope = dict(project=state["production_project_id"], workline=wl, phase="P10")
    diff = dict(artifact_id=args.artifact, revision=item["revision"], old_path=old, new_path=target,
                state_sha256=digest(raw), config_sha256=digest(config_bytes),
                sha256=item["sha256"], record_sha256=item["record_sha256"],
                script_sha256=digest(script_path(root, data).read_bytes()))
    return data, state_path, raw, state, dict(scope=scope, value=diff, applied=False,
                                             gate_id="P10-INVENTORY-REPAIR",
                                             current_task=state.get("current_task"), status=state["status"],
                                             decisions_unchanged=True, phase_accepted=False)


def _authorize_inventory(data, state, preview, args):
    from production_decisions import decision_for, validate_decisions
    scope, diff = preview["scope"], preview["value"]
    if args.expected_state_sha256 != diff["state_sha256"]:
        raise Error("STALE_REPAIR", "state_sha256")
    existing = state.get("decisions", [])
    grant = decision_for(existing, "authorization", scope)
    note = data["scope"].get("authorization_note")
    if (not grant or not _nonempty(note) or note == "withdrawn" or grant.get("value") != note):
        raise Error("REPAIR_NOT_AUTHORIZED", "authorization")
    if Path(args.decisions).resolve().is_relative_to(Path(args.config).resolve().parent):
        raise Error("REPAIR_NOT_AUTHORIZED", "use an independent decision file outside the project")
    evidence = read(args.decisions)
    validate_decisions(evidence, scope["project"])
    combined = existing + evidence
    validate_decisions(combined, scope["project"])
    if any(d["key"] != "repair_inventory_path" or "value" not in d for d in evidence):
        raise Error("REPAIR_NOT_AUTHORIZED", "repair_inventory_path")
    chosen = decision_for(combined, "repair_inventory_path", scope)
    if (not chosen or chosen not in evidence or chosen["decision_id"] != args.decision_id
            or chosen["scope"] != scope or chosen["revision"] != diff["revision"]
            or chosen["value"] != diff):
        raise Error("REPAIR_NOT_AUTHORIZED", "decision_id")


def _publish_inventory(path, state_path, raw, state):
    from production_records import digest
    text = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
    if state_path.read_bytes() != raw:
        raise Error("STALE_REPAIR", "state")
    if not (state_path.stat().st_mode & 0o222) or not os.access(state_path, os.W_OK):
        raise Error("REPAIR_NOT_AUTHORIZED", "read-only state")
    atomic(state_path, text, replace=True, markdown=True, expected=raw)
    try:
        actual = state_path.read_bytes()
        if actual != text.encode("utf-8"):
            raise Error("REPAIR_READBACK_FAILED", "state")
        data, root = load_config(path)
        checked_state(data, read(state_path), root)
    except Exception:
        atomic(state_path, raw.decode("utf-8"), replace=True, markdown=True)
        raise
    return digest(actual)


def repair_inventory(path, args):
    if not args.workline or not args.artifact or (
            args.apply and not all((args.decisions, args.decision_id, args.expected_state_sha256))):
        raise Error("INVALID_ARGUMENTS", "repair requires workline, artifact and explicit apply evidence")
    with lock(path):
        data, state_path, raw, state, result = _inventory_preview(path, args)
        if args.apply:
            _authorize_inventory(data, state, result, args)
            result["after_sha256"] = _publish_inventory(path, state_path, raw, state)
            result.update(applied=True, decision_id=args.decision_id)
        return result


def main(argv=None):
    parser = JsonParser()
    sub = parser.add_subparsers(dest="operation", required=True)
    for name in ("init", "config", "state", "update-state", "recover"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--config", required=True)
        if name in ("init", "update-state"):
            cmd.add_argument("--input", required=True)
            cmd.add_argument("--apply", action="store_true")
            cmd.add_argument("--preview-id")
        if name == "recover":
            cmd.allow_abbrev = False
            cmd.add_argument("--repair-inventory-path", action="store_true")
            cmd.add_argument("--workline")
            cmd.add_argument("--artifact")
            cmd.add_argument("--expected-state-sha256")
            cmd.add_argument("--decision-id")
            cmd.add_argument("--decisions")
            cmd.add_argument("--apply", action="store_true")
        if name == "init":
            cmd.add_argument("--decisions")
        if name == "update-state":
            cmd.add_argument("--complete-spec", action="store_true")
            cmd.add_argument("--staging-dir")
            cmd.add_argument("--horizontal-action", choices=("start", "checkpoint", "pause", "repair", "resume", "complete"))
    resource_command = sub.add_parser("resource")
    resource_command.add_argument("id")
    task_command = sub.add_parser("task")
    task_command.add_argument("id")
    task_command.add_argument("--context")
    try:
        args = parser.parse_args(argv)
        if args.operation in ("resource", "task"):
            from production_resources import resource, task
            result = resource(args.id) if args.operation == "resource" else task(
                args.id, context=read(args.context) if args.context else None)
            print(json.dumps({"status": "OK", "result": result}, ensure_ascii=False))
            return 0
        path = Path(args.config).absolute()
        if args.operation == "recover" and args.repair_inventory_path:
            try:
                result = repair_inventory(path, args)
            except (Error, OSError, ValueError) as exc:
                code = getattr(exc, "code", "INVALID_INPUT")
                method = "storyboard-director/references/production-cli.md#N2D-INVENTORY-PATH-REPAIR"
                diagnostic = dict(gate_id="P10-INVENTORY-REPAIR", status="FAIL",
                                  field="artifacts.path", actual=str(exc),
                                  limit="one verified inventory path in the active P10 workline",
                                  requirement_source=method, reason=code,
                                  evidence=dict(workline=args.workline, artifact_id=args.artifact),
                                  responsible_owner="storyboard-director", required_method=method)
                raise Error(code, str(exc), diagnostic={"diagnostics": [diagnostic]}) from exc
        elif args.operation == "recover" and any((args.apply, args.workline, args.artifact,
                                                  args.expected_state_sha256, args.decision_id, args.decisions)):
            raise Error("INVALID_ARGUMENTS", "ordinary recover is read-only")
        elif args.operation == "init":
            decisions = read(args.decisions) if args.decisions is not None else None
            if args.decisions is not None and not isinstance(decisions, list):
                raise Error("DECISIONS_INVALID", "expected a decision array")
            result = initialize(path, read(args.input), args.apply, decisions=decisions,
                                preview_id=args.preview_id)
        elif args.operation == "update-state" and args.complete_spec:
            if args.staging_dir or args.horizontal_action:
                raise Error("INVALID_ARGUMENTS", "complete-spec is a separate operation")
            result = complete_spec(path, read(args.input), args.apply, args.preview_id)
        elif args.operation == "update-state" and args.preview_id:
            raise Error("INVALID_ARGUMENTS", "--preview-id requires --complete-spec")
        else:
            data = read(path)
            root, state_path = config(path, data)
            if args.operation == "config":
                result = data
            elif args.operation == "update-state" and args.staging_dir:
                if args.horizontal_action:
                    raise Error("INVALID_ARGUMENTS", "staged publish and horizontal transition must be separate")
                from production_records import publish_pairs
                result = publish_pairs(path, read(args.input), args.staging_dir, args.apply)
            elif args.operation == "update-state":
                with lock(path):
                    old = checked_state(data, read(state_path), root)
                    resume_locator = None
                    if args.horizontal_action:
                        managed = _managed(old)
                        if args.horizontal_action == "complete" and HORIZONTAL_KIND in managed:
                            current = managed[HORIZONTAL_KIND][1]
                            parent = current.get("parent")
                            resume_locator = ({k: parent[k] for k in ("instance_id", "task_id", "locator", "completed_boundary")}
                                              if parent else current.get("origin"))
                        new = horizontal_transition(data, root, old, args.horizontal_action, read(args.input))
                    else:
                        new = checked_state(data, read(args.input), root)
                        protect_managed_context(old, new)
                        if new["artifacts"] != old["artifacts"]:
                            raise Error("STAGED_PUBLICATION_REQUIRED", "use --staging-dir for delivery pairs")
                    # Accepted findings stay frozen unless a fresh user reopen
                    # decision names this exact before/after phase state.
                    if old.get("decisions") != new.get("decisions"):
                        _refresh_questions(data, new)
                    authorize_accepted_changes(old, new)
                    old_phases = {item["phase"]: item for item in old["phases"]}
                    newly_accepted = [item["phase"] for item in new["phases"]
                                      if item["lifecycle"] == "accepted"
                                      and old_phases.get(item["phase"], {}).get("lifecycle") != "accepted"]
                    if newly_accepted:
                        from production_validation import phase_acceptance_failures, acceptance_error
                        failures = []
                        for accepted_phase in newly_accepted:
                            failures.extend(phase_acceptance_failures(path, data, new, accepted_phase))
                        if failures:
                            raise acceptance_error(failures)
                    if args.apply:
                        atomic(state_path, new, replace=True)
                    result = {"state": new, "applied": args.apply}
                    if resume_locator is not None:
                        result["resume_locator"] = resume_locator
            else:
                state = read(state_path)
                try:
                    checked_state(data, state, root)
                except Error as exc:
                    if args.operation != "recover":
                        raise
                    checked_state(data, state)
                    parent = _managed(state).get(RECOVERY_KIND, (None, {}))[1]
                    if parent.get("mode") == "rebind_entry":
                        from production_rebind import snapshot
                        source = Path(parent["request"]["staging_dir"])
                        try:
                            intact = source.is_dir() and snapshot(source) == parent["candidate_digest"]
                        except (OSError, Error):
                            intact = False
                        print(json.dumps(dict(status="OK", result=dict(rebind_entry=parent, candidate_intact=intact,
                              state_digest=_snapshot(state), entry_check=dict(status="unverified", code=exc.code))),
                              ensure_ascii=False))
                        return 0
                    if parent.get("mode") != "first_entry":
                        raise
                    # A damaged input must not hide the return locator or permit execution.
                    report = dict(first_entry=parent, state_digest=_snapshot(state),
                                  entry_check=dict(status="unverified", code=exc.code, detail=str(exc)))
                    print(json.dumps(dict(status="OK", result=report), ensure_ascii=False))
                    return 0
                result = state if args.operation == "state" else {"configuration": data, "state": state}
                if args.operation == "recover":
                    result["state_digest"] = _snapshot(state)
                    result["readiness"] = _refresh_questions(data, dict(state))
                    from production_project import source_preview
                    source_preview(data, state, read_script(root, data), result["readiness"])
                    managed = _managed(state)
                    parent = managed.get(RECOVERY_KIND, (None, {}))[1]
                    if parent.get("mode") == "first_entry":
                        from production_blocking import refresh
                        result.update(first_entry=parent, state_digest=_snapshot(state))
                        try:
                            refresh(data, root, state, parent)
                            result["entry_check"] = "matched"
                        except Error as exc:
                            result["entry_check"] = dict(status="unverified", code=exc.code, detail=str(exc))
                    live = active_horizontal(state)
                    if live and result.get("entry_check", "matched") == "matched":
                        item = live[1]
                        _context_identity(data, root, state, item)
                        if item["task_id"] != state.get("current_task"):
                            raise Error("ACTIVE_TASK_MISMATCH", item["task_id"])
                        result["horizontal_context"] = item
                        try:
                            _refs(root, state, item["source_refs"], require=item["mode"] != "design")
                        except Error as exc:
                            # A revision may be interrupted after writing its source.
                            # Return the saved boundary and explicit unresolved version check.
                            result["horizontal_source_check"] = {"status": "unverified", "code": exc.code}
                        else:
                            result["horizontal_source_check"] = {"status": "matched"}
        print(json.dumps({"status": "OK", "result": result}, ensure_ascii=False))
        return 0
    except (Error, OSError, ValueError) as exc:
        if isinstance(exc, Error) and exc.code in ("P10-FIGURE-UNIT", "BLOCKING_STATIC_INVALID", "FUSED_ENTRY_INVALID", "ENTRY_REBIND_REQUIRED", "ENTRY_IDENTITY_INVALID", "ENTRY_EXECUTION_INVALID",
                                                   "BLOCKING_DRAFT_ONLY", "STORYBOARD_BODY_INVALID"):
            from production_gate_contract import error_diagnostic
            exc.diagnostic = {"diagnostics": [error_diagnostic("update-state", exc, {})]}
        if isinstance(exc, Error) and exc.code in {"CONFIG_LOCATION", "PUBLICATION_CHANGED",
                                                   "PUBLICATION_ALIAS", "PUBLICATION_ROLLBACK_FAILED",
                                                   "PUBLICATION_SWAP_FAILED"}:
            from production_gate_contract import enrich_envelope
            field = "production_root" if exc.code == "CONFIG_LOCATION" else "publication"
            exc.diagnostic = enrich_envelope({"diagnostics": [dict(
                code=exc.code, field=field, actual=str(exc), message=str(exc),
                limit="配置位于原根，暂存和正式工程身份一致，无别名或外部变更",
                evidence={"config": str(args.config), "operation": args.operation})]})
        print(json.dumps({"status": "ERROR", "code": getattr(exc, "code", "INVALID_INPUT"),
                          "message": str(exc), **(exc.diagnostic if isinstance(exc, Error)
                                                   and (exc.code == "ACCEPTANCE_GATE_FAILED" or "diagnostics" in exc.diagnostic) else {})},
                         ensure_ascii=False))
        return 1


if __name__ == "__main__":
    import sys
    sys.modules["production_state"] = sys.modules[__name__]
    raise SystemExit(main())

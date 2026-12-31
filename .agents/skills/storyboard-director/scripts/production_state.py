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
    validate(value, read(Path(__file__).resolve().parent.parent / "references" /
                         ("production-" + kind + ".schema.json")))


def inside(root, value):
    root = Path(root).resolve()
    if not isinstance(value, str) or not value.strip():
        raise Error("INVALID_PATH", "Expected a nonempty path")
    target = (root / value).resolve()
    if not target.is_relative_to(root) or target == root:
        raise Error("PATH_ESCAPE", str(target))
    return target


# A candidate has its own outputs but never its own script authority.
_candidate = ContextVar("candidate_script", default=None)
ROLLBACK = ".production-rollback"


@contextmanager
def staged_script(stage, source, data, raw):
    token = _candidate.set((stage, data["script_input"].copy(), source, raw))
    try:
        yield
    finally:
        _candidate.reset(token)


# Explicitly selected excerpts. Offsets refer to original UTF-8 bytes, not a compiled copy.
def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _unit(value):
    value = str(value)
    number = re.fullmatch(r"(?:EP|第)?(\d+)(?:集)?", value, re.I)
    if number:
        return f"EP{int(number[1]):04d}"
    if re.fullmatch(r"第[零〇一二两三四五六七八九十百千]+集", value):
        total = digit = 0
        for c in value[1:-1].replace("两", "二").replace("〇", "零"):
            if c in "十百千":
                total += (digit or 1) * dict(十=10, 百=100, 千=1000)[c]
                digit = 0
            else:
                digit = digit * 10 + "零一二三四五六七八九".index(c)
        return _unit(total + digit)
    if not value.strip():
        raise Error("SCRIPT_UNIT_REQUIRED", value)
    return value


def _selection_id(ref):
    return _snapshot({k: v for k, v in ref.items() if k != "choice"})


def inspect_sources(request, base):
    """Index explicit files or messages once. Return only requested units, never guessed winners."""
    from production_project import script_lines
    groups, issues, cache = {}, [], {}
    scanned = 0
    if not isinstance(request.get("sources"), list) or not request["sources"] or not all(
            isinstance(s, dict) for s in request["sources"]):
        raise Error("SCRIPT_REQUIRED", "sources")
    if not isinstance(request.get("select", []), list) or ("select" in request and not request["select"]):
        raise Error("SCRIPT_UNIT_REQUIRED", "select")
    expected = [_unit(x) for x in request.get("select", [])]
    if len(expected) != len(set(expected)):
        raise Error("SCRIPT_DUPLICATE_UNIT", str(expected))
    for idx, src in enumerate(request["sources"]):
        label = src.get("path") or src.get("message")
        try:
            if "text" in src and not isinstance(src["text"], str):
                raise Error("SCRIPT_UNREADABLE", "message")
            if any(not isinstance(src.get(field, {}), dict) for field in ("requires", "provides")) or not (
                    isinstance(src.get("joint", []), list) and all(_nonempty(v) for v in src.get("joint", []))):
                raise Error("SCRIPT_BOUNDARY_INVALID", label)
            if not _nonempty(label) or not _nonempty(src.get("revision")):
                raise Error("SCRIPT_REQUIRED", "path/message and revision")
            inline = "message" in src
            if inline == ("path" in src) or inline != ("text" in src):
                raise Error("SCRIPT_REQUIRED", "one source per locator")
            name = "message:" + label if inline else str((base / label).resolve())
            if name not in cache:
                raw = src["text"].encode() if inline else Path(name).read_bytes()
                scanned += len(raw)
                lines = raw.decode("utf-8").splitlines(keepends=True)
                offsets = [0]
                for line in lines:
                    offsets.append(offsets[-1] + len(line.encode()))
                cache[name] = raw, lines, offsets
            raw, lines, offsets = cache[name]
            if inline and raw != src["text"].encode():
                raise Error("SCRIPT_CONFLICT", name)
            if not raw.strip():
                raise Error("SCRIPT_EMPTY", name)
            first, last = src.get("lines", [1, len(lines)])
            if not (type(first) is type(last) is int and 1 <= first <= last <= len(lines)):
                raise Error("SCRIPT_RANGE", name)
            _, _, markers, _ = script_lines("".join(lines[first-1:last]))
            starts = {n+first-1: _unit(v) for n, v in markers.items()}
            if not starts:
                stem = Path(label).stem
                match = re.fullmatch(r"(?:EP)?(\d+)(?:_SCRIPT)?", stem, re.I)
                starts[first] = _unit(src.get("unit", match[1] if match else stem))
            if "unit" in src and list(starts.values()) != [_unit(src["unit"])]:
                raise Error("SCRIPT_UNIT_MISMATCH", name)
            for lo, stop in zip(starts, list(starts)[1:]+[last+1]):
                key = starts[lo]
                if expected and key not in expected:
                    continue
                part = raw[offsets[lo-1]:offsets[stop-1]]
                text = part.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
                if not text.strip():
                    raise Error("SCRIPT_EMPTY", key)
                row = dict(unit=key, path=name, first=lo, last=stop-1, offset=offsets[lo-1],
                           size=len(part), eof=stop-1 == len(lines), sha256=_sha(part), revision=src["revision"],
                           kind=src.get("kind", "original"))
                if inline:
                    row["text"] = part.decode()
                for field in ("part", "requires", "provides", "joint"):
                    if field in src:
                        if len(starts) != 1:
                            raise Error("SCRIPT_UNIT_REQUIRED", field)
                        row[field] = src[field]
                groups.setdefault(key, []).append((row, text))
        except (Error, OSError, ValueError, TypeError, KeyError) as exc:
            issues.append(dict(code=getattr(exc, "code", "SCRIPT_UNREADABLE"), source=idx,
                               unit=src.get("unit"), locator=label, detail=str(exc)))
    order = expected or sorted(groups, key=lambda s: (not s.startswith("EP"), s))
    selected, units = [], []
    for key in dict.fromkeys(order):
        parts = groups.get(key, [])
        if not parts:
            issues.append(dict(code="SCRIPT_MISSING", unit=key))
            continue
        unique = {}
        for row, text in parts:
            ident = row.get("part", 1)
            if type(ident) is not int or ident < 1:
                raise Error("SCRIPT_PART_INVALID", key)
            if ident in unique:
                old, prior = unique[ident]
                same = text == prior and all(row.get(k) == old.get(k) for k in
                                              ("revision", "kind", "requires", "provides", "joint"))
                issues.append(dict(code="SCRIPT_DUPLICATE" if same else "SCRIPT_CONFLICT",
                                   unit=key, paths=[old["path"], row["path"]]))
            else:
                unique[ident] = row, text
        if sorted(unique) != list(range(1, len(unique)+1)):
            issues.append(dict(code="SCRIPT_PART_GAP", unit=key))
            continue
        if len({entry[0]["revision"] for entry in unique.values()}) != 1:
            issues.append(dict(code="SCRIPT_CONFLICT", unit=key, detail="fragment revisions"))
            continue
        if any(i.get("unit") == key and i["code"] == "SCRIPT_CONFLICT" for i in issues):
            continue
        ordered = [unique[k] for k in sorted(unique)]
        selected.extend(row for row, _ in ordered)
        units.append(dict(unit=key, text="\n".join(text for _, text in ordered)))
    result = dict(units=units, diagnostics=issues, scanned_bytes=scanned,
                  returned_chars=sum(len(x["text"]) for x in units))
    if selected and not any(i["code"] != "SCRIPT_DUPLICATE" for i in issues):
        ref = dict(path=selected[0]["path"], revision=request["revision"], scope=request["scope"],
                   external_read_only=True, sources=selected,
                   sha256=_sha("\n".join(u["text"] for u in units).encode()))
        result.update(script_input=ref, selection_sha256=_selection_id(ref))
    return result


def _binding(data):
    ref = data["script_input"]
    if "sources" not in ref:
        if "choice" in ref or "selection_sha256" in ref:
            raise Error("SCRIPT_REQUIRED", "sources")
        return {}
    choice = ref.get("choice", {})
    digest = _selection_id(ref)
    if (not ref["sources"] or ref["path"] != ref["sources"][0]["path"] or
            choice.get("selection_sha256") != digest or choice.get("source") != "user" or
            choice.get("project") != data["production_project_id"] or
            not all(_nonempty(choice.get(k)) for k in ("decision_id", "evidence")) or
            choice.get("value") not in ("use", "sign") or choice.get("revoked", False) is not False):
        raise Error("SCRIPT_CHOICE_REQUIRED", digest)
    if not re.fullmatch("[a-f0-9]{64}", str(ref.get("sha256", ""))):
        raise Error("SCRIPT_REQUIRED", "sha256")
    from production_project import _continuity
    breaks = _continuity(ref["sources"])
    if breaks:
        raise Error("SCRIPT_CONTINUITY", str(breaks))
    for row in ref["sources"]:
        if row["kind"] not in ("original", "final", "delivery", "revised"):
            raise Error("SCRIPT_KIND_INVALID", row["unit"])
        if row["kind"] == "revised" and choice["value"] != "sign":
            raise Error("SCRIPT_SIGNATURE_REQUIRED", row["unit"])
    return dict(selection_sha256=_snapshot(ref))


def _source_root(root):
    candidate = _candidate.get()
    return candidate[2] if candidate and root == candidate[0] and candidate[3] is None else root


def _source_paths(root, data, chosen=None):
    ref = data["script_input"]
    if "sources" not in ref:
        return {_input(root, data)[0]}
    base = _source_root(root)
    paths = set()
    for row in ref["sources"]:
        if chosen and row["unit"] not in chosen:
            continue
        if "text" in row:
            if not row["path"].startswith("message:"):
                raise Error("SCRIPT_REQUIRED", "message locator")
            continue
        path = base / row["path"]
        if path.resolve() != path or not path.is_file():
            raise Error("INPUT_INVALID", str(path))
        if not path.is_relative_to(base) and ref.get("external_read_only") is not True:
            raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(path))
        paths.add(path)
    return paths


def _excerpt(row):
    if any(type(row[k]) is not int for k in ("offset", "size", "first", "last")) or not (
            0 <= row["offset"] and 0 < row["size"] and 0 < row["first"] <= row["last"]):
        raise Error("SCRIPT_RANGE", row["path"])
    if "text" in row:
        raw = row["text"].encode()
    else:
        with Path(row["path"]).open("rb") as stream:
            stream.seek(row["offset"])
            raw = stream.read(row["size"] + int(row.get("eof", False)))
    if len(raw) != row["size"] or _sha(raw) != row["sha256"]:
        raise Error("SCRIPT_CHANGED", f'{row["unit"]} {row["path"]}:{row["first"]}')
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
    if not text.strip() or len(raw.decode().splitlines()) != row["last"] - row["first"] + 1:
        raise Error("SCRIPT_RANGE", row["path"])
    return text


def selected_script(root, data, units=None):
    ref = data["script_input"]
    if units is not None and (not isinstance(units, list) or not units):
        raise Error("SCRIPT_UNIT_REQUIRED", "select")
    chosen = {_unit(k) for k in units} if units else None
    _source_paths(root, data, chosen)
    texts, locations, line, count = [], [], 1, 0
    for row in ref["sources"]:
        if chosen and row["unit"] not in chosen:
            continue
        text = _excerpt(row)
        end = line + text.count("\n")
        locations.append(dict(unit=row["unit"], path=row["path"], revision=row["revision"],
                              first=row["first"], last=row["last"], lines=[line, end], sha256=row["sha256"]))
        texts.append(text)
        line = end + 1
        if "text" not in row:
            count += row["size"]
    if not texts or chosen and chosen != {row["unit"] for row in locations}:
        raise Error("SCRIPT_UNIT_MISSING", str(units))
    content = "\n".join(texts)
    digest = _sha(content.encode())
    if not chosen and digest != ref["sha256"]:
        raise Error("SCRIPT_CHANGED", ref["revision"])
    return dict(content=content, origins=locations, path=ref["path"], revision=ref["revision"],
                sha256=digest, loaded_bytes=count, returned_chars=len(content))


def script_guards(root, data):
    guards = [dict(path=str(p), sha256=_sha(p.read_bytes())) for p in sorted(_source_paths(root, data))]
    if "sources" in data["script_input"]:
        selected_script(root, data)
    return guards


def _input(root, data):
    ref = data["script_input"]
    candidate = _candidate.get()
    if candidate and root == candidate[0]:
        if ref != candidate[1]:
            raise Error("STATE_SCOPE_MISMATCH", "script")
        return candidate[2:]
    src = (root / ref["path"]).resolve()
    if not src.is_relative_to(root) and ref.get("external_read_only") is not True:
        raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(src))
    return src, None


def _available(root):
    if (root / ROLLBACK).exists() or (root / ROLLBACK).is_symlink():
        raise Error("PUBLICATION_INTERRUPTED", "recover --rollback-publication")


def config(path, data):
    path = Path(path).absolute()
    schema(data, "project")
    from production_decisions import director_contract
    director_contract(data)
    root = (path.parent / data["production_root"]).resolve()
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
    _available(root)
    _binding(data)
    if "sources" in ref:
        base = _source_root(root)
        reserved = [base / n for n in ("production-project.json", "production-state.json", ROLLBACK,
                                       "交付", data["records_root"], *data["output_paths"].values())]
        for source in _source_paths(root, data):
            if any(source.is_relative_to(p.resolve()) for p in reserved):
                raise Error("PATH_COLLISION", str(source))
        selected_script(root, data)
        return root, state
    src, snapshot = _input(root, data)
    if src in (path, state) or not src.is_file():
        raise Error("INPUT_INVALID", str(src))
    raw = snapshot if snapshot is not None else src.read_bytes()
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
    # Keep the inode stable. The OS releases the lock even on process death.
    with file.open("a+b") as stream:
        stream.seek(0)
        if stream.read(1):  # legacy exclusive-create writer
            raise Error("LOCKED", str(file))
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise Error("LOCKED", str(file)) from exc
        yield


def atomic(path, data, *, replace=False, markdown=False):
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
        spec = {k: v for k, v in data["production_spec"].items() if k in ("video_model", "planning_contract") or k not in NON_CREATIVE}
        spec.setdefault("planning_contract", "director_segments_v1")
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
    initial["script_input"].update(_binding(data), sha256=read_script(root, data)["sha256"])
    if decisions is not None:
        initial["decisions"] = decisions
        from production_decisions import BATCH_KEYS
        if any(isinstance(d, dict) and d.get("key") in BATCH_KEYS for d in decisions):
            raise Error("BATCH_COMMAND_REQUIRED", "project batch")
    checked_state(data, initial)
    data = _fill_confirmed(data, initial)
    config(path, data)
    facts = _refresh_questions(data, initial)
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
            if read_script(root, data)["sha256"] != initial["script_input"]["sha256"]:
                raise Error("SCRIPT_CHANGED", initial["script_input"]["path"])
            atomic(state, initial)
            created.append(state)
            atomic(path, data)
            created.append(path)
            if "sources" in data["script_input"]:
                read_script(root, data)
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


def complete_spec(path, additions, apply, preview_id):
    """Append genuine answers and fill only absent project fields, preserving historical facts."""
    with lock(path):
        data, root = load_config(path)
        state_path = root / data["state_file"]
        old = checked_state(data, read(state_path), root)
        if not isinstance(additions, list) or not additions:
            raise Error("DECISIONS_INVALID", "expected new decision records")
        new = dict(old, decisions=old.get("decisions", []) + additions)
        checked_state(data, new)
        if any(d["key"] not in ("authorization", "scope", "production_requirements", "delivery_units") for d in additions):
            raise Error("DECISIONS_INVALID", "only initialization answers are accepted")
        updated = _fill_confirmed(data, new)
        config(path, updated)
        facts = _refresh_questions(updated, new)
        result = _preview({"config": str(path), "configuration": updated, "state": new,
                           "readiness": facts, "applied": False, "previous": _snapshot([data, old])},
                          preview_id, apply)
        if apply:
            if old["artifacts"] or any(p["lifecycle"] != "pending" for p in old["phases"]):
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


def checked_state(data, state, root=None, requested_workline=None):
    schema(state, "state")
    if "task_basis" in state:
        basis = state["task_basis"]
        units = basis["units"]
        keys = {(u["workline"], u["unit"]) for u in units}
        if any(not re.fullmatch(r"N2D-[A-Za-z0-9-]+-T[0-9]+", f["task"]) for f in basis["facts"].values()):
            raise Error("INVALID_TASK_BASIS", "task")
        if (len(keys) != len(units) or {k for u in units for k in u["refs"]} != set(basis["facts"])
                or any(_snapshot(v) != k for k,v in basis["facts"].items())):
            raise Error("INVALID_TASK_BASIS", "unit or fact identity")
    from production_decisions import validate_decisions
    validate_decisions(state.get("decisions", []), state["production_project_id"])
    if state["production_project_id"] != data["production_project_id"]:
        raise Error("STATE_SCOPE_MISMATCH", "project")
    if any(state["script_input"][key] != data["script_input"][key] for key in ("path", "revision")):
        raise Error("STATE_SCOPE_MISMATCH", "script")
    if (state["script_input"].get("selection_sha256") != _binding(data).get("selection_sha256")
            or "sources" in data["script_input"] and
            state["script_input"].get("sha256") != data["script_input"]["sha256"]):
        raise Error("STATE_SCOPE_MISMATCH", "script selection")
    from production_decisions import batch_history
    _, receipts = batch_history(state)
    for receipt in receipts.values():
        if not receipt["value"].get("already_global") and any(
                p["phase"] == receipt["scope"]["phase"] and p["lifecycle"] == "accepted" for p in state["phases"]):
            raise Error("LOCAL_RECEIPT_NOT_GLOBAL", receipt["decision_id"])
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
        _available(root)
        recorded = state["script_input"].get("sha256")
        if recorded and read_script(root, data)["sha256"] != recorded:
            raise Error("SCRIPT_CHANGED", data["script_input"]["path"])
        protected = {root / "production-project.json", root / "production-state.json", *_source_paths(root, data)}
        for artifact in state["artifacts"]:
            for field in ("path","record_path"):
                target = inside(root, artifact[field])
                if target in protected:
                    raise Error("PATH_COLLISION", str(target))
        from production_records import validate_state_pairs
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
    from production_decisions import protect_batches
    protect_batches(old, new)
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
    if "sources" in data.get("script_input", {}):
        raise Error("SCRIPT_SET_REQUIRES_PROJECTION", "read_script")
    ref = data.get("script_input", {})
    if any(not isinstance(ref.get(k), str) or not ref[k].strip() for k in ("path", "revision")):
        raise Error("SCRIPT_REQUIRED", "path and revision")
    root = Path(root).resolve()
    path, _ = _input(root, data)
    if not path.is_file():
        raise Error("SCRIPT_NOT_FOUND", str(path))
    return path


def read_script(root, data):
    if "sources" in data.get("script_input", {}):
        _binding(data)
        return selected_script(root, data)
    path = script_path(root, data)
    _, snapshot = _input(Path(root).resolve(), data)
    try:
        raw = snapshot if snapshot is not None else path.read_bytes()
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
    managed = _managed(state)
    if RECOVERY_KIND in managed:
        raise Error("RECOVERY_ALREADY_PENDING", RECOVERY_KIND)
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
    if old.get("task_basis") != new.get("task_basis"):
        raise Error("PROTECTED_TASK_BASIS", "use the scoped task preview")
    before, after = _managed(old), _managed(new)
    if before != after:
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "use explicit lifecycle or recovery operation")
    if before and any(old.get(k) != new.get(k) for k in
                      ("current_phase", "current_task", "status", "workline", "range", "script_input", "phases")):
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "active pointer or scope")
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
    if HORIZONTAL_ID.fullmatch(new.get("current_task", "")) and HORIZONTAL_KIND not in after:
        raise Error("MANAGED_TASK_TRANSITION_REQUIRED", "horizontal start required")


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise Error("INVALID_ARGUMENTS", message)


def main(argv=None):
    parser = JsonParser()
    sub = parser.add_subparsers(dest="operation", required=True)
    for name in ("init", "config", "state", "update-state", "recover"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--config", required=True)
        if name == "recover":
            cmd.add_argument("--workline")
            cmd.add_argument("--unit")
            cmd.add_argument("--rollback-publication", action="store_true")
        if name in ("init", "update-state"):
            cmd.add_argument("--input", required=True)
            cmd.add_argument("--apply", action="store_true")
            cmd.add_argument("--preview-id")
        if name == "init":
            cmd.add_argument("--decisions")
        if name == "update-state":
            cmd.add_argument("--complete-spec", action="store_true")
            cmd.add_argument("--staging-dir")
            cmd.add_argument("--migrate-planning", action="store_true")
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
        if getattr(args, "rollback_publication", False):
            from production_records import rollback_publication
            with lock(path):
                rollback_publication(path)
        if getattr(args, "migrate_planning", False) and (not args.staging_dir or args.complete_spec):
            raise Error("INVALID_ARGUMENTS", "--migrate-planning requires staged pairs")
        if args.operation == "init":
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
                result = publish_pairs(path, read(args.input), args.staging_dir, args.apply, migrate=args.migrate_planning)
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
                state = checked_state(data, read(state_path), root)
                result = state if args.operation == "state" else {"configuration": data, "state": state}
                if args.operation == "recover":
                    from production_decisions import project_readiness
                    result["readiness"] = project_readiness(data, state, state["current_phase"])
                    from production_validation import batch_status
                    verified, invalid = batch_status(path, state)
                    if verified or invalid:
                        result["batches"] = dict(valid=[dict(receipt_id=d["decision_id"], scope=d["scope"],
                            unit_ids=list(d["value"]["units"])) for d in verified], invalid=invalid)
                    from production_decisions import director_contract
                    if state["current_phase"] == "P12" and director_contract(data):
                        from production_resources import resolve_execution_model
                        from audit_contract import catalog
                        from production_project import records
                        from production_validation import board_plan
                        wl = args.workline or data["scope"].get("workline") or state.get("workline")
                        result["readiness"] = project_readiness(data,state,"P12",wl)
                        result["readiness"]["scope"]["unit"] = args.unit
                        try:
                            if not wl or data["scope"].get("workline") not in (None,wl):
                                raise Error("NEEDS_DECISION","指定当前项目工作线")
                            if not args.unit or args.unit not in catalog(data,state,wl)[0]:
                                raise Error("NEEDS_DECISION","指定当前工作线的有效单元")
                            model = resolve_execution_model(data,state["decisions"],state,wl,unit=args.unit)
                            result["video_model"] = model["video_model"]
                            _, _, rows, problems = records(path,wl,state_override=state)
                            if any(a["kind"] == "generation_segments" and a["workline"] == wl
                                   and a["path"].endswith("/"+args.unit+"-video.md") for a in state["artifacts"]):
                                board = next((r for r in rows if r["kind"] == "storyboard"
                                              and r["scope"]["workline"] == wl and r.get("verified_director_revision")
                                              and r.get("director_unit") == args.unit),None)
                                if not board:
                                    raise Error("BOARD_PLAN_UNKNOWN",args.unit)
                                _, plan = board_plan(data,state,rows,board,execution=True)
                                result["plan_revision"] = plan["plan_revision"]
                        except Error as exc:
                            result["readiness"].update(status=exc.code, reason=str(exc))
                    managed = _managed(state)
                    if HORIZONTAL_KIND in managed:
                        item = managed[HORIZONTAL_KIND][1]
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
        print(json.dumps({"status": "ERROR", "code": getattr(exc, "code", "INVALID_INPUT"),
                          "message": str(exc), **(exc.diagnostic if isinstance(exc, Error)
                                                   and exc.code == "ACCEPTANCE_GATE_FAILED" else {})},
                         ensure_ascii=False))
        return 1


def batch_command(config_path, wl, request, apply=False):
    """Preview the exact decision body, then append only an identical user decision."""
    from production_decisions import batch_history
    from production_validation import batch_projection, bound_batch, batch_evidence, batch_status
    path = Path(config_path).absolute()
    with lock(path):
        data, root = load_config(path)
        target = root / data["state_file"]
        state = checked_state(data, read(target), root, wl)
        grants, active = batch_history(state)
        key = request["key"]
        if key == "batch_scope":
            selected, value = batch_projection(path, wl, request)
            scope = dict(project=data["production_project_id"], workline=wl,
                         phase=request["phase"], revision=selected.script["revision"])
        elif key == "batch_accept":
            grant = grants.get(request["scope_id"])
            if not grant or grant["scope"]["workline"] != wl or grant["value"]["purpose"] != "accept":
                raise Error("BATCH_AUTHORIZATION_REQUIRED", request["scope_id"])
            scope = grant["scope"]
            selected = bound_batch(path, grant)
            for r in active.values():
                if r["scope"] == scope and set(r["value"]["units"]).intersection(selected.views):
                    raise Error("BATCH_REOPEN_REQUIRED", r["decision_id"])
            verified, _ = batch_status(path, state)
            value = batch_evidence(path, state, grant, selected, verified, request.get("review"), request.get("edges", []))
        elif key == "batch_reopen":
            receipt = active.get(request["receipt_id"])
            if not receipt or receipt["scope"]["workline"] != wl:
                raise Error("BATCH_REOPEN_MISMATCH", request["receipt_id"])
            scope = receipt["scope"]
            value = dict(receipt_id=request["receipt_id"], before=receipt["value"])
        else:
            raise Error("INVALID_BATCH", key)
        expected = dict(key=key, scope=scope, value=value)
        if apply:
            decision = request.get("decision")
            if not isinstance(decision, dict) or any(decision.get(k) != v for k, v in expected.items()):
                raise Error("BATCH_DECISION_MISMATCH", key)
            updated = dict(state, decisions=state.get("decisions", []) + [decision])
            checked_state(data, updated, root, wl)
            if read(path) != data or read(target) != state:
                raise Error("PREVIEW_CHANGED", key)
            atomic(target, updated, replace=True)
        return dict(scope=scope, coverage=dict(applied=apply), records=[], diagnostics=[], decision=expected)


def unit_basis(state, wl, uid, text, *, raw=False):
    """A unit switches as a whole. Appended audit notes cannot change its archive."""
    basis = state.get("task_basis", {})
    unit = next((u for u in basis.get("units", []) if (u["workline"], u["unit"]) == (wl, uid)), None)
    if unit is None:
        if text and re.search(r"^任务依据 · N2D-", text, re.M):
            raise Error("BASIS_INCOMPLETE", f"{wl}/{uid}")
        return None
    if unit["checksum"] != _snapshot({k:v for k,v in unit.items() if k != "checksum"}):
        raise Error("BASIS_INCOMPLETE", f"{wl}/{uid}")
    size = int(unit["length"])
    if (text is None or len(text) < size or _snapshot(text[:size]) != unit["archive"]
            or re.search(r"^(?:### N2D-|复算输入 · |\| N2D-.*? \| 对象 \|)", text[size:], re.M)):
        raise Error("BASIS_ARCHIVE_CHANGED", f"{wl}/{uid}")
    facts = [basis["facts"][key] for key in unit["refs"]]
    # Only a scoped user decision can retire an independent commitment.
    # Do not delete its evidence or alter independently derived stage gates.
    if raw or not any(d["key"] == "task_obligation" for d in state.get("decisions", [])):
        return facts
    from production_decisions import decision_for
    def required(task, obj):
        scope = dict(project=state["production_project_id"], workline=wl, unit=uid,
                     task=task, object_id=obj["id"])
        if obj.get("instance_id"):
            scope["instance_id"] = obj["instance_id"]
        decision = decision_for(state["decisions"], "task_obligation", scope)
        return not (decision and decision["scope"] == scope and decision["value"] in ("exempt", "cancelled"))
    return [dict(f, objects=[o for o in f["objects"] if required(f["task"], o)])
            if f.get("objects") else f for f in facts]


def with_basis(state, wl, uid, text, facts):
    """Intern identical facts across units. Never copy a project or task log."""
    basis = state.get("task_basis", {})
    units = [u for u in basis.get("units", []) if (u["workline"], u["unit"]) != (wl, uid)]
    pool = dict(basis.get("facts", {}))
    refs = []
    for fact in facts:
        key = _snapshot(fact)
        pool[key] = fact
        if key not in refs:
            refs.append(key)
    item = dict(workline=wl, unit=uid, length=str(len(text)), archive=_snapshot(text), refs=refs)
    units.append(dict(item, checksum=_snapshot(item)))
    units.sort(key=lambda u: (u["workline"], u["unit"]))
    pool = {k:pool[k] for u in units for k in u["refs"]}
    return dict(state, task_basis=dict(units=units, facts=pool))


def publish_basis(path, state, candidate, ledger, old, updated, guard):
    """Use the existing recoverable publication; only changed files enter its manifest."""
    from production_records import _commit_pairs
    if state == candidate and old == updated:
        return
    data, root = load_config(path)
    checked_state(data, candidate)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        stage = Path(tmp) / "stage"
        stage.mkdir()
        names = []
        if old != updated:
            name = ledger.relative_to(root).as_posix()
            (stage / name).parent.mkdir(parents=True)
            atomic(stage / name, updated, markdown=True)
            names.append(name)
        names.append(data["state_file"])
        atomic(stage / names[-1], candidate)

        def verify(final=False):
            if not final:
                guard()
            if read(path) != data or read(root / names[-1]) != state or (
                    (ledger.read_bytes().decode("utf-8") if ledger.exists() else None) != (updated if final else old)):
                raise Error("PREVIEW_CHANGED", str(ledger))

        def confirm():
            if read(root / names[-1]) != candidate or ledger.read_bytes().decode("utf-8") != updated:
                raise Error("BASIS_READBACK_FAILED", str(ledger))
        _commit_pairs(path, stage, names, verify, confirm=confirm)


if __name__ == "__main__":
    import sys
    sys.modules["production_state"] = sys.modules[__name__]
    raise SystemExit(main())

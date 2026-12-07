"""Read-only project record queries over explicitly registered Markdown sources."""
import hashlib
import json
import re
from n2d_core import ConfigError, inside, load_config, read_json, script_path, select_part


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError("DUPLICATE_KEY", key)
        result[key] = value
    return result


def reject_constant(value):
    raise ConfigError("INVALID_JSON", value)


def reference_targets(ref, project, rows):
    """Resolve identity independently of revision; stale dependencies still matter."""
    if not isinstance(ref, dict):
        raise ConfigError("INVALID_REFERENCE", str(ref))
    if "scope" in ref:
        scope = ref["scope"]
        if not isinstance(scope, dict) or not scope.get("project") or not ref.get("artifact_id") or not ref.get("revision"):
            raise ConfigError("INVALID_REFERENCE", str(ref))
        if scope["project"] != project:
            return [], "UNRESOLVED_REFERENCE"
        candidates = [r for r in rows if
                      ("workline" not in scope or r["scope"]["workline"] == scope["workline"])
                      and ("record_id" not in ref or r["id"] == ref["record_id"])]
    else:
        candidates = [r for r in rows if r["scope"]["workline"] == ref["workline"] and r["id"] == ref["id"]]
    targets = [r for r in candidates if
               ref.get("artifact_id", r["source_locator"]["artifact_id"]) == r["source_locator"]["artifact_id"]]
    if not targets:
        return [], "REFERENCE_ARTIFACT_MISMATCH" if candidates and "record_id" in ref else "UNRESOLVED_REFERENCE"
    if len({r["scope"]["workline"] for r in targets}) > 1:
        return [], "AMBIGUOUS_REFERENCE"
    return targets, None


def records(config, workline):
    data, root = load_config(config)
    part = select_part(data, "production")
    state = read_json(inside(root, part["state_path"]))
    if state.get("project_id") != data["project_id"] or state.get("part") != "production":
        raise ConfigError("STATE_SCOPE_MISMATCH", workline)
    result, diagnostics, seen = [], [], set()
    if not workline.strip():
        raise ConfigError("MISSING_FIELD", "workline")
    for artifact in state.get("artifacts", []):
        shared = artifact.get("shared_with", [])
        if not isinstance(shared, list) or any(not isinstance(v, str) for v in shared):
            raise ConfigError("INVALID_SHARED_SCOPE", str(artifact.get("artifact_id")))
        if artifact.get("workline") != workline and workline not in shared:
            continue
        if artifact.get("kind") not in ("asset_inventory", "asset_supplement", "storyboard", "generation_segments", "reference_plan", "audio_editing_plan"):
            continue
        path = inside(root, artifact["path"])
        raw = path.read_bytes()
        source = raw.decode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        # Only explicit record anchors followed by a JSON fence are indexed.
        pattern = r"(?m)^<!-- N2D-RECORD: ([A-Za-z0-9_.-]+) -->[ \t]*\n[ \t]*\n?\x60\x60\x60json[ \t]*\n([\s\S]*?)^\x60\x60\x60[ \t]*$"
        matches = list(re.finditer(pattern, source))
        # Ignore examples nested inside other fenced blocks.
        visible, fence = set(), None
        for i, line in enumerate(source.splitlines(), 1):
            token = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
            if fence is None:
                visible.add(i)
                if token:
                    fence = token[1]
            elif token and token[1][0] == fence[0] and len(token[1]) >= len(fence) and not token[2].strip():
                fence = None
        matches = [m for m in matches if source.count("\n", 0, m.start()) + 1 in visible]
        anchors = [i for i, line in enumerate(source.splitlines(), 1) if i in visible and line.startswith("<!-- N2D-RECORD:")]
        if len(anchors) != len(matches):
            diagnostics.append({"code": "MALFORMED_RECORD", "path": artifact["path"]})
        if not matches:
            diagnostics.append({"code": "UNINDEXED_SOURCE", "path": artifact["path"]})
        for match in matches:
            payload = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
            if not isinstance(payload, dict) or payload.get("id") != match[1] or payload.get("kind") not in ("asset", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link"):
                raise ConfigError("INVALID_RECORD", match[1])
            key = (artifact["workline"], payload["id"])
            if key in seen:
                raise ConfigError("DUPLICATE_RECORD", str(key))
            seen.add(key)
            result.append({"id": payload["id"], "kind": payload["kind"],
                "scope": {"project": data["project_id"], "workline": artifact["workline"]},
                "access": {"requested_workline": workline, "shared": artifact["workline"] != workline},
                "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                                   "line": source.count("\n", 0, match.start()) + 1},
                "version": {"revision": artifact["revision"], "sha256": digest}, "payload": payload})
    relation_roles = {"uses", "derived_from", "represents", "covers", "continues"}
    dependency_edges = {}
    for row in result:
        owner = (row["scope"]["workline"], row["id"])
        dependency_edges.setdefault(owner, set())
        relations = row["payload"].get("relations", [])
        if not isinstance(relations, list):
            raise ConfigError("INVALID_RELATIONS", row["id"])
        for relation in relations:
            if not isinstance(relation, dict) or relation.get("role") not in relation_roles or not isinstance(relation.get("to"), dict):
                raise ConfigError("INVALID_RELATION", row["id"])
        refs = list(row["payload"].get("uses", []))
        refs.extend(relation["to"] for relation in relations if relation.get("role") in {"uses", "derived_from"})
        for ref in refs:
            targets, error = reference_targets(ref, data["project_id"], result)
            if error:
                diagnostics.append({"code": error, "id": row["id"], "ref": ref})
                continue
            for target in targets:
                if ref.get("revision") != target["version"]["revision"] or ("sha256" in ref and ref["sha256"] != target["version"]["sha256"]):
                    diagnostics.append({"code": "STALE_REFERENCE", "id": row["id"], "ref": ref})
                if any(relation.get("role") == "derived_from" and relation.get("to") is ref for relation in relations):
                    dependency_edges[owner].add((target["scope"]["workline"], target["id"]))
            if "selector" in ref:
                diagnostics.append({"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": row["id"], "ref": ref})
    active, complete = set(), set()
    def visit(node):
        if node in active:
            return True
        if node in complete:
            return False
        active.add(node)
        cyclic = any(visit(target) for target in dependency_edges.get(node, set()))
        active.remove(node)
        complete.add(node)
        return cyclic
    if any(visit(node) for node in dependency_edges if node not in complete):
        diagnostics.append({"code": "DEPENDENCY_CYCLE", "detail": "Build/reference dependency graph contains a cycle"})
    if not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS"})
    return data, root, result, diagnostics


def query(config, workline, kind, key=None, at=None):
    data, root, rows, diagnostics = records(config, workline)
    if kind not in ("asset", "alias", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "required_assets"):
        raise ConfigError("INVALID_QUERY_KIND", kind)
    if kind == "alias":
        if not key:
            raise ConfigError("MISSING_FIELD", "alias")
        selected = [r for r in rows if r["kind"] == "asset" and key in r["payload"].get("aliases", [])]
    elif kind == "required_assets":
        if not at:
            raise ConfigError("MISSING_FIELD", "scene reference")
        selected = [r for r in rows if r["kind"] == "asset" and at in r["payload"].get("scene_refs", [])]
        diagnostics.append({"code": "SCENE_COVERAGE_UNVERIFIED", "detail": "Only explicit scene mappings returned"})
    else:
        selected = [r for r in rows if r["kind"] == kind and (key is None or r["id"] == key or
                    (kind == "variant" and r["payload"].get("asset_ref") == key))]
    if not selected:
        diagnostics.append({"code": "NO_INDEXED_MATCH"})
    if kind in ("asset", "alias") and key and len(selected) > 1:
        diagnostics.append({"code": "AMBIGUOUS_MATCH"})
    return {"scope": {"project": data["project_id"], "workline": workline},
            "records": selected, "diagnostics": diagnostics, "coverage": {"indexed_records": len(rows), "matched": len(selected)}}


def context(config, workline):
    data, root, rows, diagnostics = records(config, workline)
    path = script_path(root, data)
    raw = path.read_bytes()
    return {"scope": {"project": data["project_id"], "workline": workline},
            "script": {"path": str(path), "revision": data["inputs"]["script_ref"]["revision"],
                       "sha256": hashlib.sha256(raw).hexdigest(), "content": raw.decode("utf-8")},
            "records": rows, "diagnostics": diagnostics, "coverage": {"indexed_records": len(rows)}}


def affected(config, workline, artifact_id, revision, sha256, record_id=None, source_workline=None):
    data, root, rows, diagnostics = records(config, workline)
    candidates = [r for r in rows if r["source_locator"]["artifact_id"] == artifact_id
                  and (source_workline is None or r["scope"]["workline"] == source_workline)]
    if record_id is not None:
        candidates = [r for r in candidates if r["id"] == record_id]
        diagnostics.append({"code": "SELECTOR_SCOPE_DECLARED", "detail": "Caller-selected record; other source changes not verified"})
    changed = [r for r in candidates if r["version"] != {"revision": revision, "sha256": sha256}]
    if not candidates:
        diagnostics.append({"code": "NO_INDEXED_MATCH"})
    # Follow only explicit scoped dependencies, never infer semantic impact.
    keys = {(r["scope"]["workline"], r["id"]) for r in changed}
    pending = True
    while pending:
        pending = False
        for row in rows:
            key = (row["scope"]["workline"], row["id"])
            if key in keys:
                continue
            refs = list(row["payload"].get("uses", []))
            refs.extend(relation["to"] for relation in row["payload"].get("relations", [])
                        if relation.get("role") in {"uses", "derived_from"})
            if any((target["scope"]["workline"], target["id"]) in keys
                   for ref in refs for target in reference_targets(ref, data["project_id"], rows)[0]):
                keys.add(key)
                changed.append(row)
                pending = True
    diagnostics.append({"code": "DEPENDENCY_COVERAGE_UNVERIFIED", "detail": "Explicit dependencies only; no automatic invalidation"})
    return {"scope": {"project": data["project_id"], "workline": workline},
            "records": changed, "diagnostics": diagnostics, "coverage": {"indexed_records": len(rows), "matched": len(changed)}}

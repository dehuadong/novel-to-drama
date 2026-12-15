"""Read-only project record queries over explicitly registered Markdown sources."""
import hashlib
import json
import re
from production_state import ConfigError, inside, load_config, read_json, read_script, checked_state


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError("DUPLICATE_KEY", key)
        result[key] = value
    return result


def reject_constant(value):
    raise ConfigError("INVALID_JSON", value)


def is_script_ref(ref, project):
    return (isinstance(ref, dict) and ref.get("scope") == {"project": project}
            and ref.get("artifact_id") == "script-input"
            and ref.get("record_id", "SCRIPT") == "SCRIPT")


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
        raise ConfigError("INVALID_REFERENCE", "canonical Ref scope, artifact_id and revision required")
    targets = [r for r in candidates if
               ref.get("artifact_id", r["source_locator"]["artifact_id"]) == r["source_locator"]["artifact_id"]]
    if not targets:
        return [], "REFERENCE_ARTIFACT_MISMATCH" if candidates and "record_id" in ref else "UNRESOLVED_REFERENCE"
    if len({r["scope"]["workline"] for r in targets}) > 1:
        return [], "AMBIGUOUS_REFERENCE"
    return targets, None


def shared_with(artifact):
    lines = artifact.get("shared_with", [])
    if not isinstance(lines, list) or any(not isinstance(v, str) or not v.strip() for v in lines):
        raise ConfigError("INVALID_SHARED_SCOPE", str(artifact.get("artifact_id")))
    return lines


def _edge_allowed(row, target, declared, grants):
    owner = row["scope"]["workline"]
    target_line = target["scope"]["workline"]
    if owner == target_line:
        return True
    if declared is not True:
        return False
    # The querying workline need not own the referencing row. A grant to a
    # third-party viewer must never authorize an edge between two other lines.
    if grants is not None:
        key = (target_line, target["source_locator"]["artifact_id"])
        return owner in grants.get(key, ())
    access = target.get("access", {})
    return access.get("requested_workline") == owner and access.get("shared") is True


def parse_record_matches(source):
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
    return matches, len(anchors) != len(matches)

def read_review_evidence(root, artifact):
    if artifact.get("kind") != "professional_review" or artifact.get("phase_anchor") != "N2D-P11":
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "artifact kind or phase")
    raw = inside(root, artifact["path"]).read_bytes()
    matches, malformed = parse_record_matches(raw.decode("utf-8"))
    if malformed or len(matches) != 1:
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "expected one formal record")
    match = matches[0]
    p = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
    fields = ("id", "kind", "instance_id", "task_id", "definition_version", "mode",
              "range", "locator", "script_revision", "script_sha256", "conclusion")
    if (not isinstance(p, dict) or any(not isinstance(p.get(k), str) or not p[k].strip() for k in fields)
            or p["id"] != match[1] or p["kind"] != "professional_review"
            or p["mode"] not in ("diagnosis", "review")
            or not re.fullmatch(r"N2D-P11-(ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-T0[23]", p["task_id"])
            or p["task_id"].rsplit("-", 1)[-1] != ("T02" if p["mode"] == "diagnosis" else "T03")
            or not re.fullmatch(r"[0-9a-f]{64}", p["script_sha256"])
            or "uses" in p or "relations" in p):
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "record identity or fields")
    refs = p.get("source_refs")
    if not isinstance(refs, list) or not refs:
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "source_refs")
    seen = set()
    for ref in refs:
        if (not isinstance(ref, dict) or set(ref) != {"artifact_id", "revision", "sha256"}
                or any(not isinstance(v, str) or not v.strip() for v in ref.values())
                or not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]) or ref["artifact_id"] in seen):
            raise ConfigError("INVALID_REVIEW_EVIDENCE", "source_refs")
        seen.add(ref["artifact_id"])
    findings = p.get("findings")
    if not isinstance(findings, list) or any(
            not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k].strip()
            for k in ("locator", "criterion", "evidence", "finding", "responsibility")) for item in findings):
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "findings")
    return p, raw, match.start()


def review_records(config, workline):
    data, root = load_config(config)
    state = read_json(inside(root, data["state_file"]))
    checked_state(data, state, root)
    if not workline.strip() or workline == "shared":
        raise ConfigError("INVALID_WORKLINE", workline)
    rows, diagnostics, seen = [], [], set()
    for artifact in state["artifacts"]:
        if artifact.get("workline") != workline or artifact.get("kind") != "professional_review":
            continue
        try:
            p, raw, offset = read_review_evidence(root, artifact)
            if p["id"] in seen:
                raise ConfigError("DUPLICATE_RECORD", p["id"])
            seen.add(p["id"])
            rows.append({"id": p["id"], "kind": p["kind"],
                         "scope": {"project": data["production_project_id"], "workline": workline},
                         "access": {"requested_workline": workline, "shared": False},
                         "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                                            "line": raw.decode("utf-8").count("\\n", 0, offset) + 1},
                         "version": {"revision": artifact["revision"], "sha256": hashlib.sha256(raw).hexdigest()},
                         "payload": p})
        except (ConfigError, ValueError, OSError) as exc:
            diagnostics.append({"code": "INVALID_REVIEW_EVIDENCE", "path": artifact["path"], "detail": str(exc)})
    return data, root, rows, diagnostics


def records(config, workline, *, grants=None):
    data, root = load_config(config)
    state = read_json(inside(root, data["state_file"]))
    checked_state(data, state, root)
    result, diagnostics, seen = [], [], set()
    if not workline.strip():
        raise ConfigError("MISSING_FIELD", "workline")
    if workline == "shared":
        raise ConfigError("INVALID_WORKLINE", workline)
    if grants is None:
        grants = {}
    for artifact in state.get("artifacts", []):
        shared = shared_with(artifact)
        if artifact.get("workline") != workline and workline not in shared:
            continue
        if artifact.get("kind") not in ("asset_inventory", "asset_supplement", "storyboard", "generation_segments", "reference_plan", "audio_editing_plan"):
            continue
        key = (artifact["workline"], artifact["artifact_id"])
        if key in grants and grants[key] != shared:
            raise ConfigError("INVALID_SHARED_SCOPE", str(key))
        grants[key] = shared
        path = inside(root, artifact["path"])
        raw = path.read_bytes()
        source = raw.decode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        matches, malformed = parse_record_matches(source)
        if malformed:
            diagnostics.append({"code": "MALFORMED_RECORD", "path": artifact["path"]})
        if not matches:
            diagnostics.append({"code": "UNINDEXED_SOURCE", "path": artifact["path"]})
        for match in matches:
            payload = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
            if not isinstance(payload, dict) or payload.get("id") != match[1] or payload.get("kind") not in ("asset", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"):
                raise ConfigError("INVALID_RECORD", match[1])
            # Validate only the minimum identity/source fields established by ME05-D1.
            # Optional creative details remain open and are not inferred here.
            required = {
                "voice_profile": {"character_ref": str},
                "utterance": {"script_locator": dict, "speaker_ref": str, "original_text": str},
                "sound_event": {"source_ref": str, "interval": dict},
                "edit_link": {"from_span": str, "to_span": str},
            }.get(payload["kind"], {})
            for field, expected_type in required.items():
                value = payload.get(field)
                if not isinstance(value, expected_type) or (expected_type is str and not value.strip()):
                    raise ConfigError("INVALID_RECORD", f"{match[1]}: missing or invalid {field}")
            if payload["kind"] == "bgm_cue":
                from production_audio import validate_cue
                errors = validate_cue(payload)
                if errors:
                    raise ConfigError("INVALID_RECORD", f"{match[1]}: {', '.join(errors)}")
            key = (artifact["workline"], payload["id"])
            if key in seen:
                raise ConfigError("DUPLICATE_RECORD", str(key))
            seen.add(key)
            result.append({"id": payload["id"], "kind": payload["kind"],
                "scope": {"project": data["production_project_id"], "workline": artifact["workline"]},
                "access": {"requested_workline": workline, "shared": artifact["workline"] != workline},
                "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                                   "line": source.count("\n", 0, match.start()) + 1},
                "version": {"revision": artifact["revision"], "sha256": digest}, "payload": payload})
    for row in result:
        for ref, declared in _declared_refs(row):
            if is_script_ref(ref, data["production_project_id"]):
                continue
            targets, error = reference_targets(ref, data["production_project_id"], result)
            if error:
                diagnostics.append({"code": error, "id": row["id"], "ref": ref})
                continue
            if any(not _edge_allowed(row, target, declared, grants) for target in targets):
                diagnostics.append({"code": "CROSS_WORKLINE_REFERENCE", "id": row["id"], "ref": ref})
                continue
            if any(any(ref[k] != target["version"][k] for k in ("revision", "sha256") if k in ref)
                   for target in targets):
                diagnostics.append({"code": "STALE_REFERENCE", "id": row["id"], "ref": ref})
            if "selector" in ref:
                diagnostics.append({"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": row["id"], "ref": ref})
    if not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS"})
    return data, root, result, diagnostics


def query(config, workline, kind, key=None, at=None):
    data, root, rows, diagnostics = (review_records(config, workline) if kind == "professional_review" else records(config, workline))
    if kind not in ("asset", "alias", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue", "professional_review", "required_assets"):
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
    return {"scope": {"project": data["production_project_id"], "workline": workline},
            "records": selected, "diagnostics": diagnostics, "coverage": {"indexed_records": len(rows), "matched": len(selected)}}


def context(config, workline):
    data, root, rows, diagnostics = records(config, workline)
    return {"scope": {"project": data["production_project_id"], "workline": workline},
            "script": read_script(root, data),
            "records": rows, "diagnostics": diagnostics, "coverage": {"indexed_records": len(rows)}}


def build_refs(row):
    """Read existing explicit references; sound links are not implicit build edges."""
    payload = row["payload"]
    refs = list(payload.get("uses", []))
    if row["kind"] == "generation_segment":
        segment = payload.get("segment", payload)
        if isinstance(segment, dict):
            refs.extend(segment[k] for k in ("entry_state_ref", "exit_state_ref", "reference_plan_ref")
                        if isinstance(segment.get(k), dict))
            refs.extend(item["ref"] for item in segment.get("reference_plan", [])
                        if isinstance(item, dict) and isinstance(item.get("ref"), dict))
    return refs


def _declared_refs(row):
    """Keep query diagnostics and impact traversal on the same build declarations."""
    refs = [(ref, isinstance(ref, dict) and ref.get("shared") is True) for ref in build_refs(row)]
    relations = row["payload"].get("relations", [])
    if not isinstance(relations, list):
        raise ConfigError("INVALID_RELATIONS", row["id"])
    for relation in relations:
        if not isinstance(relation, dict) or relation.get("role") not in (
                "fact_reference", "build_dependency", "review_baseline", "narrative_continuity"):
            raise ConfigError("INVALID_RELATION_ROLE", row["id"])
        if relation["role"] == "build_dependency":
            ref = relation.get("to")
            declared = ref.get("shared") if isinstance(ref, dict) else None
            if "shared" in relation:
                declared = relation["shared"] is True and (not isinstance(ref, dict)
                                                           or ref.get("shared", True) is True)
            refs.append((ref, declared))
    return refs


def build_graph(rows, project, diagnostics, edge_selectors=None, *, grants=None):
    """Only explicit build dependencies participate in cycle detection."""
    def key(row):
        return row["scope"]["workline"], row["id"]
    graph = {key(row): set() for row in rows}
    for row in rows:
        for ref, shared in _declared_refs(row):
            if is_script_ref(ref, project):
                continue
            targets, error = reference_targets(ref, project, rows)
            if error:
                diagnostics.append({"code": error, "id": row["id"], "ref": ref})
            for target in targets:
                if not _edge_allowed(row, target, shared, grants):
                    diagnostic = {"code": "CROSS_WORKLINE_REFERENCE", "id": row["id"], "ref": ref}
                    if diagnostic not in diagnostics:
                        diagnostics.append(diagnostic)
                    continue
                graph[key(row)].add(key(target))
                if edge_selectors is not None:
                    edge_selectors.setdefault((key(row), key(target)), []).append(ref.get("selector"))
    # Kahn elimination: remaining nodes include cycles and their consumers.
    remaining = {k: set(v) for k, v in graph.items()}
    ready = [k for k, v in remaining.items() if not v]
    while ready:
        node = ready.pop()
        del remaining[node]
        for k, deps in remaining.items():
            if node in deps:
                deps.remove(node)
                if not deps:
                    ready.append(k)
    if remaining:
        raise ConfigError("BUILD_DEPENDENCY_CYCLE", str(sorted(remaining)))
    return graph


def selector_overlap(change, selectors):
    """Only explicit field paths can prove disjointness; unknown forms stay conservative."""
    def field(value):
        if not isinstance(value, dict) or value.get("kind") != "field":
            return None
        path = value.get("path")
        if not isinstance(path, list) or not path or any(not isinstance(p, str) or not p for p in path):
            return None
        return tuple(path)
    changed = field(change)
    if changed is None or not selectors:
        return True
    for selector in selectors:
        used = field(selector)
        if used is None or changed[:len(used)] == used or used[:len(changed)] == changed:
            return True
    return False


def affected(config, workline, artifact_id, revision, sha256, record_id=None, source_workline=None,
             package=None, selector=None):
    grants = {}
    data, root, rows, diagnostics = records(config, workline, grants=grants)
    candidates = [r for r in rows if r["source_locator"]["artifact_id"] == artifact_id
                  and (source_workline is None or r["scope"]["workline"] == source_workline)]
    if record_id is not None:
        candidates = [r for r in candidates if r["id"] == record_id]
        diagnostics.append({"code": "SELECTOR_SCOPE_DECLARED", "detail": "Caller-selected record; other source changes not verified"})
    changed = [r for r in candidates if r["version"] != {"revision": revision, "sha256": sha256}]
    if artifact_id == "script-input" and source_workline is None and record_id in (None, "SCRIPT"):
        try:
            current = read_script(root, data)
        except ConfigError as exc:
            diagnostics.append({"code": "SCRIPT_SOURCE_UNVERIFIED", "detail": exc.code})
        else:
            if (revision, sha256) != (current["revision"], current["sha256"]):
                diagnostics.append({"code": "SCRIPT_SOURCE_VERSION_MISMATCH"})
            else:
                registered = False
                for row in rows:
                    refs = build_refs(row) + [rel.get("to") for rel in row["payload"].get("relations", [])
                                              if rel.get("role") == "build_dependency"]
                    refs = [ref for ref in refs if is_script_ref(ref, data["production_project_id"])]
                    registered = registered or bool(refs)
                    if any(not ref.get("revision") or not ref.get("sha256") for ref in refs):
                        diagnostics.append({"code": "SCRIPT_BASELINE_UNVERIFIED", "id": row["id"]})
                    if any(ref.get("revision") and ref.get("sha256") and
                           (ref["revision"], ref["sha256"]) != (revision, sha256) for ref in refs):
                        if row not in changed:
                            changed.append(row)
                if not registered:
                    diagnostics.append({"code": "SCRIPT_DEPENDENCY_COVERAGE_UNVERIFIED"})
    elif not candidates:
        diagnostics.append({"code": "NO_INDEXED_MATCH"})
    edge_selectors = {}
    graph = build_graph(rows, data["production_project_id"], diagnostics, edge_selectors, grants=grants)
    direct_keys = {(r["scope"]["workline"], r["id"]) for r in changed}
    if selector is not None:
        diagnostics.append({"code": "SELECTOR_SCOPE_DECLARED", "detail": "Caller-declared field change; not a verified source diff"})
    # Follow only explicit scoped dependencies, never infer semantic impact.
    keys = {(r["scope"]["workline"], r["id"]) for r in changed}
    pending = True
    while pending:
        pending = False
        for row in rows:
            key = (row["scope"]["workline"], row["id"])
            if key in keys:
                continue
            if any(target not in direct_keys or selector_overlap(selector, edge_selectors.get((key, target), []))
                   for target in graph[key] & keys):
                keys.add(key)
                changed.append(row)
                pending = True
    diagnostics.append({"code": "DEPENDENCY_COVERAGE_UNVERIFIED", "detail": "Explicit dependencies only; no automatic invalidation"})
    result = {"scope": {"project": data["production_project_id"], "workline": workline},
              "records": changed, "diagnostics": diagnostics,
              "coverage": {"indexed_records": len(rows), "matched": len(changed)}}
    if package is not None:
        if not isinstance(package, dict) or package.get("scope") != result["scope"]:
            raise ConfigError("REFERENCE_SCOPE_MISMATCH", "package scope")
        batches = package.get("ordered_batches")
        if not isinstance(batches, list):
            raise ConfigError("INVALID_PACKAGE_BATCHES", "ordered_batches")
        affected_batches = []
        seen_batches = set()
        for batch in batches:
            if not isinstance(batch, dict) or not isinstance(batch.get("id"), str):
                raise ConfigError("INVALID_PACKAGE_BATCHES", "batch identity")
            if not batch["id"].strip() or batch["id"] in seen_batches:
                raise ConfigError("INVALID_PACKAGE_BATCHES", "empty or duplicate batch identity")
            seen_batches.add(batch["id"])
            items = batch.get("artifact_refs", [])
            if not isinstance(items, list):
                raise ConfigError("INVALID_ARTIFACT_REFS", batch["id"])
            targets = set()
            matched = False
            for item in items:
                if not isinstance(item, dict) or not isinstance(item.get("ref"), dict):
                    raise ConfigError("INVALID_REFERENCE", batch["id"])
                resolved, error = reference_targets(item["ref"], data["production_project_id"], rows)
                if error:
                    diagnostics.append({"code": error, "batch_id": batch["id"], "ref": item["ref"]})
                covers = item.get("covers_target_ids", [])
                if not isinstance(covers, list) or any(not isinstance(t, str) or not t.strip() for t in covers):
                    raise ConfigError("INVALID_TARGET_SOURCE_MAPPING", batch["id"])
                if any(row["access"]["shared"] for row in resolved) and item.get("shared") is not True:
                    diagnostics.append({"code": "CROSS_WORKLINE_REFERENCE", "batch_id": batch["id"]})
                    continue
                if any((row["scope"]["workline"], row["id"]) in keys for row in resolved):
                    matched = True
                    targets.update(covers)
            if matched:
                affected_batches.append({"id": batch["id"], "target_ids": sorted(targets)})
        result["affected_batches"] = affected_batches
        result["coverage"]["affected_batches"] = len(affected_batches)
    return result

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


def read_review_evidence(root, artifact):
    from production_records import read_pair
    if artifact.get("kind") != "professional_review" or artifact.get("phase_anchor") != "N2D-P11":
        raise ConfigError("INVALID_REVIEW_EVIDENCE", "artifact kind or phase")
    source, obj = read_pair(root, artifact)
    items = [{"id": item["id"], "kind": item["kind"], **item["data"]} for item in obj["records"]]
    return items, source.encode(), 0


def review_records(config, workline):
    data, root, rows, diagnostics = records(config, workline, include_reviews=True)
    return data, root, [r for r in rows if r["kind"] == "professional_review"], diagnostics


def records(config, workline, *, grants=None, include_reviews=False, state_override=None, check_panels=False):
    from production_records import read_pair, locator_text, workline as check_workline, validate_links
    check_workline(workline)
    data, root = load_config(config)
    if data["scope"].get("workline") not in (None,workline):
        raise ConfigError("PROJECT_SCOPE_MISMATCH",workline)
    state = checked_state(data, state_override if state_override is not None else
                          read_json(inside(root, data["state_file"])), root, workline)
    result, diagnostics, seen = [], [], set()
    if grants is None:
        grants = {}
    for artifact in state["artifacts"]:
        shared = shared_with(artifact)
        if artifact["workline"] != workline and workline not in shared:
            continue
        if artifact["kind"] == "professional_review" and not include_reviews:
            continue
        grants[(artifact["workline"], artifact["artifact_id"])] = shared
        source, obj = read_pair(root, artifact)
        for item in obj["records"]:
            key = (artifact["workline"], item["id"])
            if key in seen:
                raise ConfigError("DUPLICATE_RECORD", str(key))
            seen.add(key)
            _, line = locator_text(source, item["locator"])
            payload = {"id": item["id"], "kind": item["kind"], "uses": item["uses"], **item["data"]}
            result.append({"id": item["id"], "kind": item["kind"],
                "scope": {"project": data["production_project_id"], "workline": artifact["workline"]},
                "access": {"requested_workline": workline, "shared": artifact["workline"] != workline},
                "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                                   "record_path": artifact["record_path"], "record_id": item["id"],
                                   "locator": item["locator"], "line": line},
                "version": {"revision": artifact["revision"], "sha256": artifact["sha256"]},
                "record_sha256": artifact["record_sha256"], "payload": payload})
    # Keep stale edges in impact traversal, but never use them as current evidence.
    current = {(r["scope"]["workline"], r["id"]): set() for r in result} if check_panels else None
    invalid = set()
    for row in result:
        key = (row["scope"]["workline"], row["id"])
        for ref, declared in _declared_refs(row):
            if is_script_ref(ref, data["production_project_id"]):
                continue
            targets, error = reference_targets(ref, data["production_project_id"], result)
            if error:
                invalid.add(key)
                diagnostics.append({"code": error, "id": row["id"], "ref": ref})
                continue
            if any(not _edge_allowed(row, target, declared, grants) for target in targets):
                invalid.add(key)
                diagnostics.append({"code": "CROSS_WORKLINE_REFERENCE", "id": row["id"], "ref": ref})
                continue
            if any(any(ref[k] != target["version"][k] for k in ("revision", "sha256") if k in ref)
                   for target in targets):
                invalid.add(key)
                diagnostics.append({"code": "STALE_REFERENCE", "id": row["id"], "ref": ref})
            elif current is not None:
                if ref["scope"].get("workline") and ref.get("record_id"):
                    current[key].add((ref["scope"]["workline"], ref["record_id"]))
                else:
                    invalid.add(key)
            if "selector" in ref:
                diagnostics.append({"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": row["id"], "ref": ref})
    validate_links(result, workline, grants, diagnostics)
    if current is not None:
        _panel_dependencies(result, workline, current, invalid, diagnostics)
    if not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS"})
    return data, root, result, diagnostics


def query(config, workline, kind, key=None, at=None):
    data, root, rows, diagnostics = (review_records(config, workline) if kind == "professional_review" else records(config, workline))
    if kind not in ("asset", "alias", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue", "professional_review", "required_assets", "inventory", "style", "panel", "previs_prompt", "soundscape", "delivery_manifest", "delivery_review"):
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
                    (kind == "variant" and r["payload"].get("parent_asset_ref", {}).get("record_id") == key))]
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
    # Structured dependencies belong to their owning record; avoid importing
    # identity/back-reference fields (e.g. wiring.segment_ref) as build cycles.
    fields = {"asset":("source_refs",),"variant":("source_refs","parent_asset_ref"),
              "image_target":("source_refs","asset_ref"),"storyboard":("style_ref",),
              "generation_segment":("style_ref","voice_refs","sound_refs"),
              "reference_plan":(),"previs_prompt":("style_ref","segment_ref"),
              "soundscape":("style_ref",),"voice_profile":("script_ref","character_ref","parent_voice_ref","source_refs"),
              "utterance":("script_ref","speaker_ref","voice_profile_ref","sound_event_ref"),
              "edit_link":("sound_event_ref",),"bgm_cue":("sound_event_ref",),
              "delivery_manifest":("artifact_refs",),"delivery_review":("manifest_ref",)}
    for key in fields.get(row["kind"],()):
        value=payload.get(key)
        for item in value if isinstance(value,list) else [value]:
            if isinstance(item,dict) and "artifact_id" in item:
                refs.append(item)
    if row["kind"] == "image_target" and isinstance(payload.get("white_block"), dict):
        white = payload["white_block"]
        refs.extend(r for r in [white.get("scene_ref"), white.get("base_white_ref"), *white.get("prop_refs", [])]
                    if isinstance(r, dict))
        refs.extend(item["identity_ref"] for item in white.get("occupants", [])
                    if isinstance(item, dict) and isinstance(item.get("identity_ref"), dict))
    if row["kind"] == "reference_plan":
        refs.extend(item["ref"] for item in payload.get("reference_plan",[]) if isinstance(item,dict) and isinstance(item.get("ref"),dict))
    if row["kind"] == "generation_segment":
        segment = payload.get("segment", payload)
        if isinstance(segment, dict):
            refs.extend(segment[k] for k in ("entry_state_ref", "exit_state_ref", "reference_plan_ref")
                        if isinstance(segment.get(k), dict))
            refs.extend(item["ref"] for item in segment.get("reference_plan", [])
                        if isinstance(item, dict) and isinstance(item.get("ref"), dict))
    return list({json.dumps(r,sort_keys=True,ensure_ascii=False):r for r in refs}.values())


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


def _panel_dependencies(rows, workline, current, invalid, diagnostics):
    """Require each owned panel to reach the registered board containing its shot."""
    boards = {}
    reachable = set()
    for row in rows:
        if row["kind"] == "storyboard" and row["scope"]["workline"] == workline:
            for shot in row["payload"]["ordered_shots"]:
                boards.setdefault(shot["shot_id"], []).append(row)
    for row in rows:
        if row["kind"] != "panel" or row["scope"]["workline"] != workline:
            continue
        panel = row["payload"]
        candidates = boards.get(panel["shot_ref"], [])
        pending = [(workline, row["id"])]
        seen = set()
        while pending:
            node = pending.pop()
            if node not in seen:
                seen.add(node)
                pending.extend(current[node] - seen)
        reachable.update(seen)
        if len(candidates) == 1 and (workline, candidates[0]["id"]) in seen:
            continue
        bad = bool(seen & invalid) or len(candidates) != 1
        code = "PANEL_STORYBOARD_DEPENDENCY_INVALID" if bad else "PANEL_STORYBOARD_DEPENDENCY_MISSING"
        diagnostics.append({
            "code": code, "gate_id": code, "status": "FAIL", "id": row["id"],
            "field": "uses / relations.build_dependency",
            "actual": {"current_dependencies": sorted(current[(workline, row["id"])]),
                       "invalid_at": sorted(seen & invalid)},
            "limit": "可沿有效构建依赖追到包含该镜头的唯一同线同场分镜源稿当前版本",
            "evidence": {**row["scope"], **row["source_locator"], **row["version"],
                         "panel_id": panel["panel_id"], "shot_ref": panel["shot_ref"],
                         "boards": [{"scene_id": b["payload"]["scene_id"], **b["source_locator"],
                                     **b["version"]} for b in candidates]},
            "reason": "引用无效或源稿无法唯一确定" if bad else "面板缺少到对应源稿的构建依赖",
            "responsible_owner": "storyboard-development",
            "requirement_source": "storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08",
            "required_method": "核对逐格来源，按授权修正依赖，复验原面板、重算影响并复核相邻连续性后返回原任务。"
        })
    _check_cycles({key: current[key] for key in reachable})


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
    _check_cycles(graph)
    return graph


def _check_cycles(graph):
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
    data, root, rows, diagnostics = records(config, workline, grants=grants, check_panels=True)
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


def publication_impact(old_config, old, candidate_config, new, changed):
    """Reverse closure over registered file and record edges from both generations."""
    from collections import defaultdict
    consumers = defaultdict(set)
    for config, state in ((old_config, old), (candidate_config, new)):
        artifacts = {(a["workline"], a["artifact_id"]): a for a in state["artifacts"]}
        for owner, artifact in artifacts.items():
            for dep in artifact.get("depends_on", []):
                name = dep if isinstance(dep, str) else dep["artifact_id"]
                local = (owner[0], name)
                if local in artifacts:
                    consumers[local].add(owner)
                    continue
                matches = [key for key, source in artifacts.items() if key[1] == name
                           and isinstance(dep, dict) and dep.get("shared") is True
                           and owner[0] in shared_with(source)]
                if len(matches) != 1:
                    raise ConfigError("UNAUTHORIZED_REFERENCE", str((owner, name)))
                consumers[matches[0]].add(owner)

        for line in sorted({key[0] for key in artifacts}):
            grants = {}
            data, _, rows, _ = records(config, line, grants=grants, include_reviews=True,
                                       state_override=state)
            diagnostics = []
            edges = build_graph(rows, data["production_project_id"], diagnostics, grants=grants)
            files = {(row["scope"]["workline"], row["id"]):
                     (row["scope"]["workline"], row["source_locator"]["artifact_id"]) for row in rows}
            # Each consumer's own line provides its complete visibility and grants.
            local_ids = {record for workline, record in files if workline == line}
            for issue in diagnostics:
                if issue["id"] in local_ids:
                    raise ConfigError("UNAUTHORIZED_REFERENCE", str(issue))
            for owner, dependencies in edges.items():
                if owner[0] == line:
                    for dependency in dependencies:
                        consumers[files[dependency]].add(files[owner])
    affected = set(changed)
    pending = list(changed)
    while pending:
        for key in consumers[pending.pop()] - affected:
            affected.add(key)
            pending.append(key)
    return affected

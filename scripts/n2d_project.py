"""Read-only project record queries over explicitly registered Markdown sources."""
import hashlib
import json
import re
from pathlib import Path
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
                      and ("range" not in scope or scope["range"] == "*" or r["scope"].get("range") in (scope["range"], "all"))
                      and ("record_id" not in ref or r["id"] == ref["record_id"])]
    else:
        raise ConfigError("INVALID_REFERENCE", "canonical Ref scope, artifact_id and revision required")
    targets = [r for r in candidates if
               ref.get("artifact_id", r["source_locator"]["artifact_id"]) == r["source_locator"]["artifact_id"]]
    if not targets:
        return [], "REFERENCE_ARTIFACT_MISMATCH" if candidates and "record_id" in ref else "UNRESOLVED_REFERENCE"
    if len({(r["scope"]["workline"], r["scope"].get("range")) for r in targets}) > 1:
        return [], "AMBIGUOUS_REFERENCE"
    return targets, None


def visible_record_matches(source):
    """Return explicit top-level N2D record anchors and their JSON payload text."""
    pattern = r"(?m)^<!-- N2D-RECORD: ([A-Za-z0-9_.-]+) -->[ \t]*\n[ \t]*\n?\x60\x60\x60json[ \t]*\n([\s\S]*?)^\x60\x60\x60[ \t]*$"
    matches = list(re.finditer(pattern, source))
    visible, fence = set(), None
    for line_number, line in enumerate(source.splitlines(), 1):
        token = re.match(r"^\s*(\x60{3,}|~{3,})(.*)$", line)
        if fence is None:
            visible.add(line_number)
            if token:
                fence = token[1]
        elif token and token[1][0] == fence[0] and len(token[1]) >= len(fence) and not token[2].strip():
            fence = None
    matches = [m for m in matches if source.count("\n", 0, m.start()) + 1 in visible]
    anchors = [i for i, line in enumerate(source.splitlines(), 1)
               if i in visible and line.startswith("<!-- N2D-RECORD:")]
    return anchors, matches


def validate_p10_asset_source(path):
    """Validate P10 asset records while leaving optional creative fields open."""
    try:
        source = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ConfigError("P10_ASSET_SOURCE_UNREADABLE", str(exc)) from exc
    anchors, matches = visible_record_matches(source)
    if not matches:
        raise ConfigError("P10_ASSET_SOURCE_UNINDEXED", str(path))
    if len(anchors) != len(matches):
        raise ConfigError("P10_ASSET_SOURCE_MALFORMED", str(path))
    seen, kinds = set(), set()
    for match in matches:
        try:
            payload = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
        except (ValueError, ConfigError) as exc:
            raise ConfigError("P10_ASSET_RECORD_INVALID", f"{match[1]}: {exc}") from exc
        if not isinstance(payload, dict) or payload.get("id") != match[1] or payload.get("kind") not in {"asset", "variant", "image_target"}:
            raise ConfigError("P10_ASSET_RECORD_INVALID", match[1])
        if match[1] in seen:
            raise ConfigError("P10_ASSET_RECORD_DUPLICATE", match[1])
        seen.add(match[1])
        kinds.add(payload["kind"])
        if payload["kind"] == "variant" and not isinstance(payload.get("asset_ref"), str):
            raise ConfigError("P10_VARIANT_PARENT_REQUIRED", match[1])
        if payload["kind"] == "image_target" and not any(
                isinstance(payload.get(field), str) and payload[field].strip()
                for field in ("asset_ref", "identity_id")):
            raise ConfigError("P10_IMAGE_TARGET_OWNER_REQUIRED", match[1])
    return {"record_ids": sorted(seen), "record_count": len(seen), "record_kinds": sorted(kinds)}


def validate_p11_storyboard_source(path, project_id, workline):
    """Validate a P11 storyboard source without conflating shots and visual panels."""
    try:
        source = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ConfigError("P11_STORYBOARD_SOURCE_UNREADABLE", str(exc)) from exc
    anchors, matches = visible_record_matches(source)
    if not matches or len(anchors) != len(matches):
        raise ConfigError("P11_STORYBOARD_SOURCE_UNINDEXED", str(path))
    seen = set()
    coverage = []
    from n2d_storyboard import validate as validate_storyboard
    for match in matches:
        try:
            payload = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
        except (ValueError, ConfigError) as exc:
            raise ConfigError("P11_STORYBOARD_RECORD_INVALID", f"{match[1]}: {exc}") from exc
        if not isinstance(payload, dict) or payload.get("id") != match[1] or payload.get("kind") != "storyboard":
            raise ConfigError("P11_STORYBOARD_RECORD_INVALID", match[1])
        if match[1] in seen:
            raise ConfigError("P11_STORYBOARD_RECORD_DUPLICATE", match[1])
        seen.add(match[1])
        scope = payload.get("scope")
        if not isinstance(scope, dict) or scope.get("project") != project_id or scope.get("workline") != workline:
            raise ConfigError("P11_STORYBOARD_SCOPE_MISMATCH", match[1])
        refs = payload.get("uses")
        if not isinstance(refs, list):
            raise ConfigError("P11_ASSET_REFERENCE_LIST_REQUIRED", match[1])
        for ref in refs:
            if (not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict)
                    or ref["scope"].get("project") != project_id
                    or not isinstance(ref["scope"].get("workline"), str)
                    or not isinstance(ref["scope"].get("range"), str)
                    or not isinstance(ref.get("artifact_id"), str)
                    or not isinstance(ref.get("revision"), str)
                    or not isinstance(ref["scope"].get("range"), str)
                    or not isinstance(ref.get("record_id"), str)):
                raise ConfigError("P11_ASSET_REFERENCE_INVALID", match[1])
        checked = validate_storyboard(payload)
        if checked["status"] != "OK":
            raise ConfigError("P11_STORYBOARD_STRUCTURE_INVALID", f"{match[1]}: {checked['diagnostics']}")
        coverage.append({"id": match[1], **checked["coverage"]})
    return {"record_ids": sorted(seen), "record_count": len(seen), "coverage": coverage}


def audit_artifacts(config, workline, range_id=None):
    """Read-only consistency audit of registered P10-P14 artifacts and their real sources."""
    data, root = load_config(config)
    part = select_part(data, "production")
    state = read_json(inside(root, part["state_path"]))
    if state.get("project_id") != data["project_id"] or state.get("part") != "production":
        raise ConfigError("STATE_SCOPE_MISMATCH", workline)
    artifacts = state.get("artifacts")
    if not isinstance(artifacts, list):
        raise ConfigError("INVALID_ARTIFACT_REGISTRY", "artifacts must be a list")
    if not isinstance(workline, str) or not workline.strip():
        raise ConfigError("MISSING_FIELD", "workline")
    from n2d_resources import ROOT as SKILL_ROOT, index as registry_index
    task_entries = registry_index(SKILL_ROOT, "task-definitions.json", "tasks")
    allowed = {
        "asset_inventory": ("P10", {"N2D-P10-T01", "N2D-P10-T03", "N2D-P10-T04"}),
        "asset_supplement": ("P10", {"N2D-P10-T01", "N2D-P10-T03", "N2D-P10-T04"}),
        "storyboard": ("P11", {"N2D-P11-T04"}),
        "generation_segments": ("P12", {"N2D-P12-T03"}),
        "reference_plan": ("P12", {"N2D-P12-T02"}),
        "audio_editing_plan": ("P13", {"N2D-P13-T01", "N2D-P13-T02", "N2D-P13-T03", "N2D-P13-T04"}),
        "production_prompt_package": ("P14", {"N2D-P14-T05"}),
    }
    diagnostics, selected, seen_ids = [], [], {}
    for position, item in enumerate(artifacts):
        if not isinstance(item, dict):
            diagnostics.append({"code": "INVALID_ARTIFACT_ENTRY", "position": position})
            continue
        artifact_id = item.get("artifact_id")
        if isinstance(artifact_id, str):
            if artifact_id in seen_ids:
                diagnostics.append({"code": "DUPLICATE_ARTIFACT_ID",
                                    "artifact_id": artifact_id, "positions": [seen_ids[artifact_id], position]})
            else:
                seen_ids[artifact_id] = position
        shared = item.get("shared_with", [])
        shared_ranges = item.get("shared_with_ranges", [])
        shared_valid = (isinstance(shared, list)
                        and all(isinstance(v, str) and v.strip() for v in shared)
                        and len(set(shared)) == len(shared))
        shared_ranges_valid = (isinstance(shared_ranges, list)
                               and all(isinstance(v, str) and v.strip() for v in shared_ranges)
                               and len(set(shared_ranges)) == len(shared_ranges))
        if not shared_valid:
            diagnostics.append({"code": "INVALID_SHARED_SCOPE", "artifact_id": artifact_id})
            shared = []
        if not shared_ranges_valid:
            diagnostics.append({"code": "INVALID_SHARED_RANGE_SCOPE", "artifact_id": artifact_id})
            shared_ranges = []
        artifact_workline = item.get("workline")
        if not isinstance(artifact_workline, str) or not artifact_workline.strip():
            selected.append(item)
            diagnostics.append({"code": "ARTIFACT_METADATA_MISSING",
                                "artifact_id": artifact_id, "field": "workline"})
        elif artifact_workline != workline and workline not in shared:
            continue
        artifact_range_filter = item.get("range")
        if (range_id is not None and artifact_range_filter not in (None, range_id, "all")
                and range_id not in shared_ranges):
            continue
        if item not in selected:
            selected.append(item)
        owner_phase, owner_task = item.get("owner_phase"), item.get("owner_task")
        kind = item.get("kind")
        if owner_phase not in ("P10", "P11", "P12", "P13", "P14"):
            diagnostics.append({"code": "ARTIFACT_OWNER_UNVERIFIED", "artifact_id": artifact_id,
                                "owner_phase": owner_phase})
        elif not isinstance(artifact_id, str) or not re.fullmatch(
                r"A-" + owner_phase + r"-[A-Za-z0-9_.-]+", artifact_id):
            diagnostics.append({"code": "ARTIFACT_OWNER_ID_MISMATCH", "artifact_id": artifact_id,
                                "owner_phase": owner_phase})
        contract = allowed.get(kind)
        if contract is None:
            diagnostics.append({"code": "ARTIFACT_KIND_UNRECOGNIZED", "artifact_id": artifact_id,
                                "kind": kind})
        elif owner_phase != contract[0]:
            diagnostics.append({"code": "ARTIFACT_KIND_OWNER_MISMATCH", "artifact_id": artifact_id,
                                "kind": kind, "owner_phase": owner_phase, "expected_phase": contract[0]})
        elif owner_task not in contract[1]:
            diagnostics.append({"code": "ARTIFACT_TASK_OWNER_MISMATCH", "artifact_id": artifact_id,
                                "owner_task": owner_task, "allowed_tasks": sorted(contract[1])})
        if isinstance(owner_task, str):
            task = task_entries.get(owner_task)
            if task is None or task.get("phase") != owner_phase:
                diagnostics.append({"code": "ARTIFACT_TASK_NOT_REGISTERED_FOR_PHASE",
                                    "artifact_id": artifact_id, "owner_task": owner_task})
        for field in ("path", "revision", "workline"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                diagnostics.append({"code": "ARTIFACT_METADATA_MISSING",
                                    "artifact_id": artifact_id, "field": field})
        artifact_range = item.get("range")
        if not isinstance(artifact_range, str) or not artifact_range.strip():
            diagnostics.append({"code": "ARTIFACT_RANGE_UNVERIFIED", "artifact_id": artifact_id})
        try:
            path = inside(root, item.get("path"))
        except ConfigError as exc:
            diagnostics.append({"code": "INVALID_ARTIFACT_LOCATION", "artifact_id": artifact_id,
                                "detail": str(exc)})
            continue
        if not path.exists():
            diagnostics.append({"code": "ARTIFACT_SOURCE_MISSING", "artifact_id": artifact_id,
                                "path": item.get("path")})
            continue
        if not path.is_file():
            diagnostics.append({"code": "ARTIFACT_SOURCE_NOT_FILE", "artifact_id": artifact_id,
                                "path": item.get("path")})
            continue
        try:
            raw = path.read_bytes()
        except OSError as exc:
            diagnostics.append({"code": "ARTIFACT_SOURCE_UNREADABLE", "artifact_id": artifact_id,
                                "detail": str(exc)})
            continue
        digest = hashlib.sha256(raw).hexdigest()
        expected_digest = item.get("sha256")
        if not isinstance(expected_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_digest):
            diagnostics.append({"code": "ARTIFACT_DIGEST_UNVERIFIED", "artifact_id": artifact_id})
        elif digest != expected_digest:
            diagnostics.append({"code": "ARTIFACT_DIGEST_MISMATCH", "artifact_id": artifact_id})
        if not raw.strip():
            diagnostics.append({"code": "ARTIFACT_SOURCE_EMPTY", "artifact_id": artifact_id})
            continue
        try:
            if kind in ("asset_inventory", "asset_supplement") and owner_phase == "P10":
                validate_p10_asset_source(path)
            elif kind == "storyboard" and owner_phase == "P11":
                validate_p11_storyboard_source(path, data["project_id"], item.get("workline"))
            elif kind == "production_prompt_package" and owner_phase == "P14":
                raw.decode("utf-8")
        except (ConfigError, UnicodeError) as exc:
            diagnostics.append({"code": "ARTIFACT_INDEX_INVALID", "artifact_id": artifact_id,
                                "detail": getattr(exc, "code", str(exc))})
    if not selected:
        diagnostics.append({"code": "NO_REGISTERED_ARTIFACTS_IN_SCOPE",
                            "detail": "No registered artifacts were found for this workline/range; coverage is unverified"})
    indexed_cache = {}
    for item in selected:
        if item.get("kind") not in ("generation_segments", "reference_plan", "audio_editing_plan"):
            continue
        index_range = range_id if range_id is not None else item.get("range")
        cache_key = (item.get("workline"), index_range)
        if cache_key not in indexed_cache:
            try:
                _, _, rows, row_diagnostics = records(config, workline, index_range)
                indexed_cache[cache_key] = (rows, row_diagnostics)
            except (ConfigError, OSError, ValueError, UnicodeError) as exc:
                indexed_cache[cache_key] = ([], [{"code": "ARTIFACT_INDEX_INVALID",
                                                   "detail": getattr(exc, "code", str(exc))}])
        rows, row_diagnostics = indexed_cache[cache_key]
        artifact_id = item.get("artifact_id")
        owned_rows = [row for row in rows if row.get("source_locator", {}).get("artifact_id") == artifact_id]
        if not owned_rows:
            diagnostics.append({"code": "ARTIFACT_INDEX_ENTRY_MISSING", "artifact_id": artifact_id})
        if any(d.get("artifact_id") == artifact_id for d in row_diagnostics):
            diagnostics.append({"code": "ARTIFACT_INDEX_DIAGNOSTIC", "artifact_id": artifact_id})
        if any(d.get("code") == "ARTIFACT_INDEX_INVALID" for d in row_diagnostics):
            diagnostics.append({"code": "ARTIFACT_INDEX_INVALID", "artifact_id": artifact_id,
                                "detail": next(d.get("detail") for d in row_diagnostics
                                               if d.get("code") == "ARTIFACT_INDEX_INVALID")})
    return {"scope": {"project": data["project_id"], "workline": workline,
                      **({"range": range_id} if range_id is not None else {})},
            "artifacts": [{"artifact_id": item.get("artifact_id"), "owner_phase": item.get("owner_phase"),
                           "owner_task": item.get("owner_task"), "kind": item.get("kind"),
                           "path": item.get("path"), "revision": item.get("revision"),
                           "range": item.get("range")} for item in selected],
            "diagnostics": diagnostics,
            "coverage": {"registered_artifacts": len(selected),
                         "phases": sorted({item.get("owner_phase") for item in selected
                                           if item.get("owner_phase") in ("P10", "P11", "P12", "P13", "P14")})}}


def records(config, workline, range_id=None, state_override=None):
    data, root = load_config(config)
    part = select_part(data, "production")
    state = state_override if state_override is not None else read_json(inside(root, part["state_path"]))
    if state.get("project_id") != data["project_id"] or state.get("part") != "production":
        raise ConfigError("STATE_SCOPE_MISMATCH", workline)
    result, diagnostics, seen = [], [], set()
    if not workline.strip():
        raise ConfigError("MISSING_FIELD", "workline")
    range_scoped_artifacts = [a for a in state.get("artifacts", [])
                              if a.get("kind") in ("asset_inventory", "asset_supplement", "storyboard",
                                                   "generation_segments", "reference_plan", "audio_editing_plan")
                              and (a.get("workline") == workline or workline in a.get("shared_with", []))
                              and a.get("range") not in (None, "all")]
    if range_scoped_artifacts and range_id is None:
        diagnostics.append({"code": "RANGE_SCOPE_REQUIRED",
                            "detail": "P10-P13 range-scoped artifacts exist; query with an explicit --range"})
    for artifact in state.get("artifacts", []):
        shared = artifact.get("shared_with", [])
        if not isinstance(shared, list) or any(not isinstance(v, str) for v in shared):
            raise ConfigError("INVALID_SHARED_SCOPE", str(artifact.get("artifact_id")))
        if artifact.get("workline") != workline and workline not in shared:
            continue
        shared_ranges = artifact.get("shared_with_ranges", [])
        if not isinstance(shared_ranges, list) or any(not isinstance(v, str) for v in shared_ranges):
            raise ConfigError("INVALID_SHARED_RANGE_SCOPE", str(artifact.get("artifact_id")))
        artifact_range = artifact.get("range")
        if artifact.get("kind") in ("asset_inventory", "asset_supplement", "storyboard",
                                    "generation_segments", "reference_plan", "audio_editing_plan") and range_id is not None and range_id != "*":
            if artifact_range is None:
                diagnostics.append({"code": "ARTIFACT_RANGE_UNVERIFIED",
                                    "artifact_id": artifact.get("artifact_id")})
            elif artifact_range not in (range_id, "all") and range_id not in shared_ranges:
                continue
        if artifact.get("kind") not in ("asset_inventory", "asset_supplement", "storyboard", "generation_segments", "reference_plan", "audio_editing_plan"):
            continue
        try:
            path = inside(root, artifact.get("path"))
        except ConfigError as exc:
            diagnostics.append({"code": "INVALID_ARTIFACT_LOCATION", "artifact_id": artifact.get("artifact_id"),
                                "detail": str(exc)})
            continue
        if not path.exists():
            diagnostics.append({"code": "ARTIFACT_SOURCE_MISSING", "artifact_id": artifact.get("artifact_id"),
                                "path": artifact.get("path")})
            continue
        if not path.is_file():
            diagnostics.append({"code": "ARTIFACT_SOURCE_NOT_FILE", "artifact_id": artifact.get("artifact_id"),
                                "path": artifact.get("path")})
            continue
        try:
            raw = path.read_bytes()
            source = raw.decode("utf-8")
        except (OSError, UnicodeError) as exc:
            diagnostics.append({"code": "ARTIFACT_SOURCE_UNREADABLE", "artifact_id": artifact.get("artifact_id"),
                                "path": artifact.get("path"), "detail": str(exc)})
            continue
        digest = hashlib.sha256(raw).hexdigest()
        owner_phase = artifact.get("owner_phase")
        if owner_phase is not None and owner_phase not in ("P10", "P11", "P12", "P13", "P14"):
            diagnostics.append({"code": "INVALID_ARTIFACT_OWNER", "artifact_id": artifact.get("artifact_id"),
                                "owner_phase": owner_phase})
            continue
        if owner_phase and not str(artifact.get("artifact_id", "")).startswith("A-" + owner_phase + "-"):
            diagnostics.append({"code": "ARTIFACT_OWNER_MISMATCH", "artifact_id": artifact.get("artifact_id"),
                                "owner_phase": owner_phase})
            continue
        # Only explicit top-level record anchors followed by a JSON fence are indexed.
        anchors, matches = visible_record_matches(source)
        if len(anchors) != len(matches):
            diagnostics.append({"code": "MALFORMED_RECORD", "path": artifact["path"]})
        if not matches:
            diagnostics.append({"code": "UNINDEXED_SOURCE", "path": artifact["path"]})
        if artifact.get("kind") in ("asset_inventory", "asset_supplement") and owner_phase not in (None, "P10"):
            diagnostics.append({"code": "P10_ASSET_OWNER_MISMATCH", "artifact_id": artifact.get("artifact_id"),
                                "owner_phase": owner_phase})
            continue
        if artifact.get("kind") == "storyboard" and owner_phase is None:
            diagnostics.append({"code": "P11_STORYBOARD_OWNER_UNVERIFIED",
                                "artifact_id": artifact.get("artifact_id")})
        if artifact.get("kind") == "storyboard" and owner_phase not in (None, "P11"):
            diagnostics.append({"code": "P11_STORYBOARD_OWNER_MISMATCH", "artifact_id": artifact.get("artifact_id"),
                                "owner_phase": owner_phase})
            continue
        if artifact.get("kind") == "storyboard" and owner_phase == "P11" and artifact.get("owner_task") != "N2D-P11-T04":
            diagnostics.append({"code": "P11_STORYBOARD_OWNER_TASK_UNVERIFIED",
                                "artifact_id": artifact.get("artifact_id")})
        if artifact.get("kind") == "generation_segments":
            if owner_phase != "P12":
                diagnostics.append({"code": "P12_GENERATION_SEGMENTS_OWNER_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "owner_phase": owner_phase})
                continue
            if artifact.get("owner_task") != "N2D-P12-T03":
                diagnostics.append({"code": "P12_GENERATION_SEGMENTS_OWNER_TASK_UNVERIFIED",
                                    "artifact_id": artifact.get("artifact_id")})
        if artifact.get("kind") == "reference_plan":
            if owner_phase != "P12":
                diagnostics.append({"code": "P12_REFERENCE_PLAN_OWNER_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "owner_phase": owner_phase})
                continue
            if artifact.get("owner_task") != "N2D-P12-T02":
                diagnostics.append({"code": "P12_REFERENCE_PLAN_OWNER_TASK_UNVERIFIED",
                                    "artifact_id": artifact.get("artifact_id")})
        if artifact.get("kind") == "audio_editing_plan":
            if owner_phase != "P13":
                diagnostics.append({"code": "P13_AUDIO_OWNER_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "owner_phase": owner_phase})
                continue
            if artifact.get("owner_task") not in {
                    "N2D-P13-T01", "N2D-P13-T02", "N2D-P13-T03", "N2D-P13-T04"}:
                diagnostics.append({"code": "P13_AUDIO_OWNER_TASK_UNVERIFIED",
                                    "artifact_id": artifact.get("artifact_id")})
            if not isinstance(artifact.get("range"), str) or not artifact["range"].strip():
                diagnostics.append({"code": "P13_AUDIO_RANGE_UNVERIFIED",
                                    "artifact_id": artifact.get("artifact_id")})
        if artifact.get("kind") in ("asset_inventory", "asset_supplement") and owner_phase == "P10" and not artifact.get("owner_task"):
            diagnostics.append({"code": "P10_ASSET_OWNER_TASK_UNVERIFIED",
                                "artifact_id": artifact.get("artifact_id")})
        for match in matches:
            payload = json.loads(match[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
            if not isinstance(payload, dict) or payload.get("id") != match[1] or payload.get("kind") not in ("asset", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"):
                raise ConfigError("INVALID_RECORD", match[1])
            if artifact.get("kind") == "storyboard" and payload.get("kind") != "storyboard":
                diagnostics.append({"code": "P11_STORYBOARD_RECORD_KIND_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "record_id": match[1]})
                continue
            if artifact.get("kind") == "generation_segments" and payload.get("kind") != "generation_segment":
                diagnostics.append({"code": "P12_GENERATION_SEGMENT_RECORD_KIND_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "record_id": match[1]})
                continue
            if artifact.get("kind") == "reference_plan" and payload.get("kind") != "reference_plan":
                diagnostics.append({"code": "P12_REFERENCE_PLAN_RECORD_KIND_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "record_id": match[1]})
                continue
            if artifact.get("kind") == "audio_editing_plan" and payload.get("kind") not in (
                    "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"):
                diagnostics.append({"code": "P13_AUDIO_RECORD_KIND_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "record_id": match[1]})
                continue
            if artifact.get("kind") in ("asset_inventory", "asset_supplement") and payload.get("kind") not in ("asset", "variant", "image_target"):
                diagnostics.append({"code": "P10_ASSET_RECORD_KIND_MISMATCH",
                                    "artifact_id": artifact.get("artifact_id"), "record_id": match[1]})
                continue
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
                from n2d_audio import validate_cue
                errors = validate_cue(payload)
                if errors:
                    raise ConfigError("INVALID_RECORD", f"{match[1]}: {', '.join(errors)}")
            key = (artifact["workline"], payload["id"])
            if key in seen:
                raise ConfigError("DUPLICATE_RECORD", str(key))
            seen.add(key)
            access = {"requested_workline": workline, "shared": artifact["workline"] != workline}
            if range_id is not None:
                access["requested_range"] = range_id
                access["shared_range"] = artifact_range not in (None, range_id)
            result.append({"id": payload["id"], "kind": payload["kind"],
                "scope": {"project": data["project_id"], "workline": artifact["workline"],
                          **({"range": artifact_range} if artifact_range is not None else {})},
                "access": access,
                "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                                   "owner_phase": owner_phase, "owner_task": artifact.get("owner_task"),
                                   "range": artifact_range,
                                   "line": source.count("\n", 0, match.start()) + 1},
                "version": {"revision": artifact["revision"], "sha256": digest}, "payload": payload})
    for row in result:
        for ref in row["payload"].get("uses", []):
            targets, error = reference_targets(ref, data["project_id"], result)
            if error:
                diagnostics.append({"code": "P11_ASSET_REFERENCE_UNRESOLVED" if row["kind"] == "storyboard" else error,
                                    "id": row["id"], "ref": ref})
                continue
            if row["kind"] == "storyboard" and any(
                    target["source_locator"]["owner_phase"] != "P10"
                    or target["kind"] not in ("asset", "variant", "image_target") for target in targets):
                diagnostics.append({"code": "P11_ASSET_REFERENCE_NOT_P10", "id": row["id"], "ref": ref})
            if any(any(ref[k] != target["version"][k] for k in ("revision", "sha256") if k in ref)
                   for target in targets):
                diagnostics.append({"code": "STALE_REFERENCE", "id": row["id"], "ref": ref})
            if "selector" in ref:
                diagnostics.append({"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": row["id"], "ref": ref})
    if not state.get("artifacts"):
        diagnostics.append({"code": "NO_REGISTERED_ARTIFACTS",
                            "detail": "No phase artifact locations have been registered"})
    elif not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS",
                            "detail": "Zero records were parsed; consult source coverage diagnostics before concluding no match"})
    return data, root, result, diagnostics


def query(config, workline, kind, key=None, at=None, range_id=None):
    data, root, rows, diagnostics = records(config, workline, range_id)
    if kind not in ("asset", "alias", "variant", "image_target", "storyboard", "generation_segment", "reference_plan", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue", "required_assets"):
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
        incomplete_codes = {
            "NO_REGISTERED_ARTIFACTS", "ARTIFACT_SOURCE_MISSING", "ARTIFACT_SOURCE_NOT_FILE",
            "ARTIFACT_SOURCE_UNREADABLE", "INVALID_ARTIFACT_LOCATION", "UNINDEXED_SOURCE",
            "MALFORMED_RECORD", "INVALID_ARTIFACT_OWNER", "ARTIFACT_OWNER_MISMATCH",
            "P10_ASSET_OWNER_MISMATCH", "P10_ASSET_OWNER_TASK_UNVERIFIED",
            "P10_ASSET_RECORD_KIND_MISMATCH", "P11_STORYBOARD_OWNER_MISMATCH",
            "P11_STORYBOARD_OWNER_UNVERIFIED", "P11_STORYBOARD_OWNER_TASK_UNVERIFIED",
            "P11_STORYBOARD_RECORD_KIND_MISMATCH",
            "P11_ASSET_REFERENCE_UNRESOLVED", "P11_ASSET_REFERENCE_NOT_P10",
            "ARTIFACT_RANGE_UNVERIFIED", "RANGE_SCOPE_REQUIRED",
        }
        if any(item.get("code") in incomplete_codes for item in diagnostics):
            diagnostics.append({"code": "MATCH_COVERAGE_UNVERIFIED",
                                "detail": "No match cannot be confirmed because one or more registered sources were not fully indexed"})
        else:
            diagnostics.append({"code": "NO_INDEXED_MATCH"})
    if kind in ("asset", "alias") and key and len(selected) > 1:
        diagnostics.append({"code": "AMBIGUOUS_MATCH"})
    scope = {"project": data["project_id"], "workline": workline}
    if range_id is not None:
        scope["range"] = range_id
    return {"scope": scope, "records": selected, "diagnostics": diagnostics,
            "coverage": {"indexed_records": len(rows), "matched": len(selected)}}


def context(config, workline, range_id=None):
    data, root, rows, diagnostics = records(config, workline, range_id)
    path = script_path(root, data)
    raw = path.read_bytes()
    scope = {"project": data["project_id"], "workline": workline}
    if range_id is not None:
        scope["range"] = range_id
    return {"scope": scope,
            "script": {"path": str(path), "revision": data["inputs"]["script_ref"]["revision"],
                       "sha256": hashlib.sha256(raw).hexdigest(), "content": raw.decode("utf-8")},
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


def build_graph(rows, project, diagnostics, edge_selectors=None):
    """Only explicit build dependencies participate in cycle detection."""
    def key(row):
        return row["scope"]["workline"], row["id"]
    graph = {key(row): set() for row in rows}
    for row in rows:
        refs = [(ref, ref.get("shared") is True) for ref in build_refs(row)]
        relations = row["payload"].get("relations", [])
        if not isinstance(relations, list):
            raise ConfigError("INVALID_RELATIONS", row["id"])
        for relation in relations:
            if not isinstance(relation, dict) or relation.get("role") not in (
                    "fact_reference", "build_dependency", "review_baseline", "narrative_continuity"):
                raise ConfigError("INVALID_RELATION_ROLE", row["id"])
            if relation["role"] == "build_dependency":
                refs.append((relation.get("to"), relation.get("shared") is True))
        for ref, shared in refs:
            targets, error = reference_targets(ref, project, rows)
            if error:
                diagnostics.append({"code": error, "id": row["id"], "workline": row["scope"]["workline"], "ref": ref})
            for target in targets:
                if target["scope"]["workline"] != row["scope"]["workline"] and not (shared or target.get("access", {}).get("shared") is True):
                    diagnostics.append({"code": "CROSS_WORKLINE_REFERENCE", "id": row["id"], "ref": ref})
                    continue
                version = target.get("version", {})
                compared = [k for k in ("revision", "sha256") if k in ref]
                version_code = ("STALE_REFERENCE" if any(k in version and ref[k] != version[k] for k in compared)
                                else "REFERENCE_VERSION_UNVERIFIED" if any(k not in version for k in compared)
                                else None)
                if version_code:
                    diagnostic = {"code": version_code, "id": row["id"], "workline": row["scope"]["workline"], "ref": ref}
                    if diagnostic not in diagnostics:
                        diagnostics.append(diagnostic)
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


def affected_worklines(config, artifact_id, revision, sha256, record_id=None, selector=None, state_override=None):
    """Enumerate registered source access scopes, not filesystem guesses."""
    data, root = load_config(config)
    state = state_override if state_override is not None else read_json(inside(root, select_part(data, "production")["state_path"]))
    sources = [a for a in state.get("artifacts", []) if a.get("artifact_id") == artifact_id]
    if len(sources) != 1:
        raise ConfigError("UNRESOLVED_REFERENCE" if not sources else "AMBIGUOUS_REFERENCE", artifact_id)
    source = sources[0]
    lines = {source["workline"], *source.get("shared_with", [])}
    results = []
    for line in sorted(lines):
        ranges = {a.get("range") for a in state.get("artifacts", [])
                  if a.get("workline") == line and a.get("range") not in (None, "all")}
        if source.get("range") not in (None, "all"):
            ranges.add(source["range"])
        ranges.update(source.get("shared_with_ranges", []))
        ranges.add("all")
        for scope_range in sorted(ranges):
            result = affected(config, line, artifact_id, revision, sha256,
                              record_id=record_id, source_workline=source["workline"],
                              selector=selector, range_id=scope_range, state_override=state)
            results.append(result)
    # Traverse consumers shared into further worklines using their actual
    # registered identity and version. Never infer an edge from sharing alone.
    visited = set()
    pending = [r for result in results for r in result["review_candidates"]]
    while pending:
        candidate = pending.pop()
        aid = candidate["artifact_id"]
        identity = (aid, candidate["record_id"])
        if aid == artifact_id or identity in visited:
            continue
        visited.add(identity)
        entry = next((a for a in state["artifacts"] if a.get("artifact_id") == aid), None)
        if not entry:
            continue
        for line in entry.get("shared_with", []):
            ranges = {"all", entry.get("range") or "all", *entry.get("shared_with_ranges", [])}
            ranges.update(a["range"] for a in state["artifacts"]
                          if a.get("workline") == line and a.get("range"))
            for scope_range in sorted(ranges):
                result = affected(config, line, aid, "", "", record_id=candidate["record_id"],
                                  source_workline=entry["workline"], range_id=scope_range,
                                  state_override=state)
                results.append(result)
                pending.extend(result["review_candidates"])
    return {"artifact_id": artifact_id, "scopes": results,
            "scope": {"project": data["project_id"]},
            "coverage": {"queried_scopes": len(results)},
            "records": [row for result in results for row in result["records"]],
            "review_candidates": [row for result in results for row in result["review_candidates"]],
            "diagnostics": [dict(d, query_scope=result["scope"]) for result in results for d in result["diagnostics"]]}


def affected(config, workline, artifact_id, revision, sha256, record_id=None, source_workline=None,
             package=None, selector=None, range_id=None, state_override=None):
    data, root, rows, diagnostics = records(config, workline, range_id, state_override=state_override)
    candidates = [r for r in rows if r["source_locator"]["artifact_id"] == artifact_id
                  and (source_workline is None or r["scope"]["workline"] == source_workline)]
    if record_id is not None:
        candidates = [r for r in candidates if r["id"] == record_id]
        diagnostics.append({"code": "SELECTOR_SCOPE_DECLARED", "detail": "Caller-selected record; other source changes not verified"})
    changed = [r for r in candidates if r["version"] != {"revision": revision, "sha256": sha256}]
    if not candidates:
        diagnostics.append({"code": "NO_INDEXED_MATCH"})
    edge_selectors = {}
    graph = build_graph(rows, data["project_id"], diagnostics, edge_selectors)
    direct_keys = {(r["scope"]["workline"], r["id"]) for r in changed}
    if selector is not None:
        diagnostics.append({"code": "SELECTOR_SCOPE_DECLARED", "detail": "Caller-declared field change; not a verified source diff"})
    # Follow only explicit scoped dependencies, never infer semantic impact.
    keys = {(r["scope"]["workline"], r["id"]) for r in changed}
    # Removed records have no graph node; explicit unresolved build refs still
    # identify their consumers without guessing from names or asset categories.
    if record_id is None and state_override is not None:
        missing_consumers = {(d.get("workline"), d.get("id")) for d in diagnostics
                             if d.get("code") in ("UNRESOLVED_REFERENCE", "REFERENCE_ARTIFACT_MISMATCH")
                             and isinstance(d.get("ref"), dict)
                             and d["ref"].get("artifact_id") == artifact_id
                             and d["ref"].get("scope", {}).get("project") == data["project_id"]
                             and (source_workline is None or d["ref"].get("scope", {}).get("workline", source_workline) == source_workline)}
        for row in rows:
            key = (row["scope"]["workline"], row["id"])
            if key in missing_consumers and key not in keys:
                keys.add(key)
                changed.append(row)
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
    scope = {"project": data["project_id"], "workline": workline}
    if range_id is not None:
        scope["range"] = range_id
    result = {"scope": scope,
              "records": changed, "diagnostics": diagnostics,
              "review_candidates": [{"scope": r["scope"], "record_id": r["id"],
                                     "artifact_id": r["source_locator"]["artifact_id"],
                                     "version": r["version"], "status": "needs_revalidation"}
                                    for r in changed if (r["scope"]["workline"], r["id"]) not in direct_keys],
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
                resolved, error = reference_targets(item["ref"], data["project_id"], rows)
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

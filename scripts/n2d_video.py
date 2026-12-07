"""P12 generation-segment prompt validation and text compilation.

This module validates text/design contracts only. It never calls a media model.
"""
import re
import os
import tempfile
from n2d_core import ConfigError

SECTIONS = (
    "【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
    "【时间轴分镜】", "【音效】", "【强制禁止项】",
)
STATUSES = {"planned", "provided_unverified", "verified", "mounted"}


def _diag(code, detail, segment_id=None):
    item = {"code": code, "detail": detail}
    if segment_id is not None:
        item["segment_id"] = segment_id
    return item


def _index(items, label, diagnostics):
    if not isinstance(items, list):
        diagnostics.append(_diag("INVALID_COLLECTION", label))
        return {}
    result = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
            diagnostics.append(_diag("INVALID_ID", label))
            continue
        if item["id"] in result:
            diagnostics.append(_diag("DUPLICATE_ID", label + ":" + item["id"]))
        result[item["id"]] = item
    return result


def _refs(owner, field, known, label, diagnostics, required=False):
    refs = owner.get(field, [])
    if not isinstance(refs, list) or (required and not refs):
        diagnostics.append(_diag("MISSING_" + field.upper(), label))
        return
    if len(refs) != len(set(refs)) if all(isinstance(x, str) for x in refs) else True:
        diagnostics.append(_diag("DUPLICATE_OR_INVALID_" + field.upper(), label))
        return
    for ref in refs:
        if not isinstance(ref, str) or ref not in known:
            diagnostics.append(_diag("UNRESOLVED_" + field.upper(), str(ref)))



def _valid_ref(ref, expected_scope, label, diagnostics, require_record=False):
    if not isinstance(ref, dict):
        diagnostics.append(_diag("INVALID_REF", label + " must be a Ref object"))
        return False
    scope = ref.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("project"), str) or not scope["project"]:
        diagnostics.append(_diag("INVALID_REF_SCOPE", label))
        return False
    if scope.get("project") != expected_scope.get("project") or (
        "workline" in scope and scope.get("workline") != expected_scope.get("workline")
    ):
        diagnostics.append(_diag("CROSS_SCOPE_REF", label))
    if not isinstance(ref.get("artifact_id"), str) or not ref["artifact_id"]:
        diagnostics.append(_diag("MISSING_REF_ARTIFACT_ID", label))
    if not isinstance(ref.get("revision"), str) or not ref["revision"]:
        diagnostics.append(_diag("MISSING_REF_REVISION", label))
    if require_record and (not isinstance(ref.get("record_id"), str) or not ref["record_id"]):
        diagnostics.append(_diag("MISSING_REF_RECORD_ID", label))
    selector = ref.get("selector")
    if selector is not None and not isinstance(selector, (str, dict, list)):
        diagnostics.append(_diag("INVALID_REF_SELECTOR", label))
    return True


def _validate_prompt(prompt, segment_id, diagnostics):
    if not isinstance(prompt, str) or not prompt.strip():
        diagnostics.append(_diag("MISSING_PROMPT", "prompt must be nonempty", segment_id))
        return
    positions = []
    for heading in SECTIONS:
        count = prompt.count(heading)
        if count != 1:
            diagnostics.append(_diag("SEVEN_SECTION_COUNT", heading + " occurs " + str(count) + " times", segment_id))
        else:
            positions.append((prompt.index(heading), heading))
    ordered = sorted(positions)
    if len(positions) == len(SECTIONS) and [h for _, h in ordered] != list(SECTIONS):
        diagnostics.append(_diag("SEVEN_SECTION_ORDER", "sections must follow the single canonical order", segment_id))
    elif len(positions) == len(SECTIONS):
        for index, (position, heading) in enumerate(ordered):
            body_start = position + len(heading)
            body_end = ordered[index + 1][0] if index + 1 < len(ordered) else len(prompt)
            if not prompt[body_start:body_end].strip():
                diagnostics.append(_diag("EMPTY_REQUIRED_SECTION", heading, segment_id))
    for marker in ("〔", "〕"):
        if marker in prompt:
            diagnostics.append(_diag("UNRESOLVED_TEMPLATE_SLOT", marker, segment_id))
    if re.search(r"(?m)^\s*同上\s*[。；;]?\s*$", prompt):
        diagnostics.append(_diag("REPEATED_AS_PREVIOUS", "final prompt cannot delegate content to '同上'", segment_id))


def validate(payload):
    diagnostics = []
    warnings = []
    if not isinstance(payload, dict):
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_PAYLOAD", "root must be object")],
                "warnings": [], "coverage": {"segments": 0, "shots": 0}}
    if payload.get("schema_version") != 1:
        diagnostics.append(_diag("UNSUPPORTED_SCHEMA", "schema_version must be 1"))
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("project"), str) or not scope.get("project") or not isinstance(scope.get("workline"), str) or not scope.get("workline"):
        diagnostics.append(_diag("INVALID_SCOPE", "explicit project and workline are required"))
    input_versions = payload.get("input_versions")
    if not isinstance(input_versions, dict):
        diagnostics.append(_diag("MISSING_INPUT_VERSIONS", "input_versions must identify P10, P11 and script versions"))
    else:
        for key in ("p10", "p11", "script"):
            if not isinstance(input_versions.get(key), str) or not input_versions[key].strip():
                diagnostics.append(_diag("MISSING_INPUT_VERSION", key))
    source_refs = payload.get("source_refs")
    source_role_refs = {}
    if not isinstance(source_refs, dict):
        diagnostics.append(_diag("MISSING_SOURCE_REFS", "source_refs must contain P10, P11 and script Ref objects"))
        source_refs = {}
    for role in ("p10_assets", "p11_storyboard", "script"):
        source_role_refs[role] = source_refs.get(role)
        _valid_ref(source_role_refs[role], scope if isinstance(scope, dict) else {}, role, diagnostics)
        version_key = {"p10_assets": "p10", "p11_storyboard": "p11", "script": "script"}[role]
        if isinstance(source_role_refs[role], dict) and source_role_refs[role].get("revision") != (input_versions.get(version_key) if isinstance(input_versions, dict) else None):
            diagnostics.append(_diag("SOURCE_REF_VERSION_MISMATCH", role))
    shots = _index(payload.get("source_shots", []), "source_shots", diagnostics)
    phases = _index(payload.get("source_phases", []), "source_phases", diagnostics)
    states = _index(payload.get("source_states", []), "source_states", diagnostics)
    assets = _index(payload.get("known_assets", []), "known_assets", diagnostics)
    for asset_id, asset in assets.items():
        asset_ref = asset.get("ref")
        _valid_ref(asset_ref, scope if isinstance(scope, dict) else {}, "known_asset:" + asset_id, diagnostics, require_record=True)
        if isinstance(asset_ref, dict):
            if asset_ref.get("record_id") != asset_id:
                diagnostics.append(_diag("ASSET_REF_RECORD_ID_MISMATCH", asset_id))
            p10_ref = source_role_refs.get("p10_assets")
            if isinstance(p10_ref, dict) and (asset_ref.get("artifact_id") != p10_ref.get("artifact_id") or asset_ref.get("revision") != p10_ref.get("revision")):
                diagnostics.append(_diag("ASSET_REF_SOURCE_MISMATCH", asset_id))
    segments = _index(payload.get("segments", []), "segments", diagnostics)
    if not segments:
        diagnostics.append(_diag("EMPTY_GENERATION_SEGMENTS", "at least one generation segment is required"))
    required_shots = payload.get("required_shot_refs", list(shots))
    if not isinstance(required_shots, list) or any(not isinstance(x, str) or x not in shots for x in required_shots):
        diagnostics.append(_diag("INVALID_REQUIRED_SHOT_REFS", "required_shot_refs must resolve to source_shots"))
        required_shots = []
    covered = set()
    model = payload.get("model_contract", {})
    if not isinstance(model, dict):
        diagnostics.append(_diag("INVALID_MODEL_CONTRACT", "model_contract must be object"))
        model = {}
    for key in ("model_id", "platform", "mode"):
        if not isinstance(model.get(key), str) or not model[key].strip():
            diagnostics.append(_diag("MISSING_MODEL_CONTRACT_FIELD", key))
    evidence = model.get("evidence", [])
    if not isinstance(evidence, list):
        diagnostics.append(_diag("INVALID_MODEL_EVIDENCE", "evidence must be a list"))
        evidence = []
    if model.get("model_id") == "seedance-2.5" and not evidence:
        diagnostics.append(_diag("MISSING_MODEL_EVIDENCE", "Seedance 2.5 adapter requires official evidence records"))
    elif not evidence:
        warnings.append(_diag("MISSING_MODEL_EVIDENCE", "model capability evidence is not yet registered"))
    for record in evidence:
        try:
            validate_evidence(record)
            if record.get("evidence_kind") == "unverified":
                warnings.append(_diag("UNVERIFIED_MODEL_CAPABILITY", record.get("claim", "unknown capability")))
        except ConfigError as exc:
            diagnostics.append(_diag("INVALID_MODEL_EVIDENCE_RECORD", str(exc)))
    if model.get("model_id") == "seedance-2.5" and model.get("mode") not in (None, "r2v"):
        # Other modes are supported capabilities; require explicit project/user selection.
        if model.get("mode_selection") != "user_confirmed":
            diagnostics.append(_diag("UNCONFIRMED_MODEL_MODE", "non-R2V Seedance mode needs explicit user selection"))
    platform = str(model.get("platform", "")).lower()
    byteplus = "byteplus" in platform or "modelark" in platform
    seed_official = platform in {"seed", "seed official", "seed official web", "seed.bytedance.com"}
    runway = "runway" in platform
    for segment_id, segment in segments.items():
        _validate_prompt(segment.get("prompt"), segment_id, diagnostics)
        legacy_cuts = segment.get("legacy_cut_notes", [])
        if legacy_cuts:
            if isinstance(legacy_cuts, list):
                warnings.append(_diag("LEGACY_INTERNAL_CUT_REVIEW", "legacy internal cuts are review notes only; generation segments are not auto-split", segment_id))
            else:
                diagnostics.append(_diag("INVALID_LEGACY_CUT_NOTES", "legacy_cut_notes must be a list", segment_id))
        prompt_text = segment.get("prompt", "")
        if runway and isinstance(prompt_text, str) and len(prompt_text) > 15000:
            diagnostics.append(_diag("RUNWAY_PROMPT_LENGTH_EXCEEDED", "Runway entry prompt limit is 15000 characters", segment_id))
        shot_refs = segment.get("shot_refs")
        _refs(segment, "shot_refs", set(shots), segment_id, diagnostics, required=True)
        if isinstance(shot_refs, list):
            covered.update(x for x in shot_refs if isinstance(x, str) and x in shots)
        _refs(segment, "phase_refs", set(phases), segment_id, diagnostics)
        for field in ("initial_state_ref", "exit_state_ref"):
            state_ref = segment.get(field)
            if not isinstance(state_ref, str) or state_ref not in states:
                diagnostics.append(_diag("UNRESOLVED_" + field.upper(), str(state_ref), segment_id))
        local_interval = segment.get("local_interval")
        if not isinstance(local_interval, dict) or local_interval.get("domain") != "segment":
            diagnostics.append(_diag("MISSING_LOCAL_INTERVAL_DOMAIN", "local_interval must use domain=segment", segment_id))
            start, end = None, None
        else:
            start, end = local_interval.get("start_ms"), local_interval.get("end_ms")
            if local_interval.get("status") not in {"planned", "estimated", "verified"}:
                diagnostics.append(_diag("INVALID_LOCAL_INTERVAL_STATUS", "status must be planned, estimated or verified", segment_id))
            if isinstance(start, bool) or not isinstance(start, int) or start != 0:
                diagnostics.append(_diag("SEGMENT_LOCAL_TIME_MUST_START_AT_ZERO", "local_interval.start_ms must be integer 0", segment_id))
            if isinstance(end, bool) or not isinstance(end, int) or end <= 0:
                diagnostics.append(_diag("INVALID_SEGMENT_DURATION", "local_interval.end_ms must be positive integer milliseconds", segment_id))
        margin = segment.get("edit_margin_ms", 0)
        if isinstance(margin, bool) or not isinstance(margin, int) or margin < 0:
            diagnostics.append(_diag("INVALID_EDIT_MARGIN", "edit_margin_ms must be a nonnegative integer; zero is valid for hard cuts", segment_id))
        for field, expected_domain in (("story_interval", "story"), ("edit_interval", "edit"), ("source_interval", "source")):
            interval = segment.get(field)
            if interval is not None:
                if not isinstance(interval, dict) or interval.get("domain") != expected_domain:
                    diagnostics.append(_diag("INVALID_TIME_DOMAIN", field + " must use domain=" + expected_domain, segment_id))
                else:
                    a, b = interval.get("start_ms"), interval.get("end_ms")
                    if any(isinstance(v, bool) or not isinstance(v, int) for v in (a, b)) or a < 0 or b <= a:
                        diagnostics.append(_diag("INVALID_TIME_INTERVAL", field + " requires positive integer milliseconds", segment_id))
                    if interval.get("status") not in {"planned", "estimated", "verified"}:
                        diagnostics.append(_diag("INVALID_TIME_INTERVAL_STATUS", field, segment_id))
        if byteplus and model.get("model_id") == "seedance-2.5" and isinstance(end, int) and not isinstance(end, bool):
            if end < 4000 or end > 30000:
                diagnostics.append(_diag("BYTEPLUS_DURATION_OUT_OF_RANGE", "BytePlus Seedance 2.5 duration must be 4000–30000ms", segment_id))
        timeline = segment.get("ordered_spans", [])
        if not isinstance(timeline, list) or not timeline:
            diagnostics.append(_diag("MISSING_TIMELINE", "timeline must contain visible intervals", segment_id))
            timeline = []
        previous_end = 0
        first_visual_start = None
        for item in timeline:
            if not isinstance(item, dict):
                diagnostics.append(_diag("INVALID_TIMELINE_ITEM", "timeline item must be object", segment_id))
                continue
            a, b = item.get("start_ms"), item.get("end_ms")
            if item.get("domain") != "segment":
                diagnostics.append(_diag("INVALID_TIMELINE_DOMAIN", "timeline intervals must use segment-local time", segment_id))
            if any(isinstance(v, bool) or not isinstance(v, int) for v in (a, b)) or a < 0 or b <= a:
                diagnostics.append(_diag("INVALID_TIMELINE_INTERVAL", "interval must be positive integer milliseconds", segment_id))
                continue
            if first_visual_start is None:
                first_visual_start = a
            if a < previous_end:
                diagnostics.append(_diag("TIMELINE_OVERLAP_OR_REORDER", "visual timeline must be ordered and non-overlapping", segment_id))
            previous_end = max(previous_end, b)
            if isinstance(end, int) and not isinstance(end, bool) and b > end:
                diagnostics.append(_diag("TIMELINE_EXCEEDS_SEGMENT", "timeline interval exceeds local segment duration", segment_id))
            _refs(item, "shot_refs", set(shots), segment_id, diagnostics, required=True)
            _refs(item, "phase_refs", set(phases), segment_id, diagnostics)
        if first_visual_start is not None and first_visual_start != 0:
            diagnostics.append(_diag("TIMELINE_MUST_START_AT_ZERO", "first visible timeline interval must begin at local 00:00", segment_id))
        if "reference_plan" not in segment:
            diagnostics.append(_diag("MISSING_REFERENCE_PLAN", "reference_plan must be explicit; use [] when no references are needed", segment_id))
            refs = []
        else:
            refs = segment.get("reference_plan")
            if not isinstance(refs, list):
                diagnostics.append(_diag("INVALID_REFERENCE_PLAN", "reference_plan must be a list", segment_id))
                refs = []
        seen = set()
        segment_slots = set()
        image_count = video_count = audio_count = 0
        ref_av_ms = 0
        for ref in refs:
            if not isinstance(ref, dict) or not isinstance(ref.get("logical_id"), str) or not ref["logical_id"]:
                diagnostics.append(_diag("INVALID_LOGICAL_REFERENCE", "logical_id is required", segment_id))
                continue
            if ref["logical_id"] in seen:
                diagnostics.append(_diag("DUPLICATE_LOGICAL_REFERENCE", ref["logical_id"], segment_id))
            seen.add(ref["logical_id"])
            status = ref.get("status")
            if status not in STATUSES:
                diagnostics.append(_diag("INVALID_REFERENCE_STATUS", ref["logical_id"], segment_id))
            slot = ref.get("segment_slot")
            if slot is not None:
                if isinstance(slot, bool) or not isinstance(slot, int) or slot < 1 or slot in segment_slots:
                    diagnostics.append(_diag("INVALID_OR_DUPLICATE_SEGMENT_SLOT", ref["logical_id"], segment_id))
                else:
                    segment_slots.add(slot)
            if not isinstance(ref.get("responsibilities"), list) or not ref["responsibilities"] or any(not isinstance(x, str) or not x.strip() for x in ref["responsibilities"]):
                diagnostics.append(_diag("MISSING_REFERENCE_RESPONSIBILITY", ref["logical_id"], segment_id))
            if status == "mounted":
                if not isinstance(ref.get("actual_slot"), str) or not ref["actual_slot"] or not isinstance(ref.get("mount_evidence"), str) or not ref["mount_evidence"]:
                    diagnostics.append(_diag("MISSING_ACTUAL_MOUNT_EVIDENCE", ref["logical_id"], segment_id))
            elif ref.get("actual_slot") is not None:
                diagnostics.append(_diag("FABRICATED_ACTUAL_SLOT", ref["logical_id"], segment_id))
            if ref.get("kind") not in ("image", "video", "audio"):
                diagnostics.append(_diag("INVALID_REFERENCE_KIND", ref["logical_id"], segment_id))
            if ref.get("asset_ref") is not None or ref.get("asset_version") is not None:
                diagnostics.append(_diag("LEGACY_ASSET_REF_SHAPE", ref["logical_id"], segment_id))
            source_ref = ref.get("ref")
            if source_ref is not None:
                _valid_ref(source_ref, payload.get("scope", {}), ref["logical_id"], diagnostics, require_record=True)
                asset_id = source_ref.get("record_id") if isinstance(source_ref, dict) else None
                asset = assets.get(asset_id) if isinstance(asset_id, str) else None
                if asset is None:
                    diagnostics.append(_diag("UNRESOLVED_ASSET_REF", str(asset_id), segment_id))
                elif isinstance(asset.get("ref"), dict):
                    registered = asset["ref"]
                    for field in ("scope", "artifact_id", "revision", "record_id"):
                        if source_ref.get(field) != registered.get(field):
                            diagnostics.append(_diag("ASSET_REF_MISMATCH", ref["logical_id"] + ":" + field, segment_id))
            elif not ref.get("origin") and ref.get("planned_placeholder") is not True:
                diagnostics.append(_diag("UNRESOLVED_REFERENCE_PLAN_SOURCE", ref["logical_id"], segment_id))
            if ref.get("kind") == "image":
                image_count += 1
            elif ref.get("kind") == "video":
                video_count += 1
                duration = ref.get("duration_ms", 0)
                if isinstance(duration, int) and not isinstance(duration, bool) and duration >= 0:
                    ref_av_ms += duration
            elif ref.get("kind") == "audio":
                audio_count += 1
                duration = ref.get("duration_ms", 0)
                if isinstance(duration, int) and not isinstance(duration, bool) and duration >= 0:
                    ref_av_ms += duration
        if (byteplus or seed_official) and model.get("model_id") == "seedance-2.5":
            if image_count > 30 or video_count > 10 or audio_count > 10 or image_count + video_count + audio_count > 50:
                diagnostics.append(_diag("SEEDANCE_REFERENCE_COUNT_EXCEEDED", "30 images, 10 videos, 10 audios, 50 total", segment_id))
        if byteplus and model.get("model_id") == "seedance-2.5" and ref_av_ms > 30000:
            diagnostics.append(_diag("BYTEPLUS_REFERENCE_DURATION_EXCEEDED", "video/audio reference duration exceeds 30000ms", segment_id))
        audio_events = segment.get("audio_events", [])
        if not isinstance(audio_events, list):
            diagnostics.append(_diag("INVALID_AUDIO_EVENTS", "audio_events must be a list", segment_id))
            audio_events = []
        for event in audio_events:
            if not isinstance(event, dict):
                diagnostics.append(_diag("INVALID_AUDIO_EVENT", "audio event must be object", segment_id))
                continue
            a, b = event.get("start_ms"), event.get("end_ms")
            if event.get("domain", "segment") != "segment":
                diagnostics.append(_diag("INVALID_AUDIO_DOMAIN", "audio event interval must use segment-local time", segment_id))
            if any(isinstance(v, bool) or not isinstance(v, int) for v in (a, b)) or a < 0 or b <= a:
                diagnostics.append(_diag("INVALID_AUDIO_INTERVAL", "audio interval must be positive integer milliseconds", segment_id))
            elif isinstance(end, int) and not isinstance(end, bool) and b > end:
                diagnostics.append(_diag("AUDIO_EXCEEDS_SEGMENT", "audio interval exceeds local segment duration", segment_id))
        dialogue_sources = segment.get("dialogue_sources", [])
        if not isinstance(dialogue_sources, list):
            diagnostics.append(_diag("INVALID_DIALOGUE_SOURCES", "dialogue_sources must be a list", segment_id))
            dialogue_sources = []
        dialogue_text_counts = {}
        for dialogue in dialogue_sources:
            if not isinstance(dialogue, dict) or not isinstance(dialogue.get("text"), str) or not dialogue["text"]:
                diagnostics.append(_diag("INVALID_DIALOGUE_SOURCE", "dialogue text is required", segment_id))
                continue
            dialogue_text_counts[dialogue["text"]] = dialogue_text_counts.get(dialogue["text"], 0) + 1
            safe_prompt = prompt_text if isinstance(prompt_text, str) else ""
            if dialogue["text"] not in safe_prompt:
                diagnostics.append(_diag("DIALOGUE_NOT_PRESERVED", "original dialogue missing from prompt", segment_id))
            if dialogue.get("speaker") is None or dialogue.get("source_locator") is None:
                diagnostics.append(_diag("DIALOGUE_SOURCE_UNLOCATED", "speaker and source_locator required", segment_id))
            delivery_note = dialogue.get("delivery_note")
            if delivery_note is not None:
                safe_prompt = prompt_text if isinstance(prompt_text, str) else ""
                if not isinstance(delivery_note, str) or delivery_note not in safe_prompt:
                    diagnostics.append(_diag("DIALOGUE_DELIVERY_NOTE_MISSING", "parenthetical breath/pause/performance note must be outside the preserved dialogue text", segment_id))
                else:
                    note_at = safe_prompt.find(delivery_note)
                    inside_quote = False
                    for opening, closing in (("“", "”"), ("「", "」"), ("『", "』"), ('"', '"')):
                        open_at = safe_prompt.rfind(opening, 0, note_at)
                        close_at = safe_prompt.find(closing, note_at + len(delivery_note))
                        if open_at >= 0 and close_at >= 0 and open_at < note_at < close_at:
                            inside_quote = True
                            break
                    if inside_quote:
                        diagnostics.append(_diag("DIALOGUE_DELIVERY_NOTE_INSIDE_TEXT", "delivery note cannot be embedded in quoted dialogue", segment_id))
        for text, expected_count in dialogue_text_counts.items():
            safe_prompt = prompt_text if isinstance(prompt_text, str) else ""
            if safe_prompt.count(text) != expected_count:
                diagnostics.append(_diag("DIALOGUE_OCCURRENCE_MISMATCH", "dialogue occurrences must match source occurrences", segment_id))
    missing = sorted(set(required_shots) - covered)
    if missing:
        diagnostics.append(_diag("SHOT_COVERAGE_GAP", "uncovered source shots: " + ", ".join(missing)))
    status = "ERROR" if diagnostics else ("PARTIAL" if warnings else "OK")
    for item in diagnostics + warnings:
        item["scope"] = payload.get("scope")
        item["ref"] = item.get("ref")
        item["location"] = {"segment_id": item.get("segment_id")} if item.get("segment_id") else {"record": "video_prompt"}
        item["impact"] = "blocking" if item in diagnostics else ("unverified" if item["code"] in {"UNVERIFIED_MODEL_CAPABILITY", "MISSING_MODEL_EVIDENCE"} else "review")
    return {"status": status, "diagnostics": diagnostics, "warnings": warnings,
            "coverage": {"segments": len(segments), "source_shots": len(shots),
                         "required_shots": len(required_shots), "covered_shots": len(set(required_shots) & covered),
                         "ordered_spans": sum(len(s.get("ordered_spans", [])) for s in segments.values()),
                         "planned_references": sum(len(s.get("reference_plan", [])) for s in segments.values())}}


def compile_prompts(payload):
    result = validate(payload)
    if result["status"] == "ERROR":
        raise ConfigError("VIDEO_PROMPT_VALIDATION_FAILED", str(result["diagnostics"]))
    return [{"segment_id": segment["id"], "prompt": segment["prompt"]}
            for segment in payload["segments"]]


def validate_evidence(record):
    """Validate evidence metadata shape; does not fetch URLs or claim live verification."""
    if not isinstance(record, dict):
        raise ConfigError("INVALID_EVIDENCE_RECORD", "evidence must be an object")
    required = ("claim", "scope", "source_url", "verified_on", "evidence_kind")
    missing = [key for key in required if not isinstance(record.get(key), str) or not record[key].strip()]
    if missing:
        raise ConfigError("INCOMPLETE_EVIDENCE_RECORD", ", ".join(missing))
    if record["evidence_kind"] not in {"official_model", "official_platform", "creative_guidance", "unverified"}:
        raise ConfigError("INVALID_EVIDENCE_KIND", record["evidence_kind"])
    return {"status": "OK", "evidence": dict(record)}


def write_text_atomic(path, text):
    """Write a compiled prompt artifact atomically within an existing parent directory."""
    from pathlib import Path
    target = Path(path)
    if not target.parent.is_dir():
        raise ConfigError("OUTPUT_PARENT_MISSING", str(target.parent))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent,
                                         prefix="." + target.name + ".", suffix=".tmp",
                                         delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return str(target)

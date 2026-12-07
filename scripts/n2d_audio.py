"""P13 text-only audio plan compiler.

Consumes P13 source records; it never creates or claims actual audio.
P12 generation-internal sound remains owned by P12 and must be referenced,
not duplicated as an independent P13 post-production event.
"""
import re
from n2d_core import ConfigError

KINDS = {"voice_profile", "utterance", "sound_event", "edit_link"}
MODES = {"generated_internal", "independent_post", "replacement", "mixed", "unknown"}
INTERVAL_DOMAINS = {"story", "edit", "segment", "source"}


def _required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ConfigError("MISSING_OR_INVALID_FIELD", field)
    return value.strip()


def _scope(payload):
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("project"), str) or not scope["project"].strip() \
            or not isinstance(scope.get("workline"), str) or not scope["workline"].strip():
        raise ConfigError("MISSING_SCOPE", "project and workline are required")
    return scope


def _interval(value, field):
    if not isinstance(value, dict):
        raise ConfigError("INVALID_INTERVAL", field)
    domain = value.get("domain")
    start, end = value.get("start_ms"), value.get("end_ms")
    status = value.get("status", "planned")
    if domain not in INTERVAL_DOMAINS:
        raise ConfigError("INVALID_INTERVAL", field)
    if status == "unknown":
        return {"domain": domain, "status": "unknown"}
    if isinstance(start, bool) or not isinstance(start, int) or isinstance(end, bool) or not isinstance(end, int) or start < 0 or end <= start:
        raise ConfigError("INVALID_INTERVAL", field)
    if status not in {"planned", "actual", "unknown"}:
        raise ConfigError("INVALID_INTERVAL_STATUS", field)
    if status == "actual" and not value.get("evidence_ref"):
        raise ConfigError("ACTUAL_INTERVAL_REQUIRES_EVIDENCE", field)
    return {"domain": domain, "start_ms": start, "end_ms": end, "status": status}


def _envelopes(payload):
    scope = _scope(payload)
    rows = payload.get("records")
    if not isinstance(rows, list) or not rows:
        raise ConfigError("MISSING_AUDIO_RECORDS", "records must contain P13 source RecordEnvelope objects")
    seen = set()
    normalized = []
    for row in rows:
        if not isinstance(row, dict) or row.get("kind") not in KINDS or not isinstance(row.get("payload"), dict):
            raise ConfigError("INVALID_AUDIO_RECORD", str(row))
        if row.get("scope", {}).get("project") != scope["project"] or row.get("scope", {}).get("workline") != scope["workline"]:
            raise ConfigError("REFERENCE_SCOPE_MISMATCH", str(row.get("id")))
        locator, version = row.get("source_locator"), row.get("version")
        if not isinstance(locator, dict) or not locator.get("artifact_id") or not locator.get("path"):
            raise ConfigError("MISSING_SOURCE_LOCATOR", str(row.get("id")))
        if not isinstance(version, dict) or not version.get("revision") or not re.fullmatch(r"[0-9a-f]{64}", str(version.get("sha256", ""))):
            raise ConfigError("INVALID_SOURCE_VERSION", str(row.get("id")))
        key = (row.get("kind"), row.get("id"))
        if not isinstance(key[1], str) or not key[1].strip() or key in seen:
            raise ConfigError("DUPLICATE_OR_INVALID_RECORD", str(key))
        seen.add(key)
        normalized.append(row)
    return scope, normalized


def compile_audio(payload):
    """Compile explicit P13 source records into a reusable text execution plan."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
    scope, rows = _envelopes(payload)
    source_diagnostics = payload.get("source_diagnostics")
    if source_diagnostics is not None and not isinstance(source_diagnostics, list):
        raise ConfigError("INVALID_SOURCE_DIAGNOSTICS", "source_diagnostics")
    blocking = {"MALFORMED_RECORD", "INVALID_RECORD", "STALE_REFERENCE", "UNRESOLVED_REFERENCE",
                "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE", "DEPENDENCY_CYCLE"}
    blocked = [item for item in (source_diagnostics or []) if isinstance(item, dict) and item.get("code") in blocking]
    if blocked:
        raise ConfigError("SOURCE_RECORDS_NOT_CLEAN", ", ".join(item["code"] for item in blocked))
    profiles = {r["id"]: r["payload"] for r in rows if r["kind"] == "voice_profile"}
    utterances = [r for r in rows if r["kind"] == "utterance"]
    events = [r for r in rows if r["kind"] == "sound_event"]
    links = [r for r in rows if r["kind"] == "edit_link"]
    if not (profiles or utterances or events or links):
        raise ConfigError("EMPTY_AUDIO_PLAN", "at least one P13 audio record is required")

    lines = ["声音与后期执行提示词（文字计划；不是音频生成结果）"]
    if profiles:
        lines.append("\n【角色声音基准】")
        for record_id, item in profiles.items():
            character = item.get("character_ref", "未指定角色引用")
            lines.append(f"- {record_id}｜角色：{character}｜音色：{item.get('timbre', '未指定')}｜音域：{item.get('range', '未指定')}｜咬字：{item.get('articulation', '未指定')}｜呼吸：{item.get('breath', '未指定')}｜节奏：{item.get('pace', '按具体表演决定')}｜适用状态：{item.get('applicable_state', '未限定')}｜例外：{item.get('exceptions', '无额外声明')}")
    if utterances:
        lines.append("\n【逐句配音与原对白】")
        for row in utterances:
            item = row["payload"]
            _required_text(item.get("original_text"), f"{row['id']}.original_text")
            locator = item.get("script_locator")
            if not isinstance(locator, dict) or not locator.get("artifact_id") or not locator.get("revision") \
                    or not isinstance(locator.get("scope"), dict) or locator["scope"].get("project") != scope["project"] \
                    or locator["scope"].get("workline", scope["workline"]) != scope["workline"]:
                raise ConfigError("INVALID_SCRIPT_LOCATOR", row["id"])
            spans = item.get("source_spans")
            if not isinstance(spans, list) or not spans:
                raise ConfigError("MISSING_SOURCE_SPANS", row["id"])
            for index, span in enumerate(spans):
                if not isinstance(span, dict) or not (span.get("selector") or span.get("source_ref") or
                        (isinstance(span.get("start"), int) and isinstance(span.get("end"), int) and span["end"] > span["start"])):
                    raise ConfigError("INVALID_SOURCE_SPAN", f"{row['id']}[{index}]")
            voice_ref = item.get("voice_ref")
            if isinstance(voice_ref, str) and voice_ref not in profiles:
                raise ConfigError("UNRESOLVED_VOICE_PROFILE", f"{row['id']}:{voice_ref}")
            if isinstance(voice_ref, dict) and voice_ref.get("record_id") not in profiles:
                raise ConfigError("UNRESOLVED_VOICE_PROFILE", row["id"])
            if item.get("mode", "unknown") not in MODES:
                raise ConfigError("INVALID_AUDIO_MODE", row["id"])
            intervals = item.get("planned_intervals", [])
            if not isinstance(intervals, list):
                raise ConfigError("INVALID_INTERVAL_LIST", row["id"])
            checked = [_interval(v, f"{row['id']}.planned_intervals") for v in intervals]
            lines.append(f"- {row['id']}｜原对白（逐字保留）：{item['original_text']}｜说话者：{item.get('speaker_ref', '未指定')}｜对象：{item.get('addressee', '未指定')}｜表演：{item.get('delivery', '待专业设计')}｜声音模式：{item.get('mode', 'unknown')}｜声线引用：{voice_ref or '未指定'}｜源定位：{item['script_locator']}｜源区间：{spans}｜计划时间：{checked or '未知/待定'}")
    if events:
        lines.append("\n【独立后期声音事件】")
        for row in events:
            item = row["payload"]
            if item.get("production_role") == "generated_internal" or item.get("mode") == "generated_internal":
                raise ConfigError("P12_SOUND_FACT_DUPLICATED", row["id"])
            if item.get("mode", "unknown") not in MODES:
                raise ConfigError("INVALID_AUDIO_MODE", row["id"])
            interval = _interval(item["interval"], f"{row['id']}.interval") if item.get("interval") else None
            lines.append(f"- {row['id']}｜类型：{item.get('kind', '未指定')}｜声源：{item.get('source_ref', '未指定')}｜空间/听者视角：{item.get('space', '未指定')} / {item.get('listener_perspective', '未指定')}｜音色/材质：{item.get('material_or_timbre', '按场景设计')}｜动态/优先级：{item.get('dynamics', '未指定')} / {item.get('priority', '未指定')}｜避让：{item.get('ducking', '未指定')}｜职责：{item.get('mode', 'unknown')}｜时间：{interval or '未知/待定'}｜参考计划：{item.get('reference_plan', '无')}")
    if links:
        lines.append("\n【剪辑、声桥与轨道衔接】")
        for row in links:
            item = row["payload"]
            for field in ("from_span", "to_span"):
                value = item.get(field)
                if not ((isinstance(value, str) and value.strip()) or
                        (isinstance(value, dict) and (value.get("id") or value.get("selector") or value.get("ref")))):
                    raise ConfigError("INVALID_EDIT_SPAN", f"{row['id']}.{field}")
            lines.append(f"- {row['id']}｜从：{item['from_span']}｜至：{item['to_span']}｜切点：{item.get('cut_kind', '未指定')}｜视觉匹配：{item.get('visual_match', '未指定')}｜声桥：{item.get('sound_bridge', '无额外声桥')}｜计划重叠：{_interval(item['planned_overlap'], row['id'] + '.planned_overlap') if item.get('planned_overlap') else '未指定'}｜理由：{item.get('rationale', '未指定')}")
    lines.extend(["", "【交付状态】", "- 本输出仅为文字声音/配音/剪辑计划，不生成音频文件。", "- 计划时间不等于实测时长；实际录音、混音、听审及版权证据均须独立记录。", "- P12生成内声音仍以P12事件为事实源；此处只表达独立后期职责及明确引用。"])
    refs = [{"id": r["id"], "kind": r["kind"], "source_locator": r["source_locator"], "version": r["version"]} for r in rows]
    diagnostics = list(source_diagnostics or [])
    if source_diagnostics is None:
        diagnostics.append({"code": "SOURCE_DIAGNOSTICS_NOT_PROVIDED"})
    source_index_status = "CLEAN" if source_diagnostics == [] else "UNVERIFIED"
    return {"scope": scope, "prompt": "\n".join(lines), "source_refs": refs,
            "coverage": {"voice_profiles": len(profiles), "utterances": len(utterances),
                         "sound_events": len(events), "edit_links": len(links), "source_records": len(rows)},
            "diagnostics": diagnostics, "status": "OK" if source_index_status == "CLEAN" else "PARTIAL",
            "source_index_status": source_index_status,
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE",
            "recording_status": "NOT_CLAIMED", "source_text_verification": "NOT_PERFORMED",
            "acceptance_status": "NOT_ACCEPTED"}

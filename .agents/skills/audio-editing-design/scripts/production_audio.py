"""P13 text-only audio/voice/edit prompt compiler.

Consumes explicit indexed records; it never infers missing creative facts.
"""
from production_state import ConfigError

try:
    from production_gate_contract import contract_result
except ImportError:
    def contract_result(function):
        return function



SPEECH_CATEGORIES = ("dialogue", "os", "vo", "voice", "voice_over", "monologue")
KINDS = ("voice_profile", "soundscape", "utterance", "sound_event", "edit_link", "bgm_cue")
SECTION_TITLES = ("声音策略与生成/后期归属表", "逐句后期配音提示词",
                  "后期环境、动作与特殊音效提示词",
                  "音乐情绪曲线、BGM Cue Sheet 及提示词",
                  "声音剪辑、声桥与混音", "声音验收及未验证事项")
SECTIONS = (("voice_profile", "声音策略与生成/后期归属表"),
            ("utterance", "逐句后期配音提示词"),
            ("sound_event", "后期环境、动作与特殊音效提示词"),
            ("bgm_cue", "音乐情绪曲线、BGM Cue Sheet 及提示词"),
            ("edit_link", "声音剪辑、声桥与混音"))


BRIDGE_MODES = ("j_cut", "l_cut", "continuous_bed", "hard_cut")


def _bridge_ref_shape(value):
    return isinstance(value, dict) and isinstance(value.get("scope"), dict) and all(
        isinstance(value.get(k), str) and value[k].strip()
        for k in ("artifact_id", "record_id", "revision"))


def bridge_structure_errors(payload):
    """Validate the optional structured bridge on an edit_link payload.

    Legacy free-text sound_bridge remains legal. Structured bridge is explicit;
    a hard cut or other intentional absence never requires invented endpoints.
    """
    bridge = payload.get("bridge")
    if bridge is None:
        return []
    if not isinstance(bridge, dict):
        return ["INVALID_SOUND_BRIDGE"]
    errors = []
    mode = bridge.get("mode")
    if mode not in BRIDGE_MODES:
        errors.append("INVALID_SOUND_BRIDGE")
    if mode == "hard_cut":
        return errors
    if bridge.get("owner") != "post":
        errors.append("SOUND_BRIDGE_OWNER_CONFLICT")
    if mode == "j_cut" and (type(bridge.get("lead_ms")) is not int or bridge.get("lead_ms", 0) <= 0):
        errors.append("INVALID_SOUND_BRIDGE")
    if mode == "l_cut" and (type(bridge.get("tail_ms")) is not int or bridge.get("tail_ms", 0) <= 0):
        errors.append("INVALID_SOUND_BRIDGE")
    if mode == "continuous_bed":
        continuity = bridge.get("continuity")
        if not isinstance(continuity, dict) or any(
                not isinstance(continuity.get(k), str) or not continuity[k].strip()
                for k in ("soundfield", "loudness", "join")):
            errors.append("INVALID_SOUND_BRIDGE")
    for side in ("from", "to"):
        endpoint = bridge.get(side)
        if not isinstance(endpoint, dict):
            errors.append("SOUND_BRIDGE_ENDPOINT_MISSING")
            continue
        for field in ("segment_ref", "sound_event_ref"):
            if not _bridge_ref_shape(endpoint.get(field)):
                errors.append("SOUND_BRIDGE_ENDPOINT_MISSING")
        if not isinstance(endpoint.get("shot_ref"), str) or not endpoint["shot_ref"].strip():
            errors.append("SOUND_BRIDGE_ENDPOINT_MISSING")
        window = endpoint.get("window")
        if (not isinstance(window, dict) or not isinstance(window.get("domain"), str) or not window["domain"].strip()
                or type(window.get("start_ms")) is not int or type(window.get("end_ms")) is not int
                or window.get("start_ms", -1) < 0 or window.get("end_ms", 0) <= window.get("start_ms", 0)):
            errors.append("SOUND_BRIDGE_RANGE_INVALID")
    return errors


def _diag(code, location, detail=""):
    return {"code": code, "location": location, "detail": detail}


def validate_cue(p):
    """Validate explicit cue declarations; evidence presence is not evidence verification."""
    errors = []
    for field in ("cue_id", "cue_version", "narrative_function"):
        if not isinstance(p.get(field), str) or not p[field].strip():
            errors.append(field)
    if p.get("cue_id") != p.get("id"):
        errors.append("cue_id")
    if not isinstance(p.get("scope_ref"), dict) or not p["scope_ref"]:
        errors.append("scope_ref")
    for field, allowed in {
        "music_state": ("enter", "continue", "change", "exit", "silence"),
        "relation_to_p12": ("none", "supplement", "replace"),
        "time_basis": ("unset", "estimated", "actual"),
        "cue_design_status": ("planned", "revised", "approved"),
        "audio_asset_status": ("not_created", "generated_or_sourced", "selected", "placed"),
        "review_status": ("not_reviewed", "text_reviewed", "audio_reviewed"),
        "rights_status": ("not_applicable", "unknown", "pending_check", "verified", "restricted"),
    }.items():
        if p.get(field) not in allowed:
            errors.append(field)
    refs = p.get("p12_audio_refs", [])
    if not isinstance(refs, list) or any(not isinstance(ref, dict) or not ref for ref in refs):
        errors.append("p12_audio_refs")
    if p.get("source_layer") != "P13":
        errors.append("source_layer")
    if isinstance(refs, list):
        for ref in refs:
            if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict) or not all(
                    isinstance(ref.get(k), str) and ref[k].strip()
                    for k in ("artifact_id", "record_id", "revision", "sha256", "selector")):
                errors.append("p12_audio_refs")
    if p.get("relation_to_p12") == "none" and refs:
        errors.append("relation_to_p12")
    if p.get("relation_to_p12") in ("supplement", "replace"):
        if not refs or not isinstance(p.get("relation_basis"), dict) or not all(
                isinstance(p["relation_basis"].get(k), str) and p["relation_basis"][k].strip()
                for k in ("reason", "range", "approval")):
            errors.append("relation_basis")
    if p.get("time_basis") == "actual":
        interval = p.get("actual_in_out")
        if not isinstance(interval, dict) or not isinstance(interval.get("domain"), str) or not interval["domain"].strip() or type(interval.get("start_ms")) is not int or type(interval.get("end_ms")) is not int or not 0 <= interval["start_ms"] < interval["end_ms"] or not p.get("actual_time_evidence"):
            errors.append("actual_in_out")
    elif p.get("actual_in_out") is not None:
        errors.append("actual_in_out")
    if p.get("review_status") == "audio_reviewed" and (p.get("audio_asset_status") == "not_created" or not p.get("audio_review_evidence")):
        errors.append("audio_review_evidence")
    if p.get("rights_status") == "verified" and (p.get("audio_asset_status") == "not_created" or not p.get("rights_source")):
        errors.append("rights_source")
    return errors


@contract_result
def validate_audio(data):
    diagnostics = []
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_SCHEMA_VERSION", "schema_version")],
                "coverage": {"records": 0}}
    scope = data.get("scope")
    if not isinstance(scope, dict) or not all(isinstance(scope.get(k), str) and scope[k].strip() for k in ("project", "workline")):
        diagnostics.append(_diag("INVALID_SCOPE", "scope", "project and workline are required"))
    rows = data.get("records")
    if not isinstance(rows, list):
        diagnostics.append(_diag("INVALID_RECORDS", "records", "records must be an array"))
        rows = []
    seen = set()
    for index, row in enumerate(rows):
        loc = f"records[{index}]"
        if not isinstance(row, dict) or row.get("kind") not in KINDS or not isinstance(row.get("payload"), dict):
            diagnostics.append(_diag("INVALID_RECORD", loc))
            continue
        payload = row["payload"]
        if payload.get("kind") != row["kind"] or payload.get("id") != row.get("id"):
            diagnostics.append(_diag("RECORD_IDENTITY_MISMATCH", loc))
        row_scope = row.get("scope")
        if not isinstance(row_scope, dict) or not all(
                isinstance(row_scope.get(k), str) and row_scope[k].strip()
                for k in ("project", "workline")):
            diagnostics.append(_diag("INVALID_SCOPE", f"{loc}.scope"))
            continue
        if not isinstance(row.get("id"), str) or not row["id"].strip():
            diagnostics.append(_diag("INVALID_RECORD_ID", loc))
            continue
        key = (row_scope["workline"], row["id"])
        if key in seen:
            diagnostics.append(_diag("DUPLICATE_RECORD", loc, str(key)))
        seen.add(key)
        required = {
            "voice_profile": {"script_ref": dict, "speaker_kind": str, "voice_state": str,
                              "description_locator": dict, "lock_locator": dict, "audio_refs": list},
            "soundscape": {"style_ref": dict, "palette_locator": dict},
            "utterance": {"sound_event_ref": dict, "speaker_ref": dict, "voice_profile_ref": dict,
                          "script_ref": dict, "original_text": str, "interval": dict,
                          "performance_locator": dict},
            "sound_event": {"owner": str, "source_ref": str, "interval": dict},
            "edit_link": {"sound_event_ref": dict, "from_span": str, "to_span": str},
            "bgm_cue": {"sound_event_ref": dict},
        }[row["kind"]]
        for field, expected in required.items():
            value = payload.get(field)
            if not isinstance(value, expected) or (expected is str and not value.strip()):
                diagnostics.append(_diag("MISSING_OR_INVALID_FIELD", f"{loc}.{field}"))
        if row["kind"] == "bgm_cue":
            diagnostics.extend(_diag("INVALID_CUE_FIELD", f"{loc}.{field}") for field in validate_cue(payload))
        if row["kind"] == "edit_link":
            diagnostics.extend(_diag(code, f"{loc}.bridge", "structured bridge") for code in bridge_structure_errors(payload))
        if row["kind"] == "sound_event" and isinstance(payload.get("interval"), dict):
            interval = payload["interval"]
            start, end = interval.get("start_ms"), interval.get("end_ms")
            if (not isinstance(interval.get("domain"), str) or not interval["domain"]
                    or type(start) is not int or type(end) is not int or start < 0 or end <= start):
                diagnostics.append(_diag("INVALID_INTERVAL", f"{loc}.interval"))
            if interval.get("status") not in (None, "planned", "unknown", "measured"):
                diagnostics.append(_diag("INVALID_INTERVAL_STATUS", f"{loc}.interval.status"))
    seen_bridges = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or (row.get("kind") or (row.get("payload") or {}).get("kind")) != "edit_link":
            continue
        payload = row.get("payload", {})
        bridge = payload.get("bridge") if isinstance(payload, dict) else None
        if not isinstance(bridge, dict) or bridge.get("mode") == "hard_cut":
            continue
        if bridge_structure_errors(payload):
            continue
        signature = tuple((bridge[k]["segment_ref"]["artifact_id"], bridge[k]["segment_ref"]["record_id"])
                          for k in ("from", "to")) + (bridge["mode"],)
        if signature in seen_bridges:
            diagnostics.append(_diag("SOUND_BRIDGE_DUPLICATE_BINDING", f"records[{index}].bridge", str(signature)))
        seen_bridges[signature] = index
    errors = diagnostics
    return {"status": "ERROR" if errors else "OK", "diagnostics": diagnostics,
            "coverage": {"records": len(rows), **{kind: sum(isinstance(r, dict) and r.get("kind") == kind for r in rows)
                                                  for kind in KINDS}}}


def _record_text(row):
    p = row["payload"]
    if row["kind"] == "soundscape":
        return "声景基准定位：" + str(p.get("palette_locator")) + "；风格引用：" + str(p.get("style_ref"))
    if row["kind"] == "voice_profile":
        facts = [f"{k}：{p[k]}" for k in ("timbre", "range", "articulation", "breath", "pace", "applicable_state", "exceptions") if p.get(k) not in (None, "", [], {})]
        return f"角色引用：{p['character_ref']}\n" + "\n".join(facts)
    if row["kind"] == "utterance":
        return (f"说话者：{p['speaker_ref']}\n原对白：{p['original_text']}\n"
                f"剧本定位：{p.get('script_locator', p['script_ref'])}\n表演要求：{p.get('delivery', '未指定')}\n"
                f"声音模式：{p.get('mode', '未指定')}")
    if row["kind"] == "sound_event":
        interval = p["interval"]
        return (f"事件类型：{p.get('event_kind', p.get('type', '未指定'))}\n"
                f"来源：{p['source_ref']}\n时间域：{interval['domain']}，"
                f"{interval['start_ms']}–{interval['end_ms']} ms（{interval.get('status', 'unknown')}）\n"
                f"声音设计：{p.get('description', p.get('material_or_timbre', '未指定'))}")
    if row["kind"] == "bgm_cue":
        fields = ("narrative_function", "emotional_curve", "music_state", "planned_in_out",
                  "time_basis", "actual_in_out", "sonic_palette", "dialogue_sfx_avoidance",
                  "search_terms", "selection_filters", "original_music_prompt", "restrictions",
                  "relation_to_p12", "relation_basis", "cue_design_status", "audio_asset_status",
                  "review_status", "rights_status")
        return "\n".join(f"{k}：{p[k]}" for k in fields if p.get(k) not in (None, "", [], {}))
    if isinstance(p.get('bridge'), dict):
        bridge = p['bridge']
        if bridge.get('mode') == 'hard_cut':
            bridge_text = '硬切（无需声桥）'
        else:
            bridge_text = '%s：%s → %s，owner=%s' % (
                bridge.get('mode', '未指定'), bridge.get('from', {}).get('shot_ref', '未指定'),
                bridge.get('to', {}).get('shot_ref', '未指定'), bridge.get('owner', '未指定'))
    else:
        bridge_text = p.get('sound_bridge', '未指定')
    return (f"剪辑关系：{p['from_span']} → {p['to_span']}\n"
            f"切换方式：{p.get('cut_kind', '未指定')}\n声桥：{bridge_text}\n"
            f"依据：{p.get('rationale', '未指定')}")


def compile_audio(data):
    validation = validate_audio(data)
    if validation["status"] == "ERROR":
        raise ConfigError("AUDIO_STRUCTURE_INVALID", ", ".join(d["code"] for d in validation["diagnostics"]))
    rows = data["records"]
    by_kind = {kind: [r for r in rows if r["kind"] == kind] for kind in KINDS}
    rendered = []

    def block(title, selected, empty):
        rendered.append("【%s】" % title)
        rendered.extend(_record_text(row) for row in selected)
        if not selected:
            rendered.append(empty)

    baseline = by_kind.get("voice_profile", []) + by_kind.get("soundscape", [])
    block(SECTION_TITLES[0], baseline,
          "本范围无此后期任务：未登记角色声线/声景基准，不据此推断无声。")
    if by_kind.get("sound_event"):
        rendered.append("\n".join(
            "声音事件 %s：%s，owner=%s" % (
                row["id"], row["payload"].get("event_kind", row["payload"].get("type", "未指定")),
                row["payload"].get("owner", "未指定"))
            for row in by_kind["sound_event"]))
    block(SECTION_TITLES[1], by_kind.get("utterance", []),
          "本范围无此后期任务：无需独立后期配音的逐句记录。")
    post_effects = [row for row in by_kind["sound_event"] if row["payload"]["owner"] == "post"
                    and row["payload"].get("category") not in SPEECH_CATEGORIES]
    block(SECTION_TITLES[2], post_effects,
          "本范围无此后期任务：无独立后期环境/拟音/特殊音效记录。")
    block(SECTION_TITLES[3], by_kind.get("bgm_cue", []),
          "本范围无此后期任务：无 BGM Cue；如实际无配乐应写明确静默/环境声策略。")
    block(SECTION_TITLES[4], by_kind.get("edit_link", []),
          "本范围无此后期任务：无独立声音剪辑链接。")
    rendered.append("【%s】\n逐项核对原台词与身份、固定声线、重复事件、同步点、时长估算、Cue 与画面节拍、声音版权依据、参考挂载及真实音频待验证；未生成即标记不可验证，不称已试听。" % SECTION_TITLES[5])
    return {"prompt": "\n\n".join(rendered),
            "section_order": list(SECTION_TITLES),
            "semantic_status": "NEEDS_REVIEW",
            "media_readiness": "NOT_APPLICABLE",
            "coverage": validation["coverage"],
            "source_records": [{"id": r["id"], "kind": r["kind"],
                "source_locator": r.get("source_locator"), "version": r.get("version")} for r in rows]}


def _bridge_ref_match(ref, kind, indexed_records):
    """Return (matched row or None, version_mismatch flag)."""
    if not isinstance(ref, dict):
        return None, False
    candidates = [row for row in indexed_records if isinstance(row, dict)
                  and (row.get("kind") or (row.get("payload") or {}).get("kind")) == kind]
    matches = [row for row in candidates if row.get("scope") == ref.get("scope")
               and row.get("source_locator", {}).get("artifact_id") == ref.get("artifact_id")
               and row.get("id") == ref.get("record_id")
               and row.get("version", {}).get("revision") == ref.get("revision")]
    if len(matches) == 1:
        return matches[0], False
    any_version = [row for row in candidates if row.get("scope") == ref.get("scope")
                   and row.get("source_locator", {}).get("artifact_id") == ref.get("artifact_id")
                   and row.get("id") == ref.get("record_id")]
    return None, bool(any_version)


@contract_result
def validate_audio_bridges(payload, indexed_records):
    """Resolve structured P13 sound bridges to the actual segment, shot and event endpoints."""
    diagnostics = []
    if not isinstance(payload, dict) or not isinstance(indexed_records, list):
        return diagnostics
    for index, row in enumerate(payload.get("records", [])):
        if not isinstance(row, dict) or (row.get("kind") or (row.get("payload") or {}).get("kind")) != "edit_link":
            continue
        item = row.get("payload", {})
        bridge = item.get("bridge") if isinstance(item, dict) else None
        if not isinstance(bridge, dict) or bridge.get("mode") == "hard_cut":
            continue
        for side in ("from", "to"):
            endpoint = bridge.get(side)
            if not isinstance(endpoint, dict):
                continue
            loc = f"records[{index}].bridge.{side}"
            segment, stale = _bridge_ref_match(endpoint.get("segment_ref"), "generation_segment", indexed_records)
            if segment is None:
                diagnostics.append(_diag("SOUND_BRIDGE_SOURCE_VERSION_MISMATCH" if stale else "SOUND_BRIDGE_SOURCE_UNRESOLVED", loc + ".segment_ref"))
            else:
                segment_ref = endpoint.get("segment_ref", {})
                if segment_ref.get("scope") != row.get("scope"):
                    diagnostics.append(_diag("SOUND_BRIDGE_SCOPE_MISMATCH", loc + ".segment_ref"))
                if segment_ref.get("record_id") != item.get("from_span" if side == "from" else "to_span"):
                    diagnostics.append(_diag("SOUND_BRIDGE_ENDPOINT_SPAN_MISMATCH", loc + ".segment_ref", str(segment_ref.get("record_id"))))
                window = endpoint.get("window")
                if isinstance(window, dict) and window.get("domain") != "segment:" + str(segment_ref.get("record_id")):
                    diagnostics.append(_diag("SOUND_BRIDGE_WINDOW_DOMAIN_MISMATCH", loc + ".window", str(window.get("domain"))))
                segment_data = _segment_data(segment)
                shot_refs = set()
                for shot in segment_data.get("shot_map", []) or []:
                    if isinstance(shot, dict) and isinstance(shot.get("shot_ref"), str):
                        shot_refs.add(shot["shot_ref"])
                for shot in segment_data.get("ordered_spans", []) or []:
                    if isinstance(shot, dict) and isinstance(shot.get("shot_ref"), str):
                        shot_refs.add(shot["shot_ref"])
                if endpoint.get("shot_ref") not in shot_refs:
                    diagnostics.append(_diag("SOUND_BRIDGE_SHOT_UNRESOLVED", loc + ".shot_ref", str(endpoint.get("shot_ref"))))
                elif (segment_data.get("planning_contract") == "director_segments_v1"
                      and isinstance(window, dict) and type(window.get("start_ms")) is int
                      and type(window.get("end_ms")) is int):
                    # Audio may lead or trail. Its declared endpoint must still touch this occurrence.
                    intervals = [span.get("local_interval") for span in segment_data.get("ordered_spans", [])
                                 if isinstance(span, dict) and span.get("shot_ref") == endpoint["shot_ref"]]
                    if not any(isinstance(iv, dict) and iv.get("domain") == "segment"
                               and type(iv.get("start_ms")) is int and type(iv.get("end_ms")) is int
                               and max(iv["start_ms"], window["start_ms"]) < min(iv["end_ms"], window["end_ms"])
                               for iv in intervals):
                        diagnostics.append(_diag("SOUND_BRIDGE_ENDPOINT_SPAN_MISMATCH", loc + ".window",
                                                 str(endpoint["shot_ref"])))
                duration = segment_data.get("planned_generation_duration_ms")
                window = endpoint.get("window")
                if type(duration) is not int:
                    diagnostics.append(_diag("SOUND_BRIDGE_RANGE_UNVERIFIED", loc + ".window"))
                elif isinstance(window, dict) and type(window.get("start_ms")) is int and type(window.get("end_ms")) is int and window["end_ms"] > duration:
                    diagnostics.append(_diag("SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS", loc + ".window", "segment duration %s" % duration))
            event, stale_event = _bridge_ref_match(endpoint.get("sound_event_ref"), "sound_event", indexed_records)
            if event is None:
                diagnostics.append(_diag("SOUND_BRIDGE_SOURCE_VERSION_MISMATCH" if stale_event else "SOUND_BRIDGE_SOUND_EVENT_UNRESOLVED", loc + ".sound_event_ref"))
            elif event.get("payload", {}).get("owner") not in (None, "post"):
                diagnostics.append(_diag("SOUND_BRIDGE_OWNER_CONFLICT", loc + ".sound_event_ref", str(event.get("payload", {}).get("owner"))))
    return diagnostics


def _sound_check(location, ok, field, actual, expected, owner="audio-editing-design"):
    if not ok:
        diag = _handoff_error("P13_SEAM_INVALID", location, field, actual, expected)
        diag.update(responsible_owner=owner, reason="声源、声窗或相邻边不符",
                    requirement_source="audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04",
                    required_method="回两端发声事实、执行时窗和后期剪辑点复核，重验原边")
        raise ConfigError(diag["code"], location + " " + field, diagnostic=diag)


def seam_audio(seams, rows):
    """Resolve the audio of actual neighbours without judging a finished mix."""
    from functools import partial
    result, used, emitted, endpoints = [], set(), {}, {}
    for edge in seams["edges"]:
        key = edge["id"]
        check = partial(_sound_check, key)
        scope = edge["left"]["ref"]["scope"]

        decision = edge["right"]["wiring"]["incoming"].get("sound_bridge")
        check(isinstance(decision, dict) and type(decision.get("required")) is bool
              and isinstance(decision.get("basis"), str) and decision["basis"].strip(),
              "sound_bridge", decision, "需桥、无桥或静默的具体依据")
        events = {}
        for side, name in (("from", "left"), ("to", "right")):
            ref = edge[name]["ref"]
            segment = _audio_target(ref, "generation_segment", rows, scope)
            check(segment, side, ref, "当前执行段", "shot-prompt-design")
            endpoints[id(segment)] = key
            p = segment["payload"]
            events[side] = []
            for link in p["sound_refs"]:
                row = _audio_target(link, "sound_event", rows, scope)
                check(row, side + ".sound_refs", link, "同版声音事件", "shot-prompt-design")
                event = row["payload"]
                window = event["interval"]
                shot = event.get("shot_ref") or event["source_ref"]
                occurrences = [s for s in p["ordered_spans"] if s["shot_ref"] == shot]
                check(occurrences, side + ".shot_ref", shot, "事件所属源镜", "storyboard-development")
                start, end = window["start_ms"], window["end_ms"]
                check(event["owner"] in ("post", "generation"), side + ".owner", event["owner"], "唯一声音归属")
                check(window["domain"] in ("segment", "segment:" + segment["id"])
                      and any(s["local_interval"]["start_ms"] <= start < end <= s["local_interval"]["end_ms"]
                              for s in occurrences), side + ".interval", window, occurrences, "shot-prompt-design")
                if event["owner"] == "generation":
                    identity = (link["artifact_id"], link["record_id"])
                    check(not any(e["ref"] == link for e in events[side]) and emitted.setdefault(identity, ref) == ref,
                          side + ".sync", link, "同一同步事件只生成一次", "shot-prompt-design")
                events[side].append(dict(ref=link, shot=shot, owner=event["owner"], interval=window,
                                         source=event["source_ref"], locator=row["source_locator"]))

        evidence = dict(decision=decision, events=events, listening="NOT_EVALUATED")
        if decision["required"]:
            link = decision.get("edit_link_ref")
            edit = _audio_target(link, "edit_link", rows, scope)
            check(edit and edit["scope"] == scope, "edit_link_ref", link, "同版后期剪辑记录")
            data = edit["payload"]
            bridge = data.get("bridge")
            check(isinstance(bridge, dict) and not bridge_structure_errors(data) and bridge["mode"] != "hard_cut"
                  and not validate_audio_bridges({"records": [edit]}, rows), "bridge", bridge, "有效双端声桥")
            for side, name in (("from", "left"), ("to", "right")):
                point = bridge[side]
                ref = edge[name]["ref"]
                check(_audio_target(point["segment_ref"], "generation_segment", rows, scope) is
                      _audio_target(ref, "generation_segment", rows, scope), side + ".segment_ref",
                      point["segment_ref"], ref)
                event = _audio_target(point["sound_event_ref"], "sound_event", rows, scope)
                actual = next((e for e in events[side] if e["owner"] == "post" and
                               _audio_target(e["ref"], "sound_event", rows, scope) is event), None)
                check(actual and actual["shot"] == point["shot_ref"], side + ".sound_event_ref",
                      point["sound_event_ref"], events[side])
                a, b = point["window"]["start_ms"], point["window"]["end_ms"]
                cut = edge[name]["interval"]
                check(actual["interval"]["start_ms"] <= a < b <= actual["interval"]["end_ms"]
                      and (b == cut[1] - cut[0] if side == "from" else a == 0),
                      side + ".window", point["window"], actual["interval"])
                if (side, bridge["mode"]) in (("from", "j_cut"), ("to", "l_cut")):
                    field = "lead_ms" if side == "from" else "tail_ms"
                    check(bridge[field] <= b-a, field, bridge[field], b-a)
            origins = {"j_cut": ("to",), "l_cut": ("from",)}.get(bridge["mode"], ("from", "to"))
            check(_audio_target(data["sound_event_ref"], "sound_event", rows, scope) in
                  [_audio_target(bridge[k]["sound_event_ref"], "sound_event", rows, scope) for k in origins],
                  "sound_event_ref", data["sound_event_ref"], origins)
            used.add(id(edit))
            evidence.update(bridge=bridge, locator=edit["source_locator"])
        else:
            check("edit_link_ref" not in decision, "sound_bridge", decision, "无桥不挂接")
        result.append(dict(edge, audio=evidence))

    # A structured bridge touching the reviewed executions cannot disappear behind a no-bridge claim.
    for row in rows:
        if row["kind"] != "edit_link" or id(row) in used:
            continue
        bridge = row["payload"].get("bridge")
        if not bridge or bridge_structure_errors(row["payload"]) or bridge["mode"] == "hard_cut":
            continue
        for side in ("from", "to"):
            target = _audio_target(bridge[side]["segment_ref"], "generation_segment", rows, row["scope"])
            if id(target) in endpoints:
                _sound_check(endpoints[id(target)], False, "edit_link", row["id"], "与实际相邻边一致的声桥")
    return dict(seams, edges=result)


def _segment_data(row):
    """Registered rows expose segment fields directly. Standalone records may wrap them."""
    data = row.get("payload", {})
    return data if "sound_refs" in data else data.get("segment", data)


def _audio_target(ref, kind, rows, scope):
    if not isinstance(ref, dict):
        return None
    row, _ = _bridge_ref_match(ref, kind, rows)
    if row is None or (ref.get("sha256") and ref["sha256"] != row["version"].get("sha256")):
        return None
    if row["scope"] == scope:
        return row
    access = row.get("access", {})
    if (row["scope"].get("project") == scope["project"] and access.get("shared") is True
            and access.get("requested_workline") == scope["workline"]):
        return row
    return None


def _handoff_error(code, location, field, actual, expected):
    module = "N2D-P13-M03" if code.startswith("P13_CUE_") else "N2D-P13-M02"
    return {**_diag(code, location, f"{field}: {actual!r} / expected {expected!r}"),
            "field": field, "actual": actual, "limit": expected, "gate_id": code,
            "requirement_source": "audio-editing-design/references/voice-sound-music-editing.md#" + module,
            "responsible_owner": "audio-editing-design", "evidence": {"record": location},
            "required_method": f"按 {module} 核同版引用与归属，回原事件修复并复验"}


def _check_speech(event, rows, scope, diagnostics):
    """Join a voiced event to its confirmed voice and, for post only, its utterance."""
    data = event["payload"]
    label = event["id"]
    voice = _audio_target(data.get("voice_profile_ref"), "voice_profile", rows, scope)
    if voice is None:
        diagnostics.append(_diag("P13_VOICE_UNRESOLVED", label, "voice_profile_ref"))
    utterances = []
    for row in rows:
        if row["kind"] != "utterance" or row["scope"] != scope:
            continue
        ref = row["payload"]["sound_event_ref"]
        if ref.get("record_id") != label:
            continue
        if _audio_target(ref, "sound_event", rows, scope) is event:
            utterances.append(row)
        elif ref.get("artifact_id") == event["source_locator"]["artifact_id"]:
            diagnostics.append(_diag("P13_EVENT_REFERENCE_INVALID", row["id"], label))
    if data["owner"] == "generation":
        if utterances:
            diagnostics.append(_diag("P13_DUPLICATE_GENERATED_VOICE", label, str([x["id"] for x in utterances])))
        return []
    if len(utterances) != 1:
        diagnostics.append(_handoff_error("P13_POST_UTTERANCE_COUNT", label, "utterance", len(utterances), 1))
        return []
    row = utterances[0]
    post = row["payload"]
    if post["original_text"].replace("\r\n", "\n") != (data.get("original_text") or "").replace("\r\n", "\n"):
        diagnostics.append(_handoff_error("P13_UTTERANCE_TEXT_MISMATCH", row["id"], "original_text",
                                          post["original_text"], data.get("original_text")))
    if any(post["interval"].get(k) != data["interval"].get(k) for k in ("domain", "start_ms", "end_ms")):
        diagnostics.append(_handoff_error("P13_UTTERANCE_WINDOW_MISMATCH", row["id"], "interval",
                                          post["interval"], data["interval"]))
    if voice is not None:
        if _audio_target(post["voice_profile_ref"], "voice_profile", rows, scope) is not voice:
            diagnostics.append(_diag("P13_UTTERANCE_VOICE_MISMATCH", row["id"], label))
        speaker = post["speaker_ref"]
        if (_audio_target(speaker, "voice_profile", rows, scope) is not voice
                and speaker != voice["payload"].get("character_ref")):
            diagnostics.append(_diag("P13_SPEAKER_MISMATCH", row["id"], label))
    return utterances


@contract_result
def validate_audio_sources(payload, indexed_records, index_diagnostics=None):
    """Validate P13 audio records against explicit P12 sound_refs in the scoped project index.

    P12 owns the event assignment. P13 retains post-production evidence separately.
    """
    base = validate_audio(payload)
    diagnostics = list(base["diagnostics"])
    if base["status"] == "ERROR":
        return {"status": "ERROR", "diagnostics": diagnostics,
                "coverage": {"records": 0, "p12_segments": 0, "linked_records": 0}}
    if not isinstance(indexed_records, list):
        return {"status": "ERROR", "diagnostics": diagnostics + [
            _diag("INVALID_PROJECT_RECORDS", "project_index")],
            "coverage": {"records": 0, "p12_segments": 0, "linked_records": 0}}
    scope = payload.get("scope", {})
    audio_rows = [row for row in indexed_records if isinstance(row, dict)
                  and row.get("kind") in KINDS]
    segment_rows = [row for row in indexed_records if isinstance(row, dict)
                    and row.get("kind") == "generation_segment"
                    and row.get("scope", {}).get("project") == scope.get("project")
                    and row.get("scope", {}).get("workline") == scope.get("workline")]
    linked, has_refs, p12_sources = [], False, []
    post_rows = []
    for segment_row in segment_rows:
        segment = _segment_data(segment_row)
        seen_events = set()
        refs = segment.get("sound_refs", []) if isinstance(segment, dict) else None
        if not isinstance(refs, list):
            diagnostics.append(_diag("INVALID_P12_SOUND_REFS", segment_row.get("id", "P12")))
            continue
        if refs and segment_row not in p12_sources:
            p12_sources.append(segment_row)
        for index, ref in enumerate(refs):
            has_refs = True
            label = f"P12.{segment_row.get('id')}.sound_refs[{index}]"
            if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict):
                diagnostics.append(_diag("INVALID_P12_SOUND_REFERENCE", label))
                continue
            if "sound_refs" in segment_row["payload"] and not ref.get("record_id"):
                diagnostics.append(_diag("INVALID_P12_SOUND_REFERENCE", label, "record_id required"))
                continue
            ref_scope = ref["scope"]
            if ref_scope.get("project") != scope.get("project"):
                diagnostics.append(_diag("P12_SOUND_REFERENCE_PROJECT_MISMATCH", label))
                continue
            candidates = [row for row in audio_rows
                          if row.get("source_locator", {}).get("artifact_id") == ref.get("artifact_id")
                          and row.get("scope", {}).get("project") == ref_scope.get("project")
                          and row.get("scope", {}).get("workline") == ref_scope.get("workline")
                          and (ref.get("record_id") is None or row.get("id") == ref.get("record_id"))]
            if ref_scope.get("workline") != scope.get("workline"):
                candidates = [row for row in candidates
                              if row.get("access", {}).get("requested_workline") == scope.get("workline")
                              and row.get("access", {}).get("shared") is True]
            if not candidates:
                diagnostics.append(_diag("P12_SOUND_REFERENCE_NOT_FOUND", label))
                continue
            for row in candidates:
                version = row.get("version", {})
                if version.get("revision") != ref.get("revision"):
                    diagnostics.append(_diag("P12_SOUND_REFERENCE_STALE", label,
                                              f"expected {ref.get('revision')}, actual {version.get('revision')}"))
                    continue
                if ref.get("sha256") is not None and version.get("sha256") != ref["sha256"]:
                    diagnostics.append(_diag("P12_SOUND_REFERENCE_STALE", label, "sha256 mismatch"))
                    continue
                if "sound_refs" in segment_row["payload"] and row["kind"] != "sound_event":
                    diagnostics.append(_diag("P13_SOUND_EVENT_REQUIRED", label, row["id"]))
                    continue
                if row["kind"] == "sound_event":
                    event = row["payload"]
                    identity = (ref_scope.get("workline"), row["id"])
                    if identity in seen_events:
                        diagnostics.append(_diag("P13_DUPLICATE_SOUND_REFERENCE", label, row["id"]))
                        continue
                    seen_events.add(identity)
                    if event["owner"] not in ("generation", "post"):
                        diagnostics.append(_diag("P13_EVENT_OWNER_INVALID", label, row["id"]))
                    duration = segment.get("planned_generation_duration_ms")
                    window = event["interval"]
                    local = window["domain"] in ("segment", "segment:" + segment_row["id"])
                    if local and type(duration) is int and window["end_ms"] > duration:
                        diagnostics.append(_diag("P13_EVENT_OUT_OF_RANGE", label, row["id"]))
                    if event.get("category") in SPEECH_CATEGORIES:
                        if not local:
                            diagnostics.append(_diag("P13_EVENT_TIME_DOMAIN", label, row["id"]))
                        post_rows.extend(_check_speech(row, audio_rows, scope, diagnostics))
                if row not in linked:
                    linked.append(row)
    same_workline_audio = [row for row in audio_rows if row.get("scope") == scope]
    # A registered UNIT also has independent post records (music, edits and voices).
    registered = any("sound_refs" in r["payload"] for r in segment_rows)
    selected = list(linked) if has_refs else list(same_workline_audio)
    if registered:
        segment_files = {r.get("source_locator", {}).get("artifact_id") for r in segment_rows}
        for row in same_workline_audio:
            artifact = row.get("source_locator", {}).get("artifact_id")
            if (row["kind"] == "sound_event" and artifact and artifact in segment_files
                    and row not in linked):
                diagnostics.append(_diag("P13_UNLINKED_SEGMENT_EVENT", row["id"], artifact))
            if has_refs and row not in linked:
                selected.append(row)
    elif has_refs:
        selected.extend(row for row in audio_rows if row.get("kind") == "bgm_cue"
                        and row.get("scope") == scope and row not in selected)
    if has_refs and not linked:
        diagnostics.append(_diag("P13_AUDIO_NOT_LINKED", "records",
                                  "P12 sound_refs did not resolve to indexed P13 audio records"))
    from production_package import _selector_exists
    for row in selected:
        if row.get("kind") != "bgm_cue":
            continue
        cue = row["payload"]
        event = _audio_target(cue["sound_event_ref"], "sound_event", audio_rows, scope)
        if event is None:
            diagnostics.append(_diag("P13_CUE_EVENT_UNRESOLVED", row["id"], "sound_event_ref"))
        else:
            planned = cue.get("planned_in_out")
            window = event["payload"]["interval"]
            if (isinstance(planned, dict) and planned.get("domain") == window["domain"]
                    and any(k in planned and planned[k] != window[k] for k in ("start_ms", "end_ms"))):
                diagnostics.append(_handoff_error("P13_CUE_WINDOW_MISMATCH", row["id"], "planned_in_out",
                                                  planned, window))
        for ref in cue.get("p12_audio_refs", []):
            matches = [s for s in segment_rows if s.get("scope") == ref["scope"]
                       and s.get("id") == ref["record_id"]
                       and s.get("source_locator", {}).get("artifact_id") == ref["artifact_id"]
                       and all(s.get("version", {}).get(k) == ref[k] for k in ("revision", "sha256"))]
            if len(matches) != 1 or not _selector_exists(matches[0]["payload"], ref["selector"]):
                diagnostics.append(_diag("CUE_P12_REFERENCE_UNRESOLVED", row["id"]))
            elif matches[0] not in p12_sources:
                p12_sources.append(matches[0])
    relevant = {row.get("id") for row in selected + segment_rows}
    relevant_paths = {row.get("source_locator", {}).get("path") for row in selected + segment_rows}
    if isinstance(index_diagnostics, list):
        for item in index_diagnostics:
            if not isinstance(item, dict):
                continue
            if item.get("id") not in relevant and item.get("path") not in relevant_paths:
                continue
            severity = "warning" if item.get("code") == "SELECTOR_COVERAGE_UNVERIFIED" else "error"
            diagnostics.append(_diag("PROJECT_INDEX_" + str(item.get("code", "UNKNOWN")),
                                     str(item.get("detail", item.get("path", "indexed source issue")))))
            diagnostics[-1]["severity"] = severity
    diagnostics.extend(validate_audio_bridges(payload, indexed_records))
    errors = [item for item in diagnostics if item.get("severity", "error") == "error"]
    warnings = [item for item in diagnostics if item.get("severity") == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "diagnostics": diagnostics,
            "records": selected, "p12_sources": p12_sources,
            "coverage": {"records": len(selected), "p12_segments": len(segment_rows),
                         "linked_records": len(linked), "linked_ids": [r["id"] for r in linked],
                         "post_utterances": sorted({r["id"] for r in post_rows})}}


def reading_error(row, field, actual, expected, **facts):
    """Keep the event and the physical location even for a failed extraction."""
    loc = row["source_locator"]
    diag = _handoff_error("P13_UTTERANCE_BODY_INVALID", row["id"], field, actual, expected)
    diag.update(gate_id="P13-UTTERANCE-BODY", reason=field,
                required_method="回原事件核对获准原句、声源和时窗，修正独立朗读块，再核声桥并复跑原任务")
    diag["evidence"].update(path=loc["path"], locator=row["payload"].get("performance_locator"),
                            event=row["payload"].get("sound_event_ref", {}).get("record_id", row["id"]),
                            **facts)
    raise ConfigError(diag["code"], row["id"] + " " + diag["detail"], diagnostic=diag)


def verify_reading(event, rows, scope, occurrence, block):
    """Compare one occurrence, never search instructions or neighbouring utterances."""
    import re
    problems = []
    matches = _check_speech(event, rows, scope, problems)
    if problems:
        first = problems[0]
        target = matches[0] if matches else event
        detail = first["code"] + "@" + target["id"] + " " + first["detail"]
        raise ConfigError("AUDIO_SOURCE_INVALID", detail, diagnostic=dict(
            code="AUDIO_SOURCE_INVALID", detail=detail, errors=problems,
            evidence=dict(record=target["id"], event=event["id"], source=occurrence)))
    if not matches:
        return None
    row, data = matches[0], event["payload"]
    text, line = block(row, occurrence)
    label = "朗读原文："
    lines = text.split("\n")
    markers = [i for i, value in enumerate(lines) if value.startswith(label)]
    expected = data["original_text"].replace("\r\n", "\n")
    if len(markers) == 1:
        index = markers[0]
        # A declared lock is a binding. Other names in performance directions are not.
        for offset, instruction in enumerate(lines[:index]):
            lock = re.match(r"^[^：:]*固定声线锁[（(]([A-Za-z0-9_.-]+)[）)][:：]", instruction)
            if lock and lock[1] != data["voice_profile_ref"]["record_id"]:
                reading_error(row, "voice_lock", lock[1], data["voice_profile_ref"]["record_id"],
                              line=line+offset, source=occurrence)
        body = "\n".join(lines[index:])[len(label):]
        line += index
        if body.startswith("\n"):
            line += 1
            body = body[1:]
    elif not markers and text == expected:
        body = text  # Legacy block containing only the complete original.
    else:
        reading_error(row, "duplicate_label" if markers else "missing_label", len(markers), 1, line=line)
    evidence = dict(event=event["id"], shot=data.get("shot_ref") or data["source_ref"],
                    owner=data["owner"], voice=data["voice_profile_ref"], interval=data["interval"],
                    source=occurrence, line=line, path=row["source_locator"]["path"],
                    locator=row["payload"]["performance_locator"], version=row["version"])
    if not body.strip() or body != expected:
        reading_error(row, "reading_body" if body.strip() else "empty_reading", body, expected,
                      line=line, source=occurrence)
    return row["id"], dict(text=text, evidence=evidence)

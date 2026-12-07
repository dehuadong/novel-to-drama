"""P13 text-only audio/voice/edit prompt compiler.

Consumes explicit indexed records; it never infers missing creative facts.
"""
from n2d_core import ConfigError

KINDS = ("voice_profile", "utterance", "sound_event", "edit_link")
SECTIONS = (("voice_profile", "声音基准"), ("utterance", "逐句配音"),
            ("sound_event", "声音事件"), ("edit_link", "剪辑关系"))


def _diag(code, location, detail=""):
    return {"code": code, "location": location, "detail": detail}


def validate_audio(data):
    diagnostics = []
    if not isinstance(data, dict) or type(data.get("schema_version", 1)) is not int:
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_SCHEMA_VERSION", "schema_version")],
                "coverage": {"records": 0}}
    scope = data.get("scope")
    if not isinstance(scope, dict) or not scope.get("project") or not scope.get("workline"):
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
        key = (row.get("scope", {}).get("workline"), row.get("id"))
        if key in seen:
            diagnostics.append(_diag("DUPLICATE_RECORD", loc, str(key)))
        seen.add(key)
        required = {
            "voice_profile": {"character_ref": str},
            "utterance": {"script_locator": dict, "speaker_ref": str, "original_text": str},
            "sound_event": {"source_ref": str, "interval": dict},
            "edit_link": {"from_span": str, "to_span": str},
        }[row["kind"]]
        for field, expected in required.items():
            value = payload.get(field)
            if not isinstance(value, expected) or (expected is str and not value.strip()):
                diagnostics.append(_diag("MISSING_OR_INVALID_FIELD", f"{loc}.{field}"))
        if row["kind"] == "sound_event" and isinstance(payload.get("interval"), dict):
            interval = payload["interval"]
            start, end = interval.get("start_ms"), interval.get("end_ms")
            if (not isinstance(interval.get("domain"), str) or not interval["domain"]
                    or type(start) is not int or type(end) is not int or start < 0 or end <= start):
                diagnostics.append(_diag("INVALID_INTERVAL", f"{loc}.interval"))
            if interval.get("status") not in (None, "planned", "unknown", "measured"):
                diagnostics.append(_diag("INVALID_INTERVAL_STATUS", f"{loc}.interval.status"))
    errors = diagnostics
    return {"status": "ERROR" if errors else "OK", "diagnostics": diagnostics,
            "coverage": {"records": len(rows), **{kind: sum(isinstance(r, dict) and r.get("kind") == kind for r in rows)
                                                  for kind in KINDS}}}


def _record_text(row):
    p = row["payload"]
    if row["kind"] == "voice_profile":
        facts = [f"{k}：{p[k]}" for k in ("timbre", "range", "articulation", "breath", "pace", "applicable_state", "exceptions") if p.get(k) not in (None, "", [], {})]
        return f"角色引用：{p['character_ref']}\n" + "\n".join(facts)
    if row["kind"] == "utterance":
        return (f"说话者：{p['speaker_ref']}\n原对白：{p['original_text']}\n"
                f"剧本定位：{p['script_locator']}\n表演要求：{p.get('delivery', '未指定')}\n"
                f"声音模式：{p.get('mode', '未指定')}")
    if row["kind"] == "sound_event":
        interval = p["interval"]
        return (f"事件类型：{p.get('event_kind', p.get('type', '未指定'))}\n"
                f"来源：{p['source_ref']}\n时间域：{interval['domain']}，"
                f"{interval['start_ms']}–{interval['end_ms']} ms（{interval.get('status', 'unknown')}）\n"
                f"声音设计：{p.get('description', p.get('material_or_timbre', '未指定'))}")
    return (f"剪辑关系：{p['from_span']} → {p['to_span']}\n"
            f"切换方式：{p.get('cut_kind', '未指定')}\n声桥：{p.get('sound_bridge', '未指定')}\n"
            f"依据：{p.get('rationale', '未指定')}")


def compile_audio(data):
    validation = validate_audio(data)
    if validation["status"] == "ERROR":
        raise ConfigError("AUDIO_STRUCTURE_INVALID", ", ".join(d["code"] for d in validation["diagnostics"]))
    rows = data["records"]
    sections, rendered = [], []
    for kind, title in SECTIONS:
        selected = [r for r in rows if r["kind"] == kind]
        if not selected:
            continue
        sections.append(title)
        rendered.append(f"【{title}】")
        rendered.extend(_record_text(row) for row in selected)
    if not rendered:
        rendered = ["【声音设计】\n本批没有登记独立P13声音目标；不据此推断无声或无配乐。"]
    return {"prompt": "\n\n".join(rendered),
            "section_order": sections,
            "semantic_status": "NEEDS_REVIEW",
            "media_readiness": "NOT_APPLICABLE",
            "coverage": validation["coverage"],
            "source_records": [{"id": r["id"], "kind": r["kind"],
                "source_locator": r.get("source_locator"), "version": r.get("version")} for r in rows]}

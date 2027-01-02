"""Deterministic P12 generation-segment checks and seven-section text assembly.

This module checks explicit structure only. It does not infer creative choices,
platform capability, media readiness, or semantic quality.
"""
import hashlib
import re
import unicodedata
from production_state import ConfigError

# The single P12 body contract: seven main columns plus the STYLE and
# PERFORMANCE extension slots fixed by the public P12 format.
SECTIONS = (
    "画幅风格", "STYLE｜视觉风格 · 全片锁死", "场景资产", "核心人物",
    "PERFORMANCE｜表演与动作 · 全片锁死", "站位声明", "时间轴分镜", "音效", "强制禁止项",
)
STYLE_SLOTS = ("成像与形体", "影调", "色彩", "空气介质", "光学与构图", "材质", "特效语言", "视觉例外")
PERFORMANCE_SLOTS = ("表演幅度与细节", "动作动势与物理反馈", "节奏与运动表现", "摄影与表演配合")
STYLE_ALIASES = {
    "成像与形体": ("成像与形体", "成像/人物形体", "成像与人物形体", "成像、形体"),
    "视觉例外": ("视觉例外", "真实视觉例外"),
}
PERFORMANCE_ALIASES = {
    "动作动势与物理反馈": ("动作动势与物理反馈", "动作动势与反馈"),
    "摄影与表演配合": ("摄影与表演配合", "表演和摄影配合", "表演与摄影配合"),
}
WIRING_HEADER = ("稳定参考号", "素材中文名称", "种类", "实际来源/目标标题",
                 "只控制什么", "不控制什么", "状态", "实际平台绑定")
_TIME = r"(\d{2}):(\d{2})(?:\.(\d{3}))?"
_TIME_RANGE = re.compile("^" + _TIME + r"\s*[-–—~～]\s*" + _TIME)
_ANCHOR = re.compile(r"@([\w\u4e00-\u9fff·]+)[（(]([^（）()]+)[）)]")
_FIGURE = re.compile(r"图\s*(\d+)")
_IMAGE_ALIAS = re.compile(r"@图片\s*(\d+)")
_LEGACY_MEDIA_TOKEN = re.compile(r"@图\s*\d+")
_FULLWIDTH = re.compile(r"[\s\u3000]")
TOKEN = re.compile(r"@(?:图片?|视频|音频)\s*\d+")
UNRESOLVED = re.compile(r"\{\{[^{}]+\}\}|〔[^〕]+〕")
_DIALOGUE_CATEGORIES = {"dialogue", "os", "vo", "voice", "voice_over", "monologue"}
_WINDOW_TOLERANCE_MS = 50
_CLOCK_WINDOW = re.compile(
    r"(?<![\d:])(\d{1,2}):(\d{2})(?:\.(\d{3}))?\s*[–—\-~～至到]\s*"
    r"(\d{1,2}):(\d{2})(?:\.(\d{3}))?")
_SECOND_WINDOW = re.compile(
    r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[–—\-~～至到]\s*"
    r"(\d+(?:\.\d+)?)\s*(?:s|秒)")
_DIALOGUE_PLACEHOLDER = re.compile(r"无台词|无对白|没有台词|没有对白")
_EMPTY_SPEECH = re.compile(r"“\s*”|「\s*」|『\s*』|\{\s*\}|\[\s*\]")
_SPEECH_VERB = re.compile(
    r"(?:说|喊|道|问|答|叫|嚷|吼|低语|嘀咕|喃喃|开口|回应|念|读)[^。；\n]{0,24}[：:]")
_QUOTED_SPEECH = re.compile(r"“[^“”]+”|「[^」]+」|『[^』]+』")
_FEED_STAGE_REFERENCE = re.compile(r"(?i)(?<![A-Za-z0-9])P(?:0[0-9]|1[0-4])(?![0-9])")
_FEED_INTERNAL_TOKEN = re.compile(
    r"(?i)(?<![A-Za-z0-9])(?:N2D[-_][A-Za-z0-9-]+|shot_map|gate_id|requirement_source|"
    r"decision_id|workline|artifact_id|record_id|continuity_mode|reference_plan|"
    r"reference_bindings|source_ref|schema_version|entry_state_ref|exit_state_ref|"
    r"media_id|media_evidence|logical_id|figure_number|local_token|panel_map|plan_revision|"
    r"director_segment_ref|director_interval|source_sha256|(?:chr|scn|prp|pos|stb)/[0-9]{3,}|"
    r"sound_refs|professional_refs|voice_refs|white_block_checks|actual_slot|mount_evidence)(?![A-Za-z0-9])")
_FEED_DEVELOPMENT = re.compile(
    r"(?i)(?<![a-z0-9_])(?:ordered_nodes|condition_status|source_refs)(?![a-z0-9_])|"
    r'(?<![a-z0-9_])kind"?\s*[:=]\s*"?(?:conditional|text)(?![a-z0-9_])|'
    r"(?<![a-z0-9_])compile\s+video\s+--(?:input|config)(?![a-z0-9_-])")
_FEED_PLACEHOLDER = re.compile(
    r"场景中文名|角色中文名|关键道具中文名|场景/空间职责|身份[/与]当前造型职责|道具职责|"
    r"站位身份|具体描述(?:即可)?|必要状态|待补(?:充|全)?|待完善|留空|自行发挥|图[NMK](?![A-Za-z])")
_FEED_DELEGATION = re.compile(
    r"(?:按|依|根据|遵照|遵循|参照|沿用)[^。\n]{0,16}"
    r"(?:既定|已确认|上游|原定|原有|先前|上述|前文|上文|原设计|已批准|已验收)"
    r"[^。\n]{0,24}(?:执行|生成|处理|就位|完成|安排|展开|继承|书写|填写|呈现|组织|照做|行动|移动|表演|拍摄|发声)")
CONTINUITY_MODES = {"first_frame": "image", "reference": None, "extension": "video"}


def _diag(code, detail, severity="error", ref=None):
    item = {"code": code, "detail": detail, "severity": severity}
    if ref is not None:
        item["ref"] = ref
    return item


def _contract_video_result(result):
    """Enrich every returned validator result, including early fail-closed returns."""
    try:
        from production_gate_contract import enrich_envelope
    except ImportError:
        return result
    return enrich_envelope(result, owner_hint="shot-prompt-design")



def _integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ConfigError("INVALID_INTEGER", name)
    return value


def _interval(value, domain, name, diagnostics):
    if not isinstance(value, dict):
        diagnostics.append(_diag("INVALID_INTERVAL", name))
        return None
    if value.get("domain") != domain:
        diagnostics.append(_diag("TIME_DOMAIN_MISMATCH", name, ref=value.get("domain")))
    try:
        start = _integer(value.get("start_ms"), name + ".start_ms")
        end = _integer(value.get("end_ms"), name + ".end_ms", 1)
    except ConfigError as exc:
        diagnostics.append(_diag(exc.code, name))
        return None
    if end <= start:
        diagnostics.append(_diag("INVALID_INTERVAL_ORDER", name))
        return None
    return start, end


def _ref(value, name, diagnostics, expected_scope=None, allow_shared_workline=False):
    if not isinstance(value, dict):
        diagnostics.append(_diag("INVALID_REFERENCE", name))
        return
    scope = value.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("project"), str) or not scope["project"].strip():
        diagnostics.append(_diag("INVALID_REFERENCE_SCOPE", name))
    if not isinstance(value.get("artifact_id"), str) or not value["artifact_id"].strip():
        diagnostics.append(_diag("INVALID_REFERENCE_ARTIFACT", name))
    if not isinstance(value.get("revision"), str) or not value["revision"].strip():
        diagnostics.append(_diag("INVALID_REFERENCE_REVISION", name))
    if isinstance(scope, dict) and isinstance(expected_scope, dict):
        if scope.get("project") != expected_scope.get("project"):
            diagnostics.append(_diag("REFERENCE_PROJECT_MISMATCH", name))
        if scope.get("workline") and scope.get("workline") != expected_scope.get("workline"):
            if allow_shared_workline:
                diagnostics.append(_diag("REFERENCE_WORKLINE_REQUIRES_RESOLUTION", name, "warning",
                                         {"workline": scope.get("workline")}))
            else:
                diagnostics.append(_diag("REFERENCE_WORKLINE_MISMATCH", name))


class VideoCapacityError(ConfigError):
    """Keep the established error code while retaining the failed capacity report."""
    def __init__(self, code, detail, capacity_match):
        super().__init__(code, detail)
        self.capacity_match = capacity_match


def segment_model_requirements(segment, *, prompt_characters=None):
    """Read only explicit segment-plan facts; text references are not media slots."""
    duration = segment.get("planned_generation_duration_ms")
    references = segment.get("reference_plan")
    counts = None
    if isinstance(references, list) and all(isinstance(item, dict) and
            item.get("media_type") in ("image", "video", "audio", "text") for item in references):
        # The optional production sheet is consumed as text unless actually mounted.
        counts = {kind: sum(item["media_type"] == kind and
                            (bool(segment.get("director_segment_ref")) or item.get("representation") != "CLEAN_GRID" or item.get("status") == "mounted")
                            for item in references)
                  for kind in ("image", "video", "audio")}
    return {"planned_generation_duration_ms": duration if type(duration) is int and duration > 0 else None,
            "reference_counts": counts, "prompt_characters": prompt_characters}


def segment_capacity_match(segment, capabilities, *, prompt_characters=None):
    from production_resources import match_video_requirements
    return match_video_requirements(segment_model_requirements(segment, prompt_characters=prompt_characters),
                                    capabilities, source="segment_plan", model_key=segment.get("model_key"))


def validate_model_capacity(segment, capabilities):
    """Compatibility diagnostic view of the single requirement matcher."""
    return segment_capacity_match(segment, capabilities)["diagnostics"]


def _validate_span_shot_map(segment, spans, diagnostics):
    """The shot map, ordered source spans and timeline must describe one plan."""
    shot_map = segment.get("shot_map")
    if not isinstance(shot_map, list) or not shot_map:
        return
    mapped = [item for item in shot_map if isinstance(item, dict)]
    if len(mapped) != len(shot_map):
        return
    by_map = {}
    for item in mapped:
        shot_ref = item.get("shot_ref")
        if isinstance(shot_ref, str):
            by_map.setdefault(shot_ref, []).append(item)
    by_span = {}
    for span in spans:
        if not isinstance(span, dict):
            continue
        shot_ref = span.get("shot_ref")
        if isinstance(shot_ref, str):
            by_span.setdefault(shot_ref, []).append(span)
    map_order = [item.get("shot_ref") for item in mapped]
    span_order = [shot for shot in dict.fromkeys(s.get("shot_ref") for s in spans if isinstance(s, dict))]
    if map_order != span_order or any(len(v) != 1 for v in by_map.values()):
        diagnostics.append(_diag("P12_SPAN_SHOT_MAP_ORDER", "shot_map shot_ref order must match ordered_spans"))
    for shot_ref in sorted(set(by_map) | set(by_span)):
        if shot_ref not in by_map or shot_ref not in by_span:
            diagnostics.append(_diag("P12_SPAN_SHOT_MAP_COVERAGE", shot_ref))
            continue
        entry = by_map[shot_ref][0]
        local = entry.get("local_interval")
        ints = []
        for span in by_span[shot_ref]:
            value = span.get("local_interval")
            if isinstance(value, dict) and type(value.get("start_ms")) is int and type(value.get("end_ms")) is int:
                ints.append((value["start_ms"], value["end_ms"]))
        if (isinstance(local, dict) and type(local.get("start_ms")) is int and type(local.get("end_ms")) is int
                and ints and (min(a for a, _ in ints), max(b for _, b in ints))
                != (local["start_ms"], local["end_ms"])):
            diagnostics.append(_diag("P12_SPAN_SHOT_MAP_INTERVAL", shot_ref))
        want_phases = list(dict.fromkeys(phase for span in by_span[shot_ref]
                                        for phase in (span.get("phase_refs") or []) if isinstance(phase, str)))
        got_phases = entry.get("phase_refs", [])
        if want_phases != got_phases:
            diagnostics.append(_diag("P12_SPAN_SHOT_MAP_PHASES", shot_ref))
    return


def validate_segment(payload):
    """Validate explicit P12 segment, reference-plan, timeline and boundary structure."""
    diagnostics = []
    if not isinstance(payload, dict) or isinstance(payload.get("schema_version"), bool) or payload.get("schema_version") != 1:
        return _contract_video_result({
            "status": "ERROR", "diagnostics": [_diag("INVALID_SCHEMA", "schema_version must be 1")],
            "coverage": {"segments": 0, "spans": 0, "references": 0}})
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not all(isinstance(scope.get(k), str) and scope[k].strip()
                                              for k in ("project", "workline")):
        diagnostics.append(_diag("MISSING_SCOPE", "scope.project and scope.workline are required"))
    segment = payload.get("segment")
    if not isinstance(segment, dict):
        diagnostics.append(_diag("MISSING_SEGMENT", "segment object is required"))
        segment = {}
    if not isinstance(segment.get("id"), str) or not segment["id"].strip():
        diagnostics.append(_diag("MISSING_SEGMENT_ID", "segment.id is required"))
    for key in ("entry_state_ref", "exit_state_ref", "reference_plan_ref"):
        _ref(segment.get(key), "segment." + key, diagnostics, scope)
    if segment.get("adapter_ref") is not None:
        _ref(segment.get("adapter_ref"), "segment.adapter_ref", diagnostics, scope)
    if segment.get("planned_edit_interval") is not None:
        _interval(segment.get("planned_edit_interval"), "edit", "segment.planned_edit_interval", diagnostics)
    duration = segment.get("planned_generation_duration_ms")
    if duration is None:
        diagnostics.append(_diag("GENERATION_DURATION_UNSPECIFIED",
                                 "planned duration is unknown; no duration is inferred", "warning"))
    else:
        try:
            _integer(duration, "planned_generation_duration_ms", 1)
        except ConfigError:
            diagnostics.append(_diag("INVALID_GENERATION_DURATION", "positive integer milliseconds required"))
            duration = None
    spans = segment.get("ordered_spans")
    if not isinstance(spans, list) or not spans:
        diagnostics.append(_diag("MISSING_ORDERED_SPANS", "at least one explicitly mapped span is required"))
        spans = []
    span_ids, local_ranges, source_ranges = set(), [], {}
    for index, span in enumerate(spans):
        label = f"ordered_spans[{index}]"
        if not isinstance(span, dict):
            diagnostics.append(_diag("INVALID_SPAN", label))
            continue
        shot_ref = span.get("shot_ref")
        if not isinstance(shot_ref, str) or not shot_ref.strip():
            diagnostics.append(_diag("MISSING_SHOT_REF", label))
        span_id = span.get("span_id")
        if span_id is not None:
            if not isinstance(span_id, str) or not span_id.strip():
                diagnostics.append(_diag("INVALID_SPAN_ID", label))
            elif span_id in span_ids:
                diagnostics.append(_diag("DUPLICATE_SPAN_ID", label, ref=span_id))
            else:
                span_ids.add(span_id)
        source_domain = span.get("source_domain")
        if not isinstance(source_domain, str) or not source_domain.strip():
            diagnostics.append(_diag("MISSING_SOURCE_DOMAIN", label))
        else:
            source_interval = _interval(span.get("source_interval"), source_domain, label + ".source_interval", diagnostics)
            if source_interval:
                prior = source_ranges.setdefault(source_domain, [])
                for start, end, prior_label in prior:
                    if source_interval[0] < end and source_interval[1] > start:
                        diagnostics.append(_diag("SOURCE_INTERVAL_OVERLAP", label, ref=prior_label))
                    if source_interval[0] < start:
                        diagnostics.append(_diag("SOURCE_INTERVAL_ORDER_MISMATCH", label, ref=prior_label))
                prior.append((source_interval[0], source_interval[1], label))
        local = _interval(span.get("local_interval"), "segment", label + ".local_interval", diagnostics)
        if local:
            local_ranges.append((local[0], local[1], label))
        if "edit_interval" in span and span["edit_interval"] is not None:
            _interval(span["edit_interval"], "edit", label + ".edit_interval", diagnostics)
        phases = span.get("phase_refs", [])
        if not isinstance(phases, list) or any(not isinstance(x, str) or not x.strip() for x in phases):
            diagnostics.append(_diag("INVALID_PHASE_REFS", label))
        if "transition" in span and not isinstance(span["transition"], str):
            diagnostics.append(_diag("INVALID_SPAN_TRANSITION", label))
    for previous, current in zip(local_ranges, local_ranges[1:]):
        if current[0] < previous[0]:
            diagnostics.append(_diag("SPAN_ORDER_MISMATCH", current[2], ref=previous[2]))
        if current[0] < previous[1]:
            diagnostics.append(_diag("LOCAL_INTERVAL_OVERLAP", current[2], ref=previous[2]))
    if duration is not None and local_ranges and local_ranges[-1][1] > duration:
        diagnostics.append(_diag("SPAN_EXCEEDS_SEGMENT_DURATION", local_ranges[-1][2]))
    intentional = segment.get("intentional_gaps", [])
    if not isinstance(intentional, list):
        diagnostics.append(_diag("INVALID_INTENTIONAL_GAPS", "intentional_gaps must be a list"))
        intentional = []
    intentional_ranges = []
    for index, gap in enumerate(intentional):
        interval = _interval(gap, "segment", f"intentional_gaps[{index}]", diagnostics)
        if interval:
            intentional_ranges.append(interval)
    if local_ranges and local_ranges[0][0] > 0:
        start, end = 0, local_ranges[0][0]
        covered = any(a <= start and b >= end for a, b in intentional_ranges)
        if not covered:
            diagnostics.append(_diag("UNDECLARED_LEADING_GAP", local_ranges[0][2], "warning",
                                     {"from_ms": start, "to_ms": end}))
    for gap_start, gap_end in intentional_ranges:
        if any(gap_start < span_end and gap_end > span_start
               for span_start, span_end, _ in local_ranges):
            diagnostics.append(_diag("INTENTIONAL_GAP_OVERLAPS_SPAN", "intentional_gaps"))
    for previous, current in zip(local_ranges, local_ranges[1:]):
        if current[0] > previous[1]:
            covered = any(a <= previous[1] and b >= current[0] for a, b in intentional_ranges)
            if not covered:
                diagnostics.append(_diag("UNDECLARED_TIMELINE_GAP", current[2], "warning",
                                         {"from_ms": previous[1], "to_ms": current[0]}))
    if duration is not None and local_ranges and local_ranges[-1][1] < duration:
        start, end = local_ranges[-1][1], duration
        covered = any(a <= start and b >= end for a, b in intentional_ranges)
        if not covered:
            diagnostics.append(_diag("UNDECLARED_TRAILING_GAP", "segment duration extends beyond mapped spans",
                                     "warning", {"from_ms": start, "to_ms": end}))
    references = segment.get("reference_plan", [])
    if not isinstance(references, list):
        diagnostics.append(_diag("INVALID_REFERENCE_PLAN", "reference_plan must be a list"))
        references = []
    logical = {}
    for index, item in enumerate(references):
        label = f"reference_plan[{index}]"
        if not isinstance(item, dict):
            diagnostics.append(_diag("INVALID_REFERENCE_ITEM", label))
            continue
        logical_id = item.get("logical_id")
        if not isinstance(logical_id, str) or not logical_id.strip():
            diagnostics.append(_diag("MISSING_LOGICAL_ID", label))
            continue
        if logical_id in logical:
            diagnostics.append(_diag("DUPLICATE_LOGICAL_ID", label, ref=logical_id))
            continue
        logical[logical_id] = item
        has_ref = "ref" in item
        has_source = "source" in item
        if has_ref == has_source:
            diagnostics.append(_diag("REFERENCE_SOURCE_CONFLICT", label, ref=logical_id))
        if has_ref:
            _ref(item.get("ref"), label + ".ref", diagnostics, scope, allow_shared_workline=True)
            if "continuity_mode" in item:
                diagnostics.append(_diag("STATIC_REFERENCE_CONTINUITY_MODE", label, ref=logical_id))
        if has_source:
            source = item.get("source")
            if not isinstance(source, dict):
                diagnostics.append(_diag("INVALID_CONTINUITY_SOURCE", label))
            else:
                _ref(source.get("ref"), label + ".source.ref", diagnostics, scope)
                status_value = item.get("status", "planned")
                media_id = source.get("media_id")
                if media_id is not None and (not isinstance(media_id, str) or not media_id.strip()):
                    diagnostics.append(_diag("MISSING_CONTINUITY_MEDIA_ID", label))
                elif media_id is None and status_value != "planned":
                    diagnostics.append(_diag("MISSING_CONTINUITY_MEDIA_ID", label))
                start, end = source.get("start_ms"), source.get("end_ms")
                supplied_range = start is not None or end is not None
                if supplied_range:
                    if any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in (start, end)) or end < start:
                        diagnostics.append(_diag("INVALID_CONTINUITY_RANGE", label))
                elif status_value != "planned":
                    diagnostics.append(_diag("MISSING_CONTINUITY_MEDIA_BINDING", label))
                mode = item.get("continuity_mode")
                if not isinstance(mode, str) or mode not in CONTINUITY_MODES:
                    diagnostics.append(_diag("INVALID_CONTINUITY_MODE", label))
                else:
                    if CONTINUITY_MODES[mode] is not None and item.get("media_type") != CONTINUITY_MODES[mode]:
                        diagnostics.append(_diag("CONTINUITY_MODE_MEDIA_MISMATCH", label))
                    numeric_range = supplied_range and all(type(x) is int and x >= 0 for x in (start, end)) and end >= start
                    if numeric_range and mode == "first_frame" and start != end:
                        diagnostics.append(_diag("FIRST_FRAME_RANGE_NOT_POINT", label))
                    if mode == "reference" and item.get("media_type") not in ("image", "video"):
                        diagnostics.append(_diag("CONTINUITY_MODE_MEDIA_MISMATCH", label))
                    if numeric_range and mode == "extension" and start != 0:
                        diagnostics.append(_diag("EXTENSION_RANGE_MUST_COVER_SOURCE", label))
                    if "figure_number" in item or "figure_number" in source:
                        diagnostics.append(_diag("SOURCE_REFERENCE_HAS_FIGURE_NUMBER", label))
        if not isinstance(item.get("representation"), str) or not item["representation"].strip():
            diagnostics.append(_diag("MISSING_REPRESENTATION", label))
        if item.get("necessity") not in ("required", "optional"):
            diagnostics.append(_diag("INVALID_REFERENCE_NECESSITY", label))
        if item.get("media_type") not in ("image", "video", "audio", "text"):
            diagnostics.append(_diag("INVALID_MEDIA_TYPE", label))
        roles = item.get("roles", [])
        if not isinstance(roles, list) or not roles:
            diagnostics.append(_diag("MISSING_REFERENCE_ROLES", label))
            continue
        for role in roles:
            if not isinstance(role, dict) or not isinstance(role.get("target"), str) or not role["target"].strip():
                diagnostics.append(_diag("INVALID_REFERENCE_ROLE", label))
                continue
            controls, excludes = role.get("controls", []), role.get("excludes", [])
            if (not isinstance(controls, list) or not isinstance(excludes, list)
                    or any(not isinstance(x, str) for x in controls + excludes)):
                diagnostics.append(_diag("INVALID_REFERENCE_ROLE_FIELDS", label))
            elif set(controls) & set(excludes):
                diagnostics.append(_diag("CONFLICTING_REFERENCE_ROLE", label, ref=logical_id))
        status = item.get("status", "planned")
        if status not in ("planned", "provided_unverified", "verified", "mounted"):
            diagnostics.append(_diag("INVALID_MEDIA_STATUS", label))
        if status != "mounted" and ("actual_slot" in item or "mount_evidence" in item):
            diagnostics.append(_diag("UNVERIFIED_MOUNT_CLAIM", label, ref=logical_id))
        if status == "mounted" and (not item.get("actual_slot") or not item.get("mount_evidence")):
            diagnostics.append(_diag("MOUNT_EVIDENCE_REQUIRED", label, ref=logical_id))
    from production_records import extension_plan_problems
    diagnostics.extend(_diag(code, detail) for code, detail in extension_plan_problems(references))
    _validate_span_shot_map(segment, spans, diagnostics)
    seen_slots = {}
    for index, item in enumerate(references):
        if not isinstance(item, dict) or item.get("status") != "mounted":
            continue
        slot = item.get("actual_slot")
        if isinstance(slot, str) and slot.strip():
            if slot in seen_slots:
                diagnostics.append(_diag("REFERENCE_SLOT_CONFLICT", f"reference_plan[{index}].actual_slot", ref=slot))
            seen_slots[slot] = index
    capacity_match = None
    if "model_key" in segment and (not isinstance(segment["model_key"], str) or not segment["model_key"].strip()):
        diagnostics.append(_diag("INVALID_MODEL_KEY", "segment.model_key"))
    else:
        from production_resources import model_capability
        key = segment.get("model_key")
        capacity_match = segment_capacity_match(segment, model_capability(key) if key is not None else None)
        diagnostics.extend(capacity_match["diagnostics"])
    bindings = segment.get("reference_bindings", [])
    if not isinstance(bindings, list):
        diagnostics.append(_diag("INVALID_REFERENCE_BINDINGS", "reference_bindings must be a list"))
        bindings = []
    tokens, binding_orders = set(), []
    for index, binding in enumerate(bindings):
        label = f"reference_bindings[{index}]"
        if not isinstance(binding, dict):
            diagnostics.append(_diag("INVALID_REFERENCE_BINDING", label))
            continue
        logical_id, token = binding.get("logical_id"), binding.get("local_token")
        if logical_id not in logical:
            diagnostics.append(_diag("UNRESOLVED_LOGICAL_REFERENCE", label, ref=logical_id))
        if not isinstance(token, str) or not token.strip():
            diagnostics.append(_diag("MISSING_LOCAL_TOKEN", label))
        elif token in tokens:
            diagnostics.append(_diag("DUPLICATE_LOCAL_TOKEN", label, ref=token))
        else:
            tokens.add(token)
        if binding.get("segment_id") != segment.get("id"):
            diagnostics.append(_diag("BINDING_SEGMENT_MISMATCH", label))
        try:
            binding_orders.append(_integer(binding.get("order"), label + ".order"))
        except ConfigError:
            diagnostics.append(_diag("INVALID_BINDING_ORDER", label))
    if binding_orders and binding_orders != list(range(len(binding_orders))):
        diagnostics.append(_diag("NONCONTIGUOUS_BINDING_ORDER", "binding order must be unique and start at zero"))
    sound_refs = segment.get("sound_refs", [])
    if not isinstance(sound_refs, list):
        diagnostics.append(_diag("INVALID_SOUND_REF_LIST", "sound_refs must be a list"))
        sound_refs = []
    for sound in sound_refs:
        _ref(sound, "sound_refs", diagnostics, scope)
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    status = "ERROR" if errors else "PARTIAL" if warnings else "OK"
    result = {"status": status, "diagnostics": diagnostics, "capacity_match": capacity_match,
              "capacity_gate": capacity_gate(capacity_match),
              "coverage": {"segments": 1 if segment.get("id") else 0, "spans": len(spans),
                           "references": len(references), "bindings": len(bindings)}}
    try:
        from production_gate_contract import enrich_envelope
        enrich_envelope(result, owner_hint="shot-prompt-design")
    except ImportError:
        pass
    return result


def render_section(value, name, segment=None, diagnostics=None):
    """Render explicitly decided whole-text nodes; never evaluate conditions."""
    if isinstance(value, str):
        return value
    if not isinstance(value, dict) or set(value) - {"key", "ordered_nodes"} or "ordered_nodes" not in value or value.get("key", name) != name:
        raise ConfigError("INVALID_SECTION_NODES", name)
    nodes = value["ordered_nodes"]
    if not isinstance(nodes, list):
        raise ConfigError("INVALID_SECTION_NODES", name)
    chunks = []
    seen = set()
    segment = segment or {}
    spans = segment.get("ordered_spans", [])
    allowed_refs = [segment.get(k) for k in ("entry_state_ref", "exit_state_ref", "reference_plan_ref", "adapter_ref")]
    for item in segment.get("reference_plan", []):
        allowed_refs.append(item.get("ref") if "ref" in item else (item.get("source") or {}).get("ref"))
    allowed_refs += segment.get("sound_refs", [])
    for node in nodes:
        if not isinstance(node, dict) or node.get("kind") not in ("text", "conditional"):
            raise ConfigError("INVALID_SECTION_NODE", name)
        status = node.get("condition_status")
        if node["kind"] == "conditional":
            if status not in ("include", "exclude"):
                raise ConfigError("UNDECIDED_SECTION_CONDITION", name)
        elif status is not None:
            raise ConfigError("INVALID_SECTION_CONDITION", name)
        text = node.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ConfigError("INVALID_SECTION_NODE_TEXT", name)
        if node.get("unresolved_slots"):
            raise ConfigError("UNRESOLVED_TEMPLATE_SLOT", name)
        refs = node.get("source_refs", [])
        if not isinstance(refs, list) or any(not isinstance(ref, dict) or ref not in allowed_refs for ref in refs):
            raise ConfigError("UNRESOLVED_SECTION_SOURCE", name)
        interval = node.get("local_interval")
        if interval is not None or (name == "时间轴分镜" and "key" in value):
            issues = []
            bounds = _interval(interval, "segment", name, issues)
            cursor = bounds[0] if bounds else 0
            for span in spans:
                local = span["local_interval"]
                if local["start_ms"] <= cursor < local["end_ms"]:
                    cursor = local["end_ms"]
            if name != "时间轴分镜" or issues or bounds is None or cursor < bounds[1]:
                raise ConfigError("INVALID_SECTION_INTERVAL", name)
        if status == "exclude" and (TOKEN.search(text) or refs and any(
                ref == item.get("ref") and item.get("status", "planned") == "planned"
                for ref in refs for item in segment.get("reference_plan", []))):
            raise ConfigError("EXCLUDED_PLANNED_REFERENCE", name)
        if status != "exclude":
            if text in seen and diagnostics is not None:
                diagnostics.append(_diag("DUPLICATE_SECTION_NODE", name, "warning"))
            seen.add(text)
            chunks.append(text)
    return "".join(chunks)


def compile_video(payload):
    """Assemble the one approved seven-section body without semantic rewriting."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
    structure = validate_segment(payload)
    if structure["status"] == "ERROR":
        codes = ", ".join(d["code"] for d in structure["diagnostics"] if d["severity"] == "error")
        raise VideoCapacityError("VIDEO_STRUCTURE_INVALID", codes, structure.get("capacity_match"))
    sections = payload.get("sections")
    if not isinstance(sections, dict):
        raise ConfigError("MISSING_SECTIONS", "sections object is required")
    unknown = set(sections) - set(SECTIONS)
    if unknown:
        raise ConfigError("UNKNOWN_SECTION", ", ".join(sorted(unknown)))
    missing = [name for name in SECTIONS if name not in sections]
    if missing:
        raise ConfigError("MISSING_SECTION", ", ".join(missing))
    chunks = []
    node_diagnostics = []
    for name in SECTIONS:
        value = render_section(sections[name], name, payload.get("segment"), node_diagnostics)
        if not isinstance(value, str) or not value.strip():
            raise ConfigError("EMPTY_SECTION", name)
        if isinstance(sections[name], str) and UNRESOLVED.search(value):
            raise ConfigError("UNRESOLVED_TEMPLATE_SLOT", name)
        chunks.append(f"【{name}】\n{value.strip()}")
    prompt = "\n\n".join(chunks)
    from production_resources import model_capability
    model_key = payload.get("segment", {}).get("model_key")
    capacity_match = segment_capacity_match(payload["segment"],
                                            model_capability(model_key) if model_key else None,
                                            prompt_characters=len(prompt))
    if capacity_match["status"] != "satisfied":
        item = next((d for d in capacity_match["diagnostics"] if d["severity"] == "error"), None)
        code = item["code"] if item else capacity_failure_code(capacity_match["status"])
        detail = item["detail"] if item else "capacity_match.status=" + capacity_match["status"]
        raise VideoCapacityError(code, detail, capacity_match)
    # The one nine-title body, its lighting, per-shot lines and @图片N aliases
    # are validated deterministically. No professional text is generated here.
    body = parse_prompt_sections(prompt)
    validate_feed_translation(body)
    _parse_slots(body[SECTIONS[1]], STYLE_SLOTS, STYLE_ALIASES, "P12_STYLE_SLOTS")
    _parse_slots(body[SECTIONS[4]], PERFORMANCE_SLOTS, PERFORMANCE_ALIASES, "P12_PERFORMANCE_SLOTS")
    lighting = parse_lighting_baselines(body["场景资产"])
    timeline = parse_timeline_section(body["时间轴分镜"])
    segment = payload.get("segment", {})
    if not isinstance(segment, dict):
        segment = {}
    validate_timeline_mapping(timeline, segment.get("shot_map"),
                               segment.get("planned_generation_duration_ms"), None)
    # The unregistered input has no authoritative inventory or WHITE-BLOCK occupants.
    if any(isinstance(check, dict) and (check.get("required") or check.get("entry_layout_ref"))
           for check in segment.get("white_block_checks") or []):
        _p12("P12_WHITE_BLOCK_BINDING_UNASSESSED",
             "核心人物绑定未评：请用该段登记项目编译，核对同版库存、入口站位图和人物图")
    # Dialogue budget and speaker/timing checks need the registered sound-event
    # records; the registered delivery path below performs those checks.
    dialogue_stats = []
    anchors = collect_prompt_anchors(body)
    plan = segment.get("reference_plan") or []
    expected = {item["figure_number"] for item in plan if isinstance(item, dict)
                and item.get("media_type") == "image" and type(item.get("figure_number")) is int}
    if plan:
        names = _continuity_anchor_names(segment)
        anchors = [a for a in anchors if a.get("alias", "").lstrip("@") not in names]
        check_anchors_and_figures(anchors, expected, {}, names)
    anchor_figures = {n for a in anchors for n in a["figures"]}
    return {"prompt": prompt, "sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "section_order": list(SECTIONS), "semantic_status": "NEEDS_REVIEW",
            "media_readiness": "NOT_APPLICABLE", "node_diagnostics": node_diagnostics,
            "capacity_match": capacity_match, "capacity_gate": capacity_gate(capacity_match), "prompt_structure": {
                "style_slots": len(STYLE_SLOTS), "performance_slots": len(PERFORMANCE_SLOTS),
                "lighting_baselines": len(lighting), "shots": len(timeline),
                "anchors": len(anchors), "figure_numbers": sorted(anchor_figures),
            }, "dialogue_budget": dialogue_stats}


def capacity_failure_code(status):
    return {"unknown": "VIDEO_CAPACITY_UNKNOWN",
            "not_evaluated": "VIDEO_CAPACITY_NOT_EVALUATED",
            "partial": "VIDEO_CAPACITY_PARTIAL"}.get(status, "VIDEO_CAPACITY_NOT_SATISFIED")


def capacity_gate(capacity_match):
    """One top-level verdict: only capacity_match.status=satisfied counts as PASS."""
    status = capacity_match.get("status") if isinstance(capacity_match, dict) else None
    return {"status": {"satisfied": "PASS", "unmet": "FAIL", "unknown": "UNKNOWN",
                        "not_evaluated": "NOT_EVALUATED", "partial": "PARTIAL"}.get(status, "NOT_EVALUATED"),
            "capacity_status": status or "not_evaluated",
            "passed": status == "satisfied", "blocking": status != "satisfied"}


def validate_video(payload):
    """Validate segment structure and, when present, the compiled seven-section body."""
    if not isinstance(payload, dict):
        return _contract_video_result({
            "status": "ERROR", "diagnostics": [_diag("INVALID_INPUT", "object required")],
            "coverage": {}})
    segment_result = validate_segment(payload)
    diagnostics = list(segment_result["diagnostics"])
    result = {"segment": segment_result, "capacity_match": segment_result.get("capacity_match")}
    if "sections" in payload and segment_result["status"] != "ERROR":
        try:
            compiled = compile_video(payload)
            diagnostics.extend(compiled.get("node_diagnostics", []))
            result["compiled"] = {"sha256": compiled["sha256"], "section_order": compiled["section_order"],
                                  "semantic_status": compiled["semantic_status"]}
            result["capacity_match"] = compiled["capacity_match"]
            for item in compiled["capacity_match"]["diagnostics"]:
                if item not in diagnostics:
                    diagnostics.append(item)
        except ConfigError as exc:
            if getattr(exc, "capacity_match", None) is not None:
                result["capacity_match"] = exc.capacity_match
            diagnostics.append(_diag(exc.code, str(exc)))
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "capacity_gate": capacity_gate(result.get("capacity_match")),
            "result": result, "diagnostics": diagnostics,
            "coverage": {"segments": segment_result["coverage"].get("segments", 0),
                         "spans": segment_result["coverage"].get("spans", 0),
                         "references": segment_result["coverage"].get("references", 0)}}

def validate_segment_sources(payload, records, index_diagnostics=None):
    """Resolve P12's explicit P10/P11 project references against the scoped project index.

    This is a cross-stage integrity check, not a semantic review or media-readiness check.
    Records must come from production_project.records(config, workline), which applies project
    configuration, workline filtering and explicit shared-with authorization.
    """
    from production_storyboard import validate as validate_storyboard

    diagnostics = []
    if not isinstance(payload, dict) or not isinstance(payload.get("scope"), dict):
        return _contract_video_result({
            "status": "ERROR", "diagnostics": [_diag("MISSING_SCOPE", "P12 scope is required")],
            "coverage": {"shots": 0, "phases": 0, "assets": 0}})
    scope = payload["scope"]
    segment = payload.get("segment")
    if not isinstance(segment, dict):
        return _contract_video_result({
            "status": "ERROR", "diagnostics": [_diag("MISSING_SEGMENT", "P12 segment object is required")],
            "coverage": {"shots": 0, "phases": 0, "assets": 0}})
    base_result = validate_segment(payload)
    if base_result["status"] == "ERROR":
        return _contract_video_result({
            "status": "ERROR", "diagnostics": base_result["diagnostics"],
            "coverage": {"shots": 0, "phases": 0, "assets": 0}})
    diagnostics.extend(base_result["diagnostics"])
    if not isinstance(records, list):
        return _contract_video_result({
            "status": "ERROR", "diagnostics": [_diag("INVALID_PROJECT_RECORDS", "records must be a list")],
            "coverage": {"shots": 0, "phases": 0, "assets": 0}})

    def resolve(ref, label, kinds, allow_shared=False):
        if not isinstance(ref, dict):
            diagnostics.append(_diag("INVALID_PROJECT_REFERENCE", label))
            return None
        ref_scope = ref.get("scope")
        if (not isinstance(ref_scope, dict)
                or ref_scope.get("project") != scope.get("project")
                or not isinstance(ref_scope.get("workline"), str)
                or not ref_scope.get("workline").strip()):
            diagnostics.append(_diag("PROJECT_REFERENCE_SCOPE_MISMATCH", label, ref=ref))
            return None
        ref_workline = ref_scope["workline"]
        cross_workline = ref_workline != scope.get("workline")
        if cross_workline and not allow_shared:
            diagnostics.append(_diag("PROJECT_REFERENCE_SCOPE_MISMATCH", label, ref=ref))
            return None
        artifact_id, revision = ref.get("artifact_id"), ref.get("revision")
        if not isinstance(artifact_id, str) or not artifact_id.strip() or not isinstance(revision, str) or not revision.strip():
            diagnostics.append(_diag("INVALID_PROJECT_REFERENCE", label, ref=ref))
            return None
        candidates = [row for row in records if isinstance(row, dict)
                      and row.get("kind") in kinds
                      and row.get("scope", {}).get("project") == scope.get("project")
                      and row.get("scope", {}).get("workline") == ref_workline
                      and row.get("source_locator", {}).get("artifact_id") == artifact_id
                      and (ref.get("record_id") is None or row.get("id") == ref.get("record_id"))]
        if not candidates:
            diagnostics.append(_diag("PROJECT_REFERENCE_NOT_FOUND", label, ref=ref))
            return None
        if cross_workline:
            candidates = [row for row in candidates if (
                row.get("access", {}).get("requested_workline") == scope.get("workline")
                and row.get("access", {}).get("shared") is True)]
            if not candidates:
                diagnostics.append(_diag("PROJECT_REFERENCE_NOT_SHARED", label,
                                         "cross-workline reference lacks explicit shared_with authorization", ref=ref))
                return None
        if len(candidates) != 1:
            diagnostics.append(_diag("PROJECT_REFERENCE_AMBIGUOUS", label, ref=ref))
            return None
        row = candidates[0]
        if cross_workline:
            diagnostics[:] = [item for item in diagnostics if not (
                item["code"] == "REFERENCE_WORKLINE_REQUIRES_RESOLUTION" and item["detail"] == label)]
        version = row.get("version", {})
        if version.get("revision") != revision:
            diagnostics.append(_diag("PROJECT_REFERENCE_STALE", label, ref={
                "expected": revision, "actual": version.get("revision"), "record_id": row.get("id")}))
            return None
        if ref.get("sha256") is not None and version.get("sha256") != ref["sha256"]:
            diagnostics.append(_diag("PROJECT_REFERENCE_STALE", label, ref={
                "expected_sha256": ref["sha256"], "actual_sha256": version.get("sha256"),
                "record_id": row.get("id")}))
            return None
        return row

    def propagate_index_diagnostics(row, label):
        if not isinstance(index_diagnostics, list) or row is None:
            return
        locator = row.get("source_locator", {})
        for item in index_diagnostics:
            if not isinstance(item, dict):
                continue
            if item.get("id") != row.get("id") and item.get("path") != locator.get("path"):
                continue
            severity = "warning" if item.get("code") == "SELECTOR_COVERAGE_UNVERIFIED" else "error"
            diagnostics.append(_diag("PROJECT_INDEX_" + str(item.get("code", "UNKNOWN")),
                                     label + ": " + str(item.get("detail", item.get("path", "indexed source issue"))),
                                     severity, ref=item.get("ref", item.get("id"))))

    storyboard_refs = []
    for key in ("entry_state_ref", "exit_state_ref"):
        row = resolve(segment.get(key), "segment." + key, {"storyboard"})
        if row is not None:
            storyboard_refs.append(row)
    if storyboard_refs:
        unique = {(r["id"], r["source_locator"]["artifact_id"], r["version"]["revision"]) for r in storyboard_refs}
        cross = len({s["shot_ref"].split("-")[0] for s in segment["ordered_spans"]}) > 1
        if len(unique) != 1 and not cross:
            diagnostics.append(_diag("STORYBOARD_BOUNDARY_SOURCE_MISMATCH",
                                     "entry and exit state references must resolve to one P11 source"))
    storyboard = storyboard_refs[0] if storyboard_refs else None
    if storyboard is not None:
        propagate_index_diagnostics(storyboard, "P11 storyboard")
        if storyboard.get("scope") != scope:
            diagnostics.append(_diag("STORYBOARD_SCOPE_MISMATCH", "P11 and P12 project/workline must match"))
        source_versions = payload.get("source_versions")
        source_revision = source_versions.get("storyboard") if isinstance(source_versions, dict) else None
        if source_revision != storyboard.get("version", {}).get("revision"):
            diagnostics.append(_diag("STORYBOARD_SOURCE_VERSION_MISMATCH",
                                     "source_versions.storyboard must match the resolved P11 revision"))
        p11 = storyboard.get("payload", {})
        if not isinstance(p11, dict):
            diagnostics.append(_diag("INVALID_P11_PAYLOAD", "indexed storyboard payload must be an object"))
            p11 = {}
        if "scope" in p11 and p11.get("scope") != storyboard.get("scope"):
            diagnostics.append(_diag("P11_RECORD_SCOPE_MISMATCH",
                                     "P11 payload scope must match its indexed record scope"))
        legacy_storyboard = any(key in p11 for key in ("shots", "phases", "schema_version"))
        if legacy_storyboard:
            # Legacy full-storyboard payloads still receive their original structural validator.
            p11_result = validate_storyboard(p11)
            if p11_result["status"] != "OK":
                for item in p11_result["diagnostics"]:
                    diagnostics.append(_diag("UPSTREAM_STORYBOARD_" + item["code"],
                                             item.get("detail", "P11 structure invalid"), ref=item.get("ref")))
        if isinstance(p11.get("ordered_shots"), list):
            # Indexed production records use ordered_shots/phase_ids; authoritative when both shapes exist.
            shot_rows = p11["ordered_shots"]
            if cross:
                from production_records import plan_boards
                from production_state import Error
                try:
                    _, sources = plan_boards(records, scope, p11["scene_id"])
                    shot_rows = [s for source in sources for s in source["payload"]["ordered_shots"]]
                except Error as exc:
                    diagnostics.append(_diag(exc.code, str(exc)))
                if storyboard_refs[-1]["payload"].get("scene_id") != segment["ordered_spans"][-1]["shot_ref"].split("-")[0]:
                    diagnostics.append(_diag("STORYBOARD_BOUNDARY_SOURCE_MISMATCH", "exit scene"))
            phase_rows = []
            shots = {item.get("shot_id"): item for item in shot_rows if isinstance(item, dict)}
            phases = {}
            for shot in shot_rows:
                if not isinstance(shot, dict):
                    continue
                for phase_id in shot.get("phase_ids", []) or []:
                    phases.setdefault(phase_id, {"id": phase_id, "shot_refs": []})["shot_refs"].append(
                        shot.get("shot_id"))
        else:
            shot_rows = p11.get("shots", [])
            phase_rows = p11.get("phases", [])
            if not isinstance(shot_rows, list):
                shot_rows = []
            if not isinstance(phase_rows, list):
                phase_rows = []
            shots = {item.get("id"): item for item in shot_rows if isinstance(item, dict)}
            phases = {item.get("id"): item for item in phase_rows if isinstance(item, dict)}
        for index, span in enumerate(segment.get("ordered_spans", []) if isinstance(segment, dict) else []):
            if not isinstance(span, dict):
                continue
            shot_id = span.get("shot_ref")
            label = f"ordered_spans[{index}]"
            if shot_id not in shots:
                diagnostics.append(_diag("P11_SHOT_NOT_FOUND", label, ref=shot_id))
                continue
            if span.get("source_domain") != "shot:" + shot_id:
                diagnostics.append(_diag("P11_SHOT_SOURCE_DOMAIN_MISMATCH", label, ref=shot_id))
            phase_refs = span.get("phase_refs", [])
            if isinstance(phase_refs, list):
                for phase_id in phase_refs:
                    phase = phases.get(phase_id)
                    if phase is None:
                        diagnostics.append(_diag("P11_PHASE_NOT_FOUND", label, ref=phase_id))
                    elif shot_id not in phase.get("shot_refs", []):
                        diagnostics.append(_diag("P11_PHASE_SHOT_MAPPING_MISMATCH", label, ref=phase_id))

    plan_row = resolve(segment.get("reference_plan_ref"), "segment.reference_plan_ref", {"reference_plan"})
    if plan_row is not None:
        propagate_index_diagnostics(plan_row, "P12 reference plan")
    if plan_row is not None and plan_row.get("scope") != scope:
        diagnostics.append(_diag("REFERENCE_PLAN_SCOPE_MISMATCH", "P12 reference plan scope mismatch"))

    from production_records import TRAJECTORY_IMAGES
    asset_count = 0
    references = segment.get("reference_plan", [])
    if not isinstance(references, list):
        diagnostics.append(_diag("INVALID_REFERENCE_PLAN", "segment.reference_plan must be a list"))
        references = []
    for index, item in enumerate(references):
        if not isinstance(item, dict):
            continue
        if "source" not in item:
            if item.get("representation") in TRAJECTORY_IMAGES:
                row = resolve(item.get("ref"), f"reference_plan[{index}].ref", {"trajectory_prompt"})
                if row is not None:
                    drawing = row["payload"]
                    shots = {span["shot_ref"] for span in segment["ordered_spans"]}
                    if (item.get("media_type") != "image" or not drawing.get("video_reference")
                            or drawing.get("representation") != item["representation"]
                            or shots.isdisjoint(drawing.get("shot_refs", []))):
                        diagnostics.append(_diag("INVALID_TRAJECTORY_REFERENCE", "核对本段获准原图、用途及源镜范围",
                                                 ref=row["id"]))
                    propagate_index_diagnostics(row, "P11 trajectory drawing")
                continue
            grid = item.get("representation") == "CLEAN_GRID"
            if grid and segment.get("director_segment_ref"):
                page = item.get("ref",{})
                row = resolve(page, f"reference_plan[{index}].ref", {"reference_plan"})
                if (not row or not page.get("page") or not _same_ref_target(page,segment.get("reference_plan_ref"))
                        or page.get("plan_revision")!=segment["plan_revision"]):
                    diagnostics.append(_diag("P12_PANEL_FEED_INVALID","须指向本段接线生产页"))
                continue
            kinds = {"panel"} if grid else {"asset", "variant", "image_target"}
            row = resolve(item.get("ref"), f"reference_plan[{index}].ref", kinds, allow_shared=not grid)
            if grid and row is not None:
                p = row["payload"]
                if (p.get("selection_kind") != "production" or p.get("cell") != 1
                        or p.get("segment_id") != segment["id"] or item.get("media_type") != "image"):
                    diagnostics.append(_diag("P12_PANEL_FEED_INVALID", "仅本段纯图板首格可指代整板"))
                propagate_index_diagnostics(row, "P11 production panel")
                continue
            if row is not None:
                asset_count += 1
                propagate_index_diagnostics(row, "P10 referenced asset")
            continue
        source = item.get("source")
        if not isinstance(source, dict):
            continue
        row = resolve(source.get("ref"), f"reference_plan[{index}].source.ref", {"generation_segment"})
        if row is None:
            continue
        propagate_index_diagnostics(row, "P12 continuity source")
        src_duration = (row.get("payload") or {}).get("planned_generation_duration_ms") if isinstance(row.get("payload"), dict) else None
        if segment.get("director_segment_ref") and item.get("status") != "planned":
            output = row["payload"].get("output_media")
            src_duration = output.get("duration_ms") if isinstance(output, dict) else None
        start, end = source.get("start_ms"), source.get("end_ms")
        if not isinstance(src_duration, int) or isinstance(src_duration, bool):
            diagnostics.append(_diag("SOURCE_DURATION_UNKNOWN", f"reference_plan[{index}].source", ref=row.get("id")))
        elif isinstance(start, int) and isinstance(end, int) and end > src_duration:
            diagnostics.append(_diag("SOURCE_RANGE_EXCEEDS_SEGMENT", f"reference_plan[{index}].source", ref=row.get("id")))
        has_range = type(start) is int and type(end) is int
        if item.get("continuity_mode") == "extension" and has_range and isinstance(src_duration, int) and end != src_duration:
            diagnostics.append(_diag("EXTENSION_RANGE_MUST_COVER_SOURCE", f"reference_plan[{index}].source", ref=row.get("id")))
        sm, tm = re.fullmatch(r"SEG(\d{6})", str(row.get("id"))), re.fullmatch(r"SEG(\d{6})", str(segment.get("id")))
        # Unit-local execution numbers restart. Registered joins check the roster, including open ends.
        origin = row["payload"].get("director_segment_ref") or {}
        target = segment.get("director_segment_ref") or {}
        cross_unit = origin.get("unit") and target.get("unit") and origin["unit"] != target["unit"]
        if not sm or not tm or (not cross_unit and int(sm.group(1)) >= int(tm.group(1))):
            diagnostics.append(_diag("SOURCE_SEGMENT_NOT_PRIOR", f"reference_plan[{index}].source.ref", ref=row.get("id")))

    errors = [item for item in diagnostics if item["severity"] == "error"]
    warnings = [item for item in diagnostics if item["severity"] == "warning"]
    result = {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK", "diagnostics": diagnostics,
              "coverage": {"shots": len(segment.get("ordered_spans", [])) if isinstance(segment, dict) else 0,
                           "phases": sum(len(x.get("phase_refs", [])) for x in segment.get("ordered_spans", [])
                                         if isinstance(x, dict)) if isinstance(segment, dict) else 0,
                           "assets": asset_count}}
    try:
        from production_gate_contract import enrich_envelope
        enrich_envelope(result, owner_hint="shot-prompt-design")
    except ImportError:
        pass
    return result


# ---------------------------------------------------------------------------
# P12 full-delivery contract validators
# ---------------------------------------------------------------------------

_PLACEHOLDER_VALUES = {
    "同上", "无", "略", "略写", "待定", "待确认", "见前文", "见上", "沿用风格",
    "沿用已确认风格", "n/a", "N/A", "—", "-",
}


def _p12(code, detail):
    raise ConfigError(code, str(detail))


def _compact(text):
    return _FULLWIDTH.sub("", text or "")


def _parse_slots(body, slots, aliases, code):
    lookup = {slot: slot for slot in slots}
    for slot, names in aliases.items():
        for name in names:
            lookup[name] = slot
    found, current = {}, None
    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            continue
        match = re.match(r"^([^：:]{1,24})[：:]\s*(.*)$", line)
        label = match.group(1).strip() if match else None
        if label in lookup:
            slot = lookup[label]
            if slot in found:
                _p12(code, "duplicate field: " + slot)
            found[slot] = [match.group(2).strip()]
            current = slot
        elif current is not None:
            found[current].append(line)
        else:
            _p12(code, "unexpected text before first field: " + line[:60])
    missing = [slot for slot in slots if slot not in found]
    if missing:
        _p12(code, "missing fields: " + ", ".join(missing))
    result = {}
    for slot in slots:
        value = "\n".join(found[slot]).strip()
        compact = _compact(value)
        if len(compact) < 4 or compact in _PLACEHOLDER_VALUES or "同上" in compact:
            _p12(code, "field lacks concrete language: " + slot)
        result[slot] = value
    return result


def parse_prompt_sections(prompt):
    """Split the one P12 prompt body into the fixed nine ordered titles."""
    if not isinstance(prompt, str) or not prompt.strip():
        _p12("P12_BODY_EMPTY", "prompt body is empty")
    lines = prompt.splitlines()
    markers = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("【") and stripped.endswith("】") and len(stripped) > 2:
            markers.append((index, stripped[1:-1].strip()))
    titles = [title for _, title in markers]
    if titles != list(SECTIONS):
        missing = [title for title in SECTIONS if title not in titles]
        extra = [title for title in titles if title not in SECTIONS]
        _p12("P12_SECTION_ORDER", {"missing": missing, "extra": extra, "actual": titles})
    sections = {}
    for position, (line_number, title) in enumerate(markers):
        end = markers[position + 1][0] if position + 1 < len(markers) else len(lines)
        body = "\n".join(lines[line_number + 1:end]).strip()
        if not body:
            _p12("P12_SECTION_EMPTY", title)
        sections[title] = body
    return sections


def parse_lighting_baselines(scene_body):
    """The scene section must state all five visible lighting elements."""
    baselines = []
    for raw in scene_body.splitlines():
        match = re.match(r"^时段光影[：:]\s*(.+)$", raw.strip())
        if not match:
            continue
        text = match.group(1).strip().rstrip("。").strip()
        parts = [part.strip() for part in re.split(r"\s*·\s*", text)]
        if len(parts) != 5 or any(not part.strip() for part in parts):
            _p12("P12_LIGHTING_FIVE_ELEMENTS", "时段光影需要五个要素：" + text[:120])
        if any(_compact(part) in _PLACEHOLDER_VALUES for part in parts):
            _p12("P12_LIGHTING_FIVE_ELEMENTS", "时段光影要素不得留空：" + text[:120])
        baselines.append(parts)
    if not baselines:
        _p12("P12_LIGHTING_MISSING", "场景资产缺少时段光影五要素")
    return baselines


def _time_ms(minute, second, fraction):
    if int(second) >= 60:
        _p12("P12_TIMECODE_INVALID", "seconds must be two digits below 60")
    if fraction is not None and fraction == "000":
        _p12("P12_TIMECODE_INVALID", "整数时间不得写 .000")
    return (int(minute) * 60 + int(second)) * 1000 + int(fraction or "0")


def _parse_shot_header(header):
    text = header.strip()
    while text.endswith("。"):
        text = text[:-1].rstrip()
    parts = [part.strip() for part in re.split(r"\s*·\s*", text)]
    if len(parts) < 4:
        _p12("P12_SHOT_HEADER_INVALID", "镜行头需五项：" + text[:120])
    size, focal, angle = parts[0], parts[1], parts[2]
    if len(parts) == 4:
        tail = parts[3]
        match = re.search(r"[（(]([^（）()]+)[）)]\s*$", tail)
        if not match:
            _p12("P12_SHOT_HEADER_INVALID", "镜行头需包含运镜（用途）：" + text[:120])
        movement = tail[:match.start()].strip()
        purpose = match.group(1).strip()
    else:
        movement = parts[3].strip()
        purpose = "·".join(parts[4:]).strip()
        match = re.search(r"[（(]([^（）()]+)[）)]\s*$", purpose)
        if match:
            purpose = match.group(1).strip()
    fields = {"size": size, "focal": focal, "angle": angle, "movement": movement, "purpose": purpose}
    if any(not value for value in fields.values()):
        _p12("P12_SHOT_HEADER_INVALID", "镜行头五项不得留空：" + text[:120])
    if any("同上" in value for value in fields.values()):
        _p12("P12_SHOT_HEADER_INVALID", "镜行头不得使用同上")
    if not re.search(r"\d", focal) or ("mm" not in focal and "毫米" not in focal):
        _p12("P12_SHOT_HEADER_INVALID", "等效焦段需写明毫米：" + focal)
    return fields


def _protected_spans(text, protected_texts):
    """Spans of recorded originals whose literal punctuation is never structure."""
    spans = []
    texts = {value for value in (protected_texts or [])
             if isinstance(value, str) and value}
    for original in sorted(texts, key=len, reverse=True):
        start = 0
        while True:
            found = text.find(original, start)
            if found < 0:
                break
            spans.append((found, found + len(original)))
            start = found + len(original)
    spans.sort()
    merged = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _mask_spans(text, spans):
    masked = list(text)
    for start, end in spans:
        for index in range(max(0, start), min(len(masked), end)):
            masked[index] = "\x00"
    return "".join(masked)


def _unprotected_positions(text, token, spans):
    positions, start = [], 0
    while True:
        found = text.find(token, start)
        if found < 0:
            return positions
        if not any(begin <= found < end for begin, end in spans):
            positions.append(found)
        start = found + 1


def _phase_time_windows(subject_text):
    """Return only time windows declared as shot phases, not dialogue windows.

    Phase syntax is the window directly after 镜内相位, followed by a colon and
    text; further phase windows continue after a semicolon with the same
    time-window-colon shape. A dialogue beat has its speaker text between the
    window and the quote colon, so it cannot be counted as a phase.
    """
    marker = subject_text.find("镜内相位")
    if marker < 0:
        return []
    text = subject_text[marker + len("镜内相位"):]
    found, cursor = [], 0
    for window in _scan_time_windows(text):
        between = text[cursor:window["start"]]
        after = text[window["end"]:].lstrip()
        if not found:
            if between.strip() or not after.startswith(("：", ":")):
                continue
        else:
            if not between.strip().startswith(("：", ":")) or not between.rstrip().endswith(("；", ";")):
                continue
            if not after.startswith(("：", ":")):
                continue
        found.append(window)
        cursor = window["end"]
    return found


def _scan_time_windows(text):
    """Read segment-local time windows written as clock or decimal-second ranges."""
    found = []
    for match in _CLOCK_WINDOW.finditer(text):
        if int(match.group(2)) >= 60 or int(match.group(5)) >= 60:
            continue
        start = (int(match.group(1)) * 60 + int(match.group(2))) * 1000 + int(match.group(3) or "0")
        end = (int(match.group(4)) * 60 + int(match.group(5))) * 1000 + int(match.group(6) or "0")
        found.append({"start_ms": start, "end_ms": end,
                      "start": match.start(), "end": match.end()})
    for match in _SECOND_WINDOW.finditer(text):
        if any(item["start"] < match.end() and match.start() < item["end"] for item in found):
            continue
        start = int(round(float(match.group(1)) * 1000))
        end = int(round(float(match.group(2)) * 1000))
        found.append({"start_ms": start, "end_ms": end,
                      "start": match.start(), "end": match.end()})
    found.sort(key=lambda item: item["start"])
    return [item for item in found if item["end_ms"] > item["start_ms"]]


def _governing_window(windows, position):
    preceding = [item for item in windows if item["end"] <= position]
    return preceding[-1] if preceding else None


def parse_timeline_section(body, protected_texts=None):
    """Parse local shot lines and keep only 画面主体 / 声音 as the two inline fields."""
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if not lines:
        _p12("P12_TIMELINE_EMPTY", "时间轴分镜为空")
    shots = []
    for line in lines:
        match = _TIME_RANGE.match(line)
        if not match:
            _p12("P12_TIMELINE_FORMAT", "每行需以 00:00-00:00 时码开始：" + line[:80])
        start = _time_ms(match.group(1), match.group(2), match.group(3))
        end = _time_ms(match.group(4), match.group(5), match.group(6))
        if end <= start:
            _p12("P12_TIMELINE_INTERVAL", "镜行结束时间需晚于起始：" + line[:80])
        rest = line[match.end():].lstrip()
        header_match = re.match(r"^\[镜头([0-9]+)\]\s*", rest)
        if not header_match:
            _p12("P12_SHOT_NUMBER_MISSING", "每行需有[镜头N]：" + line[:80])
        number = int(header_match.group(1))
        rest = rest[header_match.end():]
        protected = _protected_spans(rest, protected_texts)
        legacy = (_unprotected_positions(rest, "台词：", protected)
                  + _unprotected_positions(rest, "台词:", protected))
        if legacy:
            _p12("P12_LEGACY_DIALOGUE_FIELD",
                 "独立台词栏已移除，发声拍内联在画面主体中：" + line[:80])
        masked = _mask_spans(rest, protected)
        if _DIALOGUE_PLACEHOLDER.search(masked) or _EMPTY_SPEECH.search(masked):
            _p12("P12_DIALOGUE_PLACEHOLDER", "无对白直接省略发声拍，不得写空占位：" + line[:80])
        subject_positions = _unprotected_positions(rest, "画面主体：", protected)
        sound_positions = _unprotected_positions(rest, "声音：", protected)
        if len(subject_positions) != 1:
            _p12("P12_TIMELINE_FIELD_MISSING", "每镜需显式一次 画面主体：" + line[:80])
        if len(sound_positions) != 1:
            _p12("P12_TIMELINE_FIELD_MISSING", "每镜需显式一次 声音：" + line[:80])
        if subject_positions[0] > sound_positions[0]:
            _p12("P12_TIMELINE_FIELD_MISSING", "镜行须先写画面主体再写声音：" + line[:80])
        header = rest[:subject_positions[0]]
        subject = rest[subject_positions[0] + len("画面主体："):sound_positions[0]].strip()
        sound = rest[sound_positions[0] + len("声音："):].strip()
        if not subject or not sound:
            _p12("P12_TIMELINE_FIELD_MISSING", "画面主体/声音不得留空：" + line[:80])
        fields = _parse_shot_header(header)
        shots.append({"number": number, "start_ms": start, "end_ms": end,
                      "subject": subject, "sound": sound, "raw": line, **fields})
    if [shot["number"] for shot in shots] != list(range(1, len(shots) + 1)):
        _p12("P12_SHOT_NUMBER_SEQUENCE", "段内镜号需从1连续递增")
    return shots


_SPEECH_STAGE_DIRECTION = re.compile(r"[（(【\[][^（）()【】\[\]]*[）)】\]]")

def _speech_char_count(text):
    """Count spoken units: CJK/kana/hangul characters and non-CJK word tokens.

    Bracketed stage directions are not spoken text. Non-CJK languages must not
    be measured per Latin letter (which falsely inflates words-per-rate checks).
    """
    text = _SPEECH_STAGE_DIRECTION.sub("", text or "")
    units = 0
    for token in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", text):
        cjk = sum(1 for ch in token if ("\u3040" <= ch <= "\u30ff" or "\u3400" <= ch <= "\u9fff"
                                              or "\uac00" <= ch <= "\ud7af" or "\uf900" <= ch <= "\ufaff"))
        units += cjk if cjk else 1
        if cjk and cjk < len(token):
            units += 1
    units += len(re.findall(r"\d+(?:[.,]\d+)?", text))
    return units


def _normalise_compare(text):
    return re.sub(r"[\s、，,。.;；:：（）()\[\]【】]", "", text or "")


def _compare_either(actual, expected):
    if not expected:
        return True
    left, right = _normalise_compare(actual), _normalise_compare(expected)
    return bool(left) and left == right


def validate_timeline_mapping(timeline, shot_map, duration_ms, cameras=None):
    """Cross-check the timeline text against the registered shot_map."""
    if not isinstance(shot_map, list) or not shot_map:
        _p12("P12_SHOT_MAP_MISSING", "generation_segment.shot_map 必须逐镜登记")
    if duration_ms is not None and (type(duration_ms) is not int or duration_ms <= 0):
        _p12("P12_DURATION_INVALID", "planned_generation_duration_ms 必须为正整数")
    if len(shot_map) != len(timeline):
        _p12("P12_TIMELINE_SHOT_COUNT", "时间轴镜行数量须等于 shot_map")
    cursor = 0
    for index, (shot, line) in enumerate(zip(shot_map, timeline)):
        if not isinstance(shot, dict):
            _p12("P12_SHOT_MAP_INVALID", "shot_map 项须为对象")
        missing = {"local_shot_number", "shot_ref", "local_interval",
                   "phase_refs", "professional_refs"} - set(shot)
        if missing:
            _p12("P12_SHOT_MAP_INVALID", "shot_map 缺字段: " + ", ".join(sorted(missing)))
        if type(shot["local_shot_number"]) is not int or shot["local_shot_number"] != index + 1:
            _p12("P12_SHOT_NUMBER_SEQUENCE", "shot_map.local_shot_number 需从1连续递增")
        if line["number"] != index + 1:
            _p12("P12_SHOT_NUMBER_SEQUENCE", "镜行编号与 shot_map 不一致")
        if not isinstance(shot.get("shot_ref"), str) or not shot["shot_ref"].strip():
            _p12("P12_SHOT_MAP_INVALID", "shot_map.shot_ref 不得为空")
        interval = shot["local_interval"]
        if (not isinstance(interval, dict) or interval.get("domain") != "segment"
                or type(interval.get("start_ms")) is not int or type(interval.get("end_ms")) is not int
                or interval["end_ms"] <= interval["start_ms"]):
            _p12("P12_SHOT_MAP_INTERVAL", "shot_map.local_interval 须为 segment 毫秒区间")
        if interval["start_ms"] != line["start_ms"] or interval["end_ms"] != line["end_ms"]:
            _p12("P12_TIMELINE_INTERVAL", "镜行时码须等于 shot_map.local_interval")
        if interval["start_ms"] != cursor:
            _p12("P12_TIMELINE_GAP", "镜行时码需从00:00连续覆盖")
        cursor = interval["end_ms"]
        if not isinstance(shot.get("phase_refs"), list) or not isinstance(shot.get("professional_refs"), list):
            _p12("P12_SHOT_MAP_INVALID", "phase_refs / professional_refs 须为数组")
        if shot["phase_refs"]:
            # A shot carrying local phases must show its explicit phase sub-timecodes
            # after the 镜内相位 marker inside this shot; dialogue windows do not count.
            subject_text = line.get("subject") or line.get("raw", "")
            phase_windows = _phase_time_windows(subject_text)
            if len(phase_windows) < len(shot["phase_refs"]):
                _p12("P12_PHASE_TIMECODE_MISSING", "镜内相位需写具体局部时码: " + str(shot["phase_refs"]))
            elif any(window["start_ms"] < line["start_ms"] or window["end_ms"] > line["end_ms"]
                     for window in phase_windows):
                _p12("P12_PHASE_TIMECODE_OUT_OF_SHOT",
                     "镜内相位时码须落在本镜本地时域内: " + shot["shot_ref"])
        if cameras is not None:
            camera = cameras.get(shot["shot_ref"])
            if camera is None:
                _p12("P11_SHOT_NOT_FOUND", shot["shot_ref"])
            shot_size = str(camera.get("shot_size") or "").strip()
            if shot_size and _compact(shot_size) != _compact(line["size"]):
                _p12("P12_SHOT_SIZE_MISMATCH", shot["shot_ref"] + ": " + line["size"] + " != " + shot_size)
            focal = camera.get("equivalent_focal_mm")
            if isinstance(focal, (int, float)) and not isinstance(focal, bool):
                number = str(int(focal)) if float(focal).is_integer() else str(focal)
                if not re.search(r"(?<![0-9])" + re.escape(number) + r"(?![0-9])", line["focal"]):
                    _p12("P12_SHOT_FOCAL_MISMATCH", shot["shot_ref"] + ": " + line["focal"])
            if not _compare_either(line["angle"], str(camera.get("angle") or "")):
                _p12("P12_SHOT_CAMERA_MISMATCH", shot["shot_ref"] + " angle")
            if not _compare_either(line["movement"], str(camera.get("movement") or "")):
                _p12("P12_SHOT_CAMERA_MISMATCH", shot["shot_ref"] + " movement")
            if not _compare_either(line["purpose"], str(camera.get("purpose") or "")):
                _p12("P12_SHOT_CAMERA_MISMATCH", shot["shot_ref"] + " purpose")
    if duration_ms is not None and cursor != duration_ms:
        _p12("P12_TIMELINE_DURATION", "本地时轴须连续覆盖到 planned_generation_duration_ms")
    return {"shots": len(timeline), "duration_ms": duration_ms}


def _continuity_anchor_names(segment):
    dynamic = {item.get("logical_id") for item in segment.get("reference_plan", [])
               if isinstance(item, dict) and "source" in item}
    return {str(binding.get("local_token", "")).lstrip("@")
            for binding in segment.get("reference_bindings", [])
            if isinstance(binding, dict) and binding.get("logical_id") in dynamic}


def _anchor_context(text, start, end):
    left = max(text.rfind("\n", 0, start), text.rfind("。", 0, start), text.rfind("；", 0, start))
    right_candidates = [index for mark in ("\n", "。", "；")
                        if (index := text.find(mark, end)) >= 0]
    right = min(right_candidates) if right_candidates else len(text)
    return text[left + 1:right].strip()


def collect_prompt_anchors(sections, protected_texts=None):
    """Collect readable image aliases, and retain legacy anchors for explicit rejection."""
    anchors = []
    for title in ("场景资产", "核心人物", "站位声明", "时间轴分镜"):
        original = sections[title]
        masked = _mask_spans(original, _protected_spans(original, protected_texts))
        for match in _ANCHOR.finditer(masked):
            content = match.group(2)
            figures = [int(value) for value in _FIGURE.findall(content)]
            anchors.append({"name": match.group(1).strip(), "content": content,
                            "figures": figures, "section": title, "legacy": True})
        for match in _IMAGE_ALIAS.finditer(masked):
            figure = int(match.group(1))
            context = _anchor_context(masked, match.start(), match.end())
            display = re.match(r"^([\u4e00-\u9fff·]{1,24}?)(?:的|参考|[，,。；;\s])", context)
            anchors.append({"name": match.group(0), "alias": match.group(0), "content": context,
                            "display_name": display.group(1) if display else "",
                            "figures": [figure], "section": title, "legacy": False})
    return anchors


def validate_feed_translation(sections, protected_texts=None):
    """Reject process-specific wording in executable prose, without censoring sourced dialogue."""
    for title, text in sections.items():
        # An original line in the timeline cannot authorize the same marker in another section.
        originals = protected_texts if title == "时间轴分镜" else None
        masked = _mask_spans(text, _protected_spans(text, originals))
        normal = unicodedata.normalize("NFKC", masked)
        compact = _compact(normal)
        if compact in _PLACEHOLDER_VALUES:
            _p12("P12_FEED_PLACEHOLDER", title + " 只有空占位")
        for pattern, code, message in (
                (re.compile(r"照板生成|按板生成|面板号|出口帧六项|第[0-9]+格[：:]|(?:重音|状态锁|运镜锁|道具单实例锁)[：:]|\bGRID-[0-9]+"),
                 "P12_FEED_PROCESS_LANGUAGE", "板格或检查标签须转为具体画面与声音"),
                (_FEED_STAGE_REFERENCE, "P12_INTERNAL_STAGE_REFERENCE", "正文包含阶段编号或流程指代"),
                (_FEED_DEVELOPMENT, "P12_FEED_PROCESS_LANGUAGE", "移除条件节点字段或开发命令，保留实际视听内容"),
                (_FEED_INTERNAL_TOKEN, "P12_INTERNAL_STAGE_REFERENCE", "正文包含内部标识或字段名"),
                (_LEGACY_MEDIA_TOKEN, "P12_LEGACY_ANCHOR_SYNTAX", "旧 @图N 需改为 @图片N"),
                (_ANCHOR, "P12_LEGACY_ANCHOR_SYNTAX", "旧 @中文名（图N，职责）需改为 @图片N 与独立自然语言"),
                (_FEED_PLACEHOLDER, "P12_FEED_PLACEHOLDER", "正文含模板占位或空泛职责标签"),
                (_FEED_DELEGATION, "P12_FEED_PROCESS_LANGUAGE", "正文把视听事实转交给设计、计划或前文")):
            for match in pattern.finditer(normal):
                excerpt = normal[max(0, match.start() - 24):match.end() + 24].replace("\n", " ")
                _p12(code, title + "：" + message + "：" + excerpt)


def check_anchors_and_figures(anchors, expected_figures, name_by_figure, continuity_names=None):
    """Check readable image aliases against fixed figure numbers and wiring names."""
    continuity_names = set(continuity_names or ())
    seen, name_matched, shown_names = set(), set(), {}
    for anchor in anchors:
        if anchor.get("legacy"):
            _p12("P12_LEGACY_ANCHOR_SYNTAX",
                  "旧 @中文名（图N）不是投喂别名；改用 @图片N 并在接线表对应: " + anchor["name"])
        if not anchor["figures"] and anchor["name"] not in continuity_names:
            _p12("P12_ANCHOR_FIGURE_MISSING", anchor["name"])
        for figure in anchor["figures"]:
            if figure not in expected_figures:
                _p12("P12_ANCHOR_UNKNOWN_FIGURE", str(figure))
            expected_name = name_by_figure.get(figure)
            if expected_name:
                name_key = "".join(re.findall(r"[\u4e00-\u9fff]", expected_name))[:2]
                if anchor.get("legacy"):
                    shown = anchor["name"]
                    if shown in expected_name or expected_name in shown:
                        name_matched.add(figure)
                else:
                    shown = anchor.get("display_name") or anchor["name"]
                    shown_names.setdefault(figure, shown)
                    if ((shown and (shown in expected_name or expected_name in shown))
                            or (name_key and name_key in anchor.get("content", ""))):
                        name_matched.add(figure)
            seen.add(figure)
    for figure in sorted(seen):
        expected_name = name_by_figure.get(figure)
        if expected_name and figure not in name_matched:
            _p12("P12_ANCHOR_NAME_MISMATCH",
                  shown_names.get(figure, "@图片%d" % figure) + " / " + expected_name)
    missing = sorted(set(expected_figures) - seen)
    if missing:
        _p12("P12_ANCHOR_MISSING", "参考素材未在正文以 @图片N 出现: " + ", ".join(map(str, missing)))
    return seen

def _split_table_row(line):
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|"):
        raw = raw[:-1]
    return [cell.strip() for cell in raw.split("|")]


def parse_wiring_table(text):
    lines = text.splitlines()
    if sum(tuple(_split_table_row(line)) == WIRING_HEADER for line in lines if "|" in line) > 1:
        _p12("P12_WIRING_TABLE_INVALID", "同一段只能有一张正式接线表")
    for index, line in enumerate(lines):
        if "|" not in line:
            continue
        if tuple(_split_table_row(line)) != WIRING_HEADER:
            continue
        cursor = index + 1
        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1
        if cursor >= len(lines):
            _p12("P12_WIRING_TABLE_INVALID", "缺少表头分隔行")
        separator = _split_table_row(lines[cursor])
        if len(separator) != len(WIRING_HEADER) or not all(
                cell and "-" in cell and set(cell) <= set("-: ") for cell in separator):
            _p12("P12_WIRING_TABLE_INVALID", "表头分隔行不符合 Markdown 表格")
        rows = []
        cursor += 1
        while cursor < len(lines):
            stripped = lines[cursor].strip()
            if not stripped.startswith("|"):
                break
            cells = _split_table_row(stripped)
            if len(cells) != len(WIRING_HEADER):
                _p12("P12_WIRING_TABLE_INVALID", "接线表行需要八列：第 %d 行" % (cursor + 1))
            rows.append(dict(zip(WIRING_HEADER, cells)))
            cursor += 1
        return rows
    _p12("P12_WIRING_TABLE_MISSING", "缺少固定表头的接线表")


def _kind_cell_ok(media_type, cell):
    if media_type == "image":
        return "图" in cell
    if media_type == "video":
        return "视频" in cell
    if media_type == "audio":
        return "音频" in cell
    return "文" in cell or "字" in cell


def _status_cell_ok(status, cell):
    value = _compact(cell).lower()
    if status == "planned":
        return value in ("待制作", "待生成", "计划", "未制作", "planned", "计划态")
    if status == "provided_unverified":
        return value in ("未核验", "待核验", "未验证", "已提供未核验", "外部已提供未核验", "外部已生成未核验",
                         "已提供待核验", "provided_unverified")
    if status == "verified":
        return value in ("已核验", "已验证", "verified")
    return value in ("已挂载", "mounted", "挂载")


def validate_wiring_rows(table_rows, plan_items, anchor_figures):
    """Check the human wiring table against the registered reference plan.

    Returns figure_number -> material display name for @ anchor name checks.
    """
    lookup = {}
    for row in table_rows:
        key = row["稳定参考号"].strip()
        if not key or key in lookup:
            _p12("P12_WIRING_TABLE_INVALID", "稳定参考号必须唯一：" + key)
        lookup[key] = row
    matched = set()
    name_by_figure = {}
    for item in plan_items:
        if not isinstance(item, dict):
            _p12("P12_WIRING_TABLE_INVALID", "reference_plan item must be an object")
        media = item.get("media_type")
        if "source" in item:
            key = str(item.get("logical_id") or "")
            row = lookup.get(key)
        elif media == "image":
            figure = item.get("figure_number")
            if type(figure) is not int or figure < 1:
                _p12("P12_WIRING_TABLE_INVALID", "image reference needs figure_number")
            key = "图%d" % figure
            row = lookup.get(key)
        else:
            key = str(item.get("logical_id") or "")
            row = lookup.get(key)
            if row is None:
                candidates = [name for name, candidate in lookup.items()
                              if name not in matched and _kind_cell_ok(media, candidate["种类"])]
                if len(candidates) == 1:
                    key = candidates[0]
                    row = lookup[key]
        if row is None:
            _p12("P12_WIRING_ROW_MISSING", "参考计划项没有接线表行：" + str(key))
        if key in matched:
            _p12("P12_WIRING_TABLE_INVALID", "同一素材在接线表重复：" + key)
        matched.add(key)
        for column in ("素材中文名称", "实际来源/目标标题", "只控制什么", "不控制什么", "状态", "实际平台绑定"):
            if not row[column].strip():
                _p12("P12_WIRING_ROW_EMPTY", key + " / " + column)
        if not _kind_cell_ok(media, row["种类"]):
            _p12("P12_WIRING_KIND_MISMATCH", key)
        status = item.get("status", "planned")
        if status not in ("planned", "provided_unverified", "verified", "mounted"):
            _p12("P12_WIRING_STATUS_INVALID", key)
        if not _status_cell_ok(status, row["状态"]):
            _p12("P12_WIRING_STATUS_MISMATCH", key + ": " + row["状态"])
        binding = row["实际平台绑定"].strip()
        if status == "mounted":
            if "未挂载" in binding:
                _p12("P12_WIRING_BINDING_MISMATCH", key)
            slot = item.get("actual_slot")
            if not isinstance(slot, str) or not slot.strip() or slot != binding:
                _p12("P12_WIRING_BINDING_MISMATCH", key + ": actual_slot missing from wiring cell")
        else:
            if not binding.startswith("未挂载") or "已挂载" in binding or re.search("@图|@视频|@音频", binding):
                _p12("P12_UNVERIFIED_MOUNT_CLAIM", key + ": " + binding)
        if media == "image" and "source" not in item:
            figure = item["figure_number"]
            name_by_figure[figure] = row["素材中文名称"].strip()
    extra = sorted(set(lookup) - matched)
    if extra:
        _p12("P12_WIRING_ROW_UNUSED", "接线表行未对应参考计划项：" + ", ".join(extra))
    if set(anchor_figures) - set(name_by_figure):
        _p12("P12_WIRING_FIGURE_NOT_IN_PLAN", str(sorted(set(anchor_figures) - set(name_by_figure))))
    return name_by_figure


def _code_blocks(text):
    blocks, current, fence = [], None, None
    for raw in text.splitlines():
        match = re.match(r"^\s*(\x60{3,}|~{3,})(.*)$", raw)
        if fence is None:
            if match:
                fence = match.group(1)
                current = []
        elif match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip():
            blocks.append("\n".join(current).strip())
            fence, current = None, None
        elif current is not None:
            current.append(raw)
    if fence is not None:
        _p12("P12_PREVIS_FENCE_UNCLOSED", "预演提示词代码块未闭合")
    return blocks


def _legacy_layout_ok(n, block):
    """Read historical free-form declarations only. Paged records use the shared table."""
    compact = _compact(block)
    if n == 1:
        return any(word in compact for word in ("单格", "一格", "1格", "单图"))
    if n == 2:
        return any(word in compact for word in ("两格", "2格", "横向", "横排", "单行", "并排"))
    if n == 3:
        return any(word in compact for word in ("三格", "3格", "横向", "横排", "单行", "并排"))
    matrix = {4: ("2×2", "2x2", "2*2", "两行两列", "二行二列", "2行2列", "2列2行"),
              6: ("2×3", "3×2", "2x3", "3x2", "两行三列", "三行两列", "2行3列", "3行2列"),
              8: ("2×4", "4×2", "2x4", "4x2", "两行四列", "四行两列"),
              9: ("3×3", "3x3", "3*3", "三行三列", "3行3列"),
              10: ("2×5", "5×2", "2x5", "5x2", "两行五列", "五行两列"),
              12: ("3×4", "4×3", "3x4", "4x3", "三行四列", "四行三列")}
    if n == 5:
        return any(word in compact for word in ("上3下2", "上三下二", "3上2下", "上排3", "上排三"))
    if n == 7:
        return any(word in compact for word in ("上4下3", "上四下三", "上排4", "上排四"))
    if n == 11:
        return any(word in compact for word in ("4、4、3", "4,4,3", "4 4 3", "依次4、4、3", "4/4/3"))
    if n in matrix:
        return any(word.replace(" ", "").lower() in compact.lower() for word in matrix[n])
    return True


def validate_previs_document(text, previs_payload, segment_id, timeline, shot_map, *, page_context=None):
    """Check the registered previs prompt against per-shot manual previs rules."""
    if not isinstance(previs_payload, dict):
        _p12("P12_PREVIS_INVALID", "previs_prompt record must be an object")
    panels = previs_payload.get("panels")
    if not isinstance(panels, list) or not panels:
        _p12("P12_PREVIS_PANELS_MISSING", "previs_prompt.panels 必须逐镜登记")
    count = len(panels)
    paged = (page_context is not None or "pages" in previs_payload
             or any(isinstance(p, dict) and "panel_id" in p for p in panels)
             or re.search(r"(?m)^恰好[0-9]+格，逐行", text))
    if paged:
        from production_contract import board_layouts, read_board_pages
        if (not isinstance(page_context, dict) or not {"revision", "frame_ratio"} <= page_context.keys()
                or page_context.keys() - {"revision", "frame_ratio", "first_cell", "canvas_ratio",
                                          "workline_ratio", "page_ratios"}):
            _p12("P12_PREVIS_LAYOUT", "分页稿缺独立版次或成片画幅")
        ids = [p.get("panel_id") if isinstance(p, dict) else None for p in panels]
        read_board_pages(text, previs_payload.get("pages"), ids, owner=segment_id, **page_context)
        capacity = len(board_layouts())
        first = page_context.get("first_cell", 1)
    else:
        capacity, first = 12, 1
    page_count = (count + capacity - 1) // capacity
    labels, cursor = [], 0
    for index, panel in enumerate(panels):
        if not isinstance(panel, dict) or type(panel.get("panel_number")) is not int or panel["panel_number"] != index + first:
            _p12("P12_PREVIS_SHOT_COVERAGE", "格号按段连续")
        if type(panel.get("page_number")) is not int or panel["page_number"] != index // capacity + 1:
            _p12("P12_PREVIS_PAGE_NUMBER", "每12格分页")
        merged = any(k in panel for k in ("local_shot_numbers", "shot_refs", "merge_reason"))
        if merged:
            numbers, refs = panel.get("local_shot_numbers"), panel.get("shot_refs")
            reason = panel.get("merge_reason")
            if (not isinstance(numbers, list) or len(numbers) < 2 or not isinstance(reason, str)
                    or not reason.strip() or re.search("排版|凑格|同上|待补", reason)
                    or "shot_ref" in panel or "local_shot_number" in panel):
                _p12("P12_PREVIS_MERGE", "连续合镜须列全部镜号、源镜与实际动作依据")
        else:
            numbers, refs = [panel.get("local_shot_number")], [panel.get("shot_ref")]
        end = cursor + len(numbers)
        if (end > len(timeline) or any(type(i) is not int for i in numbers)
                or numbers != list(range(cursor+1, end+1))):
            _p12("P12_PREVIS_SHOT_COVERAGE", numbers)
        if refs != [m["shot_ref"] for m in shot_map[cursor:end]]:
            _p12("P12_PREVIS_SHOT_MISMATCH", refs)
        if any(_compact(str(panel.get("shot_size"))) != _compact(line["size"]) for line in timeline[cursor:end]):
            _p12("P12_PREVIS_SHOT_SIZE_MISMATCH", numbers)
        if merged and len({line["angle"] for line in timeline[cursor:end]}) != 1:
            _p12("P12_PREVIS_MERGE", "不能跨视点合镜")
        labels.append("+".join(map(str, numbers)))
        cursor = end
    if cursor != len(timeline) or len(shot_map) != cursor:
        _p12("P12_PREVIS_SHOT_COVERAGE", "展开镜序不齐")
    lines = text.splitlines()
    heading = lines[0] if lines else ""
    if not heading.startswith("## " + segment_id + "｜"):
        _p12("P12_PREVIS_HEADING", "预演段标题需含 " + segment_id)
    headings = list(re.finditer(r"^###\s+(?P<sid>[^\s｜]+)\s*｜\s*第\s*(?P<page>[0-9]+)\s*页\s*$", text, re.M))
    if len(headings) != page_count:
        _p12("P12_PREVIS_PAGE_HEADING", "按页唯一子标题数量须为 %d" % page_count)
    intro = text[:headings[0].start()]
    if re.search(r"(?:^|[。；：，])\s*(?:已看图|已核对图面|图面一致|预演图已验收|已核验图面)", text, re.M):
        _p12("P12_PREVIS_INVALID", "提示词不证明已验图，图面结论须另据实物复核")
    from production_records import markdown_index
    lines, _, fences = markdown_index(text, segment_id)
    if (len(fences) != page_count or any(lang != "text" for _, _, lang in fences)
            or not any(line.startswith("看图先查三点：") for line in lines[fences[-1][1]+1:])):
        _p12("P12_PREVIS_BLOCK_COUNT", "每页一个 text 块，三点在末页块外")
    parts = re.findall(r"^(本段要验什么|风险提示|预演提示词|看图先查三点)：(.*)$", text, re.M)
    if ([k for k, _ in parts] != ["本段要验什么", "风险提示", "预演提示词", "看图先查三点"]
            or "预演提示词：" not in intro or not parts[0][1].strip()
            or parts[2][1].strip()):
        _p12("P12_PREVIS_FOCUS_MISSING", "逐段依序写核验问题、风险、预演提示词和看图三点")
    checks = parts[3][1].split("；")
    if len(checks) != 3 or any(not re.search(r"镜[1-9]\d*.+", item)
                               or any(int(n) > cursor for n in re.findall(r"镜(\d+)", item))
                               for item in [parts[1][1], *checks]):
        _p12("P12_PREVIS_FOCUS_MISSING", "风险与三点均须定位实际镜号")
    merges = [f"合镜{label}：{panel['merge_reason']}" for label, panel in zip(labels, panels) if "+" in label]
    if [line for line in intro.splitlines() if line.startswith("合镜")] != merges:
        _p12("P12_PREVIS_MERGE", merges)
    for page_index, found in enumerate(headings):
        page = page_index + 1
        if found.group("sid") != segment_id or int(found.group("page")) != page:
            _p12("P12_PREVIS_PAGE_HEADING", "分页标题需连续且属于本段")
        start = found.end()
        end = headings[page_index + 1].start() if page_index + 1 < len(headings) else len(text)
        page_text = text[start:end]
        blocks = _code_blocks(page_text)
        if len(blocks) != 1:
            _p12("P12_PREVIS_BLOCK_COUNT", "每页标题下恰一个预演纯文本块")
        block = blocks[0]
        expected = panels[(page - 1) * capacity: page * capacity]
        cells = re.findall(r"第\s*([0-9]+)\s*格\s*[：:]\s*〔\s*镜\s*([0-9]+(?:\+[0-9]+)*)\s+([^〕]+?)\s*〕([^\n]*)", block)
        if len(cells) != len(expected):
            _p12("P12_PREVIS_CELL_COUNT", "第%d页格数须为 %d" % (page, len(expected)))
        if len(re.findall(r"第\s*[0-9]+\s*格\s*[：:]", block)) != len(expected):
            _p12("P12_PREVIS_CELL_COUNT", "页内存在无法识别的格标题")
        for offset, (cell_number, shot_number, shot_size, body) in enumerate(cells):
            target = expected[offset]
            if int(cell_number) != target["panel_number"] or shot_number != labels[(page-1)*capacity+offset]:
                _p12("P12_PREVIS_SHOT_MISMATCH", "格号/镜号需按生成段连续编号")
            if _compact(shot_size) != _compact(str(target["shot_size"])):
                _p12("P12_PREVIS_SHOT_SIZE_MISMATCH", shot_number)
            if (not re.fullmatch(r"主体位置：[^；]+；朝向：[^；]+；视线：[^；]+；动作：[^；]+；机位：[^；]+；光源：[^；]+", _compact(body))
                    or re.search("同上|待补|TBD|CLEAN_GRID|SHOT_TEXT|action_phase", body)):
                _p12("P12_PREVIS_SIX", shot_number)
        if paged:
            continue
        layout = re.split(r"第\s*\d+\s*格", block, 1)[0]
        declarations = re.findall(r"恰好\s*(\d+|一|两|二|三)\s*格", layout)
        names = {"一":"1", "两":"2", "二":"2", "三":"3"}
        if not _legacy_layout_ok(len(expected), layout) or any(names.get(v,v) != str(len(expected)) for v in declarations):
            _p12("P12_PREVIS_LAYOUT", "第%d页版式需符合 %d 格的固定行列" % (page, len(expected)))
    return {"pages": page_count, "cells": len(panels)}



def _ref_points_to(ref, row):
    if not isinstance(ref, dict):
        return False
    scope = ref.get("scope") or {}
    return (scope.get("project") == row["scope"].get("project")
            and scope.get("workline") == row["scope"].get("workline")
            and ref.get("artifact_id") == row["source_locator"]["artifact_id"]
            and ref.get("record_id") == row["id"]
            and ref.get("revision") == row["version"]["revision"])


def _same_ref_target(left, right):
    if not isinstance(left, dict) or not isinstance(right, dict):
        return False
    return all(left.get(key) == right.get(key) for key in ("scope", "artifact_id", "record_id", "revision"))


def _dialogue_original_texts(segment, rows):
    """Recorded originals shield their own quote/bracket/field-word content from structure."""
    texts = []
    refs = segment.get("sound_refs", [])
    if not isinstance(refs, list):
        return texts
    for sound_ref in refs:
        row = next((r for r in rows if r["kind"] == "sound_event"
                    and _ref_points_to(sound_ref, r)), None)
        if row is None:
            continue
        payload = row.get("payload") or {}
        category = str(payload.get("category") or payload.get("event_type")
                       or payload.get("type") or "").lower()
        if category not in _DIALOGUE_CATEGORIES:
            continue
        original = payload.get("original_text") or payload.get("text")
        if isinstance(original, str) and original:
            texts.append(original)
    return texts


def _speaker_names_for_profile(voice_row, rows):
    payload = voice_row.get("payload") or {}
    names = set()
    for key in ("speaker_id", "speaker_name", "speaker", "name"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            names.add(value.strip())
    heading = ((voice_row.get("source_locator") or {}).get("locator") or {}).get("heading", "")
    if isinstance(heading, str):
        for separator in ("｜", "|"):
            if separator in heading:
                name = heading.split(separator, 1)[1].strip()
                if name and "完整音色描述" not in name and "固定声线锁" not in name:
                    names.add(name)
    character_ref = payload.get("character_ref")
    if isinstance(character_ref, dict):
        for row in rows:
            if row.get("kind") in ("asset", "variant") and _ref_points_to(character_ref, row):
                data = row.get("payload") or {}
                for key in ("asset_name", "name"):
                    value = data.get(key)
                    if isinstance(value, str) and value.strip():
                        names.add(value.strip())
                aliases = data.get("aliases") or []
                if isinstance(aliases, list):
                    names.update(item.strip() for item in aliases
                                 if isinstance(item, str) and item.strip())
    return names


def _speaker_identities(rows):
    identities = {}
    for row in rows:
        if row.get("kind") != "voice_profile":
            continue
        names = _speaker_names_for_profile(row, rows)
        if names:
            identities[row["id"]] = names
    return identities


def _allows_six_rate(beat):
    """Allow the 6-character rate only for an explicitly declared ordinary, terse,
    performance-unspecified minor line. Keywords alone (or negated claims) cannot
    grant the higher rate; the read-aloud beat must state all three attributes."""
    if (not isinstance(beat, str) or "次要对白" not in beat or "短促" not in beat
            or "普通" not in beat):
        return False
    if not any(term in beat for term in ("无指定演法", "未指定演法", "无指定表演", "未指定表演")):
        return False
    for match in re.finditer("次要对白", beat):
        before = beat[max(0, match.start() - 8):match.start()]
        if re.search(r"(?:不是|并非|不属于|不算|非)\s*$", before):
            return False
    if re.search(r"(?:不|非|并非|不是|未)\s*(?:是)?(?:普通|短促)", beat):
        return False
    return True


def _speaker_at(prefix, identities):
    """Prefer the named speaker in the last clause; ignore named addressees.

    Inline beats say e.g. "林晚……朝周砚说：". The addressee after 朝/向/对
    is not the speaker; a different name in the last clause (e.g. "A看B，B说：")
    is. If the last clause has no eligible name, fall back to the earliest
    eligible name rather than a later listener mention.
    """
    import re
    candidates = []
    for identity_id, names in identities.items():
        for name in names:
            for match in re.finditer(re.escape(name), prefix):
                before = prefix[max(0, match.start() - 6):match.start()]
                if re.search(r"(?:朝|向|对|跟|同|冲|望着|望向|看向|看着|盯着)\s*$", before):
                    continue
                candidates.append((match.start(), len(name), identity_id))
    if not candidates:
        return None
    last_boundary = max((prefix.rfind(ch) for ch in "。；！？，,;！？\n"), default=-1)
    local = [item for item in candidates if item[0] > last_boundary]
    pool = local or candidates
    best = min(pool, key=lambda item: (item[0], -item[1]))
    if any(item[0] == best[0] and item[1] == best[1] and item[2] != best[2] for item in pool):
        return None
    return best[2]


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


def speech_candidates(text, first_line=1):
    """Enumerate before resolving names. Keep occurrences, including ambiguous ones."""
    found, occupied = [], set()
    def add(prefix, body, start, end, quoted):
        line = first_line + text.count("\n", 0, start)
        prefix = re.split(r"[。！？；!;]", prefix)[-1].strip().rstrip("：:").strip()
        prefix = re.sub(r"^(?:SC\d{6}-SH\d{4}|镜头?\d+)\s*[｜|·：:]?\s*", "", prefix)
        voice = re.search(r"旁白|画外(?:声|音)|内心(?:声|独白)|独白|\b(?:VO|OS)\b", prefix, re.I)
        name = re.split(r"[（(，,：: ]|旁白|画外声|画外音|内心声|内心独白|独白|(?:朝|向|对|冲|跟).+说|"
                        r"走到|低声|抬手|递给|转身|接过|喊道|说道|问道|答道|说$|喊$|问$|答$", prefix)[0]
        name = name.strip("@【】") or (voice[0] if voice else "")
        uncertain = (not name or not body.strip() or name in ("场头", "说明", "备注", "注", "场景", "字幕", "动作", "时间", "地点")
                     or (not quoted and not voice and not re.fullmatch(r"[\w·]{1,10}", name)))
        found.append((start, dict(first_line=line, last_line=line+body.count("\n"), kind="utterance",
                                  prefix=prefix, speaker=name, text=body, uncertain=uncertain, quoted=quoted,
                                  channel=voice[0] if voice else "dialogue")))
        occupied.update(range(line, line+body.count("\n")+1))

    previous = 0
    for start, end in sorted(_script_quote_spans(text)):
        prefix = text[max(previous, text.rfind("\n", 0, start)+1):start]
        add(prefix, text[start+1:end], start, end, True)
        previous = end+1
    offset = 0
    for number, line in enumerate(text.split("\n"), first_line):
        if number not in occupied:
            plain = re.match(r"^\s*([^：:]{1,80})[：:]\s*(.+)$", line)
            if plain:
                add(plain[1], plain[2], offset, offset+len(line), False)
        offset += len(line)+1
    counts = {}
    result = []
    for _, item in sorted(found, key=lambda entry: entry[0]):
        line = item["first_line"]
        counts[line] = counts.get(line, 0)+1
        result.append(dict(item, occurrence=counts[line]))
    return result


def _script_dialogue_sources(script_text, identities):
    """The reverse check still requires an attributable local speaker."""
    if not isinstance(script_text, str):
        return []
    return [(_speaker_at(item["prefix"], identities), item["text"])
            for item in speech_candidates(script_text) if not item["uncertain"]]


def _validate_dialogue_source(dialogue_sources, original, speaker_id, event_label):
    def compact(text):
        return re.sub(r"\s+", "", text or "")
    wanted = compact(original)
    hits = [speaker for speaker, body in dialogue_sources if wanted and wanted in compact(body)]
    if not hits:
        _p12("P12_DIALOGUE_NOT_IN_SCRIPT", event_label + "：原文不在正式剧本的对白中：" + original[:60])
    elif speaker_id is not None and speaker_id in hits:
        return
    elif any(speaker is not None for speaker in hits):
        _p12("P12_DIALOGUE_SOURCE_SPEAKER_MISMATCH",
             event_label + "：正式剧本对白的说话人与声音记录不符")
    else:
        _p12("P12_DIALOGUE_SOURCE_UNVERIFIED",
             event_label + "：正式剧本中的对白无法唯一定位说话人")

def _expected_voice_row(payload, rows):
    for key in ("voice_profile_ref", "speaker_ref"):
        ref = payload.get(key)
        if isinstance(ref, dict):
            row = next((r for r in rows if r["kind"] == "voice_profile"
                        and _ref_points_to(ref, r)), None)
            if row is not None:
                return row
    speaker_id = payload.get("speaker_id")
    if isinstance(speaker_id, str) and speaker_id.strip():
        for row in rows:
            if row["kind"] == "voice_profile" and (row.get("payload") or {}).get("speaker_id") == speaker_id:
                return row
    return None


_FRAME_RATIO = re.compile(r"(?<![\d.+:/\-])([1-9][0-9]*)\s*:\s*([1-9][0-9]*)(?![\d.:/])")
_FRAME_MEDIA = {"真人": "live_action", "二维": "animation_2d", "2D": "animation_2d",
                "三维": "animation_3d", "3D": "animation_3d", "混合": "hybrid"}


def _validate_frame(header, config, state, workline, video, rows):
    """Check the registered segment's own declaration, never the aspect of reference boards."""
    from production_decisions import VISUAL_FIELDS, creative_spec, project_readiness
    from production_records import confirmed_style_medium

    segment = video["id"]
    spec = project_readiness(config, state, "P12", workline)["confirmed_spec"]

    def reject(code, field, actual, expected):
        detail = f"{workline}/{segment}【画幅风格】{field} 当前 {actual}，要求 {expected}。按 N2D-P12-M05 核对本线决定和原段。"
        raise ConfigError(code, detail, diagnostic={
            "gate_id": code, "field": field, "actual": actual, "limit": expected,
            "evidence": {"segment": segment, "source": video["source_locator"]},
            "requirement_source": "shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05",
            "required_method": "核实对应用户决定与风格来源，复查原段和相邻段后重新编译"})

    fields = list(VISUAL_FIELDS)
    if "hybrid_roles" in config["production_spec"]:
        fields.append("hybrid_roles")
    for field in fields:
        if field not in spec:
            reject("P12_SPEC_UNCONFIRMED", field, "未确认或已失效", "当前范围有效的用户确认")

    text = unicodedata.normalize("NFKC", header)
    ratios = list(_FRAME_RATIO.finditer(text))
    if len(ratios) != 1 or not re.fullmatch(
            r"(?:成片|视频)?(?:画幅|宽高比|比例|画幅比例)?[ :=]*", text[:ratios[0].start()].strip()):
        reject("P12_FRAME_DECLARATION", "aspect_ratio", [m.group() for m in ratios], "栏首唯一成片宽高比")
    width, height = ratios[0].groups()
    ratio = creative_spec({"aspect_ratio": width + ":" + height})["aspect_ratio"]
    if ratio != spec["aspect_ratio"]:
        reject("P12_FRAME_MISMATCH", "aspect_ratio", ratio, spec["aspect_ratio"])
    if ((int(width) >= int(height) and re.search("竖[版幅屏]", text)) or
            (int(width) <= int(height) and re.search("横[版幅屏]", text))):
        reject("P12_FRAME_MISMATCH", "orientation", "横竖方向冲突", ratio)

    # registered_video_payload already checked the segment against the project selection.
    project_model = config["production_spec"].get("video_model") or {}
    model = video["payload"].get("model_key") or project_model.get("model_key")
    if model == "seedance25":
        values = re.findall(r"(?i)(?<![a-z0-9_])model\s*=\s*([^\s,;。、“”]*)", text)
        expected = "model=seedance-2.5"
        if values == ["seedance25"]:
            reject("P12_MODEL_LEGACY", "model", "旧稿短写 model=seedance25", "请规范为 " + expected)
        if values != ["seedance-2.5"]:
            reject("P12_MODEL_DECLARATION", "model", values or "缺失", "仅声明一次 " + expected)

    # A hybrid declaration may name its component media after the declaration.
    declaration = text[ratios[0].end():].lstrip(" ,、;:，")
    declaration = re.sub(r"^(?:横|竖)[版幅屏][ ,、;:]*", "", declaration)
    declaration = re.sub(r"^(?:表现形式|媒介)[ :=]*", "", declaration)
    tokens = "|".join(_FRAME_MEDIA)
    media = [_FRAME_MEDIA[m.upper()] for m in re.findall(tokens, declaration, re.I)]
    if not re.match(tokens, declaration, re.I):
        reject("P12_MEDIUM_MISMATCH", "medium", declaration[:16], spec["medium"])
    if not media or media[0] != spec["medium"] or (media[0] != "hybrid" and len(set(media)) != 1):
        reject("P12_MEDIUM_MISMATCH", "medium", media, spec["medium"])
    style = next((r["payload"] for r in rows if r["kind"] == "style"
                  and _ref_points_to(video["payload"]["style_ref"], r)), None)
    if style is None:
        reject("P12_STYLE_REF_MISSING", "style_ref", None, "本线同版风格")
    branch = confirmed_style_medium(style)
    if branch != spec["medium"]:
        reject("P12_STYLE_MEDIUM_MISMATCH", "style_ref", branch, spec["medium"])
    if "hybrid_roles" in spec and style["style_ref"].get("hybrid_roles") != spec["hybrid_roles"]:
        reject("P12_HYBRID_MISMATCH", "hybrid_roles", style["style_ref"].get("hybrid_roles"), spec["hybrid_roles"])
    return {"aspect_ratio": ratio, "medium": branch}


# A figure can occur elsewhere in the prompt for a different purpose. Only
# the actor's own affirmative marker clause can establish an entry binding.
_MARKER = re.compile(r"人偶|人形|假人|模型人|小人|底座|色座")
_BINDING = re.compile(r"对应|替换|取代|绑定|代表|标记为|映射为|代替|指代")
_UNCERTAIN = re.compile(r"可能|或许|疑似|大概|待定|不确定|也许|任选|或|[?？]|二选一")
_NEGATIVE = re.compile(r"不|非|禁|排除|未|勿|别用|取消|无须|无需|没有|否认|否定")
_MOTION = re.compile(r"(?:移动|运动|行走|走位)(?:路线|轨迹|路径)|运镜|镜头运动|后续动态|机位")


def _claims_motion(text, video_tokens=(), *, actor=False):
    """Resolve the source of each control separately. A wiring row owns its controls."""
    for part in re.split(r"[。；;，,！!]|但|而是", text):
        if not _MOTION.search(part) or _NEGATIVE.search(part):
            continue
        static = re.search(r"@图片|站位图|静态图|此图|该图|这张图|白模图", part)
        if not static:
            source = re.search(r"(?:参考|沿用|跟随|采用|取自|来自|按|照)\s*(@视频\d+)", part)
            if source and source.group(1) in video_tokens:
                continue
            if actor and not source and not re.search(r"控制|指定|决定|锁定", part):
                # Mentioning a camera or movement alone does not assign it to the figure.
                continue
        return True
    return False


_FACING_LANDMARK = re.compile(r"([东西南北])侧?(.+)")


def _check_entry_prose(text, occupant, where):
    """Flag explicit opening-state conflicts for review; never infer the next state."""
    facing = str(occupant.get("facing") or "")
    anchor = _FACING_LANDMARK.fullmatch(facing)
    for part in re.split(r"[。；;，,！!]", _compact(text)):
        target = re.fullmatch(r"(?:初始|开场|起始)?(?:面朝|面向|朝向)(.+)", part)
        direction = target and _FACING_LANDMARK.fullmatch(target[1])
        if anchor and direction and direction[2] == anchor[2] and direction[1] != anchor[1]:
            _p12("P12_WHITE_BLOCK_BINDING_UNASSESSED",
                 f"{where}未评：{part}与入口朝向{facing}不一致，请核对本行与站位声明")
        if occupant.get("held_prop_refs") == [] and re.fullmatch(
                r"(?:初始|开场|起始)?(?:[左右双]?手持(?:有|着)?|[左右双]手拿着).+", part):
            _p12("P12_WHITE_BLOCK_BINDING_UNASSESSED",
                 f"{where}未评：{part}，入口未登记持物，请核对道具归属和动作时点")


def _marker_claim(phrase, color, carrier="身体"):
    """Classify a single entry clause after resolving its aliases."""
    # Do not let an unrelated qualifier negate a completed mapping. Keep
    # competing colors/markers and a second predicate in the assessment.
    parts = re.split(r"[，,]", phrase)
    for index, part in enumerate(parts):
        if _BINDING.search(part) and _MARKER.search(part):
            rest = "，".join(parts[index + 1:])
            if not (_MARKER.search(rest) or _BINDING.search(rest) or re.search(r"或是|或为|也可能|待定|不确定", rest)):
                phrase = "，".join(parts[:index + 1])
            break
    if _UNCERTAIN.search(phrase):
        return "未评"
    if _NEGATIVE.search(phrase):
        return "否定或排除"
    if carrier == "色座":
        phrase, count = re.subn(re.escape(color) + r"(?:底座|色座)(?:上的?)?", color, phrase)
        if count != 1:
            return "未评"
    if len(_MARKER.findall(phrase)) != 1 or len(_BINDING.findall(phrase)) != 1:
        return "未评"
    # After normalizing explicit pedestal markings, reject any unresolved
    # carrier. Do not match 青色 inside 浅青色 or an item of clothing.
    if "底座" in phrase or "色座" in phrase:
        return "未评"
    token = re.escape(color) + r"的?(?:身体)?(?:坐姿|站姿|跪姿|蹲姿|站立|坐着)?(?:人偶|人形|假人|模型人|小人)"
    before, after = _BINDING.split(phrase)
    if re.search(r"(?:^|的|中|内|为|是|[：:])" + token + r"$", before.rstrip("，,")):
        return "绑定"
    if re.match(r"(?:于|为|是)?(?:[^，,、色]*的|白模中|图中)?" + token + r"(?=$|[，,])", after):
        return "绑定"
    return "颜色或载体不符"


def _check_marker(lines, identity_figures, entry_figure, color, location, name, other_figures,
                  *, video_tokens=(), occupant=None, fused=False):
    """One actor per line. Do not pool claims from neighbouring entries."""
    candidates = []
    matches = []
    for number, line in enumerate(lines, 1):
        aliases = {int(value) for value in _IMAGE_ALIAS.findall(line)}
        if not aliases.intersection(identity_figures):
            continue
        candidates.append(number)
        if name and name not in line:
            continue
        for clause in re.split(r"[。；;！!]", line):
            figures = {int(value) for value in _IMAGE_ALIAS.findall(clause)}
            if entry_figure not in figures or not _MARKER.search(clause):
                continue
            phrase = _compact(_IMAGE_ALIAS.sub("", clause))
            verdict = _marker_claim(phrase, color, (occupant or {}).get("marker_carrier", "身体"))
            if fused and verdict == "绑定":
                if not (re.search("原位替换|原地替换|原位取代|原地取代", phrase)
                        and all(a in phrase for a in occupant["location_anchors"])
                        and occupant["pose"] in phrase):
                    verdict = "未评"
            if name and re.search(r"(?:人偶|人形)(?:对应|代表|指代).+", phrase) and name not in phrase:
                verdict = "未评"
            if (aliases.intersection(other_figures) or figures - identity_figures - {entry_figure}
                    or verdict == "未评"):
                _p12("P12_WHITE_BLOCK_BINDING_UNASSESSED",
                     f"{location} 核心人物第{number}行未评：请分开各入口和角色，明确肯定关系及色标载体，融合图核双地标、姿态与原位替换")
            if verdict != "绑定":
                _p12("P12_WHITE_BLOCK_COLOR_BINDING",
                     f"{location} 核心人物第{number}行：{verdict}，核对{color}人偶")
            where = f"{location} 核心人物第{number}行"
            # Follow the entry reference through the rest of this actor's line,
            # including a separate sentence referring back to the same picture.
            start = next(m.start() for m in _IMAGE_ALIAS.finditer(line) if int(m[1]) == entry_figure)
            if _claims_motion(line[start:], video_tokens, actor=True):
                _p12("P12_WHITE_BLOCK_RESPONSIBILITY",
                     f"{where}：核对机位和移动路径的来源，站位图只定入口空间关系")
            if occupant is not None:
                _check_entry_prose(line[start:], occupant, where)
            matches.append(number)
    if len(matches) != 1:
        rows = "、".join(map(str, candidates)) or "缺失"
        _p12("P12_WHITE_BLOCK_BINDING_UNASSESSED" if matches else "P12_WHITE_BLOCK_COLOR_BINDING",
             f"{location} 核心人物行 {rows}：{'重复绑定未评' if matches else '缺少对应关系'}，"
             f"核对人物图 {sorted(identity_figures)}、站位图和{color}人偶")


def _panel_check(ok, sid, field, actual, expected):
    if not ok:
        raise ConfigError("P12_PANEL_FEED_INVALID", f"{sid} {field}：{actual}，应为 {expected}",
                          diagnostic=dict(field=field, evidence=sid, actual=actual, limit=expected))


def _reference_check(ok, sid, field, actual, expected):
    if not ok:
        raise ConfigError("P12_REFERENCE_INVALID", f"{sid} {field}：{actual}，应为 {expected}",
                          diagnostic=dict(gate_id="P12_REFERENCE_INVALID", field=field, evidence=sid, actual=actual, limit=expected,
                                          reason="执行段素材与接线依据不一致",
                                          requirement_source="shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03",
                                          responsible_owner="shot-prompt-design",
                                          required_method="核同版入口、素材接线、正文及挂载回执后重编本段"))


def _execution_wiring(video, wiring, table, rows, figures, prose):
    """Join the checked P11 occurrences and P10 index to this execution only."""
    sid, segment = video["id"], video["payload"]
    parent = segment["director_segment_ref"]
    unit = parent["unit"]
    shots = {span["shot_ref"] for span in segment["ordered_spans"]}
    boards = [r["payload"] for r in rows if r["kind"] == "storyboard" and r["scope"] == video["scope"]
              and any(s["shot_id"] in shots for s in r["payload"]["ordered_shots"])]
    designated = [ref for b in boards for ref in b["uses"]]
    designated.extend(shot[key] for b in boards for shot in b["ordered_shots"] if shot["shot_id"] in shots
                      for key in ("entry_white_ref", "entry_layout_ref") if shot.get(key))
    planned = {f["figure_number"] for f in figures
               if any(_same_ref_target(ref, f["image_target_ref"]) for ref in designated)}
    by_number = {f["figure_number"]: f for f in figures}
    human = {r["稳定参考号"]: r for r in table}
    aliases, selected, facts = set(), set(), []
    for item in wiring["reference_plan"]:
        number = item.get("figure_number")
        key = f"图{number}" if number else item["logical_id"]
        row = human.get(key)
        _reference_check(row, sid, "稳定参考号", key, list(human))
        if item["status"] != "mounted":
            _reference_check(row["实际平台绑定"] == "未挂载", sid, key, row["实际平台绑定"], "未挂载")
        ref = item.get("ref") or item["source"]["ref"]
        source = next((r for r in rows if _ref_points_to(ref, r)), None)
        _reference_check(source, sid, key, ref, "同版来源")
        locator = source["source_locator"]
        if item["representation"] != "CLEAN_GRID":  # page and controls checked by production_feed
            controls = list(dict.fromkeys(v for role in item["roles"] for v in role["controls"]))
            excludes = list(dict.fromkeys(v for role in item["roles"] for v in role["excludes"]))
            expected = {"实际来源/目标标题": locator["locator"].get("heading"),
                        "只控制什么": "、".join(controls), "不控制什么": "、".join(excludes)}
            for field, value in expected.items():
                _reference_check(row[field] == value, sid, key + field, row[field], value)
            _reference_check(not set(controls).intersection(excludes) and set(excludes) == set(item["excluded_roles"]),
                             sid, key + "排除", item["excluded_roles"], excludes)
        if number and source["kind"] == "image_target":
            target = by_number.get(number)
            _reference_check(target and _same_ref_target(ref, target["image_target_ref"])
                             and target.get("restriction") != "SOURCE_ONLY" and unit in target["candidates"]
                             and not any(d.get("unit", unit) == unit for d in target["issues"]),
                             sid, key, ref, "本集有效且允许执行的目标，母版与间接支撑不得直接接线")
            bases = planned.intersection(target["sources"])
            if number not in planned:
                _reference_check(bases and source["payload"].get("creation_mode") == "derivative"
                                 and any(by_number[n].get("restriction") == "SOURCE_ONLY"
                                         and (by_number[n]["asset_id"] == target["asset_id"] or
                                              _same_ref_target(target.get("parent_asset_ref"), by_number[n].get("asset_ref")))
                                         for n in bases),
                                 sid, key, ref, "当前场镜指定或由指定母版派生的可用变体")
            selected.add(number)
        elif number and source["kind"] == "trajectory_prompt":
            selected.add(number)
        if "source" in item:
            tail = any(word in item["representation"] + row["素材中文名称"] + row["只控制什么"]
                       for word in ("尾帧", "末帧", "最后一帧"))
            if tail and item["status"] != "planned":
                _reference_check(item["source"].get("tail_frame") is True, sid, key, item["source"], "尾帧取证")
            if item["status"] == "planned":
                _reference_check(not {"media_id", "start_ms", "end_ms"}.intersection(item["source"]),
                                 sid, key, item["source"], "未提供只登记需求")
        alias = None
        if item["media_type"] != "text":
            if number:
                alias = f"@图片{number}"
            else:
                links = [b["local_token"] for b in wiring["reference_bindings"] if b["logical_id"] == key]
                prefix = {"image": "@图片", "video": "@视频", "audio": "@音频"}[item["media_type"]]
                _reference_check(len(links) == 1 and re.fullmatch(prefix + "[1-9][0-9]*", links[0]),
                                 sid, key, links, prefix)
                alias = links[0]
            _reference_check(alias not in aliases, sid, key, alias, "段内别名唯一")
            aliases.add(alias)
        facts.append(dict(key=key, alias=alias, source=locator, plan=item))
        identifiers = (item["logical_id"], ref["record_id"], ref["artifact_id"], item.get("source", {}).get("media_id"))
        for token in identifiers:
            if not token or not re.fullmatch("[A-Za-z][A-Za-z0-9_-]+", token):
                continue
            _reference_check(not re.search(r"(?<![A-Za-z0-9_-])" + re.escape(token) + r"(?![A-Za-z0-9_-])", prose),
                             sid, "正文机器标识", token, "中文名称及平台别名")
    actual = set(re.findall(r"@(?:图片|视频|音频)[0-9]+", prose))
    _reference_check(actual == aliases, sid, "正文别名", sorted(actual), sorted(aliases))
    omitted = {f"图{n}" for n in planned - selected}
    reasons = wiring.get("omitted", {})
    _reference_check(isinstance(reasons, dict) and set(reasons) == omitted
                     and all(isinstance(v, str) and v.strip() for v in reasons.values()),
                     sid, "omitted", reasons, sorted(omitted))
    pending = [f["key"] for f in facts if f["plan"]["media_type"] != "text"
               and f["plan"]["status"] != "mounted"]
    return dict(segment=wiring["segment_ref"], parent=parent, interval=segment["director_interval"],
                pending=pending, incoming=wiring.get("incoming"), wiring_ref=segment.get("reference_plan_ref"),
                occurrences=wiring["panel_map"], references=facts, omitted=reasons)


def _continuity_media(root, sid, item, rows):
    """Compare the supplied extract with the previous segment's recorded output."""
    from production_state import inside
    source = item["source"]
    ref = source["ref"]
    prior = next((r for r in rows if r["kind"] == "generation_segment" and _ref_points_to(ref, r)), None)
    output = prior and prior["payload"].get("output_media")
    _reference_check(isinstance(output, dict) and output.get("media_id") == source.get("media_id")
                     and output.get("media_type") == "video" and isinstance(output.get("path"), str),
                     sid, "output_media", source, "前段同版实物")
    try:
        raw = inside(root, output["path"]).read_bytes()
    except OSError:
        raw = b""
    digest = hashlib.sha256(raw).hexdigest()
    duration = output.get("duration_ms")
    a, b = source.get("start_ms"), source.get("end_ms")
    _reference_check(raw and output.get("sha256") == digest and type(duration) is int and duration > 0
                     and type(a) is int and type(b) is int and 0 <= a <= b <= duration,
                     sid, "source", source, output)
    media = item["media_evidence"]
    _reference_check(media.get("source") == source and media.get("source_sha256") == digest,
                     sid, "media_evidence.source", media, source)
    if item["continuity_mode"] == "first_frame":
        _reference_check(a == b < duration, sid, "first_frame", [a, b], "片内单点")
    if item["continuity_mode"] == "extension":
        _reference_check((a, b) == (0, duration) and media["sha256"] == digest,
                         sid, "extension", [a, b], [0, duration])
    if source.get("tail_frame"):
        _reference_check(item["media_type"] == "image" and a == b == output.get("last_frame_ms")
                         and b < duration and output.get("last_frame_sha256") == media["sha256"],
                         sid, "tail_frame", source, "有效末帧时点和图像摘要")


def _reference_usage(root, sid, segment, wiring, table, rows, workline):
    """Report physical slots only after proving bindings. Demand stays in capacity_match."""
    items = wiring["reference_plan"]
    mounted = dict(image=0, video=0, audio=0)
    slots = {}
    entries = segment["white_block_checks"]
    assignments = [c.get("entry_layout_ref") or c.get("entry_white_ref") for c in entries]
    targets = {(r["source_locator"]["artifact_id"], r["id"]): r["payload"] for r in rows
               if r["kind"] == "image_target" and r["scope"].get("workline") == workline}

    inventory = next(r["payload"] for r in rows if r["kind"] == "inventory"
                     and r["scope"].get("workline") == workline)
    for choice in inventory["white_block_checks"]:
        if choice.get("scene_scheme") == "fused":
            for entry in entries:
                if entry["scene_id"] == choice["scene_id"]:
                    _reference_check(entry.get("entry_layout_ref"), sid, "entry_layout_ref",
                                     entry, "按已选融合方案核入口，缺目标退回资产")
        if (choice.get("scene_scheme") in ("single", "separate")
                and any(c["scene_id"] == choice["scene_id"] for c in entries)):
            _reference_check(any(_same_ref_target(i.get("ref"), choice["scene_ref"])
                                 for i in items if i["media_type"] == "image"),
                             sid, "scene_ref", choice["scene_id"], choice["scene_ref"])
    for item in items:
        kind, key = item["media_type"], item["logical_id"]
        ref = item.get("ref") or item["source"]["ref"]
        number = item.get("figure_number")
        name = f"图{number}" if number else key
        human = next((r for r in table if r["稳定参考号"] == name), {})
        controls = "、".join(t for role in item["roles"] for t in role["controls"])
        duties = controls + "、" + human.get("只控制什么", "")
        if "source" in item and kind == "image":
            _reference_check(not re.search(r"入口|初始站位|新站位|开场位置|起始位置|首镜站位|entry_state|initial_position", duties),
                             sid, key, duties, "上一段实际结束状态，入口以本段分镜为准")
        if kind == "text":
            _reference_check(item["status"] != "mounted", sid, key, item["status"], "文字不占槽")
            continue
        if item["representation"] != "CLEAN_GRID":
            _media(root, sid, ref, item, wiring["reference_bindings"], segment["model_key"],
                   segment_ref=wiring["segment_ref"] if segment.get("director_segment_ref") else None)
        if segment.get("director_segment_ref") and "source" in item and item["status"] != "planned":
            _continuity_media(root, sid, item, rows)
        target = targets.get((ref["artifact_id"], ref["record_id"]), {})
        if number and target.get("template_id") in ("SCENE-FUSED", "WHITE-BLOCK", "WHITE-EMPTY"):
            _reference_check(ref in assignments, sid, name, ref, "本段实际入口")
        if item["status"] == "mounted":
            digest = item["media_evidence"]["sha256"]
            _reference_check(digest not in slots.values(), sid, name, digest, "同一实物只挂一次")
            slots[item["actual_slot"]] = digest
            mounted[kind] += 1
    return dict(mounted=mounted, slots=slots, entries=entries, semantic_status="NEEDS_REVIEW")


def _fused_surface(layout, figure, check, segment, items, table, anchors, timeline,
                   sections, location, index, workline, dialogue):
    item = next(i for i in items if i.get("figure_number") == figure)
    row = next(r for r in table if r["稳定参考号"] == f"图{figure}")
    controls = "、".join(t for role in item["roles"] for t in role["controls"])
    contexts = [a["content"] for a in anchors if a["section"] == "场景资产" and figure in a["figures"]]
    facts = [layout["materials"], *layout["geometry_anchors"]]
    indoor = layout["environment"] == "indoor"
    facts.extend([layout["ceiling"], layout["walls"]] if indoor else [layout["terrain"], layout["sky"]])
    for duty in (controls, row["只控制什么"]):
        _reference_check(re.search("空间|几何|布局", duty) and re.search("材质|表面", duty)
                         and re.search("站位|坐标", duty) and not _claims_motion(duty)
                         and not re.search("外貌|身份|动作|镜序|轨迹|走位", duty),
                         location, "融合图职责", duty, "空间、材质与初始站位")
    positive = [part for text in contexts for part in re.split("[，,]", text)
                if not re.search("不要|不用|并非|禁止|取消|不保留|不出现|不得|移除|没有|去掉", part)]
    _reference_check(all(any(f in part for part in positive) for f in facts)
                     and not any(_claims_motion(text) for text in contexts),
                     location, "场景资产", contexts, facts)
    for other in items:
        ref = other.get("ref")
        if not ref or other is item or "figure_number" not in other:
            continue
        source = index.get((workline, ref["artifact_id"], ref["record_id"]))
        if not source or source["kind"] != "image_target":
            continue
        data = source["payload"]
        if any(_same_ref_target(ref, c.get("entry_white_ref")) for c in segment["white_block_checks"]):
            continue
        if not (_same_ref_target(ref, layout["scene_ref"]) or
                _same_ref_target(data.get("white_block", {}).get("scene_ref"), layout["scene_ref"])
                or any(_same_ref_target(r, layout["scene_ref"]) for r in data.get("source_refs", []))):
            continue
        purpose = "、".join(c for role in other["roles"] for c in role["controls"])
        if data["template_id"] != "SCENE-FUSED":
            human = next(r for r in table if r["稳定参考号"] == "图" + str(other["figure_number"]))
            _reference_check(all(re.search("补角|反打|盲区|背面", d) and not re.search("站位|入口", d)
                                 for d in (purpose, human["只控制什么"])),
                             location, "重复场景", purpose, "删除同用途图，补角须明确独立视角")
    guard = sections["强制禁止项"]
    guard = "。".join(part for part in re.split("[。；;]", guard) if re.search("禁止|不得|严禁|勿", part))
    _reference_check(all(re.search(term, guard) for term in ("人偶|彩偶", "沙盘|轴测|剖面", "串位|错位")),
                     location, "强制禁止项", guard, "禁止人偶、剖面和串位泄漏")
    if indoor:
        _reference_check(re.search("缺顶|露天|无顶|矮墙", guard), location, "强制禁止项", guard, "禁止室内缺顶或矮墙")
        spans = segment["ordered_spans"]
        start = next(i for i, s in enumerate(spans) if s["span_id"] == check["entry_span_id"])
        boundaries = {c["entry_span_id"] for c in segment["white_block_checks"]}
        for i in range(start, len(spans)):
            if i > start and spans[i]["span_id"] in boundaries:
                break
            shot = next(m for m in segment["shot_map"] if m["shot_ref"] == spans[i]["shot_ref"])
            number = shot["local_shot_number"]
            line = timeline[number-1]
            if re.search("仰拍|仰视|向上仰", line["angle"] + line["movement"]):
                subject = line["subject"]
                visible = _mask_spans(subject, _protected_spans(subject, dialogue))
                _reference_check(any(layout["ceiling"] in part and not _NEGATIVE.search(part)
                                     for part in re.split("[。；;，,]", visible)),
                                 location, f"镜头{number}", subject, layout["ceiling"])


def _media(root, sid, ref, item, bindings, model, *, panel=False, segment_ref=None):
    """Evidence consistency only. A file signature cannot establish picture content."""
    from production_state import inside, read
    from production_resources import model_capability

    status = item["status"]
    kind = item["media_type"]
    prefix = {"image": "@图片", "video": "@视频", "audio": "@音频"}[kind]
    ref_key = "panel_ref" if panel else "ref"
    check = _panel_check if panel else _reference_check
    links = [b for b in bindings if b["logical_id"] == item["logical_id"]]
    alias = prefix + str(item["figure_number"]) if "figure_number" in item else (
        links[0]["local_token"] if links else "")
    if status == "mounted":
        check(re.fullmatch(prefix + "[1-9][0-9]*", alias), sid, "local_token", alias, prefix)
        check(len(links) == 1 and links[0]["local_token"] == alias
              and links[0]["segment_id"] == sid, sid, "reference_bindings", links, alias)
    elif "figure_number" in item:
        check(not links, sid, "reference_bindings", links, "未挂载")
    media = item.get("media_evidence")
    if status == "planned":
        check("media_evidence" not in item, sid, "media_evidence", media, "计划不声称实物")
        return
    check(isinstance(media, dict) and media.get("segment_id") == sid
          and media.get(ref_key) == ref and media.get("media_type") == kind,
          sid, "media_evidence", media, ref)
    check(isinstance(media.get("path"), str), sid, "path", media.get("path"), "项目内素材路径")
    path = inside(root, media["path"])
    try:
        raw = path.read_bytes()
    except OSError:
        check(False, sid, "path", media["path"], "可读素材")
    image = ((raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[12:16] == b"IHDR"
              and b"IDAT" in raw and raw[-8:-4] == b"IEND")
             or (raw.startswith(b"\xff\xd8\xff") and b"\xff\xda" in raw and raw.endswith(b"\xff\xd9"))
             or (raw.startswith(b"RIFF") and raw[8:12] == b"WEBP"
                 and int.from_bytes(raw[4:8], "little") == len(raw)-8 and b"VP8" in raw[12:]))
    digest = hashlib.sha256(raw).hexdigest()
    check((image if kind == "image" else bool(raw)) and digest == media.get("sha256"), sid, "media_evidence.sha256",
          media.get("sha256"), "可读实物摘要一致，图像须核文件特征")
    if status == "provided_unverified":
        check("review" not in media, sid, "review", media.get("review"), "待核图面")
        return
    review = media.get("review")
    check(isinstance(review, dict) and (not panel or review.get("format") == "CLEAN_GRID")
                 and all(isinstance(review.get(k), str) and review[k].strip() for k in ("reviewer", "finding")),
                 sid, "review", review, "核验人和实际比对依据")
    if segment_ref:
        check(media.get("segment_ref") == segment_ref and review.get("sha256") == digest,
              sid, "review.sha256", review, [segment_ref, digest])
    if status == "mounted":
        slot = item["actual_slot"]
        limit = ((model_capability(model) or {}).get("max_reference_counts") or {}).get(kind)
        match = re.fullmatch(prefix + r"([1-9][0-9]*)", str(slot))
        check(match and type(limit) is int and int(match[1]) <= limit,
                     sid, "actual_slot", slot, f"平台{prefix}槽 1..{limit}")
        check(isinstance(item["mount_evidence"], str), sid, "mount_evidence", item["mount_evidence"], "回执路径")
        receipt = inside(root, item["mount_evidence"])
        try:
            proof = read(receipt)
        except (ValueError, OSError):
            proof = None
        expected = dict(segment_id=sid, media_type=kind, sha256=digest,
                        logical_id=item["logical_id"], local_token=alias, actual_slot=slot, **{ref_key: ref})
        if segment_ref:
            expected["segment_ref"] = segment_ref
        if "source" in item and "source_sha256" in media:
            expected.update(source=item["source"], source_sha256=media["source_sha256"])
        check(isinstance(proof, dict) and isinstance(proof.get("receipt_id"), str)
                     and proof["receipt_id"].strip() and all(proof.get(k) == v for k,v in expected.items()),
                     sid, "mount_evidence", item["mount_evidence"], expected)


def read_production_pages(text, pages, panel_ids, *, segment_id, revision, frame_ratio, **canvas):
    """Check the pages of one execution interval against its ordered production cell IDs."""
    from production_contract import read_board_pages
    prompts = read_board_pages(text, pages, panel_ids, owner=segment_id, revision=revision,
                               frame_ratio=frame_ratio, **canvas)
    for page, prompt in enumerate(prompts, 1):
        _panel_check(all(item in prompt for item in CLEAN_GRID_RULES), segment_id,
                     f"第{page}页制图要求", "缺项", "CLEAN_GRID")
    return prompts


CLEAN_GRID_RULES = ("#FFFFFF", "纯黑极细线", "从左到右", "从上到下", "无灰洗", "无色彩",
                    "无排线阴影", "无渐变", "无泛黄纹理", "无对话框", "无文字", "无数字",
                    "无箭头", "无标签", "无水印")


def _board_canvas(payload):
    overrides = payload.get("page_ratios", {})
    if not isinstance(overrides,dict) or any(not re.fullmatch(r"[1-9][0-9]{0,5}",k) for k in overrides):
        raise ConfigError("BOARD_LAYOUT_INVALID","page_ratios")
    return dict(canvas_ratio=payload.get("canvas_ratio"),workline_ratio=payload.get("workline_ratio"),
                page_ratios={int(k):v for k,v in overrides.items()})


def _production_cells(sid, segment, wiring, boards, rows, scope, text, ratio):
    """Expand occurrences in execution order. Only a shared seam can repeat a cell."""
    from production_storyboard import _phase_windows
    from production_contract import board_layouts
    spans = segment["ordered_spans"]
    mapping = wiring.get("panel_map", [])
    def check(ok, field, actual, expected):
        _panel_check(ok, sid, field, actual, expected)
    check(wiring.get("plan_revision") == segment["plan_revision"], "plan_revision",
          wiring.get("plan_revision"), segment["plan_revision"])
    check(len(mapping) == len(spans), "panel_map", len(mapping), len(spans))
    shots = {s["shot_id"]: (b,s) for b in boards for s in b["payload"]["ordered_shots"]}
    panels = {r["id"]:r for r in rows if r["scope"] == scope and r["kind"]=="panel"
              and r["payload"].get("selection_kind")=="director_previs"}
    ids, trace, hashes = [], [], []
    capacity = len(board_layouts())
    for local, (span,link) in enumerate(zip(spans,mapping),1):
        key = span["shot_ref"]
        board, shot = shots[key]
        cells = link.get("cells")
        check(cells and link["span_id"] == span["span_id"] and link["local_shot_number"] == local,
              "出现项",link,[local,span["span_id"]])
        a,b = (span["source_interval"][k] for k in ("start_ms","end_ms"))
        prior = a-1
        windows = _phase_windows(shot)
        for cell in cells:
            pid, ms, phases = cell["panel_id"],cell["key_ms"],cell["phase_refs"]
            check(cell["shot_ref"] == key and prior < ms < b and phases and set(phases) <= set(span["phase_refs"]),
                  "key_ms", [key,ms,phases], [a,b,span["phase_refs"]])
            prior = ms
            active = {k for k,x,y in windows if x <= ms < y}
            ref = cell.get("panel_ref")
            if ref:
                row = panels.get(ref["record_id"])
                check(row and _ref_points_to(ref,row) and ref["scope"] == scope and any(
                    o["shot_ref"] == key and o.get("key_ms")==ms and o["phase_refs"]==phases
                    for o in row["payload"]["occurrences"]), "源格",ref,[key,ms,phases])
            else:
                ref = cell["board_ref"]
                check(active and ref["scope"] == scope and _ref_points_to(ref,board),
                      "镜相位依据",ref,[key,ms])
            check(not windows or set(phases) <= active, "相位", phases, sorted(active))
            if ids and pid == ids[-1]:
                prev = trace[-1]
                before = spans[local-2]
                changed = (any(e["local_ms"] > prev["local_ms"] for e in before["events"])
                           or any(e["local_ms"] <= span["local_interval"]["start_ms"]+ms-a for e in span["events"]))
                check(prev["local"]+1 == local and cell.get("merge_reason","").strip()
                      and prev["projection"] == cell["projection"] and not changed
                      and prev["state"] == cell["state"] and hashes[-1] == cell["line_sha256"],
                      "合格",pid,"相邻、视点与状态连续、有合格依据")
            else:
                check(pid not in ids,"重复格",pid,"有序唯一")
                ids.append(pid)
                hashes.append(cell["line_sha256"])
            check((cell["page"],cell["cell"]) == ((len(ids)-1)//capacity+1,len(ids)),
                  "页格",cell,[len(ids),pid])
            trace.append(dict(cell,local=local,local_ms=span["local_interval"]["start_ms"]+ms-a))
    prompts = read_production_pages(text,wiring.get("pages"),ids,segment_id=sid,
                                   revision=segment["plan_revision"],frame_ratio=ratio,
                                   **_board_canvas(wiring))
    lines = [s.strip() for prompt in prompts for s in re.findall(r"(?m)^第[0-9]+格[：:]([^\n]+)$",prompt)]
    actual = [hashlib.sha256(line.encode()).hexdigest() for line in lines]
    check(actual==hashes,"生产格正文",actual,hashes)
    expected = [f"逐格承接｜{sid}｜第{x['page']:02}页｜第{x['cell']}格｜镜头{x['local']}｜{x['duty']}" for x in trace]
    check([s.strip() for s in text.splitlines() if s.strip().startswith("逐格承接｜")]==expected,
          "逐格承接","顺序或职责不符",expected)
    return dict(sheet=dict(segment_id=sid,panels=ids,pages=wiring["pages"],revision=segment["plan_revision"]),
                trace=trace,semantic_status="NEEDS_REVIEW")


def production_feed(root, config, state, rows, boards, video, wiring, text, table):
    from production_preview import director_delivery
    from production_validation import board_plan, read_storyboard_body
    from production_state import inside
    sid, scope, segment = video["id"],video["scope"],video["payload"]
    _, source = board_plan(config,state,rows,boards[0])
    director_delivery(root,config,state,rows,boards,source,segment["director_segment_ref"]["unit"])
    body = inside(root,boards[0]["source_locator"]["path"]).read_text(encoding="utf-8")
    read_storyboard_body(root,config,state,rows,boards[0],body)
    feed = _production_cells(sid,segment,wiring,boards,rows,scope,text,config["production_spec"]["aspect_ratio"])
    pages = wiring["pages"]
    mounted = {}
    controls = ["构图","人物关系","动作节拍","镜序"]
    excludes = ["线稿风格","分格线","拼贴","身份","首尾帧"]
    validate_wiring_rows(table,wiring["reference_plan"],
                         {i["figure_number"] for i in wiring["reference_plan"] if "figure_number" in i})
    for item in wiring["reference_plan"]:
        if item.get("representation") != "CLEAN_GRID":
            continue
        ref = item["ref"]
        number = ref.get("page")
        _panel_check(type(number) is int and 1 <= number <= len(pages) and number not in mounted
                     and ref["scope"] == scope and ref["record_id"]==wiring["id"]
                     and any(r["kind"]=="reference_plan" and _ref_points_to(ref,r) and r["payload"]==wiring
                             for r in rows),sid,"生产页",ref,"同版接线页")
        page = pages[number-1]
        human = next((r for r in table if r["稳定参考号"] == f'图{item["figure_number"]}'),{})
        figure = next((f for row in rows if row["scope"]==scope and row["kind"]=="inventory"
                       for f in row["payload"]["image_figures"] if f["figure_number"]==item["figure_number"]),{})
        labels = {"planned": ("待制作","待生成","计划"), "provided_unverified": ("待核验","已提供未核验","外部已提供未核验"),
                  "verified": ("已核验",), "mounted": ("已挂载",)}
        _panel_check(human.get("状态") in labels.get(item["status"],()) and human.get("素材中文名称")=="本段生产故事板"
                     and figure.get("state")=="active" and figure["image_target_ref"]==ref
                     and ref.get("plan_revision")==page["revision"] and ref.get("panels")==page["panels"]
                     and item["media_type"]=="image" and item["necessity"]=="optional"
                     and item["roles"]==[dict(target="本段生产故事板",controls=controls,excludes=excludes)]
                     and item["excluded_roles"]==excludes and "continuity_mode" not in item
                     and human.get("实际来源/目标标题")==page["locator"]["heading"]
                     and human.get("只控制什么")=="、".join(controls) and human.get("不控制什么")=="、".join(excludes)
                     and human.get("实际平台绑定")==item.get("actual_slot","未挂载"),sid,"清图接线",item,page)
        _media(root,sid,ref,item,wiring["reference_bindings"],segment["model_key"],panel=True,
               segment_ref=wiring["segment_ref"])
        mounted[number] = item["status"]
    _panel_check(mounted or not re.search(r"生产故事板.{0,15}(已挂载|已上传|已核验|已看图)",text),
                 sid,"media","无图声称已核图","无图")
    return dict(feed,media=mounted,exemption=None)


def _execution_sheet(root, sid, segment, wiring, cells, text):
    """Validate the actual assembly against selected source instants and visible lines."""
    from production_records import locator_text
    from production_state import inside
    _panel_check("pages" not in wiring, sid, "分页稿", "旧单块", "独立分页核对")
    mapping = wiring.get("panel_map", [])
    spans = segment["ordered_spans"]
    _panel_check(len(mapping) == len(spans), sid, "panel_map", len(mapping), len(spans))
    selected, expected, occurrence_rows = [], [], []
    for link, span in zip(mapping, spans):
        pid = link["panel_ref"]["record_id"]
        row = cells.get(pid)
        _panel_check(row and row["payload"].get("selection_kind") == "production"
                     and _ref_points_to(link["panel_ref"], row), sid, "源格", pid, span["shot_ref"])
        p = row["payload"]
        a, b = (span["source_interval"][k] for k in ("start_ms","end_ms"))
        matches = [x for x in p["occurrences"] if x["shot_ref"] == span["shot_ref"]
                   and (a <= x["key_ms"] < b if type(x.get("key_ms")) is int else
                        "segment_id" in p and (a,b) == (x.get("start_ms"),x.get("end_ms")))
                   and set(x["phase_refs"]) <= set(span["phase_refs"])]
        _panel_check(len(matches) == 1, sid, "key_ms", pid, [a,b])
        occurrence_rows.append((pid, matches[0]))
        if selected and selected[-1] == pid:
            if occurrence_rows[-2][1] == matches[0]:
                _panel_check(False, sid, "重复格", pid, "同一格只能合并两个不同的源镜出现项")
            continue
        loc = row["source_locator"]
        block = locator_text(inside(root, loc["path"]).read_text(encoding="utf-8"), loc["locator"])[0]
        image = re.search(rf"(?m)^第{p['cell']}格[：:][ \t]*(.*)$", block)
        _panel_check(image, sid, "源格正文", pid, p["cell"])
        selected.append(pid)
        expected.append((str(len(selected)), image[1].strip()))
    blocks = _code_blocks(text)
    _panel_check(len(blocks) == 1, sid, "组板提示词", len(blocks), 1)
    prompt = blocks[0]
    actual = re.findall(r"(?m)^第([0-9]+)格[：:][ \t]*(.*)$", prompt)
    layout = re.findall(r"([0-9]+)行([0-9]+)列", prompt)
    _panel_check(actual == expected and len(layout) == 1 and "16:9" in prompt
                 and all(k in prompt for k in CLEAN_GRID_RULES),
        sid, "组板顺序或画面", actual, expected)
    height, width = map(int, layout[0])
    _panel_check((height-1)*width < len(selected) <= height*width, sid, "组板格数", layout, len(selected))
    return dict(heading=sid+"｜生产故事板", panels=selected, revision=segment["plan_revision"],
                rows=height, columns=width, count=len(selected), segment_id=sid), occurrence_rows


def validate_panel_feed(root, config, state, rows, boards, plan, video, wiring, text, timeline, table):
    """Trace registered P11 cells to the already parsed P12 shot lines in source order."""
    from production_decisions import board_duties
    from production_records import plan_boards
    from production_preview import panel_delivery

    sid, scope, segment = video["id"], video["scope"], video["payload"]
    unit, _ = plan_boards(rows, scope, boards[0]["payload"]["scene_id"])
    filename = video["source_locator"]["path"].rsplit("/", 1)[-1]
    _panel_check(filename == unit + "-video.md", sid, "unit", filename, unit)
    if plan.get("director"):
        _panel_check(len(segment["ordered_spans"])==len(segment["shot_map"])==len(timeline),
                     sid,"执行镜行",len(timeline),len(segment["ordered_spans"]))
        for index,(span,shot,line) in enumerate(zip(segment["ordered_spans"],segment["shot_map"],timeline),1):
            _panel_check(shot["shot_ref"]==span["shot_ref"] and line["number"]==index
                         and shot["local_interval"]==span["local_interval"]
                         and shot["phase_refs"]==span["phase_refs"],sid,"执行镜行",shot,span)
        return production_feed(root,config,state,rows,boards,video,wiring,text,table)
    duties = {key: board_duties(config, state,
                               scope["workline"], unit, seg, boards)
              for key, seg in plan["segments"].items()}
    cells = {r["id"]: r for r in rows if r["kind"] == "panel" and r["scope"] == scope}
    if plan.get("execution"):
        from production_validation import board_plan
        _, source = board_plan(config, state, rows, boards[0])
        choices = {k: board_duties(config, state, scope["workline"], unit, s, boards)
                   for k, s in source["segments"].items()}
        manifest = panel_delivery(root, boards, source, choices, rows, state["decisions"])
        authorized = {pid for grid in manifest["production"] for pid in grid["panels"]}
        cells = {k: r for k,r in cells.items() if k in authorized}
        sheet, occurrences, exemption = None, [], None
        if duties[sid]["production"]:
            sheet, occurrences = _execution_sheet(root, sid, segment, wiring, cells, text)
        else:
            exemption = duties[sid]
    else:
        manifest = panel_delivery(root, boards, plan, duties, rows, state["decisions"])
        sheet = next((s for s in manifest["production"] if s.get("segment_id") == sid), None)
        exemption = next((s for s in manifest["exemptions"] if s.get("segment_id") == sid), None)
        occurrences = [(pid, item) for pid in (sheet["panels"] if sheet else [])
                       for item in cells[pid]["payload"]["occurrences"]]
    items = [i for i in wiring["reference_plan"] if i.get("representation") == "CLEAN_GRID"]
    _panel_check(len(items) <= int(bool(sheet)), sid, "CLEAN_GRID", len(items), "至多一张本段生产板")
    status = "无图"
    if sheet or plan.get("execution"):
        from production_validation import read_storyboard_body
        from production_state import inside
        origin = boards[0]
        source = inside(root, origin["source_locator"]["path"]).read_bytes().decode("utf-8")
        read_storyboard_body(root, config, state, rows, origin, source,
                             execution_plan=plan if plan.get("execution") else None)
    if items:
        item = items[0]
        if plan.get("execution"):
            _panel_check(item.get("plan_revision") == sheet["revision"]
                         and item.get("panels") == sheet["panels"], sid, "旧板绑定", item, sheet)
        first = cells[sheet["panels"][0]]
        ref = item["ref"]
        number = item["figure_number"]
        figure = next((f for r in rows if r["kind"] == "inventory" and r["scope"] == scope
                       for f in r["payload"]["image_figures"] if f["figure_number"] == number), None)
        if plan.get("execution"):
            _panel_check(figure and figure.get("plan_revision") == sheet["revision"]
                         and figure.get("panels") == sheet["panels"], sid, "图号组板版本", number, sheet["revision"])
        _panel_check(_ref_points_to(ref, first) and figure and figure["state"] == "active"
                     and figure["image_target_ref"] == ref, sid, "image_figures", ref, first["id"])
        human = next(r for r in table if r["稳定参考号"] == f"图{number}")
        controls = ["构图", "人物关系", "动作节拍", "镜序"]
        excludes = ["线稿风格", "分格线", "拼贴", "身份", "首尾帧"]
        role = dict(target="本段生产故事板", controls=controls, excludes=excludes)
        _panel_check(item["roles"] == [role] and item["excluded_roles"] == excludes
                     and item["necessity"] == "optional" and human["只控制什么"] == "、".join(controls)
                     and human["不控制什么"] == "、".join(excludes),
                     sid, "roles", item["roles"], role)
        labels = {"planned": ("待制作", "待生成", "计划"), "provided_unverified": ("待核验", "已提供未核验", "外部已提供未核验"),
                  "verified": ("已核验",), "mounted": ("已挂载",)}
        _panel_check(human["状态"] in labels[item["status"]]
                     and human["素材中文名称"] == "本段生产故事板" and human["实际来源/目标标题"] == sheet["heading"]
                     and human["实际平台绑定"] == item.get("actual_slot", "未挂载"),
                     sid, "清图接线", human, sheet["heading"])
        _media(root, sid, ref, item, wiring["reference_bindings"], segment["model_key"], panel=True)
        status = f"图{number} " + item["status"]

    if not items:
        _panel_check(not re.search(r"本段生产故事板.{0,15}(?:已挂载|已上传|已核验|已看图)", text),
                     sid, "media", "无图却声称已核图或挂载", "无图")
    mapping = wiring.get("panel_map", [])
    spans = segment["ordered_spans"]
    _panel_check(len(mapping) == (len(spans) if sheet else 0), sid, "panel_map", len(mapping),
                 len(spans) if sheet else 0)
    rendered = [line.strip() for line in text.splitlines() if line.strip().startswith("逐格承接｜")]
    expected, trace = [], []
    for cursor, (pid, occurrence) in enumerate(occurrences):
        row = cells[pid]
        link, span = mapping[cursor], spans[cursor]
        local = link["local_shot_number"]
        _panel_check(_ref_points_to(link["panel_ref"], row) and link["panel_ref"]["scope"] == scope
                     and link["span_id"] == span.get("span_id") and local <= len(timeline)
                     and segment["shot_map"][local-1]["shot_ref"] == occurrence["shot_ref"]
                     and timeline[local-1]["number"] == local, sid, f"panel_map[{cursor}]", link,
                     [pid, span.get("span_id"), occurrence["shot_ref"]])
        cell = sheet["panels"].index(pid)+1 if plan.get("execution") else row["payload"]["cell"]
        expected.append(f"逐格承接｜{sheet['heading']}｜第{cell}格｜镜头{local}｜{link['duty']}｜{status}")
        trace.append(dict(**link, occurrence=occurrence, local_interval=span["local_interval"],
                          shot_size=timeline[local-1]["size"]))
    _panel_check(rendered == expected, sid, "逐格承接", rendered, expected)
    intentions = plan["segments"][sid]["intents"]
    landing = {key: [shot["local_shot_number"] for shot in segment["shot_map"]
                     if shot["shot_ref"] == intent["shot_ref"]] for key, intent in intentions.items()}
    _panel_check(all(landing.values()), sid, "intents", landing, "五项段意图均落到本段镜行")
    return dict(sheet=sheet, exemption=exemption, media=status, trace=trace, intent_shots=landing,
                semantic_status="NEEDS_REVIEW")


def reading_digest(source_lines, drawing):
    return hashlib.sha256("\n".join([*source_lines,drawing.strip()]).encode()).hexdigest()


def check_final_previs(root, rows, path, previs_path, duties, segment_id, prompt):
    """Read the entire planned unit, even when invoked on its first attachment."""
    from production_records import locator_text, markdown_index

    videos = [r for r in rows if r["kind"] == "generation_segment" and r["source_locator"]["path"] == path]
    expected = [sid for sid in duties if duties[sid]["final_previs"]]
    attachments = [r for r in rows if r["kind"] == "previs_prompt" and r["source_locator"]["path"] == previs_path]
    def mismatch(field, actual, expected_ids):
        raise ConfigError("P12_PREVIS_REQUIRED", f"{path} {field} {actual} 应为 {expected_ids}",
                          diagnostic=dict(field=field, actual=actual, limit=expected_ids,
                                          evidence=dict(video=path, previs=previs_path, segment=segment_id)))
    if not duties or segment_id not in duties or [v["id"] for v in videos] != list(duties):
        mismatch("generation_segment", [v["id"] for v in videos], list(duties))
    if [r["payload"]["segment_ref"]["record_id"] for r in attachments] != expected:
        mismatch("previs_prompt", [r["payload"]["segment_ref"]["record_id"] for r in attachments], expected)
    source = (root / path).read_text(encoding="utf-8")
    preview = (root / previs_path).read_text(encoding="utf-8") if expected else ""
    for body, ids in ((source, list(duties)), (preview, expected)):
        headings = [h.split("｜")[0] for _, level, h in markdown_index(body, path)[1]
                    if level == 2 and h.startswith("SEG")]
        if headings != ids:
            mismatch("headings", headings, ids)
    by_segment = dict(zip(expected, attachments))
    evidence = {}
    for video in reversed(videos) if any(v["payload"].get("director_segment_ref") for v in videos) else videos:
        sid = video["id"]
        locator = video["source_locator"]["locator"]
        section, _ = locator_text(source, dict(locator, block=0))
        if len(_code_blocks(section)) != 1:
            _p12("P12_PREVIS_BLOCK_COUNT", f"{sid} 终稿须唯一投喂块")
        block, _ = locator_text(source, locator)
        if not locator["block"] or locator["heading"].split("｜")[0] != sid or (sid == segment_id and block != prompt):
            _p12("P12_PREVIS_STALE", sid)
        digest = hashlib.sha256(block.encode()).hexdigest()
        proof = dict(feed_sha256=digest, revision=video["version"]["revision"], decision=duties[sid]["decision_id"],
                     video=path, segment=sid, status="EXEMPT", image="UNASSESSED")
        evidence[sid] = proof
        proof["locator"] = locator
        if sid not in by_segment:
            proof["basis"] = duties[sid].get("basis") or duties[sid]["decision_id"]
            continue
        item = by_segment[sid]
        payload = item["payload"]
        revision = video["payload"].get("plan_revision", "")
        if video["payload"].get("director_segment_ref") and (not isinstance(payload.get("panels"),list)
                or not payload.get("pages")):
            _p12("P12_PREVIS_PANELS_MISSING",sid)
        if str(revision).startswith("exec-") and payload.get("plan_revision") != revision:
            _p12("P12_PREVIS_STALE", sid)
        if not _same_ref_target(payload.get("style_ref"), video["payload"].get("style_ref")):
            _p12("P12_PREVIS_STYLE_MISMATCH", sid)
        if (not _ref_points_to(payload["segment_ref"], video)
                or payload["segment_ref"].get("sha256", video["version"]["sha256"]) != video["version"]["sha256"]):
            _p12("P12_PREVIS_STALE", sid)
        target = item["source_locator"]["locator"]
        if target["block"] != 0 or target["heading"].split("｜")[0] != sid:
            _p12("P12_PREVIS_HEADING", sid)
        section, _ = locator_text(preview, target)
        lines = parse_timeline_section(parse_prompt_sections(block)["时间轴分镜"],
                                       _dialogue_original_texts(video["payload"], rows))
        try:
            context = None
            if video["payload"].get("director_segment_ref"):
                context = dict(frame_ratio=duties[sid]["frame_ratio"],revision=digest,**_board_canvas(payload))
                drawings = re.findall(r"(?m)^第[0-9]+格[：:]([^\n]+)$",section)
                if len(drawings) != len(payload["panels"]):
                    _p12("P12_PREVIS_PANELS_MISSING",sid)
                for panel, drawing in zip(payload["panels"],drawings):
                    if not isinstance(panel,dict):
                        _p12("P12_PREVIS_INVALID",sid)
                    numbers = panel.get("local_shot_numbers",[panel.get("local_shot_number")])
                    if not isinstance(numbers,list) or not all(type(n) is int and 1<=n<=len(lines) for n in numbers):
                        _p12("P12_PREVIS_SHOT_COVERAGE",sid)
                    source_lines = [lines[n-1]["raw"] for n in numbers]
                    if panel.get("reading_sha256") != reading_digest(source_lines,drawing):
                        _p12("P12_PREVIS_STALE",f"{sid} 镜行或格文变化，须重新盲读")
                if "#FFFFFF" in section and "纯黑极细线" in section:
                    _p12("P12_PREVIS_INVALID","生产板不可抵交终稿预演")
            summary = validate_previs_document(section, payload, sid, lines, video["payload"]["shot_map"],
                                               page_context=context)
        except ConfigError as exc:
            raise ConfigError(exc.code, f"{sid} {exc}", diagnostic=dict(
                field="panels", actual=str(exc), limit=[line["size"] for line in lines],
                evidence=dict(video=path, previs=previs_path, segment=sid, locator=locator,
                              panels=payload["panels"], record=item["id"]))) from exc
        if payload.get("feed_sha256") != digest:
            raise ConfigError("P12_PREVIS_STALE", f"{sid} 回终稿重做并复核预演",
                              diagnostic=dict(field="feed_sha256", actual=payload.get("feed_sha256"), limit=digest,
                                              evidence=dict(video=path, previs=previs_path, segment=sid, locator=locator)))
        proof.update(summary, status="CHECKED", path=previs_path, record=item["id"],
                     previs_revision=item["version"]["revision"])
    return evidence


def validate_registered_delivery(root, config_data, state, workline, video_row, prompt, rows,
                                 script_text=None, *, board_context, final=True):
    """Validate the three registered P12 deliverables of one segment/UNIT.

    The Markdown body is the single source of professional text; the JSON
    records, locators and canonical references are the source of identities,
    figure numbers, time domains and state. This validator is deterministic
    only and does not create or infer artistic decisions.
    """
    from pathlib import Path as _Path
    from production_records import locator_text

    root = _Path(root)
    segment = video_row["payload"]
    segment_id = video_row["id"]
    path = video_row["source_locator"]["path"]
    filename = path.rsplit("/", 1)[-1]
    if not filename.endswith("-video.md"):
        _p12("P12_VIDEO_PATH_INVALID", path)
    unit = filename[:-len("-video.md")]
    folder = (config_data.get("output_paths") or {}).get("video_prompts", "P12-video-prompts")
    wiring_path = "%s/%s/%s-wiring.md" % (folder, workline, unit)
    previs_path = "%s/%s/%s-previs.md" % (folder, workline, unit)
    artifacts = [a for a in state.get("artifacts", []) if a.get("workline") == workline]
    from production_decisions import board_duties
    boards, plan = board_context
    duties = {sid: (dict(final_previs=True,decision_id=None,frame_ratio=config_data["production_spec"]["aspect_ratio"])
                    if plan.get("director") else board_duties(config_data,state,workline,unit,seg,boards))
              for sid, seg in plan["segments"].items()}
    for sid, duty in duties.items():
        duty["basis"] = [item for item in plan["segments"][sid].get("exemptions", [])
                         if item["kind"] == "final_previs"]
    due = [sid for sid, duty in duties.items() if duty["final_previs"]]
    files = [("reference_plan", wiring_path)]
    if final and due:
        if not any(a["path"] == previs_path for a in artifacts):
            raise ConfigError("P12_PREVIS_REQUIRED", f"{previs_path} 应交 {due}",
                              diagnostic=dict(field="previs_prompt", actual=[], limit=due, evidence=path))
        files.append(("previs_prompt", previs_path))
    for expected_kind, expected_path in files:
        found = [a for a in artifacts if a.get("path") == expected_path and a.get("kind") == expected_kind]
        if len(found) != 1:
            _p12("P12_UNIT_DELIVERY_INCOMPLETE", expected_path)
        if not (root / expected_path).is_file() or not (root / found[0].get("record_path", "")).is_file():
            _p12("P12_UNIT_DELIVERY_INCOMPLETE", expected_path)

    plan_ref = segment.get("reference_plan_ref")
    plan_row = next((r for r in rows if r["kind"] == "reference_plan" and _ref_points_to(plan_ref, r)), None)
    if plan_row is None:
        _p12("P12_WIRING_SEGMENT_MISMATCH", "reference_plan_ref 未解析到本段接线记录")
    if plan_row["source_locator"]["path"] != wiring_path:
        _p12("P12_WIRING_PATH_MISMATCH", wiring_path)
    plan_payload = plan_row["payload"]
    if plan.get("execution") and plan_payload.get("plan_revision") != segment["plan_revision"]:
        _p12("P12_WIRING_SEGMENT_MISMATCH", "接线计划版本已失效")
    if not _ref_points_to(plan_payload.get("segment_ref"), video_row):
        _p12("P12_WIRING_SEGMENT_MISMATCH", plan_payload.get("segment_ref"))
    from production_provenance import artifact_provenance_issues, artifact_contexts
    headers = [("video", path), ("wiring", wiring_path)]
    if final and due:
        headers.append(("previs", previs_path))
    for label, relative in headers:
        header_path = root / relative
        if not header_path.is_file():
            _p12("P12_UNIT_DELIVERY_INCOMPLETE", relative)
        contexts = artifact_contexts(root, config_data, state, workline, rows, relative,
                                     unit=getattr(state, "unit", None))
        problems = artifact_provenance_issues(header_path.read_text(encoding="utf-8"), label, relative,
            contexts=contexts, project=config_data, state=state, workline=workline)
        if problems:
            _p12("P12_PROVENANCE_HEADER_INVALID", label + ": " + "; ".join(problems))

    sections = parse_prompt_sections(prompt)
    protected_dialogue = _dialogue_original_texts(segment, rows)
    validate_feed_translation(sections, protected_dialogue)
    _parse_slots(sections[SECTIONS[1]], STYLE_SLOTS, STYLE_ALIASES, "P12_STYLE_SLOTS")
    _parse_slots(sections[SECTIONS[4]], PERFORMANCE_SLOTS, PERFORMANCE_ALIASES, "P12_PERFORMANCE_SLOTS")
    lighting = parse_lighting_baselines(sections["场景资产"])
    timeline = parse_timeline_section(sections["时间轴分镜"], protected_dialogue)
    shot_map = segment.get("shot_map")
    cameras = {}
    for row in rows:
        if row["kind"] == "storyboard" and row["scope"].get("workline") == workline:
            for shot in row["payload"].get("ordered_shots", []) or []:
                if isinstance(shot, dict) and isinstance(shot.get("shot_id"), str) and isinstance(shot.get("camera"), dict):
                    cameras[shot["shot_id"]] = shot["camera"]
    validate_timeline_mapping(timeline, shot_map, segment.get("planned_generation_duration_ms"), cameras)

    sound_summary = _validate_sound_events(segment, rows, timeline, shot_map, script_text,
                                            prompt=prompt, segment_id=segment_id)
    dialogue_stats = sound_summary.pop("dialogue")

    anchors = collect_prompt_anchors(sections, protected_dialogue)
    wiring_source = (root / wiring_path).read_text(encoding="utf-8")
    wiring_section, _ = locator_text(wiring_source, plan_row["source_locator"]["locator"])
    table_rows = parse_wiring_table(wiring_section)
    plan_items = plan_payload.get("reference_plan", [])
    # A continuity still has a platform alias but never a P10 figure.
    stills = {i["logical_id"] for i in plan_items if "source" in i and i["media_type"] == "image"}
    tokens = {b["local_token"] for b in plan_payload["reference_bindings"] if b["logical_id"] in stills}
    anchors = [a for a in anchors if a.get("alias") not in tokens]
    anchor_figures = sorted({n for a in anchors for n in a["figures"]})
    name_by_figure = validate_wiring_rows(table_rows, plan_items, set(anchor_figures))
    expected_figures = {item["figure_number"] for item in plan_items
                        if item.get("media_type") == "image" and type(item.get("figure_number")) is int}
    check_anchors_and_figures(anchors, expected_figures, name_by_figure, _continuity_anchor_names(segment))
    wiring_by_figure = {row["稳定参考号"].strip(): row for row in table_rows}

    style_ref = segment.get("style_ref")
    if not isinstance(style_ref, dict) or not style_ref.get("artifact_id"):
        _p12("P12_STYLE_REF_MISSING", "generation_segment.style_ref 必填")

    frame = _validate_frame(sections["画幅风格"], config_data, state, workline, video_row, rows)
    voice_refs = segment.get("voice_refs", [])
    if not isinstance(voice_refs, list):
        _p12("P12_VOICE_REFS_INVALID", "voice_refs must be a list")
    expected_voices = set()
    for sound_ref in segment.get("sound_refs", []) if isinstance(segment.get("sound_refs"), list) else []:
        sound_row = next((r for r in rows if r["kind"] == "sound_event" and _ref_points_to(sound_ref, r)), None)
        if sound_row is None:
            continue
        payload = sound_row.get("payload") or {}
        category = str(payload.get("category") or payload.get("event_type") or payload.get("type") or "").lower()
        if category in _DIALOGUE_CATEGORIES:
            voice_row = _expected_voice_row(payload, rows)
            if voice_row is not None:
                expected_voices.add(voice_row["id"])
    supplied_voices = set()
    lock_count = 0
    for voice_ref in voice_refs:
        voice_row = next((r for r in rows if r["kind"] == "voice_profile" and _ref_points_to(voice_ref, r)), None)
        if voice_row is None:
            _p12("P12_VOICE_PROFILE_UNRESOLVED", str(voice_ref))
            continue
        supplied_voices.add(voice_row["id"])
        profile = voice_row["payload"]
        voice_source = (root / voice_row["source_locator"]["path"]).read_text(encoding="utf-8")
        lock, _ = locator_text(voice_source, profile.get("lock_locator") or {})
        if _compact(lock) not in _compact(prompt):
            _p12("P12_VOICE_LOCK_MISSING", profile.get("speaker_id", voice_row["id"]))
        locator_text(voice_source, profile.get("description_locator") or {})
        lock_count += 1
    missing_voices = sorted(expected_voices - supplied_voices)
    if missing_voices:
        _p12("P12_VOICE_REFS_COVERAGE",
             "voice_refs must cover every dialogue speaker: " + ", ".join(missing_voices))

    inventory = next((r for r in rows if r["kind"] == "inventory" and r["scope"].get("workline") == workline), None)
    if inventory is None:
        _p12("P12_INVENTORY_MISSING", workline)
    figure_by_target = {}
    inventory_refs = {}
    for item in inventory["payload"].get("image_figures", []):
        target = item.get("image_target_ref") or {}
        if item.get("state") == "active":
            figure_by_target[(target.get("artifact_id"), target.get("record_id"))] = item.get("figure_number")
            inventory_refs[item.get("figure_number")] = target
    video_ids = {item["logical_id"] for item in plan_items
                 if item.get("media_type") == "video" and any(
                     _MOTION.search(control) for role in item.get("roles", [])
                     for control in role.get("controls", []))}
    video_tokens = {binding["local_token"] for binding in plan_payload.get("reference_bindings", [])
                    if binding.get("logical_id") in video_ids and binding.get("segment_id") == segment_id}
    white_figures = set()
    for check in segment.get("white_block_checks", []) or []:
        if not check.get("required"):
            continue
        if check.get("entry_layout_ref"):
            continue
        white_ref = check.get("entry_white_ref") or {}
        figure = figure_by_target.get((white_ref.get("artifact_id"), white_ref.get("record_id")))
        if figure is None:
            _p12("P12_WHITE_BLOCK_FIGURE_MISSING", str(white_ref))
        white_figures.add(figure)
        hits = [anchor for anchor in anchors if anchor["section"] == "场景资产" and figure in anchor["figures"]]
        if not any(any(word in anchor["content"] for word in ("只控", "仅控"))
                   and any(word in anchor["content"] for word in ("几何", "站位", "拓扑", "空间"))
                   for anchor in hits):
            _p12("P12_WHITE_BLOCK_RESPONSIBILITY",
                 "白模段需在场景资产写仅控制空间几何/初始站位的职责：图%d" % figure)
        wired = wiring_by_figure.get("图%d" % figure)
        if wired is None:
            _p12("P12_WHITE_BLOCK_WIRING_MISSING", "图%d" % figure)
        if (_claims_motion(wired["只控制什么"]) or
                any(_claims_motion(hit["content"], video_tokens) for hit in hits)):
            _p12("P12_WHITE_BLOCK_RESPONSIBILITY", f"图{figure} 只定入口位置、朝向与遮挡，请核对该图的控制范围")
        if not (any(word in wired["只控制什么"] for word in ("几何", "空间", "站位", "拓扑"))
                and any(word in wired["不控制什么"] for word in ("材质", "外貌", "服装", "光影", "动态"))):
            _p12("P12_WHITE_BLOCK_RESPONSIBILITY", "图%d 接线职责未区分几何/站位与材质/外貌/光影/动态" % figure)

    layouts = any(c.get("entry_layout_ref") for c in segment["white_block_checks"])
    if white_figures or layouts:
        by_identity = {}
        for row in rows:
            key = (row["scope"].get("workline"), row["source_locator"]["artifact_id"], row["id"])
            by_identity.setdefault(key, row)
        asset_figures = {}
        for item in plan_items:
            if item.get("media_type") != "image":
                continue
            item_ref = item.get("ref") or {}
            target_row = by_identity.get((workline, item_ref.get("artifact_id"), item_ref.get("record_id")))
            if (target_row is None or not _ref_points_to(item_ref, target_row)
                    or target_row["kind"] != "image_target"
                    or "identity" not in target_row["payload"].get("reference_roles", [])):
                continue
            number = figure_by_target.get((item_ref["artifact_id"], item_ref["record_id"]))
            if number == item["figure_number"] and _same_ref_target(inventory_refs.get(number), item_ref):
                asset_figures[number] = target_row["payload"].get("asset_ref")
        core = sections["核心人物"]
        core_lines = _mask_spans(core, _protected_spans(core, protected_dialogue)).splitlines()
        for check in segment.get("white_block_checks", []) or []:
            if not check.get("required"):
                continue
            fused = bool(check.get("entry_layout_ref"))
            white_ref = check["entry_layout_ref" if fused else "entry_white_ref"]
            white_row = by_identity.get((workline, white_ref.get("artifact_id"), white_ref.get("record_id")))
            figure = figure_by_target.get((white_ref["artifact_id"], white_ref["record_id"]))
            if figure is None:
                _p12("P12_WHITE_BLOCK_FIGURE_MISSING", str(white_ref))
            location = f"{segment_id} / {check.get('entry_span_id')} / @图片{figure}"
            if (white_row is None or not _ref_points_to(white_ref, white_row)
                    or not _same_ref_target(inventory_refs[figure], white_ref)
                    or not any(item.get("figure_number") == figure and _same_ref_target(item.get("ref"), white_ref)
                               for item in plan_items)):
                _p12("P12_WHITE_BLOCK_WIRING_MISSING", location)
            white_block = white_row["payload"]["scene_layout" if fused else "white_block"]
            if fused:
                _fused_surface(white_block, figure, check, segment, plan_items, table_rows,
                               anchors, timeline, sections, location, by_identity, workline, protected_dialogue)
            for occupant in white_block.get("occupants", []) or []:
                color = str(occupant.get("marker_color") or "")
                if "group_count" in occupant:
                    if not any(color and color in line and figure in map(int, _IMAGE_ALIAS.findall(line))
                               and not _NEGATIVE.search(line) and occupant.get("region", "") in line
                               and re.search(r"(?<![0-9])" + str(occupant["group_count"]) + "人", line)
                               for line in core_lines):
                        _p12("P12_WHITE_BLOCK_COLOR_BINDING", "群像颜色绑定缺失：" + color)
                    continue
                ident = occupant.get("identity_ref") or {}
                ident_row = by_identity.get((ident.get("scope", {}).get("workline"),
                                             ident.get("artifact_id"), ident.get("record_id")))
                if ident_row is None or not _ref_points_to(ident, ident_row):
                    _p12("P12_WHITE_BLOCK_COLOR_BINDING", f"{location} 人物身份失效：{ident}")
                candidates = {n for n, ref in asset_figures.items() if _same_ref_target(ref, ident)}
                _check_marker(core_lines, candidates, figure, color,
                              f"{location} / {ident_row['id']}", ident_row["payload"].get("asset_name"),
                              asset_figures.keys() - candidates, video_tokens=video_tokens, occupant=occupant, fused=fused)

        forbidden = sections["强制禁止项"]
        if not (any(word in forbidden for word in ("白模", "灰白", "人偶", "素模", "彩偶"))
                and any(word in forbidden for word in ("禁止", "不得", "勿"))):
            _p12("P12_WHITE_BLOCK_LEAKAGE_GUARD", "白模段的强制禁止项需禁止灰白素模/人偶视觉泄漏")

    previs_summary = {"status": "NOT_DUE"}
    if final:
        proof = check_final_previs(root, rows, path, previs_path, duties, segment_id, prompt)
        previs_summary = {k: proof[segment_id].get(k, 0) for k in ("pages", "cells")}
    feed = validate_panel_feed(root, config_data, state, rows, *board_context, video_row, plan_payload,
                               wiring_section, timeline, table_rows)
    usage = _reference_usage(root, segment_id, segment, plan_payload, table_rows, rows, workline)
    if segment.get("director_segment_ref"):
        from production_project import asset_index
        figures = asset_index(config_data, root, workline, rows, [])["records"]
        prose = "\n".join(_mask_spans(body, _protected_spans(body, protected_dialogue))
                          if title == "时间轴分镜" else body for title, body in sections.items())
        usage["execution"] = _execution_wiring(video_row, plan_payload, table_rows, rows, figures, prose)
    for title in ("场景资产", "站位声明", "核心人物", "时间轴分镜"):
        prose = _mask_spans(sections[title], _protected_spans(sections[title], protected_dialogue))
        for clause in re.split("[。；;！!\\n]", prose):
            conflict = re.search(r"(?:上段|前段|上一段|前一段).{0,8}(?:截图|尾帧).{0,12}(?:覆盖|重定|决定|控制)(?:本段|新)?(?:入口|站位|初态)", clause)
            if conflict and not _NEGATIVE.search(conflict.group()) and not _NEGATIVE.search(
                    re.split("[，,]", clause[:conflict.start()])[-1]):
                _reference_check(False, segment_id, title, clause, "截图仅核前段末态，复查当前入口")
    return {"status": "OK", "feed_sha256": hashlib.sha256(prompt.strip().encode()).hexdigest(),
            "reference_usage": usage, "panel_feed": feed, "frame": frame, "sections": len(sections), "style_slots": len(STYLE_SLOTS),
            "performance_slots": len(PERFORMANCE_SLOTS), "lighting_baselines": len(lighting),
            "shots": len(timeline), "anchors": len(anchors), "figure_numbers": anchor_figures,
            "voice_locks": lock_count, "wiring_rows": len(table_rows),
            "previs": previs_summary, "previs_evidence": proof if final else {}, "dialogue": dialogue_stats, "sound": sound_summary}


def _validate_sound_events(segment, rows, timeline, shot_map, script_text=None,
                            prompt=None, segment_id=None):
    """Check sound-event ownership and ordered inline dialogue occurrences.

    Every generation dialogue event is matched to one literal occurrence in
    its own shot's 画面主体. An occurrence is consumed once; matching uses the
    event's interval, its recorded speaker identity and the sentence narrator
    beside the occurrence, never whole-prompt containment or text-set dedupe.
    """
    sound_refs = segment.get("sound_refs", [])
    if not isinstance(sound_refs, list):
        _p12("P12_SOUND_REFS_INVALID", "sound_refs must be a list")
    seen_ids = set()
    events = []
    for sound_ref in sound_refs:
        row = next((r for r in rows if r["kind"] == "sound_event" and _ref_points_to(sound_ref, r)), None)
        if row is None:
            _p12("P12_SOUND_EVENT_UNRESOLVED", str(sound_ref))
        if row["id"] in seen_ids:
            _p12("P12_SOUND_EVENT_DUPLICATED", row["id"])
        seen_ids.add(row["id"])
        payload = row["payload"]
        owner = payload.get("owner")
        if owner not in ("generation", "post"):
            _p12("P12_SOUND_OWNERSHIP_INVALID", row["id"])
        interval = payload.get("interval")
        if (not isinstance(interval, dict) or interval.get("domain") != "segment"
                or type(interval.get("start_ms")) is not int or type(interval.get("end_ms")) is not int
                or interval["end_ms"] <= interval["start_ms"]):
            _p12("P12_SOUND_EVENT_INTERVAL", row["id"])
        category = str(payload.get("category") or payload.get("event_type") or payload.get("type") or "").lower()
        events.append({"row": row, "payload": payload, "category": category,
                       "owner": owner, "interval": interval,
                       "original": payload.get("original_text") or payload.get("text")})

    for line in timeline:
        if "后期" in line["sound"] and "不生成" not in line["sound"]:
            _p12("P12_POST_SOUND_OWNERSHIP", "后期声音须写明本段不生成：" + line["sound"][:80])

    label = ("段 %s / " % segment_id) if segment_id else ""
    dialogue_events = [event for event in events if event["category"] in _DIALOGUE_CATEGORIES]
    identities = _speaker_identities(rows)
    dialogue_sources = _script_dialogue_sources(script_text, identities) if script_text is not None else None
    generated, post = [], []
    for event in dialogue_events:
        original = event["original"]
        if not isinstance(original, str) or not original.strip():
            _p12("P12_SOUND_EVENT_TEXT_MISSING", event["row"]["id"])
        event_label = label + "事件 " + str(event["row"]["id"])
        if dialogue_sources is not None:
            voice_row = _expected_voice_row(event["payload"], rows)
            _validate_dialogue_source(dialogue_sources, original,
                                      voice_row["id"] if voice_row is not None else None, event_label)
        shot_ref = event["payload"].get("shot_ref") or event["payload"].get("source_ref")
        interval = event["interval"]
        matches = [i for i in range(len(shot_map))
                   if shot_map[i]["shot_ref"] == shot_ref
                   and timeline[i]["start_ms"] <= interval["start_ms"]
                   and interval["end_ms"] <= timeline[i]["end_ms"]]
        if len(matches) != 1:
            _p12("P12_SOUND_EVENT_UNLOCATED", event["row"]["id"])
        event["shot"] = matches[0]
        event["event_label"] = event_label
        if event["owner"] == "generation":
            generated.append(event)
        else:
            post.append(event)

    for event in post:
        shot = event["shot"]
        line = timeline[shot]
        original = event["original"]
        if prompt is not None and original in prompt:
            _p12("P12_POST_DIALOGUE_DUPLICATED", event["event_label"] + "：后期原文不得进入投喂正文：" + original[:60])
        if "后期" not in line["sound"]:
            _p12("P12_POST_SOUND_OWNERSHIP", "后期声音须在声音栏标明：" + original[:60])
        window_list = _scan_time_windows(line["sound"])
        interval = event["interval"]
        if not any(abs(item["start_ms"] - interval["start_ms"]) <= _WINDOW_TOLERANCE_MS
                   and abs(item["end_ms"] - interval["end_ms"]) <= _WINDOW_TOLERANCE_MS
                   for item in window_list):
            _p12("P12_POST_DIALOGUE_WINDOW_MISSING",
                 event["event_label"] + "：声音栏仅留时窗，须写出与记录一致的段内时窗")

    occurrences = {}
    for event in generated:
        original = event["original"]
        if original in occurrences:
            continue
        items = []
        for index, line in enumerate(timeline):
            position = 0
            while True:
                found = line["subject"].find(original, position)
                if found < 0:
                    break
                items.append({"shot": index, "start": found, "end": found + len(original),
                              "consumed": False})
                position = found + len(original)
        occurrences[original] = items

    for event in generated:
        voice_row = _expected_voice_row(event["payload"], rows)
        if voice_row is None or voice_row["id"] not in identities:
            _p12("P12_DIALOGUE_SPEAKER_UNRESOLVED",
                 event["event_label"] + "：发声事件须有可解析的说话身份")
        event["speaker"] = voice_row["id"]
        if event["original"] in timeline[event["shot"]]["sound"]:
            _p12("P12_DIALOGUE_IN_SOUND_FIELD",
                 event["event_label"] + "：声音栏不得复述对白原文")

    windows_by_shot = [_scan_time_windows(line["subject"]) for line in timeline]
    stats = []
    ordered = sorted(generated, key=lambda item: (item["shot"], item["interval"]["start_ms"],
                                                   item["interval"]["end_ms"], item["row"]["id"]))
    for event in ordered:
        available = occurrences.get(event["original"], [])
        unconsumed = [item for item in available if not item["consumed"]]
        viable = [item for item in unconsumed if item["shot"] == event["shot"]]
        if not viable:
            if unconsumed:
                _p12("P12_DIALOGUE_SHOT_MISMATCH",
                     event["event_label"] + "：原文出现在不属于该事件的镜头")
            _p12("P12_DIALOGUE_MISSING_FROM_PROMPT",
                 event["event_label"] + "：画面主体未找到记录原文（漏句或改词）：" + event["original"][:60])
        for item in viable:
            window = _governing_window(windows_by_shot[item["shot"]], item["start"])
            item["window"] = window
            item["window_match"] = bool(
                window is not None
                and abs(window["start_ms"] - event["interval"]["start_ms"]) <= _WINDOW_TOLERANCE_MS
                and abs(window["end_ms"] - event["interval"]["end_ms"]) <= _WINDOW_TOLERANCE_MS)
            subject = timeline[item["shot"]]["subject"]
            prefix = subject[window["end"]:item["start"]] if window else subject[:item["start"]]
            item["prefix"] = prefix
            item["speaker"] = _speaker_at(prefix, identities)
        good = [item for item in viable
                if item["window_match"] and item["speaker"] == event["speaker"]]
        if good:
            chosen = sorted(good, key=lambda item: item["start"])[0]
            window = chosen["window"]
            shot_line = timeline[event["shot"]]
            if window["start_ms"] < shot_line["start_ms"] or window["end_ms"] > shot_line["end_ms"]:
                _p12("P12_DIALOGUE_WINDOW_OUT_OF_SHOT",
                     event["event_label"] + "：发声窗越过本镜时域")
            chosen["consumed"] = True
            beat = chosen.get("prefix", "")
            characters = _speech_char_count(event["original"])
            seconds = (event["interval"]["end_ms"] - event["interval"]["start_ms"]) / 1000.0
            rate = characters / seconds if seconds > 0 else 0.0
            window_text = "%d–%dms" % (event["interval"]["start_ms"], event["interval"]["end_ms"])
            if rate > 6.0 + 1e-9:
                _p12("P12_DIALOGUE_BUDGET_EXCEEDED",
                     event["event_label"] + "：发声窗 " + window_text + " 内 %d 字 / %.3fs（%.2f 字/秒）超过上限"
                     % (characters, seconds, rate))
            if rate > 4.5 + 1e-9:
                allowed = _allows_six_rate(beat)
                if not allowed:
                    _p12("P12_DIALOGUE_BUDGET_RATE",
                         event["event_label"] + "：超过4.5字/秒须明确写普通、短促且未指定演法的次要对白；关键词不能豁免")
            for found in re.finditer(r"([0-9]+(?:\.[0-9]+)?)\s*字\s*[/／]\s*秒", beat):
                value = float(found.group(1))
                if value < 4.5 - 1e-9 or value > 6.0 + 1e-9:
                    _p12("P12_DIALOGUE_BUDGET_RATE", "字/秒初估须在允许区间内：" + found.group(0))
                if value > 4.5 + 1e-9 and not _allows_six_rate(beat):
                    _p12("P12_DIALOGUE_BUDGET_RATE", "只有明确普通、短促且未指定演法的次要对白才可用6字/秒")
            stats.append({"shot": shot_line["number"], "event": event["row"]["id"],
                          "characters": characters, "window_ms": [event["interval"]["start_ms"],
                                                                 event["interval"]["end_ms"]],
                          "seconds": round(seconds, 3), "rate": round(rate, 2)})
            continue
        window_matched = [item for item in viable if item["window_match"]]
        speaker_matched = [item for item in viable if item["speaker"] == event["speaker"]]
        if window_matched:
            if any(item["speaker"] is None for item in window_matched):
                _p12("P12_DIALOGUE_SPEAKER_UNRESOLVED",
                     event["event_label"] + "：发声窗已对上，但无法唯一定位说话人，需专业复核")
            _p12("P12_DIALOGUE_SPEAKER_MISMATCH",
                 event["event_label"] + "：发声窗已对上，但说话身份与记录不符")
        if speaker_matched:
            if all(item["window"] is None for item in speaker_matched):
                _p12("P12_DIALOGUE_WINDOW_MISSING",
                     event["event_label"] + "：说话人已对上，但正文缺少该发声拍的段内时码")
            if any(item["window"] and (item["window"]["start_ms"] < timeline[event["shot"]]["start_ms"]
                                       or item["window"]["end_ms"] > timeline[event["shot"]]["end_ms"])
                   for item in speaker_matched):
                _p12("P12_DIALOGUE_WINDOW_OUT_OF_SHOT",
                     event["event_label"] + "：发声窗越过本镜时域")
            _p12("P12_DIALOGUE_TIMING_MISMATCH",
                 event["event_label"] + "：发声窗与记录不一致（错拍）")
        if all(item["window"] is None for item in viable):
            _p12("P12_DIALOGUE_WINDOW_MISSING",
                 event["event_label"] + "：发声拍缺少段内时码，无法核对时段")
        if all(item["speaker"] is None for item in viable):
            _p12("P12_DIALOGUE_SPEAKER_UNRESOLVED",
                 event["event_label"] + "：无法唯一定位说话人，需专业复核")
        _p12("P12_DIALOGUE_TIMING_MISMATCH",
             event["event_label"] + "：发声窗与记录不一致（错拍）")

    leftovers = [item for items in occurrences.values() for item in items if not item["consumed"]]
    if leftovers:
        first = leftovers[0]
        _p12("P12_DIALOGUE_DUPLICATED",
             label + "镜头 %d：同一原文出现未消费的重复发声拍（%d 处）"
             % (timeline[first["shot"]]["number"], len(leftovers)))

    for index, line in enumerate(timeline):
        consumed_spans = sorted((item["start"], item["end"]) for items in occurrences.values()
                                for item in items if item["consumed"] and item["shot"] == index)
        masked = _mask_spans(line["subject"], consumed_spans)
        for match in _QUOTED_SPEECH.finditer(masked):
            inner = match.group(0)[1:-1]
            if not re.search(r"[^\s\x00]", inner):
                continue
            prefix = masked[max(0, match.start() - 40):match.start()]
            if _SPEECH_VERB.search(prefix) or inner.rstrip().endswith(("。", "！", "？", "…", "!", "?")):
                _p12("P12_DIALOGUE_UNVERIFIED",
                     label + "镜头 %d：疑似额外发声无法定位到声音事件，交专业复核：%s"
                     % (line["number"], match.group(0)[:40]))
        for match in _SPEECH_VERB.finditer(masked):
            after = masked[match.end():].lstrip()
            if after.startswith("\x00"):
                continue
            openings = {"“": "”", "「": "」", "『": "』", "{": "}", "[": "]", "<": ">"}
            if after[:1] in openings:
                closing = after.find(openings[after[0]], 1)
                if closing > 0 and not re.search(r"[^\s\x00]", after[1:closing]):
                    continue
            after = re.split(r"[。！？\n]", after, 1)[0]
            if re.search(r"[A-Za-z0-9\u4e00-\u9fff]", after):
                _p12("P12_DIALOGUE_UNVERIFIED",
                     label + "镜头 %d：疑似额外发声无法定位到声音事件，交专业复核：%s"
                     % (line["number"], match.group(0)[:60]))

    return {"events": len(events), "dialogue_events": len(dialogue_events),
            "dialogue": stats, "generation_dialogue": len(generated),
            "post_dialogue": len(post)}

def compare_plan(segment, sid, plan):
    """Compare the compiled mapping to the verified occurrence view."""
    from production_state import Error
    expected = plan["segments"].get(sid)
    spans = segment.get("ordered_spans", [])
    def mismatch(field, actual, limit):
        raise Error("BOARD_PLAN_MISMATCH", f"{sid} {field} 与当前计划不符",
                    diagnostic=dict(field=field, evidence=sid, actual=actual, limit=limit))
    if not expected:
        mismatch("segment", sid, list(plan["segments"]))
    if plan.get("director"):
        from production_state import _snapshot
        if segment.get("execution_draft") or expected.get("execution_draft"):
            mismatch("execution_draft",True,False)
        for key in ("video_model","director_segment_ref","order","execution_order","director_interval",
                    "planned_generation_duration_ms","entry","exit","ordered_spans"):
            if _snapshot(segment.get(key)) != _snapshot(expected[key]):
                mismatch(key,segment.get(key),expected[key])
    if len(spans) != len(expected["spans"]):
        mismatch("ordered_spans", len(spans), len(expected["spans"]))
    for i, (item, source) in enumerate(zip(spans, expected["spans"]), 1):
        interval = item["source_interval"]
        actual = [item["shot_ref"], interval["start_ms"], interval["end_ms"], item["phase_refs"]]
        wanted = [source[k] for k in ("shot_ref","start_ms","end_ms","phase_refs")]
        if actual != wanted:
            mismatch(f"ordered_spans[{i}]", actual, wanted)
    if segment.get("plan_revision") != expected["revision"]:
        mismatch("plan_revision", segment.get("plan_revision"), expected["revision"])


def plan_revision(boards, model, groups):
    """Bind execution order and source revisions without hashing derived prompts."""
    import json
    sources = [(b["scope"], b["id"], b["version"]) for b in boards]
    windows = [[(s["shot_ref"], s["source_interval"]["start_ms"], s["source_interval"]["end_ms"],
                 s["phase_refs"]) for s in group] for group in groups]
    raw = json.dumps([sources, model, windows], sort_keys=True, separators=(",", ":"))
    return "exec-" + hashlib.sha256(raw.encode()).hexdigest()


def plan_generation(boards, model, limit_ms):
    """T01 suggestion. Minimize in-shot seams first, then calls, then short tails."""
    from production_storyboard import director_sources
    if any("planning_contract" in b["payload"] or "director_segments" in b["payload"] for b in boards):
        raise ConfigError("BOARD_PLAN_MISMATCH", "导演段只能由 N2D-P11-T06 选界")
    director_sources(boards)
    if not boards or not model or not limit_ms:
        raise ConfigError("BOARD_PLAN_UNKNOWN", "未核模型或容量")
    shots = [s for b in boards for s in b["payload"]["ordered_shots"]]
    points, starts, cost, parent = [(0, 0, False)], [], {0: (0, 0, 0)}, {}
    clock = 0
    for i, shot in enumerate(shots):
        starts.append(clock)
        duration = shot["duration_budget_ms"]
        for t in sorted(set(shot.get("resume_ms", []))):
            if not any(w["start_ms"] < t < w["end_ms"] for w in shot["speech"] + shot.get("protected", [])):
                points.append((clock+t, i, True))
        clock += duration
        if i == len(shots)-1 or not shot.get("keep_next"):
            points.append((clock, i+1, False))
    for j, (end, index, internal) in enumerate(points[1:], 1):
        for i in range(j-1, -1, -1):
            length = end - points[i][0]
            if length > limit_ms:
                break
            if i not in cost:
                continue
            cuts, calls, waste = cost[i]
            boundary = not internal and index < len(shots) and (
                shots[index-1]["shot_id"].split("-")[0] != shots[index]["shot_id"].split("-")[0]
                or shots[index-1].get("cut_after"))
            score = (cuts + int(internal), calls+1, waste+(limit_ms-length)**2 - (limit_ms**2 if boundary else 0))
            if j not in cost or score < cost[j]:
                parent[j], cost[j] = i, score
    j = len(points)-1
    if j not in cost:
        t, i, _ = points[max(cost)]
        raise ConfigError("BOARD_PLAN_INVALID", f"{shots[i]['shot_id']} {t}ms 起 {limit_ms}ms 无合法续接，回导演核许可")
    groups = []
    while j:
        a, i, _ = points[parent[j]]
        b = points[j][0]
        group = []
        while i < len(shots) and starts[i] < b:
            shot = shots[i]
            start = max(0, a-starts[i])
            end = min(shot["duration_budget_ms"], b-starts[i])
            # A split is a time suggestion. Do not duplicate a multi-phase sequence
            # across both sides when the source has no phase timing evidence.
            phases = shot["phase_ids"]
            if len(phases) > 1 and (start or end < shot["duration_budget_ms"]):
                phases = []
            domain = "shot:"+shot["shot_id"]
            local = starts[i]+start-a
            group.append(dict(span_id=f"SP{len(group)+1}", shot_ref=shot["shot_id"], source_domain=domain,
                              source_interval=dict(domain=domain, start_ms=start, end_ms=end),
                              local_interval=dict(domain="segment", start_ms=local, end_ms=local+end-start),
                              phase_refs=phases))
            i += 1
        groups.append(group)
        j = parent[j]
    groups.reverse()
    complete = all(s["phase_refs"] for g in groups for s in g)
    return dict(plan_revision=plan_revision(boards, model, groups) if complete else None,
                model_key=model, groups=groups)


def validate_execution_reference(segment, selection):
    from production_resources import check_execution_features
    if (segment.get("planning_contract") != "director_segments_v1"
            or segment.get("video_model") != selection["video_model"]
            or segment.get("model_key") != selection["key"]):
        raise ConfigError("BOARD_PLAN_MISMATCH", "执行段须引用当前范围的模型、模式与决定")
    check_execution_features(selection,segment.get("execution_features", {}))
    features = dict(segment.get("execution_features", {}))
    if segment.get("sound_refs"):
        features["sound"] = True
    for item in segment.get("reference_plan", []):
        if isinstance(item, dict):
            for key in ("extension","first_frame","last_frame"):
                if item.get(key) or key in (item.get("role"),item.get("continuity_mode")):
                    features[key] = True
    check_execution_features(selection, features)
    if segment.get("execution_draft"):
        raise ConfigError("BOARD_PLAN_UNKNOWN", "执行映射草稿不可编译或交付", diagnostic=dict(
            field="execution_draft", actual=True, limit=False, evidence=segment.get("director_segment_ref"),
            reason="尚未完成接线与正式正文",responsible_owner="shot-prompt-design",
            required_method="按 N2D-P12-T02 核素材后复验正文及编译"))


def _execution_error(parent, field, actual, limit, reason, task="N2D-P12-T01"):
    raise ConfigError("BOARD_PLAN_MISMATCH", f"{parent} {field} · {reason} → {task}", diagnostic=dict(
        field=field, actual=actual, limit=limit, evidence=parent, reason=reason,
        requirement_source="shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02",
        responsible_owner="storyboard-development" if "P11" in task else "shot-prompt-design",
        required_method=f"回 {task} 复核受阻时窗，保留源镜，复验相邻缝"))


def _execution_cuts(parent, occurrences, limit, review, caps):
    """Shortest feasible path inside one frozen parent, never across two parents."""
    from production_resources import match_video_requirements
    total = parent["cost_ms"]
    if total <= limit and review is None:
        return [0, total]
    points, blocked = {0:"start", total:"end"}, []
    for offset, span, shot, _ in occurrences:
        a,b = span["start_ms"],span["end_ms"]
        end = offset+b-a
        if end < total and not shot.get("keep_next"):
            points[end] = "preferred" if shot.get("cut_after") and shot.get("cut_basis") else "end"
        for moment in shot.get("resume_ms", []):
            if not a < moment < b:
                continue
            locks = [w for w in shot["speech"] + shot.get("protected", []) if w["start_ms"] < moment < w["end_ms"]]
            if locks or moment < a+span.get("reuse", {}).get("duration_ms",0):
                blocked.append([shot["shot_id"],moment,locks])
            else:
                points[offset+moment-a] = "inner"
    intervals = None
    if review is not None:
        # Only a measured residual deficit may force extra executions.
        if (not isinstance(review,dict) or not isinstance(review.get("optimization"),str)
                or not review["optimization"].strip() or not isinstance(review.get("windows"),list)):
            _execution_error(parent["id"],"capacity_review",review,"优化依据与实测窗口","缺少等义优化复核")
        prior = match_video_requirements(review.get("after_optimization"),caps)
        if not any(r["field"] != "max_duration_seconds" and r["status"]=="exceeded" for r in prior["checks"]):
            _execution_error(parent["id"],"capacity_review",prior["status"],"实际超限","不得无因拆段")
        intervals = set()
        for w in review["windows"]:
            if not isinstance(w,dict):
                _execution_error(parent["id"],"windows",w,"起止和需求","窗口格式")
            a,b = w.get("start_ms"),w.get("end_ms")
            if type(a) is not int or type(b) is not int or a not in points or b not in points or a>=b:
                _execution_error(parent["id"],"windows",w,sorted(points),"非许可窗口")
            if not isinstance(w.get("requirements"),dict):
                _execution_error(parent["id"],"requirements",w,"完整实测需求","缺窗口需求")
            req = dict(w["requirements"], planned_generation_duration_ms=b-a)
            if match_video_requirements(req,caps)["status"]=="satisfied":
                intervals.add((a,b))
    best = {0:(0,0,0,0,(0,))}
    times = sorted(points)
    for j,end in enumerate(times[1:],1):
        for i in range(j-1,-1,-1):
            start = times[i]
            if end-start > limit:
                break
            if start not in best or intervals is not None and (start,end) not in intervals:
                continue
            inner,ordinary,count,waste,path = best[start]
            score = (inner+(points[end]=="inner"),ordinary+(points[end]=="end"),
                     count+1,waste+(limit-end+start)**2,path+(end,))
            if end not in best or score < best[end]:
                best[end] = score
    if total not in best:
        _execution_error(parent["id"],"director_interval",dict(tried=times,blocked=blocked,from_ms=max(best)),
                         limit,"无完整合法路径，核实际容量与已试位置，缺许可回 N2D-P11-T04",
                         "N2D-P12-T01" if intervals is not None else "N2D-P11-T06")
    return best[total][-1]


def director_execution(boards, unit, selection, *, reviews=None):
    """Project each authorized occurrence independently. Source clocks never reset."""
    from production_storyboard import _phase_windows, _director_states
    from production_state import _snapshot
    caps = selection["capabilities"]
    limit = caps["max_duration_seconds"]*1000
    shots, windows, states, events, parents = {}, {}, {}, {}, []
    revision = boards[0]["payload"].get("director_revision")
    for board in boards:
        data = board["payload"]
        if (not revision or data.get("director_revision") != revision or "segment_plan" in data
                or data.get("planning_contract") != "director_segments_v1"):
            _execution_error(unit,"director_revision",data.get("director_revision"),revision,"导演段未冻结或混版","N2D-P11-T06")
        for shot in data["ordered_shots"]:
            key = shot["shot_id"]
            shots[key] = shot
            windows[key] = _phase_windows(shot)
        snapshots, changes = _director_states(data,windows)
        states.update(snapshots)
        events.update(changes)
        parents.extend((board,seg) for seg in data["director_segments"])
    reviews = {} if reviews is None else reviews
    if not parents or not isinstance(reviews,dict) or set(reviews)-{p["id"] for _,p in parents}:
        _execution_error(unit,"capacity_review",reviews,"当前导演段","缺段或错误范围")
    result = {}
    for index,(owner,parent) in enumerate(parents,1):
        pid = parent["id"]
        if parent["order"] != index or pid != f"SEG{index:06}":
            _execution_error(unit,"order",pid,index,"导演段乱序","N2D-P11-T06")
        ref = dict(scope=owner["scope"], unit=unit, phase="P11", kind="director_segment",
                   artifact_id=owner["source_locator"]["artifact_id"], record_id=pid,
                   revision=owner["version"]["revision"], director_revision=revision, storyboard_id=owner["id"])
        occurrences,clock = [],0
        for span in parent["ordered_spans"]:
            occurrences.append((clock,span,shots[span["shot_ref"]],span["shot_ref"]))
            clock += span["end_ms"]-span["start_ms"]
        if clock != parent["cost_ms"]:
            _execution_error(pid,"cost_ms",clock,parent["cost_ms"],"父段占用不符","N2D-P11-T06")
        cuts = _execution_cuts(parent,occurrences,limit,reviews.get(pid),caps)
        for number,(start,end) in enumerate(zip(cuts,cuts[1:]),1):
            group = []
            for offset,span,shot,key in occurrences:
                a = span["start_ms"]+max(0,start-offset)
                b = min(span["end_ms"],span["start_ms"]+end-offset)
                if a>=b:
                    continue
                local = offset+a-span["start_ms"]-start
                phases = [k for k,x,y in windows[key] if x<b and a<y]
                if not phases and a==span["start_ms"] and b==span["end_ms"]:
                    phases = span["phase_refs"]
                if not phases:
                    _execution_error(pid,"phase_refs",[a,b],key,"分取相位未定位","N2D-P11-T04")
                domain = "shot:"+key
                item = dict(span_id=f"SP{len(group)+1}",shot_ref=key,source_domain=domain,
                            source_interval=dict(domain=domain,start_ms=a,end_ms=b),
                            local_interval=dict(domain="segment",start_ms=local,end_ms=local+b-a),
                            phase_refs=phases, director_span_id=span["span_id"],
                            events=[dict(id=e["id"],local_ms=local+e["at_ms"]-a) for e in events.get(key,[])
                                    if e["id"] in span["event_refs"] and a<=e["at_ms"]<b])
                if "reuse" in span and a==span["start_ms"]:
                    item["reuse"] = span["reuse"]
                if a:
                    note = shot["resume_evidence"][str(a)]
                    item["handoff"] = "，".join(note[k] for k in ("basis","action","focus","motion","sound","constraint"))
                group.append(item)
            order = len(result)+1
            sid = f"SEG{order:06}"
            first,last = group[0],group[-1]
            record = dict(planning_contract="director_segments_v1",director_segment_ref=ref,execution_order=number,
                          director_interval=[start,end],order=order,model_key=selection["key"],
                          video_model=selection["video_model"],ordered_spans=group,planned_generation_duration_ms=end-start,
                          entry=states[first["shot_ref"],first["source_interval"]["start_ms"]],
                          exit=states[last["shot_ref"],last["source_interval"]["end_ms"]])
            if number==1 and pid in reviews:
                record["capacity_review"] = reviews[pid]
            result[sid] = record
    version = "exec-"+_snapshot([revision,selection["adapter_revision"],selection["decision_revision"],
                                 [{k:v for k,v in row.items() if k!="capacity_review"} for row in result.values()]])
    for record in result.values():
        record["plan_revision"] = version
    totals = {}
    for record in result.values():
        totals[record["director_segment_ref"]["record_id"]] = record["execution_order"]
    titles = {}
    for sid, record in result.items():
        pid = record["director_segment_ref"]["record_id"]
        titles[sid] = f'{sid}｜导演段 {pid} · 执行 {record["execution_order"]}/{totals[pid]}'
    return dict(plan_revision=version,segments=result,titles=titles,model_key=selection["key"])


def _seam_check(ok, key, field, actual, expected):
    if not ok:
        raise ConfigError("P12_SEAM_INVALID", f"{key} {field}，应为 {expected}", diagnostic=dict(
            gate_id="P12_SEAM_INVALID", evidence=key, field=field, actual=actual, limit=expected,
            reason="执行端点与同版接线或出入口不符", responsible_owner="shot-prompt-design",
            requirement_source="shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06",
            required_method="回两端源镜、实际段及接线核实起势与取样，修后复验相邻边"))


def _execution_edge(previous, row, left, right):
    from production_state import _snapshot
    endpoints = [{k: n[k] for k in ("ref", "parent", "interval", "revision")} for n in (left, right)]
    key = _snapshot([row["scope"], "execution", *endpoints])
    before, after = previous["payload"], row["payload"]
    last, first = before["ordered_spans"][-1], after["ordered_spans"][0]
    incoming = right["wiring"].get("incoming")
    _seam_check(isinstance(incoming, dict) and incoming.get("from_ref") == left["ref"]
                and incoming.get("layer", "execution") == "execution"
                and incoming.get("strategy") in ("tail_frame", "hard_cut", "reset")
                and all(isinstance(incoming.get(k), str) and incoming[k].strip()
                        for k in ("basis", "opening", "preserve", "discard")),
                key, "incoming", incoming, [left["ref"], "独立起势、保留、舍弃与依据"])
    split = left["parent"] == right["parent"]
    if split:
        _seam_check(left["interval"][1] == right["interval"][0], key, "director_interval",
                    right["interval"], left["interval"][1])
    outgoing, entry = before["exit"], after["entry"]
    strategy = incoming["strategy"]
    media = [f["plan"] for f in right["wiring"]["references"] if "source" in f["plan"]]
    frames = [i for i in media if i["continuity_mode"] == "first_frame"]
    for item in media:
        src = item["source"]["ref"]
        if src.get("artifact_id") != right["ref"]["artifact_id"] or item in frames:
            _seam_check(_same_ref_target(src, left["ref"]), key, "source", src, left["ref"])
    if strategy == "tail_frame":
        _seam_check(len(frames) == 1 and frames[0]["source"].get("tail_frame") is True
                    and frames[0]["status"] == "mounted" and frames[0].get("mount_evidence")
                    and outgoing.get("instances") == entry.get("instances")
                    and outgoing.get("scene_ref", outgoing.get("scene_id")) ==
                    entry.get("scene_ref", entry.get("scene_id")),
                    key, "tail_frame", frames, "同版已挂有效末帧及一致入口")
    else:
        _seam_check(not frames, key, "first_frame", frames, "独立起势")
    if strategy == "reset":
        _seam_check(not any(m["continuity_mode"] == "extension" for m in media),
                    key, "extension", strategy, "跳时换地独立重建入口")
        instances = entry.get("instances", {})
        _seam_check(incoming.get("scene_ref") == entry.get("scene_ref") and entry.get("scene_ref")
                    and incoming.get("instances") == sorted(instances),
                    key, "reset", incoming, [entry.get("scene_ref"), sorted(instances)])
    elif strategy == "hard_cut":
        shared = incoming.get("shared_event")
        _seam_check(isinstance(shared, str) and shared.strip(), key, "shared_event", shared, "共同事件和视点变化")
    # Event IDs are scene-local. A shared incident may be identified explicitly across scenes.
    def occurrences(p):
        return {(s["shot_ref"].split("-SH")[0], e["id"]) for s in p["ordered_spans"]
                if not s.get("reuse") for e in s["events"]}
    old, new = occurrences(before), occurrences(after)
    common = incoming.get("event_id")
    if common is not None:
        _seam_check(any(i == common for _, i in old) and not any(i == common for _, i in new),
                    key, "event_id", common, "前段已发生，后段只承接结果")
    _seam_check(not old.intersection(new), key, "events", sorted(old & new), "事件不重复执行")
    return dict(id=key, layer="execution", unit=right["parent"]["unit"], split=split, strategy=strategy,
                left=dict(left, span=last, state=outgoing), right=dict(right, span=first, state=entry),
                semantic_status="NEEDS_REVIEW")


def execution_seams(units, videos, read_execution, focus=None):
    """Join registered, verified projections in roster order. Never bridge a missing unit."""
    groups = {unit: [] for unit in units}
    for row in videos:
        p = row["payload"]
        unit = p["director_segment_ref"]["unit"]
        _seam_check(unit in groups, row["id"], "unit", unit, "授权集序")
        groups[unit].append(row)
    edges, opened, cache = [], [], {}

    def node(row):
        if id(row) not in cache:
            wiring = read_execution(row)  # replays parent projection, protections, panels and receipts
            p = row["payload"]
            ref = wiring["segment"]
            _seam_check(_ref_points_to(ref, row) and not p.get("execution_draft"), row["id"],
                        "segment", ref, "当前正式执行段")
            cache[id(row)] = dict(ref=ref, parent=p["director_segment_ref"], interval=p["director_interval"],
                                  revision=p["plan_revision"], locator=row["source_locator"], wiring=wiring)
        return cache[id(row)]

    previous = None
    for index, (unit, group) in enumerate(groups.items()):
        if not group:
            if previous and (focus is None or previous is focus):
                opened.append(dict(side="to", known=node(previous)["ref"], missing_unit=unit))
            previous = None
            continue
        group.sort(key=lambda r: r["payload"]["order"])
        if focus is None or group[0] is focus:
            node(group[0])  # a single execution also needs a verified projection
        if not index and (focus is None or group[0] is focus):
            first_plan = node(group[0])["wiring"]
            _seam_check(not first_plan.get("incoming")
                        and not any("source" in f["plan"] for f in first_plan["references"]),
                        unit, "incoming", first_plan.get("incoming"), "授权起点无前段")
        if previous is None and unit != units[0] and (focus is None or group[0] is focus):
            opened.append(dict(side="from", known=node(group[0])["ref"], missing_unit=units[index-1]))
        for row in group:
            if previous and (focus is None or focus is previous or focus is row):
                edges.append(_execution_edge(previous, row, node(previous), node(row)))
            previous = row
    return dict(edges=edges, open_ends=opened)


def verified_execution(boards, unit, selection, videos):
    from production_state import _snapshot
    reviews = {r["payload"]["director_segment_ref"]["record_id"]:r["payload"]["capacity_review"]
               for r in videos if "capacity_review" in r["payload"] and "director_segment_ref" in r["payload"]}
    expected = director_execution(boards,unit,selection,reviews=reviews)
    if [r["id"] for r in videos] != list(expected["segments"]):
        _execution_error(unit,"execution_order",[r["id"] for r in videos],list(expected["segments"]),"漏交、拼并或乱序")
    for row in videos:
        sid = row["id"]
        body = row["payload"]
        wanted = expected["segments"][sid]
        for key in (*wanted,"capacity_review"):
            if _snapshot(body.get(key)) != _snapshot(wanted.get(key)):
                _execution_error(sid,key,body.get(key),wanted.get(key),"与同版导演段投影不符")
        locator = row.get("source_locator",{}).get("locator")
        if locator and locator["heading"] != expected["titles"][sid]:
            _execution_error(sid,"heading",locator["heading"],expected["titles"][sid],"执行标题与定位不符")
        wanted["execution_draft"] = body.get("execution_draft",False)
        first_scene = wanted["ordered_spans"][0]["shot_ref"].split("-SH")[0]
        intents = next(b["payload"]["source_intents"] for b in boards if b["payload"]["scene_id"]==first_scene)
        wanted.update(id=sid,revision=expected["plan_revision"],intents=intents,spans=[
            dict(shot_ref=s["shot_ref"],phase_refs=s["phase_refs"],start_ms=s["source_interval"]["start_ms"],
                 end_ms=s["source_interval"]["end_ms"]) for s in wanted["ordered_spans"]])
    expected.update(execution=True,director=True,entries=[],notices=[])
    return expected


def execution_plan(boards, videos, model, limit_ms, decisions, unit):
    """Project P12 once, then prove source coverage against P11, not the wiring."""
    from production_storyboard import segment_plan
    if not limit_ms or not model:
        raise ConfigError("BOARD_PLAN_UNKNOWN", f"{unit} 未核模型时长")
    execution = []
    groups = []
    for n, row in enumerate(videos, 1):
        p = row["payload"]
        sid = row["id"]
        spans = []
        group = p.get("ordered_spans")
        if (not isinstance(group, list) or not group or p.get("model_key") != model or p.get("order") != n
                or type(p.get("order")) is not int or "spans" in p or "segment_plan" in p):
            raise ConfigError("BOARD_PLAN_MISMATCH", f"{unit}/{sid} 模型、段序或出现项")
        occurrences = set()
        local = 0
        for s in group:
            if (not isinstance(s, dict) or not isinstance(s.get("span_id"), str) or not s["span_id"].strip()
                    or s["span_id"] in occurrences or not isinstance(s.get("shot_ref"), str)
                    or not isinstance(s.get("phase_refs"), list) or not s["phase_refs"]
                    or not isinstance(s.get("source_interval"), dict)
                    or not {"start_ms", "end_ms"} <= s["source_interval"].keys()):
                raise ConfigError("BOARD_PLAN_MISMATCH", f"{sid} 出现项 ID、时窗或相位无效")
            occurrences.add(s["span_id"])
            interval = s["source_interval"]
            if not all(type(interval[k]) is int for k in ("start_ms","end_ms")):
                raise ConfigError("BOARD_PLAN_MISMATCH", f"{sid} 镜内时窗须为毫秒整数")
            end = local + interval["end_ms"] - interval["start_ms"]
            if (s.get("source_domain") != "shot:"+s["shot_ref"] or interval.get("domain") != s["source_domain"]
                    or s.get("local_interval") != dict(domain="segment", start_ms=local, end_ms=end)):
                raise ConfigError("BOARD_PLAN_MISMATCH", f"{sid} {s['span_id']} 源时窗与本地时钟不符")
            local = end
            span = {k: s[k] for k in ("shot_ref","phase_refs","entry_ref","board_ref","purpose",
                                       "decision_id","handoff") if k in s}
            span.update(start_ms=interval["start_ms"], end_ms=interval["end_ms"])
            spans.append(span)
        if local != p.get("planned_generation_duration_ms"):
            raise ConfigError("BOARD_PLAN_MISMATCH", f"{sid} 生成时长与源镜区间和不符")
        groups.append(group)
        execution.append(dict(p, id=sid, revision=p.get("plan_revision"), spans=spans))
    revision = plan_revision(boards, model, groups)
    if not execution or any(s["revision"] != revision for s in execution):
        raise ConfigError("BOARD_PLAN_MISMATCH", f"{unit} 计划缺失或已过期，重核源镜与单元段序")
    try:
        result = segment_plan(boards, limit_ms, decisions=decisions, unit=unit, execution=execution)
    except ConfigError as exc:
        if exc.code != "BOARD_PLAN_INVALID":
            raise
        raise ConfigError("BOARD_PLAN_MISMATCH", str(exc), diagnostic={
            k: val for k, val in exc.diagnostic.items() if k not in ("responsible_owner","required_method")
        }) from exc
    result["execution"] = True
    return result

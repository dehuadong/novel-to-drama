"""Deterministic P12 generation-segment checks and seven-section text assembly.

This module checks explicit structure only. It does not infer creative choices,
platform capability, media readiness, or semantic quality.
"""
import hashlib
import re
from n2d_core import ConfigError

SECTIONS = (
    "画幅风格", "场景资产", "核心人物", "站位声明",
    "时间轴分镜", "音效", "强制禁止项",
)
TOKEN = re.compile(r"@(?:图|视频|音频)[0-9]+")
UNRESOLVED = re.compile(r"\{\{[^{}]+\}\}|〔[^〕]+〕")


def _diag(code, detail, severity="error", ref=None):
    item = {"code": code, "detail": detail, "severity": severity}
    if ref is not None:
        item["ref"] = ref
    return item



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


def validate_model_capacity(segment, capabilities):
    """Check planned media inputs and duration against the selected model."""
    diagnostics = []
    if capabilities is None:
        return [_diag("MODEL_CAPACITY_UNCONFIRMED", "model capacity not registered", "warning")]
    limit = capabilities["max_duration_seconds"]
    duration = segment.get("planned_generation_duration_ms")
    if limit is None:
        diagnostics.append(_diag("MODEL_DURATION_LIMIT_UNKNOWN", "duration limit unknown", "warning"))
    elif type(duration) is int and duration > limit * 1000:
        diagnostics.append(_diag("MODEL_DURATION_EXCEEDED", str(limit)))
    counts = {}
    for item in segment.get("reference_plan", []):
        if not isinstance(item, dict):
            continue
        kind = item.get("media_type")
        if kind not in ("image", "video", "audio"):
            continue
        counts[kind] = counts.get(kind, 0) + 1
    total_limit = capabilities.get("max_total_references")
    if total_limit is not None and sum(counts.values()) > total_limit:
        diagnostics.append(_diag("MODEL_TOTAL_REFERENCES_EXCEEDED", str(total_limit)))
    for kind, count in counts.items():
        if kind not in capabilities["reference_types"]:
            diagnostics.append(_diag("MODEL_REFERENCE_TYPE_UNSUPPORTED", kind))
            continue
        maximum = capabilities["max_reference_counts"][kind]
        if maximum is None:
            diagnostics.append(_diag("MODEL_REFERENCE_LIMIT_UNKNOWN", kind, "warning"))
        elif count > maximum:
            diagnostics.append(_diag("MODEL_REFERENCE_COUNT_EXCEEDED", f"{kind}: {count}/{maximum}"))
    return diagnostics


def validate_segment(payload):
    """Validate explicit P12 segment, reference-plan, timeline and boundary structure."""
    diagnostics = []
    if not isinstance(payload, dict) or isinstance(payload.get("schema_version"), bool) or payload.get("schema_version") != 1:
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_SCHEMA", "schema_version must be 1")],
                "coverage": {"segments": 0, "spans": 0, "references": 0}}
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
        _ref(item.get("ref"), label + ".ref", diagnostics, scope, allow_shared_workline=True)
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
    if "model_key" not in segment:
        diagnostics.append(_diag("MODEL_CAPACITY_UNCONFIRMED", "model selection missing", "warning"))
    else:
        from n2d_resources import model_capability
        key = segment["model_key"]
        if not isinstance(key, str) or not key.strip():
            diagnostics.append(_diag("INVALID_MODEL_KEY", "segment.model_key"))
        else:
            diagnostics.extend(validate_model_capacity({**segment, "reference_plan": references}, model_capability(key)))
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
    return {"status": status, "diagnostics": diagnostics,
            "coverage": {"segments": 1 if segment.get("id") else 0, "spans": len(spans),
                         "references": len(references), "bindings": len(bindings)}}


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
    allowed_refs += [item.get("ref") for item in segment.get("reference_plan", [])]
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
        raise ConfigError("VIDEO_STRUCTURE_INVALID", codes)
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
    model_key = payload.get("segment", {}).get("model_key")
    if model_key:
        from n2d_resources import model_capability
        caps = model_capability(model_key)
        text_limit = caps.get("max_text_characters") if caps else None
        if text_limit is not None and len(prompt) > text_limit:
            raise ConfigError("MODEL_TEXT_LIMIT_EXCEEDED", f"{len(prompt)}/{text_limit}")
    # Exact token lookup: @图1 does not match @图10.
    segment = payload.get("segment", {})
    bindings = segment.get("reference_bindings", []) if isinstance(segment, dict) else []
    if not isinstance(bindings, list):
        raise ConfigError("INVALID_REFERENCE_BINDINGS", "segment.reference_bindings must be a list")
    binding_tokens = [item.get("local_token") for item in bindings if isinstance(item, dict)]
    declared = payload.get("declared_tokens", binding_tokens)
    if not isinstance(declared, list) or any(not isinstance(x, str) for x in declared):
        raise ConfigError("INVALID_DECLARED_TOKENS", "declared_tokens must be strings")
    declared_set = set(declared)
    if declared_set != set(binding_tokens):
        raise ConfigError("REFERENCE_BINDING_TOKEN_MISMATCH", "declared_tokens must match segment.reference_bindings")
    used = set(TOKEN.findall(prompt))
    undeclared = sorted(used - declared_set)
    if undeclared:
        raise ConfigError("UNDECLARED_REFERENCE_TOKEN", ", ".join(undeclared))
    return {"prompt": prompt, "sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "section_order": list(SECTIONS), "semantic_status": "NEEDS_REVIEW",
            "media_readiness": "NOT_APPLICABLE", "declared_tokens": sorted(declared_set),
            "used_tokens": sorted(used), "node_diagnostics": node_diagnostics}


def validate_video(payload):
    """Validate segment structure and, when present, the compiled seven-section body."""
    if not isinstance(payload, dict):
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_INPUT", "object required")],
                "coverage": {}}
    segment_result = validate_segment(payload)
    diagnostics = list(segment_result["diagnostics"])
    result = {"segment": segment_result}
    if "sections" in payload and segment_result["status"] != "ERROR":
        try:
            compiled = compile_video(payload)
            diagnostics.extend(compiled.get("node_diagnostics", []))
            result["compiled"] = {"sha256": compiled["sha256"], "section_order": compiled["section_order"],
                                  "semantic_status": compiled["semantic_status"]}
        except ConfigError as exc:
            diagnostics.append(_diag(exc.code, str(exc)))
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "result": result, "diagnostics": diagnostics,
            "coverage": {"segments": segment_result["coverage"].get("segments", 0),
                         "spans": segment_result["coverage"].get("spans", 0),
                         "references": segment_result["coverage"].get("references", 0)}}

def validate_segment_sources(payload, records, index_diagnostics=None):
    """Resolve P12's explicit P10/P11 project references against the scoped project index.

    This is a cross-stage integrity check, not a semantic review or media-readiness check.
    Records must come from n2d_project.records(config, workline), which applies project
    configuration, workline filtering and explicit shared-with authorization.
    """
    from n2d_storyboard import validate as validate_storyboard

    diagnostics = []
    if not isinstance(payload, dict) or not isinstance(payload.get("scope"), dict):
        return {"status": "ERROR", "diagnostics": [_diag("MISSING_SCOPE", "P12 scope is required")],
                "coverage": {"shots": 0, "phases": 0, "assets": 0}}
    scope = payload["scope"]
    segment_range = scope.get("range")
    if not isinstance(segment_range, str) or not segment_range.strip() or segment_range == "*":
        return {"status": "ERROR", "diagnostics": [_diag("P12_RANGE_SCOPE_REQUIRED",
                "P12 video validation requires one explicit production range")],
                "coverage": {"shots": 0, "phases": 0, "assets": 0}}
    segment = payload.get("segment")
    if not isinstance(segment, dict):
        return {"status": "ERROR", "diagnostics": [_diag("MISSING_SEGMENT", "P12 segment object is required")],
                "coverage": {"shots": 0, "phases": 0, "assets": 0}}
    base_result = validate_segment(payload)
    if base_result["status"] == "ERROR":
        return {"status": "ERROR", "diagnostics": base_result["diagnostics"],
                "coverage": {"shots": 0, "phases": 0, "assets": 0}}
    diagnostics.extend(base_result["diagnostics"])
    if not isinstance(records, list):
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_PROJECT_RECORDS", "records must be a list")],
                "coverage": {"shots": 0, "phases": 0, "assets": 0}}

    def resolve(ref, label, kinds, allow_shared=False):
        if not isinstance(ref, dict):
            diagnostics.append(_diag("INVALID_PROJECT_REFERENCE", label))
            return None
        ref_scope = ref.get("scope")
        if (not isinstance(ref_scope, dict)
                or ref_scope.get("project") != scope.get("project")
                or not isinstance(ref_scope.get("workline"), str)
                or not ref_scope.get("workline").strip()
                or not isinstance(ref_scope.get("range"), str)
                or not ref_scope.get("range").strip()):
            diagnostics.append(_diag("PROJECT_REFERENCE_SCOPE_MISMATCH", label, ref=ref))
            return None
        ref_workline = ref_scope["workline"]
        ref_range = ref_scope["range"]
        cross_range = ref_range not in (segment_range, "all")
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
                      and row.get("scope", {}).get("range") in (ref_range, "all")
                      and row.get("source_locator", {}).get("artifact_id") == artifact_id
                      and (ref.get("record_id") is None or row.get("id") == ref.get("record_id"))]
        if not candidates:
            diagnostics.append(_diag("PROJECT_REFERENCE_NOT_FOUND", label, ref=ref))
            return None
        if cross_range:
            candidates = [row for row in candidates if row.get("access", {}).get("shared_range") is True]
            if not candidates:
                diagnostics.append(_diag("PROJECT_REFERENCE_RANGE_MISMATCH", label,
                                         ref={"expected": segment_range, "actual": ref_range}))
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
            if row.get("source_locator", {}).get("owner_phase") != "P11" or row.get("source_locator", {}).get("owner_task") != "N2D-P11-T04":
                diagnostics.append(_diag("P11_STORYBOARD_OWNER_INVALID", "P12 requires the registered P11-T04 storyboard source"))
            storyboard_refs.append(row)
    if storyboard_refs:
        unique = {(r["id"], r["source_locator"]["artifact_id"], r["version"]["revision"]) for r in storyboard_refs}
        if len(unique) != 1:
            diagnostics.append(_diag("STORYBOARD_BOUNDARY_SOURCE_MISMATCH",
                                     "entry and exit state references must resolve to one P11 source"))
    storyboard = storyboard_refs[0] if storyboard_refs else None
    if storyboard is not None:
        propagate_index_diagnostics(storyboard, "P11 storyboard")
        indexed_scope = storyboard.get("scope", {})
        if any(indexed_scope.get(key) != scope.get(key) for key in ("project", "workline")):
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
        p11_scope = p11.get("scope", {})
        if any(p11_scope.get(key) != indexed_scope.get(key) for key in ("project", "workline")):
            diagnostics.append(_diag("P11_RECORD_SCOPE_MISMATCH",
                                     "P11 payload project/workline must match its indexed record scope"))
        p11_result = validate_storyboard(p11)
        if p11_result["status"] != "OK":
            for item in p11_result["diagnostics"]:
                diagnostics.append(_diag("UPSTREAM_STORYBOARD_" + item["code"],
                                         item.get("detail", "P11 structure invalid"), ref=item.get("ref")))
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
    if plan_row is not None:
        plan_scope = plan_row.get("scope", {})
        if (any(plan_scope.get(key) != scope.get(key) for key in ("project", "workline"))
                or plan_scope.get("range") not in (segment_range, "all")):
            diagnostics.append(_diag("REFERENCE_PLAN_SCOPE_MISMATCH", "P12 reference plan project/workline/range mismatch"))
        locator = plan_row.get("source_locator", {})
        valid_plan_owner = (
            locator.get("artifact_kind") == "reference_plan" and locator.get("owner_task") == "N2D-P12-T02"
        ) or (
            locator.get("artifact_kind") == "generation_segments" and locator.get("owner_task") == "N2D-P12-T03"
        )
        if locator.get("owner_phase") != "P12" or not valid_plan_owner:
            diagnostics.append(_diag("REFERENCE_PLAN_OWNER_INVALID",
                                     "P12 reference plan must come from a registered T02 reference-plan source or T03 generation-segment source"))

    asset_count = 0
    references = segment.get("reference_plan", [])
    if not isinstance(references, list):
        diagnostics.append(_diag("INVALID_REFERENCE_PLAN", "segment.reference_plan must be a list"))
        references = []
    for index, item in enumerate(references):
        if not isinstance(item, dict):
            continue
        row = resolve(item.get("ref"), f"reference_plan[{index}].ref", {"asset", "variant", "image_target"}, allow_shared=True)
        if row is not None:
            asset_count += 1
            propagate_index_diagnostics(row, "P10 referenced asset")

    errors = [item for item in diagnostics if item["severity"] == "error"]
    warnings = [item for item in diagnostics if item["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK", "diagnostics": diagnostics,
            "coverage": {"shots": len(segment.get("ordered_spans", [])) if isinstance(segment, dict) else 0,
                         "phases": sum(len(x.get("phase_refs", [])) for x in segment.get("ordered_spans", [])
                                       if isinstance(x, dict)) if isinstance(segment, dict) else 0,
                         "assets": asset_count}}


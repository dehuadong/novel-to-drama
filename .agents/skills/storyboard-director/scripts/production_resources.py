"""Resolve registered resources without guessing paths or anchors."""
import re
from production_state import Error as ConfigError, inside, read as read_json
from pathlib import Path
from production_runtime import repository_root, skill_root, skills_dir, resolve_skill_resource

ROOT = repository_root()
REGISTRY = skill_root() / "references"


def _collection_for(root):
    """Use a supplied fixture/project skill collection when present."""
    root = Path(root).resolve()
    if root == ROOT.resolve():
        return skills_dir()
    for candidate in (root / "skills", root / ".agents" / "skills"):
        if candidate.is_dir():
            return candidate.resolve()
    return skills_dir()


def _registry_path(root, filename):
    collection = _collection_for(root)
    owner = (collection / "storyboard-director").resolve()
    try:
        owner.relative_to(collection)
    except ValueError as exc:
        raise ConfigError("REGISTRY_PATH_ESCAPE", str(owner)) from exc
    target = (owner / "references" / filename).resolve()
    try:
        target.relative_to(owner)
    except ValueError as exc:
        raise ConfigError("REGISTRY_PATH_ESCAPE", filename) from exc
    return target


def index(root, filename, key):
    data = read_json(_registry_path(root, filename))
    if data.get("schema_version") != 1 or not isinstance(data.get(key), list):
        raise ConfigError("INVALID_REGISTRY", filename)
    result = {}
    for item in data[key]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ConfigError("INVALID_ENTRY", filename)
        if item["id"] in result:
            raise ConfigError("DUPLICATE_ID", item["id"])
        result[item["id"]] = item
    return result


def extract(text, anchor, include_nested_anchors=False, *, heading=None):
    lines = text.splitlines(keepends=True)
    visible = []
    fence = None
    for i, line in enumerate(lines):
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            token = match.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            visible.append(i)
    headings = [(i, len(re.match(r"^(#{1,6})\s", lines[i]).group(1)))
                for i in visible if re.match(r"^(#{1,6})\s", lines[i])]
    # Registered natural headings are exact, scoped to one file and never inferred
    # from the machine ID. Ignore examples in fenced blocks just as for legacy IDs.
    if heading is not None:
        hits = [(i, level) for i, level in headings if lines[i][level:].strip() == heading]
        if len(hits) != 1:
            raise ConfigError("ANCHOR_AMBIGUOUS" if hits else "ANCHOR_MISSING", anchor)
        start, level = hits[0]
        end = next((i for i, n in headings if i > start and n <= level), len(lines))
        return "".join(lines[start:end])
    # A stable ID may be carried by a Markdown heading (canonical since the C batch)
    # or by the legacy HTML comment (retained for parsing older documents).
    comment_pattern = re.compile(r"^\s*<!--\s*" + re.escape(anchor) + r"(?=\s|\||-->)")
    comment_hits = [i for i in visible if comment_pattern.search(lines[i])]
    token_pattern = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(anchor) + r"(?![A-Za-z0-9_-])")
    heading_hits = [(i, level) for i, level in headings
                    if re.match(re.escape(anchor) + r"(?=$|[｜|:：\s])", re.match(r"^#{1,6}\s+(.+?)\s*$", lines[i]).group(1))]
    if len(comment_hits) + len(heading_hits) != 1:
        raise ConfigError("ANCHOR_MISSING" if not comment_hits and not heading_hits else "ANCHOR_AMBIGUOUS", anchor)
    if heading_hits:
        # The stable ID lives in the heading itself: extract that section through
        # the next same/higher heading, then apply the existing nested-anchor stop.
        start, level = heading_hits[0]
        end = next((i for i, n in headings if i > start and n <= level), len(lines))
    else:
        pos = comment_hits[0]
        before = [(i, n) for i, n in headings if i < pos]
        after = [(i, n) for i, n in headings if i > pos]
        # Prefer the heading after the anchor when it is a child of the preceding
        # section heading. This supports anchor-before-heading task/module sections.
        anchor_id = re.search(r"<!--\s*([^\s|]+)", lines[pos]).group(1)
        heading_matches_anchor = bool(after) and anchor_id in lines[after[0][0]]
        use_after = bool(after) and (
            not before
            or heading_matches_anchor
            or any(line.strip() for line in lines[before[-1][0]+1:pos])
        )
        if use_after:
            start, level = pos, after[0][1]
            end = next((i for i, n in after[1:] if n <= level), len(lines))
        elif before:
            start, level = before[-1]
            end = next((i for i, n in after if n <= level), len(lines))
        elif after:
            start, level = pos, after[0][1]
            end = next((i for i, n in after[1:] if n <= level), len(lines))
        else:
            start, end = pos, len(lines)
    if include_nested_anchors:
        # Keep package-local templates/subanchors, but stop at the next
        # vertical task/module or horizontal P11 package task/module.
        ids = (r"N2D-(?:"
               r"ENTRY-P\d+(?:-(?:ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR))?"
               r"|P\d+-(?:T|M)\d+"
               r"|P11-(?:ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR)-(?:T|M)\d+"
               r")\b")
        next_anchor = re.compile(r"^\s*(?:<!--\s*" + ids + r"|#{1,6}\s+" + ids + r")")
    else:
        # Non-nested extraction stops at the next visible anchor, including
        # package-local subanchors, preserving the legacy false-mode behavior.
        ids = r"N2D-(?:ENTRY-P\d+(?:-(?:ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR))?|P\d+)\b"
        next_anchor = re.compile(r"^\s*(?:<!--\s*" + ids + r"|#{1,6}\s+" + ids + r")")
    later_anchors = [i for i in visible if i > (heading_hits[0][0] if heading_hits else comment_hits[0]) and next_anchor.search(lines[i])]
    if later_anchors:
        end = min(end, later_anchors[0])
    return "".join(lines[start:end])

def _read_resource(resource_id, root, entries):
    if resource_id not in entries:
        raise ConfigError("RESOURCE_NOT_FOUND", resource_id)
    entry = entries[resource_id]
    reference = entry["path"]
    parts = Path(reference).parts if isinstance(reference, str) else ()
    try:
        if len(parts) >= 2 and parts[1] in ("references", "scripts", "SKILL.md"):
            path = resolve_skill_resource(reference, collection=_collection_for(root))
        else:
            # Explicit registry-relative fixture/project resources remain supported.
            path = inside(root, reference)
    except (RuntimeError, ConfigError) as exc:
        raise ConfigError("RESOURCE_PATH_INVALID", str(exc)) from exc
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError("RESOURCE_UNREADABLE", str(path)) from exc
    if entry.get("anchor"):
        content = extract(content, entry["anchor"], entry.get("include_nested_anchors", False),
                          heading=entry.get("heading"))
    return {**entry, "content": content}


def dependency_order(ids, entries, missing, cycle):
    ordered, active, done = [], set(), set()
    def visit(key):
        if key in active:
            raise ConfigError(cycle, key)
        if key in done:
            return
        if key not in entries:
            raise ConfigError(missing, key)
        active.add(key)
        deps = entries[key].get("dependencies", [])
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ConfigError("INVALID_DEPENDENCIES", key)
        for dep in deps:
            visit(dep)
        active.remove(key)
        done.add(key)
        ordered.append(key)
    for key in ids:
        visit(key)
    return ordered


def _without_nested_templates(rows, task_id=None):
    """Compact only the delivered text. Selection and method evidence use the original rows."""
    parent_ids = {"n2d-p11-m07", "n2d-p11-m08"}
    if task_id in ("N2D-P11-BLOCK-T01", "N2D-P11-BLOCK-T02", "N2D-P11-BLOCK-T03"):
        parent_ids.add("n2d-p12-m06")
    parents = {r["id"]: r for r in rows if r["id"] in parent_ids}
    if not parents:
        return rows
    result = []
    for row in rows:
        key = row["id"]
        if key in ("n2d-p11-tpl-shot", "n2d-p11-tpl-state", "n2d-p11-tpl-space"):
            parent = parents.get("n2d-p11-m07")
        elif key == "n2d-p11-tpl-panel":
            parent = parents.get("n2d-p11-m08")
        elif key == "n2d-p12-tpl-boundary":
            parent = parents.get("n2d-p12-m06")
        else:
            parent = None
        # Both rows came from the same installation and registry snapshot.
        # Keep legacy layouts and never infer a child from the parent alone.
        if not parent:
            result.append(row)
            continue
        # The segment pair uses explicit anchors, not mapped natural headings.
        compatible = (parent.get("version") == row.get("version") if key == "n2d-p12-tpl-boundary"
                      else parent.get("heading") and row.get("heading"))
        if (compatible
                and parent["path"] == row["path"] and parent.get("version") and row.get("version")
                and row.get("anchor") == key.upper() and parent.get("anchor") == parent["id"].upper()
                and row["content"].partition("\n")[2].strip()
                and parent["content"].count(row["content"]) == 1):
            continue
        result.append(row)
    return result


def resource(resource_id, root=ROOT):
    entries = index(root, "resource-registry.json", "resources")
    order = dependency_order([resource_id], entries, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
    result = _read_resource(resource_id, root, entries)
    deps = [_read_resource(key, root, entries) for key in order[:-1]]
    result["resolved_dependencies"] = _without_nested_templates(deps)
    return result


def condition(rule, context):
    if isinstance(rule, dict) and rule.get("op") == "all":
        rules = rule.get("rules")
        if not isinstance(rules, list) or not rules:
            raise ConfigError("INVALID_CONDITION", str(rule))
        return all([condition(child, context) for child in rules])
    if not isinstance(rule, dict) or rule.get("op") not in {"exists", "eq", "in"}:
        raise ConfigError("INVALID_CONDITION", str(rule))
    key = rule.get("key")
    if not isinstance(key, str):
        raise ConfigError("INVALID_CONDITION", str(rule))
    if rule["op"] == "exists":
        return key in context
    if key not in context:
        if rule.get("optional") is True:
            return False
        raise ConfigError("NEEDS_DECISION", key)
    if rule["op"] == "eq":
        return context[key] == rule.get("value")
    values = rule.get("values")
    if not isinstance(values, list):
        raise ConfigError("INVALID_CONDITION", key)
    return context[key] in values


_MODEL_CAPABILITY_FIELDS = (
    "reference_types", "max_reference_counts", "max_duration_seconds",
    "max_total_references", "max_text_characters",
)
_MODEL_EVIDENCE_STATUSES = {
    "vendor_published", "user_confirmed", "user_provided_unverified",
    "derived", "unknown",
}


def _validate_capability_evidence(item):
    """Require explicit provenance for every registered video-model capability."""
    key = item.get("model_key")
    evidence = item.get("capability_evidence")
    if not isinstance(evidence, dict) or set(evidence) != set(_MODEL_CAPABILITY_FIELDS):
        raise ConfigError("INVALID_MODEL_EVIDENCE", key + ": capability_evidence fields")
    for field in _MODEL_CAPABILITY_FIELDS:
        record = evidence[field]
        if not isinstance(record, dict):
            raise ConfigError("INVALID_MODEL_EVIDENCE", key + "." + field)
        status = record.get("status")
        if not isinstance(status, str) or status not in _MODEL_EVIDENCE_STATUSES:
            raise ConfigError("INVALID_MODEL_EVIDENCE", key + "." + field + ".status")
        value = item.get(field)
        if status == "unknown":
            if value is not None:
                raise ConfigError("UNKNOWN_MODEL_CAPABILITY_HAS_VALUE", key + "." + field)
            if any(name in record for name in ("source_url", "recorded_on", "derived_from", "method")):
                raise ConfigError("INVALID_MODEL_EVIDENCE", key + "." + field + ": unknown has evidence claims")
            continue
        if value is None:
            raise ConfigError("MODEL_CAPABILITY_VALUE_MISSING", key + "." + field)
        if status == "vendor_published":
            url = record.get("source_url")
            if not isinstance(url, str) or not url.startswith(("https://", "http://")):
                raise ConfigError("MODEL_EVIDENCE_SOURCE_REQUIRED", key + "." + field)
            if not isinstance(record.get("recorded_on"), str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", record["recorded_on"]):
                raise ConfigError("MODEL_EVIDENCE_DATE_REQUIRED", key + "." + field)
        elif status in ("user_confirmed", "user_provided_unverified"):
            if not isinstance(record.get("recorded_on"), str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", record["recorded_on"]):
                raise ConfigError("MODEL_EVIDENCE_DATE_REQUIRED", key + "." + field)
            if not isinstance(record.get("note"), str) or not record["note"].strip():
                raise ConfigError("MODEL_EVIDENCE_NOTE_REQUIRED", key + "." + field)
        elif status == "derived":
            sources = record.get("derived_from")
            if (not isinstance(sources, list) or not sources
                    or any(not isinstance(source, str) or source not in _MODEL_CAPABILITY_FIELDS
                           and not any(source.startswith(field + ".") for field in _MODEL_CAPABILITY_FIELDS)
                           for source in sources)
                    or not isinstance(record.get("method"), str) or not record["method"].strip()):
                raise ConfigError("MODEL_DERIVATION_REQUIRED", key + "." + field)
    total = evidence["max_total_references"]
    if total.get("status") == "derived":
        sources = total.get("derived_from", [])
        if any(not source.startswith("max_reference_counts.") for source in sources):
            raise ConfigError("MODEL_DERIVATION_SOURCE_INVALID", key + ".max_total_references")
        if total.get("method") == "sum":
            counts = item.get("max_reference_counts")
            if not isinstance(counts, dict) or any(type(v) is not int for v in counts.values()):
                raise ConfigError("MODEL_DERIVATION_INPUT_INVALID", key + ".max_total_references")
            if item["max_total_references"] != sum(counts.values()):
                raise ConfigError("MODEL_DERIVATION_VALUE_MISMATCH", key + ".max_total_references")


def _video_models(root):
    """Validate the same registry for runtime lookup and publication."""
    data = read_json(_registry_path(root, "resource-registry.json"))
    models = {}
    for item in data.get("model_capabilities", []):
        if not isinstance(item, dict):
            raise ConfigError("INVALID_MODEL_REGISTRY", "expected object")
        model_key = item.get("model_key")
        if not isinstance(model_key, str) or not model_key.strip() or model_key in models:
            raise ConfigError("INVALID_MODEL_REGISTRY", str(model_key))
        _validate_capability_evidence(item)
        types = item.get("reference_types")
        counts = item.get("max_reference_counts")
        duration = item.get("max_duration_seconds")
        if types is None:
            if counts is not None:
                raise ConfigError("INVALID_MODEL_CAPABILITIES", model_key + ": unknown reference_types requires unknown counts")
        elif (not isinstance(types, list) or any(t not in ("image", "video", "audio") for t in types)
                or len(set(types)) != len(types)
                or (counts is not None and (
                    not isinstance(counts, dict) or set(counts) != set(types)
                    or any(v is not None and (type(v) is not int or v < 0) for v in counts.values())
                ))):
            raise ConfigError("INVALID_MODEL_CAPABILITIES", model_key)
        if duration is not None and (type(duration) is not int or duration <= 0):
            raise ConfigError("INVALID_MODEL_CAPABILITIES", model_key + ".max_duration_seconds")
        for field in ("max_total_references", "max_text_characters"):
            value = item.get(field)
            if value is not None and (type(value) is not int or value <= 0):
                raise ConfigError("INVALID_MODEL_CAPABILITIES", model_key + "." + field)
        models[model_key] = item
    return models


def model_capability(key, root=ROOT):
    return _video_models(root).get(key)


def model_capacity_table(root=ROOT):
    """Publish from structured evidence. Runtime lookup never parses Markdown."""
    rows = ["|模型键与名称|参考类型|分类上限（份）|综合（份）|单段（秒 / 毫秒）|完整正文（字符）|",
            "|---|---|---|---|---|---|"]
    for key, caps in _video_models(root).items():
        evidence = caps["capability_evidence"]

        def cell(field, display):
            source = evidence[field]
            tag = source["status"]
            if "recorded_on" in source:
                tag += " " + source["recorded_on"]
            if tag == "derived":
                tag += " " + source["method"]
            return ("未知" if caps.get(field) is None else str(display)) + " · " + tag

        types = caps.get("reference_types") or []
        counts = caps.get("max_reference_counts") or {}
        seconds = caps.get("max_duration_seconds")
        fields = [f"{key} · {caps['model']}", cell("reference_types", "、".join(types)),
                  cell("max_reference_counts", "、".join(f"{k} {counts[k] if counts.get(k) is not None else '未知'}" for k in types)),
                  cell("max_total_references", caps.get("max_total_references")),
                  cell("max_duration_seconds", f"{seconds} / {seconds * 1000}" if seconds is not None else None),
                  cell("max_text_characters", caps.get("max_text_characters"))]
        rows.append("|" + "|".join(fields) + "|")
    return "\n".join(rows)

def resolve_video_model(explicit_key=None, *, explicit_source="task_explicit", project_config=None,
                        root=ROOT):
    """Resolve references only; capability values remain in the registered model record."""
    sources = []
    if project_config is not None:
        spec = project_config["production_spec"]
        if "video_model" in spec:
            reference = spec["video_model"]
            if (not isinstance(reference, dict)
                    or not {"model_key", "source"} <= set(reference)
                    or set(reference) - {"model_key", "source", "decision_id", "policy_ref", "authorization_id"}
                    or not isinstance(reference["model_key"], str) or not reference["model_key"].strip()
                    or reference["source"] not in ("confirmed", "default_execution_path")
                    or any(not isinstance(reference[k], str) or not reference[k].strip()
                           for k in ("decision_id", "policy_ref", "authorization_id") if k in reference)):
                raise ConfigError("INVALID_PROJECT_VIDEO_MODEL", "production_spec.video_model")
            sources.append({"source": "project_" + reference["source"], "key": reference["model_key"],
                            **{k: reference[k] for k in ("policy_ref", "authorization_id") if k in reference}})
    if explicit_key is not None:
        if not isinstance(explicit_key, str) or not explicit_key.strip():
            raise ConfigError("INVALID_CONTEXT" if explicit_source == "task_explicit" else "INVALID_MODEL_KEY",
                              "model_adapter" if explicit_source == "task_explicit" else "segment.model_key")
        sources.append({"source": explicit_source, "key": explicit_key})
    if len({item["key"] for item in sources}) > 1:
        raise ConfigError("VIDEO_MODEL_CONFLICT", "; ".join(
            f'{item["source"]}: {item["key"]}' for item in sources))
    key = sources[0]["key"] if sources else None
    caps = model_capability(key, root) if key is not None else None
    return {"key": key, "capabilities": caps, "sources": sources,
            "status": "registered" if caps else "unregistered" if key else "unspecified"}


_VIDEO_REFERENCE_TYPES = ("image", "video", "audio")


def match_video_requirements(requirements, capabilities, *, source="task_context", model_key=None):
    """Match explicit requirements against the one registered capacity record.

    The result describes numerical compatibility, not verified media performance.
    Missing demand is not zero; only a complete count map yields an exact total.
    """
    if not isinstance(requirements, dict) or set(requirements) - {
            "planned_generation_duration_ms", "reference_types", "reference_counts", "total_references", "prompt_characters"}:
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "expected supported requirement fields")
    for field in ("planned_generation_duration_ms", "total_references", "prompt_characters"):
        value = requirements.get(field)
        minimum = 1 if field == "planned_generation_duration_ms" else 0
        if value is not None and (type(value) is not int or value < minimum):
            raise ConfigError("INVALID_VIDEO_REQUIREMENTS", field)
    counts = requirements.get("reference_counts")
    if counts is None:
        counts = {}
    if not isinstance(counts, dict) or set(counts) - set(_VIDEO_REFERENCE_TYPES):
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "reference_counts")
    if any(v is not None and (type(v) is not int or v < 0) for v in counts.values()):
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "reference_counts")
    requested_types = requirements.get("reference_types")
    if requested_types is None:
        requested_types = []
    if (not isinstance(requested_types, list) or
            any(kind not in _VIDEO_REFERENCE_TYPES for kind in requested_types) or
            len(set(requested_types)) != len(requested_types) or
            any(counts.get(kind) == 0 for kind in requested_types)):
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "reference_types conflicts with reference_counts")
    known_count = sum(v for v in counts.values() if v is not None)
    complete_counts = all(counts.get(kind) is not None for kind in _VIDEO_REFERENCE_TYPES)
    total = requirements.get("total_references")
    total_source = source
    minimum_total = known_count + sum(counts.get(kind) is None for kind in requested_types)
    if total is not None and (total < minimum_total or complete_counts and total != known_count):
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "total_references conflicts with reference_counts")
    if total is None and complete_counts:
        total, total_source = known_count, source + "_count_sum"

    registered = capabilities is not None
    caps = capabilities or {}
    evidence = caps.get("capability_evidence", {})
    checks, diagnostics = [], []

    def diag(code, detail, severity):
        item = {"code": code, "detail": detail, "severity": severity}
        if item not in diagnostics:
            diagnostics.append(item)

    def row(field, requirement, limit, status, reason, *, origin=source, media_type=None,
            requirement_unit=None, limit_unit=None):
        # A missing numeric value is unknown even when a partial registration has
        # evidence for other values in the same field.
        record = evidence.get(field, {})
        item = {"field": field, "requirement": requirement, "limit": limit,
                "requirement_source": origin, "status": status, "reason": reason,
                "evidence_status": record.get("status", "unknown") if limit is not None else "unknown",
                "evidence": record if limit is not None or record.get("status") == "unknown" else {}}
        if media_type is not None:
            item["media_type"] = media_type
        if requirement_unit is not None:
            item["requirement_unit"] = requirement_unit
        if limit_unit is not None:
            item["limit_unit"] = limit_unit
        checks.append(item)

    def bound(field, required, limit, unknown_code, unknown_detail, exceeded_code, exceeded_detail,
              *, scale=1, origin=source, media_type=None, requirement_unit=None, limit_unit=None):
        if required is None:
            status, reason = "not_evaluated", "REQUIREMENT_UNSPECIFIED"
        elif required == 0 and field in ("max_reference_counts", "max_total_references"):
            status, reason = "not_applicable", "NO_REFERENCE_DEMAND"
        elif limit is None:
            status, reason = "unknown", unknown_code if registered else "MODEL_CAPACITY_UNCONFIRMED"
            if registered:
                diag(unknown_code, unknown_detail, "warning")
        elif required > limit * scale:
            status, reason = "exceeded", exceeded_code
            diag(exceeded_code, exceeded_detail, "error")
        else:
            status, reason = "satisfied", "WITHIN_REGISTERED_LIMIT"
        row(field, required, limit, status, reason, origin=origin, media_type=media_type,
            requirement_unit=requirement_unit, limit_unit=limit_unit)

    duration = requirements.get("planned_generation_duration_ms")
    duration_limit = caps.get("max_duration_seconds")
    bound("max_duration_seconds", duration, duration_limit,
          "MODEL_DURATION_LIMIT_UNKNOWN", "duration limit unknown",
          "MODEL_DURATION_EXCEEDED", str(duration_limit), scale=1000,
          requirement_unit="ms", limit_unit="seconds")
    # Preserve the existing segment warning when the registered duration limit
    # is absent, including a segment whose own duration is still unspecified.
    if source == "segment_plan" and registered and duration_limit is None:
        diag("MODEL_DURATION_LIMIT_UNKNOWN", "duration limit unknown", "warning")

    total_limit = caps.get("max_total_references")
    if total is None and total_limit is not None and minimum_total > total_limit:
        # Even if the exact total is unknown, a known subtotal can prove overflow.
        total, total_source = minimum_total, source + "_known_lower_bound"
    bound("max_total_references", total, total_limit,
          "MODEL_TOTAL_REFERENCE_LIMIT_UNKNOWN", "total reference limit unknown",
          "MODEL_TOTAL_REFERENCES_EXCEEDED", str(total_limit), origin=total_source,
          requirement_unit="references", limit_unit="references")
    if total is None and minimum_total and registered and total_limit is None:
        diag("MODEL_TOTAL_REFERENCE_LIMIT_UNKNOWN", "total reference limit unknown", "warning")

    supported = caps.get("reference_types")
    per_type = caps.get("max_reference_counts")
    for kind in _VIDEO_REFERENCE_TYPES:
        count = counts.get(kind)
        maximum = per_type.get(kind) if isinstance(per_type, dict) else None
        demanded = kind in requested_types or (count is not None and count > 0)
        if count is None and not demanded:
            type_status, type_reason = "not_evaluated", "REQUIREMENT_UNSPECIFIED"
        elif count == 0:
            type_status, type_reason = "not_applicable", "NO_REFERENCE_DEMAND"
        elif supported is None:
            type_status, type_reason = "unknown", ("MODEL_REFERENCE_TYPES_UNKNOWN" if registered
                                                  else "MODEL_CAPACITY_UNCONFIRMED")
            if registered:
                diag("MODEL_REFERENCE_TYPES_UNKNOWN", "supported reference types unknown", "warning")
        elif kind not in supported:
            type_status, type_reason = "unsupported", "MODEL_REFERENCE_TYPE_UNSUPPORTED"
            diag(type_reason, kind, "error")
        else:
            type_status, type_reason = "satisfied", "REGISTERED_TYPE_SUPPORTED"
        row("reference_types", kind if demanded else None, supported, type_status, type_reason, media_type=kind)
        if count and type_status in ("unknown", "unsupported"):
            row("max_reference_counts", count, maximum,
                "unknown" if type_status == "unknown" else "not_evaluated", type_reason,
                media_type=kind, requirement_unit="references", limit_unit="references")
        else:
            bound("max_reference_counts", count, maximum,
                  "MODEL_REFERENCE_LIMIT_UNKNOWN", kind,
                  "MODEL_REFERENCE_COUNT_EXCEEDED", f"{kind}: {count}/{maximum}",
                  media_type=kind, requirement_unit="references", limit_unit="references")

    characters = requirements.get("prompt_characters")
    text_limit = caps.get("max_text_characters")
    bound("max_text_characters", characters, text_limit,
          "MODEL_TEXT_LIMIT_UNKNOWN", "text character limit unconfirmed",
          "MODEL_TEXT_LIMIT_EXCEEDED", f"{characters}/{text_limit}",
          origin="compiled_text" if source == "segment_plan" and characters is not None else
                 "task_context_estimate" if source == "task_context" else source,
          requirement_unit="characters", limit_unit="characters")

    states = {item["status"] for item in checks}
    if not registered and (source == "segment_plan" or "unknown" in states):
        diag("MODEL_CAPACITY_UNCONFIRMED", "model capacity not registered" if model_key
             else "model selection missing", "warning")
    if states & {"exceeded", "unsupported"}:
        status = "unmet"
    elif "unknown" in states:
        status = "unknown"
    elif states <= {"not_evaluated", "not_applicable"}:
        status = "not_evaluated"
    elif "not_evaluated" in states:
        status = "partial"
    else:
        status = "satisfied"
    return {"status": status, "model_key": model_key or caps.get("model_key"),
            "model_status": "registered" if registered else "unregistered" if model_key else "unspecified",
            "checks": checks, "diagnostics": diagnostics}


def confirmed_adapter(project, decisions, state, workline, unit, root=ROOT, explicit_key=None):
    from production_decisions import execution_decision
    from production_state import _snapshot
    ref, decision = execution_decision(project, decisions, state, workline, unit)
    key = ref["model_key"]
    if explicit_key is not None and key != explicit_key:
        raise ConfigError("VIDEO_MODEL_CONFLICT", f"{unit}: {explicit_key} / {key}")
    caps = model_capability(key, root)
    mode = (caps or {}).get("execution_modes", {}).get(ref["mode"])
    missing = []
    if caps:
        for field in _MODEL_CAPABILITY_FIELDS:
            status = caps["capability_evidence"][field]["status"]
            if caps.get(field) is None or status not in ("vendor_published", "user_confirmed", "derived"):
                missing.append(field)
        if any(v is None for v in (caps.get("max_reference_counts") or {}).values()):
            missing.append("max_reference_counts")
    if not mode or not mode.get("version"):
        missing.append("mode")
    elif project["production_spec"].get("aspect_ratio") not in mode.get("aspect_ratios", []):
        missing.append("aspect_ratio")
    if missing:
        raise ConfigError("NEEDS_DECISION", "video_model: 未核 " + key + " / " + ", ".join(missing),
                          diagnostic=dict(field="video_model", actual=ref, limit=missing, evidence=unit,
                                          reason="必要能力未核，不自动改选模型"))
    return dict(key=key, status="registered", capabilities=caps, video_model=ref, mode=ref["mode"],
                adapter_revision=_snapshot([caps, mode]), decision_revision=decision["revision"],
                sources=[dict(source="user", decision_id=ref["decision_id"], scope=decision["scope"])])


def check_execution_features(selection, features):
    mode = selection["capabilities"]["execution_modes"][selection["mode"]]
    if not isinstance(features, dict) or any(k not in ("first_frame","last_frame","extension","sound")
                                            or type(v) is not bool for k,v in features.items()):
        raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "execution_features")
    for key, needed in features.items():
        if needed and mode.get(key) is not True:
            raise ConfigError("NEEDS_DECISION", "video_model: 未核 " + key,
                              diagnostic=dict(field=key, actual=mode.get(key), limit=True, evidence=selection["video_model"]))


def resolve_execution_model(project_config, decisions, state, workline, *, explicit_key=None,
                            explicit_source="task_explicit", root=ROOT, unit=None):
    """Bind project execution once for tasks, registered segments and stage checks."""
    from production_decisions import require_video_model_decision, director_contract
    if director_contract(project_config):
        return confirmed_adapter(project_config, decisions, state, workline, unit, root, explicit_key)
    selection = resolve_video_model(explicit_key, explicit_source=explicit_source,
                                    project_config=project_config, root=root)
    if project_config is not None:
        reference = project_config["production_spec"].get("video_model")
        if reference is not None:
            require_video_model_decision(project_config, decisions, workline=workline, state=state)
        # Standalone segment diagnostics predate project authorization. They
        # cannot override a configured project or bypass a removed reference.
        elif (explicit_source != "segment_explicit"
              or any(d.get("key") in ("authorization", "video_model") for d in decisions or [])):
            raise ConfigError("NEEDS_DECISION", "video_model: restore the authorized project model reference")
    return selection


def resolve_video_payload(payload, *, project_config=None, decisions=None, state=None, workline=None):
    """Inherit a model into an ephemeral segment, never into the caller's source data."""
    segment = payload.get("segment")
    if not isinstance(segment, dict):
        return payload, None  # The video validator owns malformed segment diagnostics.
    if "model_key" in segment and segment["model_key"] is None:
        raise ConfigError("INVALID_MODEL_KEY", "segment.model_key")
    from production_decisions import director_contract
    if not director_contract(project_config) and any(k in segment for k in ("director_segment_ref","planning_contract")):
        raise ConfigError("NEEDS_DECISION", "video_model: 新版执行须配置工作线与决定")
    if not isinstance(segment.get("director_segment_ref", {}), dict):
        raise ConfigError("BOARD_PLAN_MISMATCH", "director_segment_ref")
    selection = resolve_execution_model(project_config, decisions, state, workline,
                                        unit=(segment.get("director_segment_ref") or {}).get("unit"),
                                        explicit_key=segment.get("model_key"), explicit_source="segment_explicit")
    if director_contract(project_config):
        from production_video import validate_execution_reference
        validate_execution_reference(segment, selection)
    if selection["key"] is not None:
        payload = {**payload, "segment": {**segment, "model_key": selection["key"]}}
    # Compiled/checked delivery metadata needs provenance, not a second stored capability record.
    return payload, {k: v for k, v in selection.items() if k != "capabilities"}


def _capacity_review_resources(match):
    """Load existing review methods from observed match rows; never choose an adjustment."""
    methods = {
        "max_duration_seconds": "n2d-p12-m02",
        "reference_types": "n2d-p12-m03",
        "max_reference_counts": "n2d-p12-m03",
        "max_total_references": "n2d-p12-m03",
        "max_text_characters": "n2d-p12-m05",
    }
    resources = []
    for row in match["checks"]:
        if row["status"] in ("exceeded", "unsupported"):
            resources.extend(("n2d-p12-m01", methods[row["field"]], "n2d-p12-m08"))
        elif row["status"] == "unknown":
            # Read the evidence/assumption contract, not a presumed repair method.
            resources.append("n2d-p12-m01")
    return list(dict.fromkeys(resources))


def task(task_id, root=ROOT, context=None, *, project_config=None, decisions=None, decision_scope=None, state=None):
    result = _selected_task(task_id, root, context, project_config=project_config,
                            decisions=decisions, decision_scope=decision_scope, state=state)
    result["resources"] = _without_nested_templates(result["resources"], task_id)
    return result


def _selected_task(task_id, root, context, *, project_config, decisions, decision_scope, state):
    entries = index(root, "task-definitions.json", "tasks")
    if task_id not in entries:
        if isinstance(task_id, str) and task_id.endswith("#N2D-P10-T01") and "N2D-P10-T01" in entries:
            raise ConfigError("TASK_NOT_FOUND", task_id, diagnostic={
                "field": "task_id", "actual": task_id, "limit": "N2D-P10-T01",
                "evidence": {"task_id": "N2D-P10-T01", "supplied": task_id}})
        raise ConfigError("TASK_NOT_FOUND", task_id)
    entry = entries[task_id]
    context = {} if context is None else context
    if not isinstance(context, dict):
        raise ConfigError("INVALID_CONTEXT", "expected object")
    if task_id == "N2D-P14-T03":
        context = {"review_target": "all", **context}
    def rule_keys(rule):
        if isinstance(rule, dict) and rule.get("op") == "all":
            return {key for child in rule.get("rules", []) for key in rule_keys(child)}
        return {rule.get("key")} if isinstance(rule, dict) and isinstance(rule.get("key"), str) else set()
    from production_decisions import director_contract, storyboard_extras
    if director_contract(project_config):
        for key, registered in entries.items():
            if "director_dependencies" in registered:
                entries[key] = dict(registered, dependencies=registered["director_dependencies"])
        entry = entries[task_id]
        if "director_boundary_resource" in entry:
            source = dict(op="eq", key="segment_boundary", value=True, optional=True)
            mapped = dict(op="all", rules=[source, dict(source, key="downstream_mapping")])
            rules = [dict(r, condition=mapped) if r["condition"] == source and r["resource_id"].startswith("n2d-p12-") else r
                     for r in entry["conditional_resources"]]
            rules.append(dict(resource_id=entry["director_boundary_resource"], condition=source))
            entry = dict(entry, conditional_resources=rules,
                         optional_context_choices={**entry.get("optional_context_choices", {}),
                                                   "downstream_mapping": [True, False]})
            if context.get("downstream_mapping") and not context.get("segment_boundary"):
                raise ConfigError("INVALID_TASK_CONTEXT", "downstream_mapping requires segment_boundary")
    director = entry.get("director_previs_resources") and director_contract(project_config)
    if director:
        scope = decision_scope or {}
        unit = scope.get("unit") or context.get("unit")
        scene = context.get("scene")
        if (scope.get("unit") and context.get("unit", unit) != unit) or (scene and not unit):
            raise ConfigError("INVALID_TASK_CONTEXT", "unit/scene")
        from production_records import UNIT, SCENE
        for axis, pattern in (("unit", UNIT), ("scene", SCENE)):
            if axis in context and (not isinstance(context[axis], str) or not re.fullmatch(pattern, context[axis])):
                raise ConfigError("INVALID_TASK_CONTEXT", axis)
        current = dict(state or {})
        if decisions is not None:
            current["decisions"] = decisions
        extras = storyboard_extras(project_config, current, scope.get("workline"), unit, scene)
        kinds = {k for grant in extras["grants"] for k in grant["selections"]}
        required = [key for key in entry["required_resources"] if key != "n2d-p11-board-scope"]
        required.extend(resource for k, resource in entry["director_previs_resources"].items() if k == "default" or k in kinds)
        entry = dict(entry, required_resources=required, context_choices={}, storyboard_extras=extras,
                     conditional_resources=[r for r in entry["conditional_resources"]
                                            if r["resource_id"] != "n2d-p11-m08"])
    known_context = (set(entry.get("context_choices", {})) | set(entry.get("optional_context_choices", {}))
                     | {"model_adapter", "video_requirements"})
    for item in entry.get("conditional_resources", []):
        known_context |= rule_keys(item.get("condition"))
    if director:
        known_context.update(("unit", "scene"))
    scoped_video = director_contract(project_config) and entry["phase"] == "P12"
    unit = (decision_scope or {}).get("unit")
    if scoped_video:
        from production_records import UNIT
        known_context.add("unit")
        if task_id == "N2D-P12-T01":
            known_context.update(("execution_boundary","execution_features","capacity_reviews"))
        if unit and context.get("unit",unit) != unit:
            raise ConfigError("INVALID_TASK_CONTEXT","unit")
        unit = unit or context.get("unit")
        if unit is not None and (not isinstance(unit,str) or not re.fullmatch(UNIT,unit)):
            raise ConfigError("INVALID_TASK_CONTEXT","unit")
    unknown_context = sorted(set(context) - known_context)
    if unknown_context:
        raise ConfigError("INVALID_TASK_CONTEXT", ", ".join(unknown_context))
    if not director and task_id in ("N2D-P11-T04", "N2D-P11-T05") and "storyboard_artifact" not in context and project_config:
        from production_decisions import board_scope
        scope = decision_scope or {}
        choice = board_scope(project_config, dict(state or {}, decisions=decisions or []),
                             scope.get("workline"), scope.get("unit"), scope.get("segment"))
        if choice["status"] == "READY":
            context = dict(context, storyboard_artifact=choice["panel_methods"])
    for key, choices in entry.get("context_choices", {}).items():
        if key in context and any(type(context[key]) is type(choice) and context[key] == choice for choice in choices):
            continue
        if ((task_id == "N2D-P10-T01" and key == "continuity_review")
                or task_id in ("N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05")):
            missing = key not in context
            evidence = {"task_id": task_id, "key": key}
            if missing and key in ("standing_white", "empty_white"):
                evidence["missing"] = key
            raise ConfigError("CONTEXT_REQUIRED" if missing else "INVALID_CONTEXT", key, diagnostic={
                "field": "context." + key, "actual": context.get(key), "limit": choices,
                "actual_status": "missing" if missing else "reported",
                "evidence": evidence})
        if key not in context:
            # Only explicitly reserved user choices keep the user-decision state.
            if key == "storyboard_artifact":
                raise ConfigError("NEEDS_DECISION", key)
            raise ConfigError("CONTEXT_REQUIRED", key)
        raise ConfigError("INVALID_CONTEXT", key)
    for key, choices in entry.get("optional_context_choices", {}).items():
        if key in context and not any(type(context[key]) is type(choice) and context[key] == choice for choice in choices):
            raise ConfigError("INVALID_CONTEXT", key)
    # The CLI always supplies a decision list (possibly empty), so this also
    # covers invocations without a project config: a direct boolean in
    # --context is never sufficient user-confirmation evidence.
    if not director and task_id == "N2D-P11-T04" and (project_config is not None or decisions is not None or decision_scope is not None):
        from production_decisions import decision_for, panel_methods, phase_scope, standalone_storyboard_scope
        if project_config is not None:
            scope_filter = phase_scope(project_config, state or {}, "P11", (decision_scope or {}).get("workline"))
        else:
            scope_filter = decision_scope or standalone_storyboard_scope(decisions or [])
        decision = decision_for(decisions or [], "storyboard_artifact", scope_filter)
        if project_config and (decision_scope or {}).get("unit"):
            from production_decisions import board_scope
            resolved = board_scope(project_config, dict(state or {}, decisions=decisions or []),
                                   decision_scope.get("workline"), decision_scope["unit"], decision_scope.get("segment"))
            decision = next((d for d in decisions or [] if d["decision_id"] == resolved["decision_id"]), None)
        value = decision.get("value") if decision is not None else None
        choice = panel_methods(value)
        if decision is None or choice is not context.get("storyboard_artifact"):
            raise ConfigError("NEEDS_DECISION", "storyboard_artifact: recorded source=user decision required")
    if task_id in {"N2D-P10-T03", "N2D-P10-T05"} and context.get("character_board") == "char-8":
        if context.get("identity_master_state") not in ("existing", "planned"):
            raise ConfigError("NEEDS_DECISION", "identity_master_state")
    if (task_id in {"N2D-P10-T04", "N2D-P10-T05"} and context.get("scene_fused")
            and (context.get("empty_white") or context.get("standing_white"))):
        raise ConfigError("INVALID_CONTEXT", "scene_fused: 请分开装配实景与独立白模")
    optional_unknown = sorted(key for key in entry.get("optional_context_choices", {}) if key not in context)
    context_evaluations = [{"key": key, "status": "provided" if key in context else "unknown",
                            "value": context.get(key)} for key in entry.get("optional_context_choices", {})]
    context_warnings = [{"code": "OPTIONAL_CONTEXT_UNKNOWN", "key": key,
                         "detail": "not supplied; related conditional resources were not loaded; only explicit false means no"}
                        for key in optional_unknown]
    selected = list(entry["required_resources"])
    for item in entry.get("conditional_resources", []):
        if condition(item["condition"], context or {}):
            selected.append(item["resource_id"])
    order = dependency_order([task_id], entries, "TASK_DEPENDENCY_MISSING", "TASK_DEPENDENCY_CYCLE")
    registry = index(root, "resource-registry.json", "resources")
    model_result = {}
    video_review = (task_id == "N2D-P14-T03" and context["review_target"] in ("video", "all")
                    and (project_config is not None and "P12" in project_config["scope"]["enabled_phases"]
                         or "model_adapter" in context or context["review_target"] == "video"))
    if scoped_video and task_id == "N2D-P12-T01":
        from production_decisions import execution_decision
        try:
            execution_decision(project_config,decisions,state,(decision_scope or {}).get("workline"),unit)
        except ConfigError as exc:
            if exc.code != "NEEDS_DECISION":
                raise
            guide = entry["confirmation_resource"]
            return {**entry, "resolve_model_adapter":False, "status":"NEEDS_DECISION",
                    "required_resources":[guide], "conditional_resources":[], "dependency_order":order[:-1],
                    "warnings":context_warnings, "context_evaluations":context_evaluations,
                    "confirmation":dict(exc.diagnostic, models=list(_video_models(root))),
                    "resources":[_read_resource(guide,root,registry)]}
        if type(context.get("execution_boundary", False)) is not bool:
            raise ConfigError("INVALID_VIDEO_REQUIREMENTS", "execution_boundary")
        if context.get("execution_boundary") or context.get("capacity_reviews"):
            selected.append(entry["execution_boundary_resource"])
    if entry.get("resolve_model_adapter") or video_review or scoped_video:
        selection = resolve_execution_model(project_config, decisions, state,
                                            (decision_scope or {}).get("workline"),
                                            explicit_key=context.get("model_adapter"), root=root, unit=unit)
        if scoped_video:
            check_execution_features(selection,context.get("execution_features",{}))
        if selection["status"] != "registered":
            raise ConfigError("NEEDS_DECISION", "video_model: verify the authorized model and its registration")
        model_result["adapter_selection"] = selection
        model_result["capacity_match"] = match_video_requirements(
            context.get("video_requirements", {}), selection["capabilities"], model_key=selection["key"])
        if entry["phase"] == "P12":
            # A newly observed deficit is a resource-loading fact, not permission
            # to execute another task or change the supplied plan/context.
            selected.extend(_capacity_review_resources(model_result["capacity_match"]))
    resources = dependency_order(selected, registry, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
    try:
        loaded = [_read_resource(r, root, registry) for r in resources]
    except ConfigError as exc:
        if entry["phase"] != "P14":
            raise
        raise ConfigError(exc.code, f"{task_id} / {exc}") from exc
    # A formal review still owns its evidence source. Only omit the duplicate
    # payload when the same installation returned the complete enclosing section.
    contract = "n2d-p11-professional-review-contract"
    evidence = "n2d-p11-professional-review-evidence"
    if contract in resources and evidence in resources:
        parent = loaded[resources.index(contract)]
        child = loaded[resources.index(evidence)]
        if (parent.get("heading") and child.get("heading") and parent["path"] == child["path"]
                and child["content"].partition("\n")[2].strip()
                and parent["content"].endswith(child["content"])):
            loaded.remove(child)
    return {**entry, **model_result,
            "dependency_order": order[:-1],
            "context_evaluations": context_evaluations,
            "warnings": context_warnings,
            "resources": loaded}


def authority_method(tasks, registry, owner, tid, path, anchor, *, root, contexts=(),
                     project=None, state=None, workline=None):
    """Resolve one claim against the installed task, never a global union of anchors."""
    if tid not in tasks:
        raise ConfigError("TASK_NOT_FOUND", "unknown task " + tid)
    entry = tasks[tid]
    from production_decisions import director_contract
    if (entry.get("director_previs_resources") or entry.get("director_boundary_resource")) and director_contract(project):
        entry = _selected_task(tid, root, {}, project_config=project, state=state,
                               decisions=(state or {}).get("decisions", []), decision_scope={"workline": workline})
    required = entry["required_resources"]
    origins = [key for key in required if registry[key].get("anchor") == tid]
    if len(origins) != 1 or registry[origins[0]]["path"] != owner + "/SKILL.md":
        raise ConfigError("TASK_OWNER_MISMATCH", entry["entry"] + " / " + owner)
    dependency_order([tid], tasks, "TASK_DEPENDENCY_MISSING", "TASK_DEPENDENCY_CYCLE")
    origin = registry[origins[0]]
    _read_resource(origins[0], root, registry)
    if "heading" in origin:
        # The entry and the task can select different sections in the same file.
        owners = [key for key, item in registry.items()
                  if item.get("anchor") == entry["entry"] and item["path"] == origin["path"]]
        if len(owners) != 1:
            raise ConfigError("TASK_OWNER_MISMATCH", entry["entry"])
        _read_resource(owners[0], root, registry)
    else:
        _read_resource("entry", root, {"entry": dict(origin, anchor=entry["entry"])})
    # A whole P11 method keeps its registered identity without a heading ID.
    # Count both forms together so a conflicting explicit location fails closed.
    from production_state import HORIZONTAL_ID
    whole_method = (HORIZONTAL_ID.fullmatch(tid) and path.startswith(owner + "/references/")
                    and path.endswith(".md") and anchor.startswith(tid.rsplit("-", 1)[0] + "-"))
    keys = [key for key, item in registry.items()
            if item["path"] == path and item["kind"] == "markdown"
            and (item.get("anchor") == anchor or
                 (whole_method and "anchor" not in item and "heading" not in item and key.upper() == anchor))]
    if len(keys) != 1:
        raise ConfigError("METHOD_LOCATION_MISMATCH", path + "#" + anchor)
    key = keys[0]
    baseline = dependency_order(required, registry, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
    context = None
    if key in baseline:
        source = "required" if key in required else "dependency"
        method = _read_resource(key, root, registry)
    else:
        possible = required + [r["resource_id"] for r in entry.get("conditional_resources", [])]
        reachable = dependency_order(possible, registry, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
        if key not in reachable and not entry.get("resolve_model_adapter"):
            raise ConfigError("TASK_RESOURCE_MISMATCH", tid + " / " + key)
        if not contexts:
            raise ConfigError("CONTEXT_REQUIRED" if key in reachable else "TASK_RESOURCE_MISMATCH", tid + " / " + key)
        for context in contexts:
            assembled = _selected_task(tid, root=root, context=context, project_config=project, state=state,
                                       decisions=(state or {}).get("decisions", []), decision_scope={"workline": workline})
            method = next((r for r in assembled["resources"] if r["id"] == key), None)
            if method:
                source = "conditional" if any(r["resource_id"] == key for r in entry["conditional_resources"]) else "dependency"
                break
        else:
            raise ConfigError("CONDITION_NOT_MET" if key in reachable else "TASK_RESOURCE_MISMATCH", tid + " / " + key)
    # A heading with no method body cannot serve as evidence.
    body = re.sub(r"<!--.*?-->", "", method["content"], flags=re.S)
    if not any(line.strip() and not line.lstrip().startswith("#") for line in body.splitlines()):
        raise ConfigError("EMPTY_METHOD", path + "#" + anchor)
    from production_state import _snapshot
    return dict(resource=key, source=source, context=context, revision=_snapshot(method["content"]),
                size=len(method["content"]), definition_version=entry["definition_version"])

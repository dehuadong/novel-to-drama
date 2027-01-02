"""P14 delivery coverage and derived text-package compiler.

The package is a view over explicit source references, not a second editable
fact store. It validates declared targets and batch order without inferring
creative completeness or media readiness.
"""
from production_state import ConfigError
import json

try:
    from production_gate_contract import contract_result
except ImportError:
    def contract_result(function):
        return function



STATUSES = ("planned", "reviewed", "accepted", "not_provided", "not_applicable")
REQUIRED_REF = ("scope", "artifact_id", "revision")


def _diagnostic(code, location, detail="", severity="error", **context):
    return {"code": code, "location": location, "detail": detail, "severity": severity, **context}


def _endpoints(left, right):
    return {side: node["record_id"] for side, node in (("left", left), ("right", right))
            if isinstance(node, dict) and isinstance(node.get("record_id"), str)}


def _valid_style_baseline(value):
    import re
    if not isinstance(value, dict) or set(value) != {"id", "version", "sha256", "branch", "hybrid_roles"}:
        return False
    if not all(isinstance(value[k], str) and value[k].strip() for k in ("id", "version", "sha256")):
        return False
    if not re.fullmatch(r"[0-9a-f]{64}", value["sha256"]):
        return False
    if value["branch"] is not None and value["branch"] not in ("live_action", "animation_2d", "animation_3d", "hybrid"):
        return False
    roles = value["hybrid_roles"]
    return roles is None or (isinstance(roles, dict) and set(roles) == {"character", "background"}
                             and all(isinstance(v, str) and v.strip() for v in roles.values()))


def _selector_exists(payload, selector):
    """Resolve a conservative JSON-pointer selector within a record payload."""
    if not isinstance(selector, str) or not selector.startswith("/") or selector == "/":
        return False
    current = payload
    for raw in selector[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif isinstance(current, list) and token.isdigit() and int(token) < len(current):
            current = current[int(token)]
        else:
            return False
    return True


BOUNDARY_JUDGMENTS = ("passed", "needs_review", "not_verified")
BOUNDARY_KINDS = ("same_shot_split", "hidden_seam", "reaction_cut", "scene_change", "episode_recap_then_scene", "hard_cut")


def _ref_piece(ref):
    return (json.dumps(ref.get("scope"), ensure_ascii=False, sort_keys=True), ref.get("artifact_id"), ref.get("record_id"), ref.get("revision"))


def _boundary_ref_ok(ref):
    return (isinstance(ref, dict) and isinstance(ref.get("scope"), dict)
            and all(isinstance(ref.get(k), str) and ref[k].strip() for k in ("artifact_id", "record_id", "revision")))


def _catalog_entry_for(ref, catalog, *, exact=True):
    ref_key = _ref_piece(ref)
    for entry in catalog:
        if not isinstance(entry, dict) or _ref_piece(entry)[:3] != ref_key[:3]:
            continue
        same_version = entry.get("revision") == ref.get("revision")
        if same_version == exact:
            return entry
    return None


def _entry_kind(entry):
    return entry.get("kind") or ((entry.get("payload") or {}).get("kind") if isinstance(entry.get("payload"), dict) else None)


@contract_result
def validate_continuity_review(review, catalog, scope):
    """Mechanical checks for an explicit, ordered pair review; not artistic judgement."""
    diagnostics = []
    if not isinstance(review, dict):
        return [_diagnostic("INVALID_CONTINUITY_REVIEW", "continuity_review")]
    order = review.get("ordered_nodes")
    pairs = review.get("pairs")
    if not isinstance(order, list) or not order or (
            len(order) == 1 and sum(_entry_kind(e) == "generation_segment" for e in catalog) != 1):
        diagnostics.append(_diagnostic("CONTINUITY_ORDER_REQUIRED", "continuity_review.ordered_nodes"))
        order = []
    if not isinstance(pairs, list):
        diagnostics.append(_diagnostic("INVALID_CONTINUITY_PAIRS", "continuity_review.pairs"))
        pairs = []

    def neighbors(index):
        start = max(0, index - 1)
        return _endpoints(order[start], order[start + 1] if len(order) > 1 else None)

    node_keys = []
    for index, node in enumerate(order):
        name = f"continuity_review.ordered_nodes[{index}]"
        if not _boundary_ref_ok(node):
            diagnostics.append(_diagnostic("BOUNDARY_ENDPOINT_MISSING", name, "canonical ref with record_id and revision required", **neighbors(index)))
            node_keys.append(None)
            continue
        node_keys.append(_ref_piece(node))
        entry = _catalog_entry_for(node, catalog)
        if entry is None:
            older = _catalog_entry_for(node, catalog, exact=False)
            code = "BOUNDARY_ENDPOINT_VERSION_MISMATCH" if older else "BOUNDARY_ENDPOINT_MISSING"
            diagnostics.append(_diagnostic(code, name, "from approved generation-segment order", **neighbors(index)))
        elif node.get("sha256", entry.get("sha256")) != entry.get("sha256"):
            diagnostics.append(_diagnostic("BOUNDARY_ENDPOINT_VERSION_MISMATCH", name, **neighbors(index)))
        elif _entry_kind(entry) != "generation_segment":
            diagnostics.append(_diagnostic("BOUNDARY_ENDPOINT_NOT_SEGMENT", name, str(_entry_kind(entry)), **neighbors(index)))
    valid_keys = [key for key in node_keys if key is not None]
    for index, node in enumerate(order):
        if _boundary_ref_ok(node) and node.get("scope") != scope:
            diagnostics.append(_diagnostic("BOUNDARY_SCOPE_MISMATCH", f"continuity_review.ordered_nodes[{index}]", **neighbors(index)))
    segment_keys = {_ref_piece(entry) for entry in catalog if _entry_kind(entry) == "generation_segment"}
    if segment_keys and set(valid_keys) != segment_keys:
        diagnostics.append(_diagnostic("BOUNDARY_NODE_COVERAGE", "continuity_review.ordered_nodes",
                                       "ordered_nodes must cover every generation segment in the package source catalog"))
    if len(set(valid_keys)) != len(valid_keys):
        diagnostics.append(_diagnostic("BOUNDARY_ORDER_DUPLICATE", "continuity_review.ordered_nodes"))
    # A malformed node is already an error. Never invent an edge across it.
    expected = dict.fromkeys((left, right) for left, right in zip(node_keys, node_keys[1:])
                             if left is not None and right is not None)
    seen, ids = {}, set()
    for index, pair in enumerate(pairs):
        loc = f"continuity_review.pairs[{index}]"
        if not isinstance(pair, dict):
            diagnostics.append(_diagnostic("INVALID_BOUNDARY_PAIR", loc))
            continue
        from_ref, to_ref = pair.get("from_ref"), pair.get("to_ref")

        def pair_error(code, location, detail=""):
            return _diagnostic(code, location, detail, **_endpoints(from_ref, to_ref))

        pair_id = pair.get("id")
        if not isinstance(pair_id, str) or not pair_id.strip() or pair_id in ids:
            diagnostics.append(pair_error("INVALID_BOUNDARY_PAIR", loc, "unique nonempty id required"))
        else:
            ids.add(pair_id)
        if not _boundary_ref_ok(from_ref) or not _boundary_ref_ok(to_ref):
            diagnostics.append(pair_error("BOUNDARY_ENDPOINT_MISSING", loc))
            continue
        key = (_ref_piece(from_ref), _ref_piece(to_ref))
        for field, endpoint in (("from_ref", from_ref), ("to_ref", to_ref)):
            bound = _catalog_entry_for(endpoint, catalog)
            if bound and endpoint.get("sha256", bound.get("sha256")) != bound.get("sha256"):
                diagnostics.append(pair_error("BOUNDARY_ENDPOINT_VERSION_MISMATCH", f"{loc}.{field}"))
            if (bound is None
                    and _catalog_entry_for(endpoint, catalog, exact=False) is not None):
                diagnostics.append(pair_error("BOUNDARY_ENDPOINT_VERSION_MISMATCH",
                                               f"{loc}.{field}", endpoint["record_id"]))
        seen[key] = seen.get(key, 0) + 1
        if key not in expected:
            diagnostics.append(pair_error("BOUNDARY_PAIR_NOT_ADJACENT", loc, f"{pair_id}: endpoints are not adjacent in approved order"))
        for field in ("exit", "entry", "text_evidence", "wiring_evidence"):
            if not isinstance(pair.get(field), str) or not pair[field].strip():
                diagnostics.append(pair_error("BOUNDARY_REVIEW_FIELD_MISSING", f"{loc}.{field}", str(pair_id)))
        allowed = pair.get("allowed_changes")
        if not isinstance(allowed, list) or any(not isinstance(x, str) or not x.strip() for x in allowed):
            diagnostics.append(pair_error("BOUNDARY_REVIEW_FIELD_MISSING", f"{loc}.allowed_changes", str(pair_id)))
        if pair.get("judgment") not in BOUNDARY_JUDGMENTS:
            diagnostics.append(pair_error("INVALID_BOUNDARY_JUDGMENT", f"{loc}.judgment", str(pair_id)))
        kinds = pair.get("kinds")
        if not isinstance(kinds, list) or not kinds or any(kind not in BOUNDARY_KINDS for kind in kinds) or len(set(kinds)) != len(kinds):
            diagnostics.append(pair_error("INVALID_BOUNDARY_KINDS", f"{loc}.kinds", str(pair_id)))
        bridge = pair.get("sound_bridge")
        if not isinstance(bridge, dict) or type(bridge.get("required")) is not bool:
            diagnostics.append(pair_error("BOUNDARY_SOUND_BRIDGE_STATE_INVALID", f"{loc}.sound_bridge", str(pair_id)))
        elif bridge["required"]:
            edit_ref = bridge.get("edit_link_ref")
            entry = _catalog_entry_for(edit_ref, catalog) if _boundary_ref_ok(edit_ref) else None
            if entry is None or _entry_kind(entry) != "edit_link":
                diagnostics.append(pair_error("BOUNDARY_SOUND_BRIDGE_BROKEN", f"{loc}.sound_bridge.edit_link_ref", str(pair_id)))
            else:
                payload = entry.get("payload") if isinstance(entry.get("payload"), dict) else {}
                if payload.get("from_span") != from_ref.get("record_id") or payload.get("to_span") != to_ref.get("record_id"):
                    diagnostics.append(pair_error("BOUNDARY_SOUND_BRIDGE_BROKEN", f"{loc}.sound_bridge.edit_link_ref", "edit_link endpoints differ from pair"))
                from production_audio import bridge_structure_errors
                # P13 also permits ordinary edits without a bridge and explicit hard cuts.
                actual = payload.get("bridge")
                if not isinstance(actual, dict) or actual.get("mode") == "hard_cut" or bridge_structure_errors(payload):
                    diagnostics.append(pair_error("BOUNDARY_SOUND_BRIDGE_BROKEN", f"{loc}.sound_bridge.edit_link_ref", str(pair_id)))
                elif (edit_ref.get("sha256", entry.get("sha256")) != entry.get("sha256")
                      or any(_ref_piece(actual[side]["segment_ref"]) != _ref_piece(endpoint)
                             for side, endpoint in (("from", from_ref), ("to", to_ref)))):
                    diagnostics.append(pair_error("BOUNDARY_SOUND_BRIDGE_BROKEN", f"{loc}.sound_bridge.edit_link_ref", str(pair_id)))
    for left, right in expected:
        count = seen.get((left, right), 0)
        if count != 1:
            code = "BOUNDARY_PAIR_MISSING" if not count else "BOUNDARY_PAIR_DUPLICATE"
            diagnostics.append(_diagnostic(code, "continuity_review.pairs", f"{left[2]} → {right[2]}",
                                           left=left[2], right=right[2]))
    return diagnostics

def registered_text(source, row, figure, extract, locate):
    """Use the single-record feed rules, including the nested voice evidence."""
    text = extract(source, row, figure)
    fields = {"voice_profile": ("description_locator", "lock_locator"),
              "utterance": ("performance_locator",), "soundscape": ("palette_locator",)}
    for field in fields.get(row["kind"], ()):
        locate(source, row["payload"][field])
    if row["source_locator"]["locator"]["block"] == 0 and not text.partition("\n")[2].strip():
        raise ConfigError("P14_EMPTY_SOURCE_SECTION", row["id"])
    return text


def _unit_exclusion(row, unit, mapping, enabled):
    """Paths here already passed the schema-2 layout and scene mapping checks."""
    loc, kind = row["source_locator"], row["kind"]
    phase = loc["record_path"].split("/")[2]
    if phase not in enabled:
        return "disabled_phase"
    if phase == "P10" and kind in ("image_target", "asset", "variant"):
        if unit not in row["payload"].get("unit_ids", [unit]):
            return "other_unit"
    elif phase == "P11" and mapping is not None:
        if loc["path"].split("/")[2] != unit:
            return "other_unit"
    elif phase in ("P12", "P13") and kind not in ("voice_profile", "soundscape"):
        if not loc["path"].split("/")[-1].startswith(unit + "-"):
            return "other_unit"
    return None


def registered_coverage(manifest, rows, enabled, closure):
    """Compare the frozen target map with the independent, authorized project index."""
    scope = manifest["scope"]
    line = scope["workline"]
    payload = manifest["payload"]
    units = payload["unit_ids"]
    inventory = next((r["payload"] for r in rows
                      if r["scope"] == scope and r["kind"] == "inventory"), {})
    known = inventory.get("unit_ids", [])
    if (len(units) != 1 or not isinstance(units[0], str) or not units[0]
            or (known and units[0] not in known)):
        raise ConfigError("P14_DELIVERY_UNIT_MISMATCH", str(units))
    unit = units[0]
    mapping = inventory.get("scene_unit_map")
    if mapping is not None and manifest["source_locator"]["path"].split("/")[-2] != unit:
        raise ConfigError("P14_DELIVERY_UNIT_MISMATCH", unit)
    targets = {}
    for target, refs in payload["coverage"]["target_map"].items():
        for ref in refs:
            key = (ref["scope"].get("workline"), ref["artifact_id"], ref["record_id"])
            if target in targets.setdefault(key, []):
                raise ConfigError("DUPLICATE_ARTIFACT_REFERENCE", str(key))
            targets[key].append(target)
    missing = []
    if (None, "script-input", "SCRIPT") not in targets:
        missing.append("script-input/SCRIPT")
    feed_blocks = set()
    report = {"unit": unit, "direct": [], "dependencies": [], "context": [], "excluded": []}
    figures = {(f["image_target_ref"]["artifact_id"], f["image_target_ref"]["record_id"]): f
               for f in inventory.get("image_figures", [])
               if f["image_target_ref"]["scope"].get("workline") == line}
    for row in rows:
        loc, kind = row["source_locator"], row["kind"]
        owner, ident = row["scope"]["workline"], row["id"]
        key = (owner, loc["artifact_id"], ident)
        selected = key in targets
        linked = (owner, ident) in closure
        if owner != line and not (selected or linked):
            continue
        phase = loc["record_path"].split("/")[2]
        if phase == "P14":
            if selected:
                raise ConfigError("P14_SELF_REFERENCE", ident)
            continue
        entry = {"artifact_id": key[1], "record_id": ident, "kind": kind,
                 "workline": owner, "revision": row["version"]["revision"]}
        reason = _unit_exclusion(row, unit, mapping, enabled) if owner == line else None
        if not reason and owner == line and kind in ("image_target", "trajectory_prompt"):
            figure = figures.get(key[1:])
            if not figure:
                raise ConfigError("IMAGE_FIGURE_MISSING", ident)
            if figure["state"] != "active":
                reason = "retired"
            entry["figure_number"] = figure["figure_number"]
        shared_baseline = kind in ("voice_profile", "soundscape") or (
            kind == "image_target" and "unit_ids" not in row["payload"])
        if reason:
            if selected:
                raise ConfigError("P14_TARGET_OUTSIDE_SCOPE", f"{ident}: {reason}")
            report["excluded"].append(dict(entry, reason=reason))
        elif selected:
            if kind in ("image_target", "trajectory_prompt", "generation_segment"):
                block = (loc["path"], loc["locator"]["heading"], loc["locator"]["block"])
                if block in feed_blocks:
                    raise ConfigError("P14_DUPLICATE_PROMPT_LOCATOR", ident)
                feed_blocks.add(block)
            report["direct"].append(dict(entry, targets=targets[key], locator=loc["locator"],
                                         path=loc["path"], sha256=row["version"]["sha256"]))
        elif (kind in ("inventory", "style", "asset", "variant", "panel_coverage")
              or (len(known) > 1 and not linked and shared_baseline)):
            report["dependencies" if linked else "context"].append(entry)
        elif linked and (kind == "sound_event" or owner != line):
            report["dependencies"].append(entry)
        else:
            missing.append(f"{loc['path']}#{ident}")
    if missing:
        raise ConfigError("P14_UNMAPPED_DELIVERY_TARGET", ", ".join(missing))
    report["basis"] = "registered_records"
    return report


def plan_order_checks(catalog, segments, review):
    """Check even a mutually consistent reversal against the independent plan."""
    sources = [e["payload"] for e in catalog if _entry_kind(e) == "storyboard"
               and isinstance(e.get("payload"), dict)]
    if any("source_intents" in s for s in sources) or any(
            isinstance(e.get("payload"),dict) and str(e["payload"].get("plan_revision")).startswith("exec-")
            for e in segments):
        failure = [_diagnostic("BOUNDARY_PLAN_MISMATCH", "continuity_review.ordered_nodes",
                               "按导演源镜重核实际段序及逐次区间")]
        shots = [shot for source in sources for shot in source.get("ordered_shots", [])]
        if not shots or not segments or any(not isinstance(e.get("payload"),dict)
                or type(e["payload"].get("order")) is not int or not e.get("record_id") for e in segments):
            return failure
        ordered = sorted(segments, key=lambda r: r["payload"].get("order", 0))
        nodes = review.get("ordered_nodes") if isinstance(review, dict) else None
        if nodes and (not isinstance(nodes, list) or [n.get("record_id") for n in nodes if isinstance(n, dict)]
                      != [x["record_id"] for x in ordered]):
            return failure
        cursor = end = 0
        revision = ordered[0]["payload"].get("plan_revision")
        if not str(revision).startswith("exec-"):
            return failure
        for index, entry in enumerate(ordered, 1):
            p = entry["payload"]
            if p.get("order") != index or p.get("plan_revision") != revision or not p.get("ordered_spans"):
                return failure
            for number, span in enumerate(p["ordered_spans"]):
                if not isinstance(span,dict) or not isinstance(span.get("source_interval"),dict):
                    return failure
                interval = span["source_interval"]
                a, b = interval.get("start_ms"), interval.get("end_ms")
                if type(a) is not int or type(b) is not int or not span.get("shot_ref"):
                    return failure
                if (cursor >= len(shots) or span["shot_ref"] != shots[cursor]["shot_id"]
                        or not 0 <= a <= end < b <= shots[cursor]["duration_budget_ms"]
                        or a < end and (number or not span.get("decision_id") or not span.get("purpose"))):
                    return failure
                end = b
                if end == shots[cursor]["duration_budget_ms"]:
                    cursor, end = cursor+1, 0
        return [] if cursor == len(shots) else failure
    boards = [e["payload"] for e in catalog if _entry_kind(e) == "storyboard"
              and isinstance(e.get("payload"), dict) and "segment_plan" in e["payload"]]
    if not boards or not segments:
        return []  # Legacy standalone package or a scope without video.
    # A cross-scene segment belongs to its opening scene. Continuation scenes
    # may have no entries of their own. Order is global to the authorized unit.
    plans = []
    for board in boards:
        if not isinstance(board["segment_plan"], list):
            return [_diagnostic("BOUNDARY_PLAN_MISMATCH", "segment_plan")]
        plans.extend(board["segment_plan"])
    if not all(isinstance(p, dict) and type(p.get("order")) is int for p in plans):
        return [_diagnostic("BOUNDARY_PLAN_MISMATCH", "segment_plan.order")]
    ordered = sorted(plans, key=lambda p: p["order"])
    planned = [p.get("id") for p in ordered]
    order = review.get("ordered_nodes") if isinstance(review, dict) else None
    actual = [e.get("record_id") for e in segments]
    if isinstance(order, list) and order and all(isinstance(n, dict) for n in order):
        actual = [n.get("record_id") for n in order]
    if ([p["order"] for p in ordered] != list(range(1, len(plans)+1))
            or len(segments) != len(planned)
            or ((len(segments) == 1 or order) and actual != planned)):
        return [_diagnostic("BOUNDARY_PLAN_MISMATCH", "continuity_review.ordered_nodes",
                            "回正式场稿核段序与首尾", actual=actual, limit=planned)]
    return []


@contract_result
def validate_package(data):
    diagnostics = []
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.get("schema_version") != 1:
        return {"status": "ERROR", "diagnostics": [_diagnostic("INVALID_SCHEMA", "schema_version")],
                "coverage": {"targets": 0, "covered": 0, "batches": 0, "references": 0}}
    scope = data.get("scope")
    if not isinstance(scope, dict) or not all(isinstance(scope.get(k), str) and scope[k].strip()
                                               for k in ("project", "workline")):
        diagnostics.append(_diagnostic("INVALID_SCOPE", "scope", "project and workline are required"))
        scope = {}
    expected = data.get("expected_targets")
    if not isinstance(expected, list) or not expected:
        diagnostics.append(_diagnostic("MISSING_EXPECTED_TARGETS", "expected_targets",
                                       "Declare the approved delivery target range explicitly"))
        expected = []
    target_ids = []
    target_status = {}
    for i, target in enumerate(expected):
        loc = f"expected_targets[{i}]"
        if not isinstance(target, dict) or not isinstance(target.get("id"), str) or not target["id"].strip():
            diagnostics.append(_diagnostic("INVALID_TARGET", loc))
            continue
        if target["id"] in target_ids:
            diagnostics.append(_diagnostic("DUPLICATE_EXPECTED_TARGET", loc, target["id"]))
        target_ids.append(target["id"])
        status = target.get("status", "planned")
        if status not in STATUSES:
            diagnostics.append(_diagnostic("INVALID_TARGET_STATUS", loc))
        target_status[target["id"]] = status
    catalog = data.get("source_catalog")
    if not isinstance(catalog, list):
        diagnostics.append(_diagnostic("SOURCE_CATALOG_UNAVAILABLE", "source_catalog",
                                       "Provide exact records from the shared project query index"))
        catalog = []
    catalog_entries = []
    for i, source in enumerate(catalog):
        if not isinstance(source, dict) or not isinstance(source.get("scope"), dict):
            diagnostics.append(_diagnostic("INVALID_SOURCE_CATALOG_ENTRY", f"source_catalog[{i}]"))
            continue
        catalog_entries.append(source)
    batches = data.get("ordered_batches")
    if not isinstance(batches, list) or not batches:
        diagnostics.append(_diagnostic("MISSING_BATCHES", "ordered_batches"))
        batches = []
    batch_ids, seen_targets, refs_seen, mapped_targets = set(), [], set(), set()
    rendered_batches = []
    style_baselines = {}
    for i, batch in enumerate(batches):
        loc = f"ordered_batches[{i}]"
        if not isinstance(batch, dict) or not isinstance(batch.get("id"), str) or not batch["id"].strip():
            diagnostics.append(_diagnostic("INVALID_BATCH", loc))
            continue
        batch_id = batch["id"]
        if batch_id in batch_ids:
            diagnostics.append(_diagnostic("DUPLICATE_BATCH", loc, batch_id))
        batch_ids.add(batch_id)
        ids = batch.get("target_ids")
        if not isinstance(ids, list) or not ids:
            diagnostics.append(_diagnostic("BATCH_WITHOUT_TARGETS", loc))
            ids = []
        for target_id in ids:
            if not isinstance(target_id, str) or target_id not in target_ids:
                diagnostics.append(_diagnostic("UNKNOWN_BATCH_TARGET", loc, str(target_id)))
                continue
            if target_id in seen_targets:
                diagnostics.append(_diagnostic("DUPLICATE_TARGET_COVERAGE", loc, target_id))
            seen_targets.append(target_id)
        refs = batch.get("artifact_refs", [])
        if not isinstance(refs, list):
            diagnostics.append(_diagnostic("INVALID_ARTIFACT_REFS", loc))
            refs = []
        texts = []
        for j, item in enumerate(refs):
            rloc = f"{loc}.artifact_refs[{j}]"
            if not isinstance(item, dict):
                diagnostics.append(_diagnostic("INVALID_ARTIFACT_REF", rloc))
                continue
            covers = item.get("covers_target_ids")
            if not isinstance(covers, list) or not covers:
                diagnostics.append(_diagnostic("MISSING_TARGET_SOURCE_MAPPING", rloc,
                                               "Each source reference must explicitly map to one or more batch targets"))
                covers = []
            for target_id in covers:
                if target_id not in ids:
                    diagnostics.append(_diagnostic("SOURCE_MAPPING_OUTSIDE_BATCH", rloc, str(target_id)))
                elif target_status.get(target_id) in ("not_applicable", "not_provided"):
                    diagnostics.append(_diagnostic(
                        "NOT_APPLICABLE_TARGET_MAPPED" if target_status.get(target_id) == "not_applicable"
                        else "NOT_PROVIDED_TARGET_MAPPED", rloc, target_id))
                else:
                    mapped_targets.add(target_id)
            ref = item.get("ref")
            if not isinstance(ref, dict) or not all(ref.get(k) for k in REQUIRED_REF) or not isinstance(ref.get("scope"), dict):
                diagnostics.append(_diagnostic("INVALID_REFERENCE", rloc))
                continue
            if ref["scope"].get("project") != scope.get("project"):
                diagnostics.append(_diagnostic("CROSS_PROJECT_REFERENCE", rloc))
            ref_workline = ref["scope"].get("workline")
            identity = (ref["scope"].get("project"), ref_workline, ref["artifact_id"],
                        ref.get("record_id"), ref.get("selector"))
            matches = [source for source in catalog_entries
                       if source["scope"].get("project") == ref["scope"].get("project")
                       and source["scope"].get("workline") == ref_workline
                       and source.get("artifact_id") == ref["artifact_id"]
                       and source.get("revision") == ref["revision"]
                       and (ref.get("record_id") is None or source.get("record_id") == ref.get("record_id"))]
            if not matches:
                diagnostics.append(_diagnostic("UNRESOLVED_REFERENCE", rloc,
                                               "No source record matches scope, artifact, revision and optional record_id"))
            elif len(matches) > 1 and ref.get("record_id") is None:
                diagnostics.append(_diagnostic("AMBIGUOUS_REFERENCE", rloc,
                                               "Specify record_id or a narrower stable selector"))
            else:
                source = matches[0]
                payload = source.get("payload")
                if isinstance(payload, dict) and payload.get("kind") == "bgm_cue":
                    from production_audio import validate_cue
                    for field in validate_cue(payload):
                        diagnostics.append(_diagnostic("INVALID_CUE_FIELD", rloc, field))
                if isinstance(payload, dict) and payload.get("kind") == "generation_segment":
                    from production_audio import KINDS
                    segment = payload.get("segment")
                    sound_refs = segment.get("sound_refs", []) if isinstance(segment, dict) else []
                    if not isinstance(sound_refs, list):
                        diagnostics.append(_diagnostic("INVALID_P12_SOUND_REFS", rloc))
                        sound_refs = []
                    for sound in sound_refs:
                        if not isinstance(sound, dict) or not isinstance(sound.get("scope"), dict):
                            diagnostics.append(_diagnostic("UNRESOLVED_P12_SOUND_REF", rloc))
                            continue
                        candidates = [entry for entry in catalog_entries
                                      if entry["scope"] == sound["scope"]
                                      and entry["scope"].get("project") == scope.get("project")
                                      and entry.get("artifact_id") == sound.get("artifact_id")
                                      and entry.get("revision") == sound.get("revision")
                                      and (sound.get("record_id") is None or entry.get("record_id") == sound["record_id"])
                                      and (sound.get("sha256") is None or entry.get("sha256") == sound["sha256"])
                                      and isinstance(entry.get("payload"), dict)
                                      and entry["payload"].get("kind") in KINDS
                                      and (entry["scope"].get("workline") == scope.get("workline")
                                           or entry.get("access", {}).get("shared") is True)]
                        if not candidates:
                            diagnostics.append(_diagnostic("UNRESOLVED_P12_SOUND_REF", rloc))
                style_group = item.get("style_group", "default")
                if not isinstance(style_group, str) or not style_group.strip():
                    diagnostics.append(_diagnostic("INVALID_STYLE_GROUP", rloc))
                    style_group = "default"
                if item.get("style_required") is True and (not isinstance(payload, dict) or "style_baseline" not in payload):
                    diagnostics.append(_diagnostic("MISSING_STYLE_BASELINE", rloc))
                if style_group != "default" and not (isinstance(item.get("style_group_reason"), str) and item["style_group_reason"].strip()):
                    diagnostics.append(_diagnostic("MISSING_STYLE_GROUP_REASON", rloc))
                if isinstance(payload, dict) and "style_baseline" in payload:
                    baseline = payload["style_baseline"]
                    if not _valid_style_baseline(baseline):
                        diagnostics.append(_diagnostic("INVALID_STYLE_BASELINE", rloc))
                    else:
                        style_baselines.setdefault(style_group, []).append((rloc, baseline))
                if ref_workline and ref_workline != scope.get("workline"):
                    if item.get("shared") is not True or source.get("access", {}).get("shared") is not True:
                        diagnostics.append(_diagnostic("CROSS_WORKLINE_REFERENCE", rloc,
                                                       "Cross-workline access is not authorized by the project index"))
                if source.get("sha256") and not ref.get("sha256"):
                    diagnostics.append(_diagnostic("UNPINNED_REFERENCE", rloc,
                                                   "Indexed source has a content digest; pin sha256 to freeze the exact input",
                                                   "warning"))
                elif ref.get("sha256") and ref["sha256"] != source.get("sha256"):
                    diagnostics.append(_diagnostic("STALE_REFERENCE", rloc,
                                                   "Source content digest differs from the referenced revision"))
                if ref.get("selector") is not None:
                    if not _selector_exists(source.get("payload"), ref["selector"]):
                        diagnostics.append(_diagnostic("UNRESOLVED_SELECTOR", rloc,
                                                       f"Selector not found in indexed record: {ref['selector']}"))
            if identity in refs_seen:
                diagnostics.append(_diagnostic("DUPLICATE_ARTIFACT_REFERENCE", rloc))
            refs_seen.add(identity)
            baselines = data.get("baseline_refs", {})
            if not isinstance(baselines, dict):
                diagnostics.append(_diagnostic("INVALID_BASELINE_REFS", "baseline_refs"))
                baselines = {}
            expected_version = baselines.get(item.get("baseline_key", ""))
            if expected_version and expected_version != ref["revision"]:
                diagnostics.append(_diagnostic("STALE_REFERENCE", rloc,
                                               f"expected {expected_version}; found {ref['revision']}"))
            content = item.get("execution_text")
            if not isinstance(content, str) or not content.strip():
                diagnostics.append(_diagnostic("EXECUTION_TEXT_UNAVAILABLE", rloc,
                                               "Reference is recorded but no verified executable text was supplied",
                                               "warning"))
            else:
                texts.append(content.strip())
        rendered_batches.append({"id": batch_id, "target_ids": ids, "texts": texts})
    applicable_targets = [key for key in target_ids if target_status.get(key) not in ("not_applicable", "not_provided")]
    missing = [key for key in applicable_targets if key not in seen_targets]
    for key in missing:
        diagnostics.append(_diagnostic("MISSING_TARGET_COVERAGE", "expected_targets", key))
    unmapped = [key for key in applicable_targets if key in seen_targets and key not in mapped_targets]
    for key in unmapped:
        diagnostics.append(_diagnostic("TARGET_WITHOUT_SOURCE_MAPPING", "expected_targets", key))
    covered = [key for key in applicable_targets if key in seen_targets and key in mapped_targets]
    not_applicable = [key for key in target_ids if target_status.get(key) == "not_applicable"]
    not_provided = [key for key in target_ids if target_status.get(key) == "not_provided"]
    for key in not_provided:
        diagnostics.append(_diagnostic("TARGET_NOT_PROVIDED", "expected_targets", key, "warning"))
    for group in style_baselines.values():
        first = group[0][1]
        for location, baseline in group[1:]:
            if baseline != first:
                diagnostics.append(_diagnostic("STYLE_INHERITANCE_MISMATCH", location, "Referenced visual style baselines differ"))
    segment_entries = [entry for entry in catalog_entries if _entry_kind(entry) == "generation_segment"]
    diagnostics.extend(plan_order_checks(catalog_entries, segment_entries, data.get("continuity_review")))
    if len(segment_entries) > 1 and "continuity_review" not in data:
        diagnostics.append(_diagnostic("CONTINUITY_REVIEW_REQUIRED", "continuity_review",
                                       "multiple generation segments require an explicit ordered boundary review",
                                       segment_ids=[row["record_id"] for row in segment_entries
                                                    if isinstance(row.get("record_id"), str)]))
    if "continuity_review" in data:
        diagnostics.extend(validate_continuity_review(data.get("continuity_review"), catalog_entries, scope))
        from production_audio import validate_audio_bridges
        bridge_index = [{**entry, "id": entry.get("record_id", entry.get("id")),
                         "kind": entry.get("kind") or (entry.get("payload") or {}).get("kind"),
                         "version": entry.get("version") or {"revision": entry.get("revision"),
                                                               "sha256": entry.get("sha256")},
                         "source_locator": entry.get("source_locator") or {"artifact_id": entry.get("artifact_id")}}
                        for entry in catalog_entries]
        for bridge_diag in validate_audio_bridges({"records": bridge_index}, bridge_index):
            bridge_diag.setdefault("severity", "error")
            # Preserve the shared bridge criterion but route a faulty source to its producer.
            bridge_diag["responsible_owner"] = "audio-editing-design"
            diagnostics.append(bridge_diag)
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "diagnostics": diagnostics,
            "coverage": {"basis": "declared_targets", "targets": len(target_ids), "covered": len(covered),
                         "missing": len(missing), "unmapped": len(unmapped), "not_applicable": len(not_applicable),
                         "not_provided": len(not_provided), "unindexed_sources": 0, "batches": len(rendered_batches), "references": len(refs_seen)},
            "rendered_batches": rendered_batches}


def require_valid_package(validation, *, units=None):
    """Preserve the public error code and the individual checks on every entry path."""
    if validation["status"] != "ERROR":
        return
    errors = [item for item in validation["diagnostics"] if item["severity"] == "error"]
    facts = {"causes": errors}
    if isinstance(units, list) and all(isinstance(unit, str) for unit in units):
        facts["unit_ids"] = units
    if errors and all(item["code"].startswith("SOUND_BRIDGE_") for item in errors):
        facts["responsible_owner"] = "audio-editing-design"
    if errors:
        facts["location"] = errors[0].get("location", "package")
    detail = ", ".join(item["code"] + "@" + item.get("location", "") for item in errors)
    raise ConfigError("PACKAGE_STRUCTURE_INVALID", detail, diagnostic=facts)


def compile_package(data):
    validation = validate_package(data)
    require_valid_package(validation, units=data.get("unit_ids") if isinstance(data, dict) else None)
    lines = []
    for batch in validation["rendered_batches"]:
        lines.append(f"## {batch['id']}")
        if not batch["texts"]:
            lines.append("本批次已登记来源引用，但当前未提供可验证的执行正文；不得将其视为已汇编。")
        else:
            lines.extend(batch["texts"])
        lines.append("")
    prompt = "\n".join(lines).rstrip() + "\n"
    return {"prompt": prompt, "batches": validation["rendered_batches"],
            "coverage": validation["coverage"], "diagnostics": validation["diagnostics"],
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE",
            "acceptance_status": "NOT_ACCEPTED"}


def apply_project_index_diagnostics(validation, index_diagnostics):
    """Preserve the difference between absent source, unindexed source and malformed index."""
    if not isinstance(index_diagnostics, list):
        return validation
    mapped = {
        "UNINDEXED_SOURCE": ("UNINDEXED_SOURCE", "warning"),
        "NO_INDEXED_RECORDS": ("NO_INDEXED_RECORDS", "warning"),
        "SELECTOR_COVERAGE_UNVERIFIED": ("SELECTOR_COVERAGE_UNVERIFIED", "warning"),
        "SCENE_COVERAGE_UNVERIFIED": ("SCENE_COVERAGE_UNVERIFIED", "warning"),
        "MALFORMED_RECORD": ("MALFORMED_INDEX_RECORD", "error"),
        "DUPLICATE_RECORD": ("DUPLICATE_INDEX_RECORD", "error"),
        "INVALID_RECORD": ("INVALID_INDEX_RECORD", "error"),
    }
    for item in index_diagnostics:
        if not isinstance(item, dict):
            continue
        code, severity = mapped.get(item.get("code"), ("PROJECT_INDEX_" + str(item.get("code", "UNKNOWN")), "error"))
        validation["diagnostics"].append(_diagnostic(
            code, item.get("path", item.get("id", "project_index")),
            item.get("detail", ""), severity))
        if code in ("UNINDEXED_SOURCE", "NO_INDEXED_RECORDS"):
            validation["coverage"]["unindexed_sources"] += 1
    errors = [d for d in validation["diagnostics"] if d["severity"] == "error"]
    warnings = [d for d in validation["diagnostics"] if d["severity"] == "warning"]
    validation["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
    return validation


def audit_edges(segments, review, edits, scope):
    """Bind ordered checks to actual registered rows, including a two-unit seam."""
    def ref(row):
        return dict(scope=row["scope"], artifact_id=row["source_locator"]["artifact_id"],
                    record_id=row["id"], **row["version"])
    catalog = [dict(ref(r), kind=r["kind"], payload=r["payload"]) for r in segments + edits]
    diagnostics = validate_continuity_review(review, catalog, scope)
    if diagnostics:
        return diagnostics
    # A consistent reversal of both submitted lists must not define its own order.
    parents = [r["payload"].get("director_segment_ref") for r in segments]
    if parents and all(parents) and len({p["unit"] for p in parents}) == 1:
        segments = sorted(segments, key=lambda r: r["payload"]["order"])
    if all(parents):
        keys = [_ref_piece(ref(row)) for row in segments]
        if [_ref_piece(n) for n in review["ordered_nodes"]] != keys:
            diagnostics.append(_diagnostic("BOUNDARY_PLAN_MISMATCH", "continuity_review.ordered_nodes"))
        if [(_ref_piece(p["from_ref"]), _ref_piece(p["to_ref"])) for p in review["pairs"]] != list(zip(keys, keys[1:])):
            diagnostics.append(_diagnostic("BOUNDARY_PLAN_MISMATCH", "continuity_review.pairs"))
    return diagnostics


def audit_execution_edges(units, videos, rows, seams, reviews, incoming):
    """Rebuild adjacency from the roster and registered projections before reading P14 claims."""
    from production_audio import seam_audio
    from production_state import _snapshot

    def reject(code, field, actual, expected, owner="ai-production-prompt-development"):
        raise ConfigError(code, field, diagnostic=dict(field=field, actual=actual, limit=expected,
            responsible_owner=owner, reason=code, evidence=field,
            required_method="回责任源核同版双端、接线及声音，再重验后集登记和原边",
            requirement_source="N2D-P14-M05"))

    groups = {unit: [] for unit in units}
    for row in videos:
        unit = row["payload"]["director_segment_ref"]["unit"]
        if unit not in groups:
            reject("BOUNDARY_SCOPE_MISMATCH", row["id"], unit, units)
        groups[unit].append(row)
    if seams["open_ends"] or not all(groups.values()):
        reject("BOUNDARY_UNVERIFIED", "open_ends", seams["open_ends"], units, "shot-prompt-design")
    edits = [r for r in rows if r["kind"] == "edit_link"]
    ordered, pairs, backlinks = [], [], {}
    scope = videos[0]["scope"]

    def ref(row):
        return dict(scope=row["scope"], artifact_id=row["source_locator"]["artifact_id"],
                    record_id=row["id"], **row["version"])

    def verify(unit, group, review):
        errors = audit_edges(group, review, edits, scope)
        if errors:
            first = errors[0]
            reject(first["code"], unit+"."+first["location"], first, [ref(r) for r in group])
        pairs.extend(review["pairs"])

    for unit, group in groups.items():
        group.sort(key=lambda r: r["payload"]["order"])
        order = [r["payload"]["order"] for r in group]
        if order != list(range(1, len(group)+1)):
            reject("BOUNDARY_PLAN_MISMATCH", unit+".order", order, "连续执行段序", "shot-prompt-design")
        if ordered:
            ends = [ordered[-1], group[0]]
            verify(unit, ends, dict(ordered_nodes=list(map(ref, ends)), pairs=incoming.get(unit, [])))
        elif incoming.get(unit):
            reject("BOUNDARY_PAIR_NOT_ADJACENT", unit, incoming[unit], [])
        review = reviews.get(unit)
        if len(group) > 1 or review is not None:
            verify(unit, group, review)
        ordered.extend(group)

    if len(seams["edges"]) != len(ordered)-1:
        reject("BOUNDARY_NODE_COVERAGE", "execution.edges", len(seams["edges"]), len(ordered)-1)
    for left, right, edge, pair in zip(ordered, ordered[1:], seams["edges"], pairs):
        endpoints = []
        for side, row, index in (("left", left, -1), ("right", right, 0)):
            p, node = row["payload"], edge[side]
            endpoint = dict(ref=node["ref"], parent=p["director_segment_ref"],
                            interval=p["director_interval"], revision=p["plan_revision"])
            if (not _boundary_ref_ok(node["ref"]) or _ref_piece(node["ref"]) != _ref_piece(ref(row))
                    or node["ref"].get("sha256", row["version"].get("sha256")) != row["version"].get("sha256")
                    or any(node[k] != v for k, v in endpoint.items())
                    or node["span"] != p["ordered_spans"][index] or node["state"] != p["exit" if index else "entry"]
                    or node["wiring"]["segment"] != node["ref"]):
                reject("BOUNDARY_ENDPOINT_VERSION_MISMATCH", pair["id"]+"."+side, node["ref"], ref(row),
                       "shot-prompt-design")
            if node["wiring"].get("pending"):
                reject("BOUNDARY_UNVERIFIED", pair["id"]+"."+side+".pending",
                       node["wiring"]["pending"], [], "shot-prompt-design")
            endpoints.append(endpoint)
        key = _snapshot([scope, "execution", *endpoints])
        before, after = [e["parent"]["unit"] for e in endpoints]
        if edge["unit"] != after or edge["layer"] != "execution" or edge["id"] != key or pair["id"] != key:
            reject("BOUNDARY_PLAN_MISMATCH", after+".pairs.id", [pair["id"], edge["id"]], key)
        if pair["judgment"] != "passed":
            reject("BOUNDARY_REVIEW_PENDING", key+".judgment", pair["judgment"], "passed")
        if before != after:
            backlinks[before] = dict(unit=after, id=key)
    checked = seam_audio(seams, rows)
    for edge, pair in zip(checked["edges"], pairs):
        if pair["sound_bridge"] != edge["audio"]["decision"]:
            reject("BOUNDARY_SOUND_BRIDGE_BROKEN", pair["id"]+".sound_bridge", pair["sound_bridge"],
                   edge["audio"]["decision"], "audio-editing-design")
    return dict(ordered_nodes=list(map(ref, ordered)), pairs=pairs, backlinks=backlinks)


def delivery_navigation(text, manifest, audit, rows):
    """Check the six human sections against the independently expanded unit."""
    from production_records import markdown_index
    from collections import Counter

    unit = audit["unit"]
    line = manifest["scope"]["workline"]
    loc = manifest["source_locator"]

    def reject(field, actual, expected, at=None):
        raise ConfigError("P14_DELIVERY_BODY", f"{unit} {field}: {actual}", diagnostic=dict(
            field=field, actual=actual, limit=expected, unit_ids=[unit], reason="P14_DELIVERY_BODY",
            evidence=dict(loc, line=at), responsible_owner="ai-production-prompt-development",
            required_method="回交付索引核本单元源块及四类覆盖，复编后重查九项和决定",
            requirement_source="ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M05"))

    lines, headings, fences = markdown_index(text, "delivery")
    for start, end, _ in fences:
        lines[start:end+1] = [""] * (end-start+1)
    sections = [(i, title) for i, depth, title in headings if depth == 2]
    titles = ["1. 覆盖范围", "2. P10 资产与风格", "3. P11 导演分镜", "4. P12 视频/接线/预演",
              "5. P13 声音", "6. 实际缺失/未验证项"]
    if [title for _, title in sections] != titles:
        reject("sections", [title for _, title in sections], titles)
    expected = Counter()
    by_key = {(r["scope"]["workline"], r["source_locator"]["artifact_id"], r["id"]): r for r in rows}
    for role, label in (("direct", "交付"), ("dependencies", "依赖"), ("context", "上下文")):
        for entry in audit[role]:
            # Shared inventory and style remain navigable even when not export targets.
            if role != "direct" and entry["kind"] not in ("inventory", "style"):
                continue
            source = by_key[entry["workline"], entry["artifact_id"], entry["record_id"]]
            ref = source["source_locator"]
            block = ref["locator"]
            address = f'{ref["path"]}#{block["heading"]}@{block["block"]}'
            identity = f'{source["id"]}@{entry["revision"]}'
            section = {"P10": 2, "P11": 3, "P12": 4, "P13": 5}[ref["path"][:3]]
            expected[(section, f"{label}：{identity}｜{address}")] += 1
    actual = Counter()
    scope = f"范围：{line}｜{unit}"
    scopes = []
    for n, (start, title) in enumerate(sections, 1):
        end = sections[n][0] if n < 6 else len(lines)
        body = [s.strip() for s in lines[start+1:end] if s.strip()]
        if not body:
            reject(title, None, "实际内容或不适用依据", start+1)
        for i in range(start+1, end):
            value = lines[i].strip()
            if value.startswith("范围："):
                scopes.append((n, value))
            if value.startswith(("交付：", "依赖：", "上下文：")):
                actual[n, value] += 1
                if actual[n, value] > expected[n, value]:
                    reject(title, value, "同节同版唯一源块", i+1)
    if scopes != [(1, scope)]:
        reject("scope", scopes, scope)
    if actual != expected:
        reject("navigation", "缺项", list(expected-actual))
    return dict(unit=unit, sections=6, locations=sum(actual.values()))


def review_evidence(text, items, targets, read_block, *, media=False, registered=False):
    """Resolve each human verdict against the same unit's registered source blocks.

    The caller supplies authorized targets and a read-only block reader. A
    matching excerpt proves location only. Artistic judgement remains explicit.
    """
    import re
    from production_records import markdown_index
    lines, headings, fences = markdown_index(text, "review")
    sections = {}
    for a, b, _ in fences:
        lines[a:b+1] = [""] * (b-a+1)
    seen = set()
    if registered:
        required = ["逐项验收结果", "问题与责任源", "用户验收待确认状态"]
        parts = [(i, name) for i, depth, name in headings if depth == 2]
        if [name for _, name in parts] != required or any(
                not "".join(lines[start+1:stop]).strip()
                for (start, _), (stop, _) in zip(parts, parts[1:]+[(len(lines), "")])):
            return [dict(code="P14_REVIEW_BODY", field="sections", actual=parts,
                         limit=required, location="review", line=1, status="FAIL")]
    for i, line in enumerate(lines):
        # Only explicit declarations, never a keyword search through quotations.
        if line.strip().rstrip("。") in {"未执行任何审查", "审查状态：未审", "审查状态：待审"}:
            problem_line = i + 1
            return [dict(code="P14_REVIEW_BODY", field="审查状态", actual=line.strip(),
                         limit="完成实际复核", location="review", line=problem_line, status="FAIL")]
    for i, level, name in headings:
        match = re.match(r"^(DLV-\d+)(?:$|[ ｜])", name)
        if match:
            stop = next((n for n, depth, _ in headings if n > i and depth <= level), len(lines))
            sections.setdefault(match[1], []).append((i, lines[i+1:stop]))
    for i, line in enumerate(lines):
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) > 1 and re.fullmatch(r"DLV-\d+", cells[0]):
            sections.setdefault(cells[0], []).append((i, cells[1:]))
    issues = []
    expected = {f"DLV-{n:02d}" for n in range(1,10)}
    by_id = {x.get("criterion_id"):x for x in items if isinstance(x, dict)
             and isinstance(x.get("criterion_id"), str)}
    def problem(key, field, actual, limit, pending=False, **details):
        issues.append(dict(code="P14_REVIEW_EVIDENCE", field=field, actual=actual, limit=limit,
                           location=key, status="UNVERIFIED" if pending else "FAIL",
                           line=sections[key][0][0]+1 if key in sections else None, **details))
    if set(sections) != expected or set(by_id) != expected or len(items) != 9:
        problem("review", "criterion_id", [list(sections), list(by_id)], sorted(expected))
    for key in sorted(expected & sections.keys() & by_id.keys()):
        item = by_id[key]
        if len(sections[key]) != 1:
            problem(key, "criterion_id", len(sections[key]), 1)
            continue
        if registered and not parts[0][0] < sections[key][0][0] < parts[1][0]:
            problem(key, "criterion_id", key, "逐项验收结果内")
        fields = {}
        for raw in sections[key][0][1]:
            name, sep, value = raw.strip().partition("：")
            if not sep or name not in {"状态", "对象", "位置", "摘录", "机械", "专业", "处置", "复验", "范围", "退回"}:
                continue
            if name in fields:
                problem(key, name, "重复", "唯一")
            fields[name] = value.strip()
        for name in ("状态","对象","位置","摘录","机械","专业","处置","复验"):
            if fields.get(name) in (None, "", "见记录", "待审", "未审"):
                problem(key, name, fields.get(name), "具体证据")
        if fields.get("状态") != item.get("status"):
            problem(key, "status", fields.get("状态"), item.get("status"))
        if fields.get("状态") not in ("verified","text_reviewed"):
            problem(key, "状态", fields.get("状态"), "完成复核", True)
        for name in ("机械","专业"):
            verdict, _, reason = fields.get(name,"").partition("｜")
            if verdict != "通过" or reason.strip() in {"", "见记录", "待审", "未审", "未执行任何审查"}:
                details = {}
                if verdict == "失败":
                    owner, _, task = fields.get("退回", "").partition("｜")
                    if owner in {"visual-asset-prompt-design", "storyboard-development",
                                 "shot-prompt-design", "audio-editing-design"} and task.strip():
                        details = dict(responsible_owner=owner, return_to=task, target=fields.get("对象"))
                    else:
                        problem(key, "退回", fields.get("退回"), "责任技能｜原任务及受影响对象")
                problem(key, name, fields.get(name), "通过｜具体依据", verdict != "失败", **details)
        action = fields.get("处置","")
        if action != "无问题" and not re.fullmatch(r"(?:已修复|保留警告)｜\S.*", action):
            problem(key, "处置", action, "已修复及复验，或列保留警告理由", True)
        if key == "DLV-09":
            scope = fields.get("范围","")
            if not re.fullmatch(("媒体" if media else "仅文本")+"｜\\S.+", scope):
                problem(key, "范围", scope, "媒体｜实测证据" if media else "仅文本｜未评范围", True)
        identity = fields.get("对象","")
        ref = targets.get(identity)
        evidence = item.get("evidence")
        if (not ref or not identity or not isinstance(evidence, str) or not evidence.startswith(identity+"｜")
                or evidence.partition("｜")[2].strip() in {"", "见记录", "待审", "未审"} or evidence in seen):
            problem(key, "对象", identity, "同单元目标及同版 evidence")
            continue
        seen.add(evidence)
        location, block = read_block(ref)
        if fields.get("位置") != location:
            problem(key, "位置", fields.get("位置"), location)
        quote = fields.get("摘录","")
        if not quote or quote not in block:
            problem(key, "摘录", quote, location)
    return issues


def review_targets(rows):
    """Derive applicable execution families from this unit's actual records."""
    families = {"image_target": "image", "trajectory_prompt": "image", "generation_segment": "video",
                "voice_profile": "audio", "soundscape": "audio", "utterance": "audio",
                "bgm_cue": "audio", "edit_link": "audio", "sound_event": "audio"}
    return {families[r["kind"]] for r in rows if r["kind"] in families}


def quality_view(task, rows, checks, context):
    """Project already checked objects, never create a second delivery record."""
    local = {r["id"] for r in rows}
    receipts = [c for c in checks if not c.get("record_id") or c["record_id"] in local]
    view = {"task": task, "scope": "unit", "professional_judgment_required": True}
    if task.endswith("T01"):
        view["coverage"] = [c["registered"] for c in receipts if "registered" in c]
    if task.endswith(("T02", "T04")):
        view["plans"] = [dict(board=r["id"], version=r["version"],
                              segments=r["payload"].get("segment_plan", []))
                         for r in rows if r["kind"] == "storyboard"]
        execution = [r for r in rows if r["kind"] == "generation_segment"
                     and str(r["payload"].get("plan_revision")).startswith("exec-")]
        if execution:
            view["plans"] = [dict(segment=r["id"], revision=r["payload"]["plan_revision"],
                                  spans=r["payload"]["ordered_spans"]) for r in execution]
        view["boundaries"] = [r["payload"].get("continuity_review") for r in rows
                              if r["kind"] == "delivery_manifest"]
    if task.endswith(("T03", "T04")):
        target = context.get("review_target", "all")
        stages = {"image": ("P10",), "video": ("P11", "P12"), "audio": ("P13",)}
        view["target"] = target
        view["applicable"] = sorted(review_targets(rows))
        view["sources"] = [dict(id=r["id"], kind=r["kind"], version=r["version"], source=r["source_locator"])
                           for r in rows if r["source_locator"]["path"][:3] in
                           stages.get(target, ("P10", "P11", "P12", "P13"))]
    if task.endswith("T05"):
        view["evidence"] = [c for c in receipts if c["id"] in ("P14-REVIEW-BODY", "P14-REVIEW-EVIDENCE")]
        view["signoff"] = [c for c in checks if c["id"] == "P14_SIGNOFF"]
        view["candidate"] = "BLOCKED"
        if view["evidence"] and all(c["status"] == "PASS" or (
                c["id"] == "P14_SIGNOFF" and c["diagnostic"]["code"] in
                ("USER_DECISION_RECORD_REQUIRED", "P14_REVIEW_PENDING")) for c in checks):
            view["candidate"] = "EVIDENCE_CHECKED"
    return view

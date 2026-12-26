"""Read-only project record queries over explicitly registered Markdown sources."""
from bisect import bisect_right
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
    from production_records import AuditView
    view = state if isinstance(state, AuditView) else None
    evidence, edges = view.binding_evidence(data, root, result) if view else ([], {})
    # Keep stale edges in impact traversal, but never use them as current evidence.
    current = {(r["scope"]["workline"], r["id"]): set() for r in result} if check_panels else None
    invalid = set()
    for row in result:
        key = (row["scope"]["workline"], row["id"])
        for ref, declared, candidates in _audit_refs(row, result, evidence, edges.get(row["id"], ())):
            if is_script_ref(ref, data["production_project_id"]):
                continue
            targets, error = reference_targets(ref, data["production_project_id"], candidates)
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
    from production_state import _managed, RECOVERY_KIND
    recovery = _managed(state).get(RECOVERY_KIND, (None, {}))[1]
    validate_links(result, workline, grants, diagnostics, decisions=state.get("decisions", []),
                   reentry=recovery if recovery.get("mode") == "first_entry" else None,
                   evidence=evidence,
                   audit_unit=view.unit if view else None,
                   aspect_ratio=data.get("production_spec", {}).get("aspect_ratio"),
                   model=(data.get("production_spec", {}).get("video_model") or {}).get("model_key"))
    if current is not None:
        _panel_dependencies(result, workline, current, invalid, diagnostics)
    if not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS"})
    if view is not None:
        view.verify(data, root, workline)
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


_SCENE_HEAD = re.compile(
    r"^(?:(?:第[零〇一二三四五六七八九十百千两0-9]+场|场次?\s*\d+)\s*[·、:：-]?\s*)?"
    r"(?P<id>SC(?!000000)\d{6})(?![\d-])|"
    r"^(?:第[零〇一二三四五六七八九十百千两0-9]+场|场次?\s*\d+|"
    r"(?:INT|EXT|INT/EXT)\.\s+|(?:内外景|内景|外景|内|外)[ .·/，：:-]+|\d+[-－]\d+\s+)")
_EPISODE_LABEL = r"(?:EP\s*\d+(?!\d)|第\s*[零〇一二三四五六七八九十百千两\d]+\s*集)"
_EPISODE_HEAD = re.compile("^" + _EPISODE_LABEL, re.IGNORECASE)
_EPISODE_SELECTION = re.compile(rf"({_EPISODE_LABEL})(?:\s*至\s*({_EPISODE_LABEL}))?", re.IGNORECASE)
_ALL = ("all", "全稿", "全片", "全文", "全剧")


def episode_number(value):
    """Only decimal or canonical Chinese integers, never approximate quantities."""
    if value.isdecimal():
        return int(value) if len(value) <= 9 else 0
    digits = "零一二三四五六七八九"
    value = value.replace("〇", "零")
    if value == "两":
        return 2
    value = re.sub("两(?=[百千])", "二", value)
    if not value or any(c not in digits + "十百千" for c in value):
        return 0
    total = 0
    for place, marker in ((1000, "千"), (100, "百"), (10, "十")):
        if marker not in value:
            continue
        part, value = value.split(marker, 1)
        if total and part.startswith("零"):
            if total % (place * 100):
                return 0
            part = part[1:]
        elif total and not total % (place * 100):
            return 0
        if not total and marker == "十" and not part:
            part = "一"
        if len(part) != 1 or part not in digits[1:]:
            return 0
        total += place * digits.index(part)
    if not value:
        return total
    if total and total % 100 == 0:
        if not value.startswith("零"):
            return 0
        value = value[1:]
    return total + digits.index(value) if len(value) == 1 and value in digits[1:] else 0


def episode_id(label):
    number = label[2:] if label[:2].upper() == "EP" else label[1:-1]
    return episode_number(number.strip())


def script_lines(content):
    """Match physical budget lines. Ignore markup for recognition only."""
    from production_state import _script_quote_spans
    raw = content.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.splitlines()
    heads, episodes, omitted = {}, {}, set()
    comment = directory = False
    fence = None
    titles = {}
    for n, line in enumerate(lines, 1):
        title = line.strip().lstrip("#").strip().strip("*")
        if fence:
            omitted.add(n)
            if title.startswith(fence):
                fence = None
            continue
        if comment or title.startswith("<!--"):
            omitted.add(n)
            comment = "-->" not in title
            continue
        if title.startswith(("```", "~~~")):
            fence = title[:3]
            omitted.add(n)
            continue
        if directory and (not title or title == "正文"):
            directory = False
        if title.rstrip("：:") in ("目录", "示例", "样例"):
            directory = True
        if (directory or title == "正文" or re.fullmatch(r"[-—_=*]{3,}", line.strip())
                or re.match(r"^(?:目录|示例|例子|注释|注|样例)(?:[：:\s]|$)|^>|^[-*] \[|\.{3,}\s*\d+$", title)):
            omitted.add(n)
            continue
        titles[n] = title
    visible = "\n".join("" if n in omitted else line for n, line in enumerate(lines, 1))
    quoted = set()
    if any(ch in visible for ch in '“「『"'):
        breaks = [i for i, ch in enumerate(visible) if ch == "\n"]
        for start, end in _script_quote_spans(visible):
            quoted.update(range(bisect_right(breaks, start)+2, bisect_right(breaks, end)+2))
    for n, title in titles.items():
        if n in quoted:
            continue
        ep = _EPISODE_HEAD.match(title)
        if ep:
            episodes[n] = ep[0]
            title = title[ep.end():].lstrip(" ：:·")
        match = _SCENE_HEAD.match(title)
        if ep and not match:
            # A short episode name may precede the first scene on the same line.
            for gap in re.finditer(r"[\s｜|·]+", title):
                if re.search(r'[“「『"：:。！？]', title[:gap.start()]):
                    break
                match = _SCENE_HEAD.match(title[gap.end():])
                if match:
                    title = title[gap.end():]
                    break
        if match:
            heads[n] = (match["id"], match[0], title[match.end():].lstrip(" ：:·"))
        elif ep and not re.search(r'[“「『"：:。！？]', title):
            omitted.add(n)
        elif not episodes and not heads and re.fullmatch(r"《[^》]+》(?:\s+(?:验收剧本|剧本|v\d+|全[一二三四五六七八九十两0-9]+集))*", title):
            omitted.add(n)
    return lines, heads, episodes, omitted


def source_bounds(scope, lines, heads, episodes, roster):
    if scope in _ALL:
        return 1, len(lines)
    counted = re.fullmatch(r"\s*全部\s*([^\s集]+)\s*集\s*", scope)
    if scope.strip().startswith("全部"):
        count = episode_number(counted[1]) if counted else 0
        if not count or (roster and (len(roster) != count or any(
                key != f"EP{pos:04}" for pos, key in enumerate(roster, 1)))):
            return None
        if episodes:
            ids = [episode_id(label) for label in episodes.values()]
            if len(ids) != count or any(i != pos for pos, i in enumerate(ids, 1)):
                return None
        elif not roster or any("lines" not in item for item in roster.values()):
            return None
        return 1, len(lines)
    selected = _EPISODE_SELECTION.fullmatch(scope)
    if selected and episodes:
        ids = [episode_id(x) for x in episodes.values()]
        start, stop = episode_id(selected[1]), episode_id(selected[2] or selected[1])
        if (not all(ids) or ids != sorted(set(ids)) or start not in ids or stop not in ids
                or stop < start or ids.index(stop) - ids.index(start) != stop - start):
            return None
        boundaries = [*episodes, len(lines)+1]
        return boundaries[ids.index(start)], boundaries[ids.index(stop)+1]-1
    numbers = re.fullmatch(r"(?:第|L)?(\d+)(?:行)?(?:[-—至:]+L?(\d+))?行?", scope)
    if numbers and (scope.startswith("L") or "行" in scope):
        return int(numbers[1]), int(numbers[2] or numbers[1])
    if len(roster) > 1 and re.split(r"[,，、\s]+", scope.strip()) == list(roster):
        ranges = [v.get("lines") for v in roster.values()]
        if (all(isinstance(x, list) and len(x) == 2 and all(type(i) is int for i in x) for x in ranges)
                and all(a[1]+1 == b[0] for a,b in zip(ranges, ranges[1:]))):
            return ranges[0][0], ranges[-1][1]
    if scope in roster and roster[scope].get("lines"):
        return roster[scope]["lines"]
    for markers in (episodes, heads):
        hits = [n for n, h in markers.items() if scope == h or (markers is heads and
                (scope == h[0] or scope == h[1] or h[1].startswith(scope+" ")))]
        if len(hits) == 1:
            n = hits[0]
            stops = set(markers) | set(episodes)
            return n, min((i for i in stops if i > n), default=len(lines)+1)-1
    if selected:
        return None
    if "至" in scope:
        left, right = scope.split("至", 1)
        first = [n for n, line in enumerate(lines, 1) if line.strip() == left.strip()]
        last = [n for n, line in enumerate(lines, 1) if line.strip() == right.strip()]
        if len(first) == len(last) == 1:
            return first[0], last[0]
    return None


def resolve_source(request, parsed, roster):
    """One source of truth for coverage, task spans and independent rechecks."""
    lines, heads, episodes, omitted = parsed
    bounds = source_bounds(request, lines, heads, episodes, roster)

    def valid(pair):
        return (isinstance(pair, (list, tuple)) and len(pair) == 2 and all(type(x) is int for x in pair)
                and 1 <= pair[0] <= pair[1] <= len(lines))

    if not valid(bounds):
        raise ConfigError("SCOPE_NOT_LOCATED", "范围与原稿集头、集数或集目行界不能唯一对应",
                          diagnostic=dict(field="script_input.scope", actual=request,
                                          limit="同版原稿唯一且完整的授权行界",
                                          evidence=dict(headers=list(episodes), units=list(roster))))
    lo, hi = bounds
    assigned, ranges = {}, {}
    counted = request.strip().startswith("全部")
    strict = request not in _ALL
    starts = [n for n in episodes if lo <= n <= hi]
    if counted and starts and any(n not in omitted and lines[n-1].strip() for n in range(lo, starts[0])):
        raise ConfigError("UNASSIGNED_LINE", "正文在首个集头之前")
    if strict and starts and roster and len(starts) != len(roster):
        raise ConfigError("UNIT_SPAN_CONFLICT", "集头与获准集目数量不一致")
    for pos, (key, item) in enumerate(roster.items()):
        span = item.get("lines")
        label = item["range"]
        if strict and span is not None:
            claimed = _EPISODE_HEAD.match(label)
            if claimed and key.startswith("EP") and episode_id(claimed[0]) != int(key[2:]):
                raise ConfigError("UNIT_SPAN_CONFLICT", key)
            declared = label[claimed.end():].strip() if claimed else label
            if declared.startswith("L") or declared.endswith("行"):
                expected = source_bounds(declared, lines, heads, episodes, {})
                if expected and list(expected) != span:
                    raise ConfigError("UNIT_SPAN_CONFLICT", key)
        if span is None:
            span = source_bounds(label, lines, heads, episodes, {})
            if not span and len(roster) == 1 and not strict:
                span = bounds
        if not valid(span) or span[0] < lo or span[1] > hi:
            raise ConfigError("UNIT_SPAN_REQUIRED", key)
        if strict and ranges and span[0] <= next(reversed(ranges.values()))[1]:
            raise ConfigError("UNIT_SPAN_CONFLICT", key)
        if strict and starts:
            marker = starts[pos]
            if (not span[0] <= marker <= span[1] or
                    (key.startswith("EP") and int(key[2:]) != episode_id(episodes[marker])) or
                    (pos + 1 < len(starts) and span[1] >= starts[pos+1])):
                raise ConfigError("UNIT_SPAN_CONFLICT", key)
        ranges[key] = list(span)
        for n in range(span[0], span[1]+1):
            if n in assigned:
                raise ConfigError("UNIT_SPAN_CONFLICT", key)
            assigned[n] = key
    if strict:
        body = {n for n in range(lo, hi+1) if n not in omitted and lines[n-1].strip()}
        if not body or any(not any(n in body for n in range(start, end))
                           for start, end in zip(starts, starts[1:] + [hi+1])):
            raise ConfigError("NO_AUTHORIZED_CONTENT", request)
        if roster:
            missing = body - assigned.keys()
            if missing:
                raise ConfigError("UNASSIGNED_LINE", str(min(missing)))
            if {assigned[n] for n in body} != set(roster):
                raise ConfigError("UNIT_SPAN_REQUIRED", "空集")
    return lo, hi, ranges, assigned


def source_preview(data, state, script, facts):
    """Expose bounds only. Permission and localization remain separate."""
    from audit_contract import catalog
    from production_gate_contract import enrich_envelope
    request = data["script_input"]["scope"]
    wl = facts["scope"].get("workline")
    info = dict(requested=request, revision=script["revision"], sha256=script["sha256"])
    try:
        if state["script_input"].get("sha256", script["sha256"]) != script["sha256"]:
            raise ConfigError("SCRIPT_CHANGED", "script_input.sha256")
        roster = {}
        if wl and any(d["key"] == "delivery_units" and d["scope"].get("workline") == wl
                      for d in state.get("decisions", [])):
            roster, _ = catalog(data, state, wl)
        parsed = script_lines(script["content"])
        lo, hi, ranges, _ = resolve_source(request, parsed, roster)
        info.update(first_line=lo, last_line=hi, units=ranges)
    except ConfigError as exc:
        info.update(code=exc.code, field="script_input.scope", actual=request,
                    limit="同版原稿与授权集目一致的唯一行界", evidence=facts["scope"],
                    reason=str(exc), status="UNVERIFIED")
        enrich_envelope([info])
        if facts["status"] == "READY":
            facts["status"] = "UNVERIFIED"
    facts["source_bounds"] = info


def source_view(data, state, wl, script, phase, unit=None):
    """Derive obligations solely from the authorized input. No artifact lookup here."""
    return script_projection(data, state, wl, script, unit, phase=phase)


def script_projection(data, state, wl, script, unit=None, *, phase=None):
    """Resolve registered text bounds even for a draft. Release still requires readiness."""
    from production_decisions import project_readiness
    from production_runtime import load_registered_module
    from production_records import workline
    workline(wl)
    load_registered_module("production_video")
    from production_video import speech_candidates
    request = data["script_input"]["scope"]
    scope = dict(project=data["production_project_id"], workline=wl, revision=script["revision"],
                 sha256=script["sha256"], requested=request, unit=unit)
    result = dict(scope=scope, scenes=[], utterances=[], unresolved=[])
    def unknown(reason):
        result["unresolved"].append(dict(kind="scope", reason=reason))
        return result
    fixed = data["scope"].get("workline") or state.get("workline")
    if fixed and fixed != wl:
        raise ConfigError("PROJECT_SCOPE_MISMATCH", wl)
    if state["script_input"].get("sha256", script["sha256"]) != script["sha256"]:
        return unknown("SCRIPT_CHANGED")
    if ((phase or request not in _ALL)
            and project_readiness(data, state, phase or state["current_phase"], wl)["missing"]):
        return unknown("USER_DECISION_RECORD_REQUIRED")
    roster = {}
    if any(d["key"] == "delivery_units" and d["scope"].get("workline") == wl
           for d in state.get("decisions", [])):
        from audit_contract import catalog, check_unit_decisions
        roster, _ = catalog(data, state, wl)
        if request not in _ALL:
            for key in roster:
                if not unit or key == unit:
                    check_unit_decisions(data, dict(state, current_phase=phase or state["current_phase"]), wl, key)
    lines, heads, episodes, omitted = script_lines(script["content"])
    try:
        lo, hi, ranges, assignment = resolve_source(request, (lines, heads, episodes, omitted), roster)
    except ConfigError as exc:
        return unknown(exc.code)
    if unit:
        if unit not in roster:
            return unknown("UNIT_NOT_AUTHORIZED")
        lo, hi = ranges[unit]
    scope.update(first_line=lo, last_line=hi)
    current = None
    episode = next((v for n, v in reversed(episodes.items()) if n <= lo), None)
    for n in range(lo, hi+1):
        episode = episodes.get(n, episode)
        if n in omitted or not lines[n-1].strip():
            if current and (not current["heading"] or n in episodes):
                current = None
            continue
        uid = assignment.get(n)
        if not roster and episode and episode[:2].upper() == "EP" and 0 < episode_id(episode) <= 9999:
            uid = f"EP{episode_id(episode):04}"
        if roster and not uid:
            result["unresolved"].append(dict(kind="unit", first_line=n, last_line=n, reason="UNASSIGNED_LINE"))
        if n in episodes or n in heads or not current or current["unit"] != uid:
            ident, label, _ = heads.get(n, (None, None, None))
            current = dict(kind="scene" if label else "fragment", first_line=n, last_line=n,
                           occurrence=1, scene_id=ident, heading=label, unit=uid, episode=episode)
            result["scenes"].append(current)
        current["last_line"] = n
    for scene in result["scenes"]:
        start, end = scene["first_line"], scene["last_line"]
        body = "\n".join("" if n in omitted else heads[n][2] if n in heads else lines[n-1]
                         for n in range(start, end+1))
        for speech in speech_candidates(body, start):
            row = dict(speech, scene_id=scene["scene_id"], unit=scene["unit"])
            result["utterances"].append(row)
            if row["uncertain"]:
                result["unresolved"].append(dict(row, reason="SPEECH_UNCERTAIN"))
        if not scene["scene_id"]:
            result["unresolved"].append(dict(scene, reason="SCENE_MAPPING_REQUIRED"))
    if not result["scenes"]:
        return unknown("NO_AUTHORIZED_CONTENT")
    return result


def context(config, workline):
    data, root = load_config(config)
    state = checked_state(data, read_json(root / data["state_file"]))
    script = read_script(root, data)
    source = source_view(data, state, workline, script, state["current_phase"])
    bounds = source["scope"]
    lines = script["content"].splitlines(keepends=True)
    # A pre-decision query can inspect its configured input, but conveys no production grant.
    inspection = (bounds["requested"] == "all" and not any(
        d["key"] in ("scope", "authorization") for d in state.get("decisions", []))
        and any(x["reason"] == "USER_DECISION_RECORD_REQUIRED" for x in source["unresolved"]))
    if "first_line" not in bounds and not inspection:
        script["content"] = ""
    elif bounds["requested"] not in _ALL:
        script["content"] = "".join(lines[bounds["first_line"]-1:bounds["last_line"]])
    try:
        _, _, rows, diagnostics = records(config, workline, state_override=state)
    except (ValueError, OSError) as exc:
        rows = []
        diagnostics = [dict(code=getattr(exc, "code", "UNREADABLE"), detail=str(exc), severity="error")]
    local = [r for r in rows if r["scope"]["workline"] == workline]
    if local and source["unresolved"] and not any(d.get("severity") == "error" for d in diagnostics):
        from production_validation import _source_map, _source_notes
        inv = next((r["payload"] for r in local if r["kind"] == "inventory"), {})
        known = set(inv.get("scene_ids", [])) or {r["payload"]["scene_id"] for r in local if r["kind"] == "storyboard"}
        failures = []
        def unresolved(stage, code, item, actual, status="FAIL"):
            failures.append(dict(item, reason=code))
        notes = _source_notes(root, local)
        mapped = _source_map(source, inv, known, notes, unresolved)
        source["bindings"] = mapped
        for item in source["unresolved"]:
            if item["reason"] == "SCENE_MAPPING_REQUIRED":
                continue
            if item["reason"] == "SPEECH_UNCERTAIN":
                from production_validation import _speech_decision
                if _speech_decision(item, notes):
                    continue
            failures.append(item)
        source["unresolved"] = failures
    if inspection:
        source["status"] = "UNVERIFIED"
    else:
        for item in source["unresolved"]:
            diag = dict(code=item["reason"], evidence=item)
            if item.get("kind") == "scope":
                diag.update(field="script_input.scope", actual=bounds["requested"],
                            limit="同版原稿与授权集目一致的唯一行界", reason=item["reason"],
                            status="UNVERIFIED", evidence=bounds)
            diagnostics.append(diag)
    return {"scope": {"project": data["production_project_id"], "workline": workline},
            "script": script, "records": rows, "diagnostics": diagnostics,
            "coverage": {"indexed_records": len(rows), "source": source}}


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
        refs.extend(link["panel_ref"] for link in payload.get("panel_map", []))
        refs.extend(item["ref"] for item in payload.get("reference_plan",[]) if isinstance(item,dict) and isinstance(item.get("ref"),dict))
    if row["kind"] == "generation_segment":
        segment = payload.get("segment", payload)
        if isinstance(segment, dict):
            refs.extend(segment[k] for k in ("entry_state_ref", "exit_state_ref", "reference_plan_ref")
                        if isinstance(segment.get(k), dict))
            refs.extend(item["ref"] for item in segment.get("reference_plan", [])
                        if isinstance(item, dict) and isinstance(item.get("ref"), dict))
    return list({json.dumps(r,sort_keys=True,ensure_ascii=False):r for r in refs}.values())


def _audit_refs(row, rows, evidence, links):
    """Only matched placement uses can consult an otherwise hidden return."""
    if links:
        ordinary = []
        for ref in row["payload"]["uses"]:
            route = next((edge for edge in links if edge["source"] == ref), None)
            if route is None:
                ordinary.append(ref)
                continue
            if not route["adjacent"]:
                # Even an empty evidence list must reach reference_targets.
                yield ref, False, evidence
        row = dict(row, payload=dict(row["payload"], uses=ordinary))
    # Even a relation to the same target must pass the normal resolver.
    for ref, declared in _declared_refs(row):
        yield ref, declared, rows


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
        required = {panel["shot_ref"]}
        if panel.get("selection_kind") == "production":
            required.update(ref["id"] for ref in panel.get("source_refs", []) if ref["kind"] == "shot")
        candidates = [b for shot in sorted(required) for b in boards.get(shot, [])]
        pending = [(workline, row["id"])]
        seen = set()
        while pending:
            node = pending.pop()
            if node not in seen:
                seen.add(node)
                pending.extend(current[node] - seen)
        reachable.update(seen)
        unique = all(len(boards.get(shot, [])) == 1 for shot in required)
        if unique and all((workline, b["id"]) in seen for b in candidates):
            continue
        bad = bool(seen & invalid) or not unique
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

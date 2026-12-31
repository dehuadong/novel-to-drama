"""Read-only project record queries over explicitly registered Markdown sources."""
from production_state import unit_basis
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


def _pair_rows(root, data, workline, artifact):
    from production_records import read_pair, locator_text
    source, obj = read_pair(root, artifact)
    for item in obj["records"]:
        _, line = locator_text(source, item["locator"])
        payload = {"id": item["id"], "kind": item["kind"], "uses": item["uses"], **item["data"]}
        yield {"id": item["id"], "kind": item["kind"],
            "scope": {"project": data["production_project_id"], "workline": artifact["workline"]},
            "access": {"requested_workline": workline, "shared": artifact["workline"] != workline},
            "source_locator": {"artifact_id": artifact["artifact_id"], "path": artifact["path"],
                               "record_path": artifact["record_path"], "record_id": item["id"],
                               "locator": item["locator"], "line": line},
            "version": {"revision": artifact["revision"], "sha256": artifact["sha256"]},
            "record_sha256": artifact["record_sha256"], "payload": payload}


def records(config, workline, *, grants=None, include_reviews=False, state_override=None, check_panels=False):
    from production_records import workline as check_workline, validate_links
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
        for row in _pair_rows(root, data, workline, artifact):
            key = (artifact["workline"], row["id"])
            if key in seen:
                raise ConfigError("DUPLICATE_RECORD", str(key))
            seen.add(key)
            result.append(row)
    from production_decisions import director_contract
    if director_contract(data) and any(p["phase"]=="P11" and p["lifecycle"]=="accepted" for p in state["phases"]):
        from production_records import plan_boards
        from production_storyboard import registered_director_plan
        from production_contract import director_review_key, has_director_review, safe, snapshot
        for board in result:
            if board["kind"] != "storyboard" or board["scope"]["workline"] != workline:
                continue
            try:
                uid, sources = plan_boards(result,board["scope"],board["payload"]["scene_id"])
                if sources[0] is not board:
                    continue
                frozen = registered_director_plan(root,data,state,uid,sources,verify=True)
                ledger = snapshot(safe(root,f"交付/{workline}/分集登记/{uid}.md")) or ""
                facts = unit_basis(state, workline, uid, ledger)
                if not has_director_review(ledger,director_review_key(root,sources,result,state), facts):
                    raise ConfigError("BOARD_PLAN_UNKNOWN","N2D-P11-T05")
                if facts is None:
                    receipts = [b for b in ledger.split("\n### ") if b.startswith("N2D-P11-T06 · 复验 · ")]
                    verified = (receipts and receipts[-1].startswith("N2D-P11-T06 · 复验 · OBJECTS_CHECKED · ")
                                and "导演生成段版本 · " + frozen["director_revision"] in receipts[-1].splitlines())
                else:
                    verified = next((f.get("plan") for f in reversed(facts)
                                     if f["task"] == "N2D-P11-T06" and not f.get("planned")), None) == frozen["director_revision"]
                if not verified:
                    raise ConfigError("BOARD_PLAN_UNKNOWN","N2D-P11-T06")
                board["director_unit"] = uid
                board["verified_director_revision"] = frozen["director_revision"]
                from production_validation import _board_speech
                from production_video import _speaker_identities
                names = _speaker_identities([r for r in result if r["scope"] == board["scope"]])
                for source in sources:
                    if any(shot["speech"] for shot in source["payload"]["ordered_shots"]):
                        speakers = {}
                        for line in _board_speech(root,source,set().union(*names.values())):
                            speakers.setdefault(line["target"],set()).add(line["speaker"])
                        source["director_speakers"] = {shot: sorted(names) for shot, names in speakers.items()}
            except ConfigError as exc:
                diagnostics.append(dict(code=exc.code,id=board["id"],detail=str(exc)))
    # Keep stale edges in impact traversal, but never use them as current evidence.
    # A diagnostic view can resolve an external endpoint without treating its
    # episode as a local deliverable or replaying the other episode's tasks.
    support = getattr(state, "support", ())
    lookup = result + [r for r in support if (r["scope"]["workline"], r["id"]) not in seen]
    grants.update(getattr(state, "support_grants", {}))
    current = {(r["scope"]["workline"], r["id"]): set() for r in lookup} if check_panels else None
    invalid = set()
    for row in result:
        key = (row["scope"]["workline"], row["id"])
        for ref, declared in _declared_refs(row):
            if is_script_ref(ref, data["production_project_id"]):
                continue
            targets, error = reference_targets(ref, data["production_project_id"], lookup)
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
    validate_links(result, workline, grants, diagnostics, decisions=state.get("decisions", []),
                   aspect_ratio=data.get("production_spec", {}).get("aspect_ratio"))
    if current is not None:
        _panel_dependencies(result, workline, current, invalid, diagnostics)
    if not result:
        diagnostics.append({"code": "NO_INDEXED_RECORDS"})
    return data, root, result, diagnostics


def query(config, workline, kind, key=None, at=None):
    data, root, rows, diagnostics = (review_records(config, workline) if kind == "professional_review" else records(config, workline))
    if kind == "asset_index":
        return asset_index(data, root, workline, rows, diagnostics, key, at)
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
    r"(?:INT|EXT|INT/EXT)\.\s+|(?:内景|外景|内|外)[ .·/，：:-]+|\d+[-－]\d+\s+)")
_EPISODE_HEAD = re.compile(r"^(?:EP\d{4}|第[零〇一二三四五六七八九十百千两0-9]+集)")
_ALL = ("all", "全稿", "全片", "全文", "全剧")


def script_lines(content):
    """Strip markup only for recognition. Preserve original line numbers and literal dialogue."""
    from production_video import _script_quote_spans
    raw = content.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.split("\n")
    quoted = set()
    for start, end in _script_quote_spans(raw):
        quoted.update(range(raw.count("\n", 0, start)+2, raw.count("\n", 0, end)+2))
    heads, episodes, omitted = {}, {}, set()
    example = comment = directory = False
    for n, line in enumerate(lines, 1):
        if n in quoted:
            continue
        title = line.strip().lstrip("#").strip().strip("*")
        if directory and (not title or title == "正文" or line.startswith("#")):
            directory = False
        if title.rstrip("：:") in ("目录", "示例", "样例"):
            directory = True
        if directory or title == "正文":
            omitted.add(n)
            continue
        if title.startswith("<!--"):
            comment = True
        if comment:
            omitted.add(n)
            comment = "-->" not in title
            continue
        if title.startswith("```"):
            example = not example
            omitted.add(n)
            continue
        if example or re.match(r"^(?:目录|示例|例子|注释|注|样例)(?:[：:\s]|$)|^>|^[-*] \[|\.{3,}\s*\d+$", title):
            omitted.add(n)
            continue
        ep = _EPISODE_HEAD.match(title)
        if ep:
            episodes[n] = ep[0]
            title = title[ep.end():].lstrip(" ：:·")
            if not title:
                omitted.add(n)
        match = _SCENE_HEAD.match(title)
        if match:
            heads[n] = (match["id"], match[0], title[match.end():].lstrip(" ：:·"))
    return lines, heads, episodes, omitted


def source_bounds(scope, lines, heads, episodes, roster):
    if scope in _ALL:
        return 1, len(lines)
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
    if "至" in scope:
        left, right = scope.split("至", 1)
        first = [n for n, line in enumerate(lines, 1) if line.strip() == left.strip()]
        last = [n for n, line in enumerate(lines, 1) if line.strip() == right.strip()]
        if len(first) == len(last) == 1:
            return first[0], last[0]
    return None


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
    if phase and project_readiness(data, state, phase, wl)["missing"]:
        return unknown("USER_DECISION_RECORD_REQUIRED")
    roster = {}
    if any(d["key"] == "delivery_units" and d["scope"].get("workline") == wl
           and d["scope"].get("revision") == script["revision"] for d in state.get("decisions", [])):
        from audit_contract import catalog
        roster, _ = catalog(data, state, wl)
    lines, heads, episodes, omitted = script_lines(script["content"])
    origins = script.get("origins", [])
    for origin in origins:
        episodes[origin["lines"][0]] = origin["unit"]
    bounds = source_bounds(request, lines, heads, episodes, roster)
    def valid(pair):
        return (isinstance(pair, (list, tuple)) and len(pair) == 2 and all(type(x) is int for x in pair)
                and 1 <= pair[0] <= pair[1] <= len(lines))
    if not valid(bounds):
        return unknown("SCOPE_NOT_LOCATED")
    lo, hi = bounds
    assignment, ranges = {}, {}
    for key, item in roster.items():
        span = item.get("lines")
        if span is None:
            span = source_bounds(item["range"], lines, heads, episodes, {})
            if not span and len(roster) == 1:
                span = bounds
        if not valid(span) or span[0] < lo or span[1] > hi:
            return unknown("UNIT_SPAN_REQUIRED")
        if origins and any(o["unit"] != key and o["lines"][0] <= span[1] and o["lines"][1] >= span[0]
                           for o in origins):
            return unknown("UNIT_SPAN_CONFLICT")
        ranges[key] = span
        for n in range(span[0], span[1]+1):
            if n in assignment:
                return unknown("UNIT_SPAN_CONFLICT")
            assignment[n] = key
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
        if not roster and episode and episode.startswith("EP"):
            uid = episode
        if roster and not uid:
            result["unresolved"].append(dict(kind="unit", first_line=n, last_line=n, reason="UNASSIGNED_LINE"))
        if n in heads or not current or current["unit"] != uid:
            ident, label, _ = heads.get(n, (None, None, None))
            current = dict(kind="scene" if label else "fragment", first_line=n, last_line=n,
                           occurrence=1, scene_id=ident, heading=label, unit=uid, episode=episode)
            result["scenes"].append(current)
        current["last_line"] = n
    for scene in result["scenes"]:
        start, end = scene["first_line"], scene["last_line"]
        if origins:
            scene["origins"] = [dict(path=o["path"], revision=o["revision"],
                                     first=o["first"] + max(start-o["lines"][0], 0),
                                     last=o["first"] + min(end, o["lines"][1])-o["lines"][0])
                                for o in origins if o["lines"][0] <= end and o["lines"][1] >= start]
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


def _scene_of(row):
    path = row["source_locator"]["path"]
    match = re.search(r"/(SC\d{6})(?:/|\.md$)", path)
    return row["payload"].get("scene_id") or (match.group(1) if match else None)


def _unit_of(row, source_units):
    parts = row["source_locator"]["path"].split("/")
    if parts[0].startswith(("P11-", "P14-")) and len(parts) > 3 and parts[2] in source_units:
        return parts[2]
    if parts[0].startswith(("P12-", "P13-")):
        return parts[-1].split("-")[0] if parts[-1].split("-")[0] in source_units else None
    return row["payload"].get("unit")


def _selection(units, requested):
    keys = requested.split(",")
    if not requested or [u for u in units if u in keys] != keys:
        raise ConfigError("INVALID_UNIT_SELECTION", requested)
    return keys


def _dependencies(roots, resolve, project, units, grants):
    """Walk only consumed records. A narrative edge is evidence, not a build dependency."""
    def key(r):
        return r["scope"]["workline"], r["id"]
    pending = list(roots)
    visited, graph, issues = {}, {}, []
    while pending:
        row = pending.pop()
        owner = key(row)
        if owner in visited:
            continue
        visited[owner] = row
        graph[owner] = set()
        links = [(ref, shared, False) for ref, shared in _declared_refs(row)]
        for relation in row["payload"].get("relations", []):
            if relation["role"] == "narrative_continuity":
                links.append((relation.get("to"), False, True))
        for ref, shared, neighbor in links:
            if is_script_ref(ref, project):
                continue
            targets, error = resolve(ref)
            if error:
                issues.append(dict(code=error, id=row["id"], ref=ref))
                continue
            for target in targets:
                problem = None
                if not _edge_allowed(row, target, shared, grants):
                    problem = "CROSS_WORKLINE_REFERENCE"
                elif any(ref[k] != target["version"][k] for k in ("revision", "sha256") if k in ref):
                    problem = "STALE_REFERENCE"
                elif neighbor:
                    left, right = _unit_of(row, units), _unit_of(target, units)
                    if left not in units or right not in units or abs(units.index(left)-units.index(right)) > 1:
                        problem = "INVALID_NEIGHBOR"
                if problem:
                    issues.append(dict(code=problem, id=row["id"], ref=ref))
                    continue
                if not neighbor:
                    graph[owner].add(key(target))
                pending.append(target)
    _check_cycles(graph)
    return list(visited.values()), issues


def task_records(roots, rows, units, grants, selected, scenes):
    """Resolve declared dependencies with the same authority as scoped reads."""
    if not roots:
        return []
    project = roots[0]["scope"]["project"]
    def resolve(ref):
        return reference_targets(ref, project, rows)
    reached, issues = _dependencies(roots, resolve, project, list(units), grants)
    if issues:
        raise ConfigError(issues[0]["code"], str(issues[0]))
    if not selected:
        return reached

    # The inventory is an index, not an instruction to send the entire library.
    assets = {r["payload"].get("asset_id") for r in reached}
    images = {r["id"] for r in reached if r["kind"] == "image_target"}
    result = []
    for row in reached:
        if row["kind"] == "inventory" and row["id"] not in selected:
            inv = row["payload"]
            mapping = inv.get("scene_unit_map", {})
            payload = dict(id=row["id"], kind="inventory",
                asset_names={k:v for k,v in inv.get("asset_names", {}).items() if k in assets},
                image_figures=[f for f in inv.get("image_figures", [])
                               if f["image_target_ref"]["record_id"] in images],
                scene_unit_map={k:v for k,v in mapping.items() if k in scenes},
                white_block_checks=[c for c in inv.get("white_block_checks", []) if c["scene_id"] in scenes])
            row = dict(row, payload=payload)
        result.append(row)
    return result


class ReadScope:
    """Read-only diagnostic projection. It is never an acceptance grant."""
    def __init__(self, config, wl, requested, scene=None, phase=None, record_id=None):
        from audit_contract import catalog, check_unit_decisions
        from production_contract import select
        from production_records import AuditView
        data, root = load_config(config)
        state = checked_state(data, read_json(root / data["state_file"]))
        units, grant = catalog(data, state, wl)
        keys = _selection(units, requested)
        script = read_script(root, data)
        phase = phase or state["current_phase"]
        enabled = data["scope"]["enabled_phases"]
        if phase not in enabled:
            raise ConfigError("PHASE_OUTSIDE_PART", phase)
        due = sorted(p for p in enabled if p <= phase)
        for uid in keys:
            for stage in due:
                check_unit_decisions(data, dict(state, current_phase=stage), wl, uid)
        full = source_view(data, state, wl, script, phase)
        if "first_line" not in full["scope"]:
            raise ConfigError(full["unresolved"][0]["reason"], wl)
        scenes = [s for s in full["scenes"] if s["unit"] in keys and
                  (scene is None or scene == s["scene_id"])]
        if scene is not None and (len(keys) != 1 or not scene or len(scenes) != 1):
            raise ConfigError("SCENE_NOT_AUTHORIZED", str(scene))
        for uid in keys:
            if not any(s["unit"] == uid for s in scenes):
                raise ConfigError("NO_AUTHORIZED_CONTENT", uid)
        self.views = {}
        self.issues = []
        roots, cache, grants = {}, {}, {}
        coverage_rows = []
        registered = {(a["workline"], a["artifact_id"]): a for a in state["artifacts"]}

        def load(a):
            identity = a["workline"], a["artifact_id"]
            if identity not in cache:
                grants[identity] = shared_with(a)
                cache[identity] = list(_pair_rows(root, data, wl, a))
            return cache[identity]

        def resolve(ref):
            if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict) or not ref.get("artifact_id"):
                return [], "INVALID_REFERENCE"
            line = ref["scope"].get("workline", wl)
            a = registered.get((line, ref["artifact_id"]))
            if line != wl and (not a or wl not in shared_with(a)):
                return [], "CROSS_WORKLINE_REFERENCE"
            try:
                candidates = load(a) if a else []
            except (ValueError, OSError) as exc:
                return [], getattr(exc, "code", "UNREADABLE")
            return reference_targets(ref, data["production_project_id"], candidates)

        all_rows = {}
        for uid in keys:
            view = AuditView(state, wl, due, uid, len(units) > 1)
            self.views[uid] = view
            local = []
            for artifact in view["artifacts"]:
                try:
                    local.extend(load(artifact))
                except (ValueError, OSError) as exc:
                    self.issues.append(dict(code=getattr(exc, "code", "UNREADABLE"), unit=uid,
                                            path=artifact["path"], detail=str(exc)))
            try:
                selected, _ = select(local, uid, wl, len(units) == 1)
            except ConfigError as exc:
                self.issues.append(dict(code=exc.code, unit=uid))
                selected = local
            coverage_rows.extend(selected)
            if record_id:
                selected = [r for r in selected if r["id"] == record_id
                            and uid in r["payload"].get("usage_units", [uid])]
                if not selected:
                    raise ConfigError("MISSING_INPUT", record_id)
            seeds = []
            for row in selected:
                if scene and _scene_of(row) != scene and row["kind"] not in ("inventory", "style"):
                    continue
                if (wl, row["id"]) in roots and roots[wl, row["id"]] is not row:
                    raise ConfigError("DUPLICATE_RECORD", row["id"])
                roots[wl, row["id"]] = row
                seeds.append(row)
            reached, missing = _dependencies(seeds, resolve, data["production_project_id"], list(units), grants)
            if record_id and not seeds:
                raise ConfigError("MISSING_INPUT", record_id)
            view.support = [r for r in reached if r["scope"]["workline"] != wl or _unit_of(r, units) not in (None, uid)]
            view.support_grants = grants
            all_rows.update(((r["scope"]["workline"], r["id"]), r) for r in reached)
            self.issues.extend(missing)
        self.grants = grants
        self.roots = set(roots)
        self.rows = list(all_rows.values())
        inventory = next((r["payload"] for r in coverage_rows if r["kind"] == "inventory"), {})
        mapping = inventory.get("scene_unit_map", {})

        def covered(s):
            return (s["unit"] in inventory.get("unit_ids", []) and s["scene_id"] in inventory.get("scene_ids", [])
                    and mapping.get(s["scene_id"], s["unit"]) == s["unit"])

        absent = [s for s in full["scenes"] if not covered(s)]
        boards = {(_unit_of(r, units), _scene_of(r)) for r in coverage_rows if r["kind"] == "storyboard"}
        for s in scenes:
            if s["scene_id"] and not covered(s):
                self.issues.append(dict(code="SOURCE_SCENE_MISSING", location=s))
            elif s["scene_id"] and "P11" in due and (s["unit"], s["scene_id"]) not in boards:
                self.issues.append(dict(code="SOURCE_BOARD_MISSING", location=s))

        def selected_line(x):
            return not x.get("unit") or (x["unit"] in keys and (not scene or x.get("scene_id") == scene))

        self.source = dict(full, scenes=scenes, utterances=[x for x in full["utterances"] if selected_line(x)],
                           unresolved=[x for x in full["unresolved"] if selected_line(x)])
        spans = [(s["first_line"], s["last_line"]) for s in scenes]
        self.source["scope"] = dict(full["scope"], unit=keys[0] if len(keys) == 1 else None,
                                    first_line=spans[0][0], last_line=spans[-1][1], spans=spans)
        lines = script["content"].splitlines(keepends=True)
        self.script = dict(script, content="".join("".join(lines[a-1:b]) for a, b in spans))
        if "origins" in script:
            self.script.update(origins=[o for o in script["origins"] if o["unit"] in keys],
                               returned_chars=len(self.script["content"]))
        dependencies = [r for r in self.rows if (r["scope"]["workline"], r["id"]) not in roots]
        needed = {(_unit_of(r, units), _scene_of(r)) for r in dependencies if r["scope"]["workline"] == wl}
        for uid in {u for u, _ in needed if u} - set(keys):
            if uid not in units:
                raise ConfigError("UNIT_NOT_AUTHORIZED", uid)
            check_unit_decisions(data, dict(state, current_phase=phase), wl, uid)
        required = [x for x in full["unresolved"] if not selected_line(x) and
                    ((x.get("unit"), x.get("scene_id")) in needed or (x.get("unit"), None) in needed)]
        for x in self.source["unresolved"] + required:
            self.issues.append(dict(code=x["reason"], evidence=x, severity="warning"))
        for issue in self.issues:
            issue.setdefault("severity", "error")
        self.ids = {(r["scope"]["workline"], r["id"]) for r in self.rows}
        # Global coverage must not copy unrelated dialogue into a local script slice.
        unresolved = [{k: x[k] for k in ("reason", "unit", "scene_id", "first_line", "last_line") if k in x}
                      for x in full["unresolved"]]
        self.report = dict(read_only=True, acceptance="NOT_EVALUATED", phase=phase, workline=wl,
            roster=dict(decision=grant["decision_id"], revision=script["revision"], units=list(units),
                        scene_count=len(full["scenes"]), missing_scenes=absent, unresolved=unresolved,
                        status="PARTIAL" if unresolved or absent else "INDEXED"),
            selected=dict(units=keys, scene=scene, scenes=scenes, scene_count=len(scenes), record_count=len(roots)),
            dependency_count=len(dependencies),
            dependencies=[dict(scope=r["scope"], version=r["version"], record_sha256=r["record_sha256"],
                               **r["source_locator"]) for r in dependencies],
            boundaries=[dict(left=a, right=b, status="NOT_EVALUATED") for a, b in zip(units, list(units)[1:])
                        if a in keys or b in keys], issues=self.issues)


def context(config, workline, *, selection=None):
    if selection:
        return dict(scope=selection.source["scope"], script=selection.script, records=selection.rows,
                    diagnostics=selection.issues, coverage=dict(indexed_records=len(selection.rows),
                    source=selection.source, projection=selection.report))
    data, root = load_config(config)
    state = checked_state(data, read_json(root / data["state_file"]))
    script = read_script(root, data)
    source = source_view(data, state, workline, script, state["current_phase"])
    bounds = source["scope"]
    lines = script["content"].removeprefix("\ufeff").replace("\r\n","\n").replace("\r","\n").split("\n")
    # A pre-decision query can inspect its configured input, but conveys no production grant.
    inspection = (bounds["requested"] == "all" and not any(
        d["key"] in ("scope", "authorization") for d in state.get("decisions", []))
        and any(x["reason"] == "USER_DECISION_RECORD_REQUIRED" for x in source["unresolved"]))
    if "first_line" not in bounds and not inspection:
        script["content"] = ""
    elif bounds["requested"] not in _ALL:
        script["content"] = "\n".join(lines[bounds["first_line"]-1:bounds["last_line"]])
    if "origins" in script:
        script["returned_chars"] = len(script["content"])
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
        diagnostics.extend(dict(code=x["reason"], evidence=x) for x in source["unresolved"])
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
        for link in payload.get("panel_map", []):
            if "cells" in link:
                refs.extend(cell.get("panel_ref") or cell["board_ref"] for cell in link["cells"])
            else:
                refs.append(link["panel_ref"])
        for item in payload.get("reference_plan", []):
            ref = item.get("ref")
            if not isinstance(ref,dict):
                continue
            # A local page is a locator inside this wiring record, never an external dependency.
            n = ref.get("page")
            pages = payload.get("pages",[])
            if (item.get("representation")=="CLEAN_GRID" and type(n) is int
                    and isinstance(pages,list) and 1 <= n <= len(pages) and isinstance(pages[n-1],dict)
                    and ref["scope"]==row["scope"] and ref["record_id"]==row["id"]
                    and ref["artifact_id"]==row["source_locator"]["artifact_id"]
                    and ref["revision"]==row["version"]["revision"] and pages[n-1].get("page")==n
                    and ref.get("plan_revision")==payload.get("plan_revision")==pages[n-1].get("revision")
                    and ref.get("panels")==pages[n-1].get("panels") and ref.get("panels")):
                continue
            refs.append(ref)
    if row["kind"] == "generation_segment":
        segment = payload.get("segment", payload)
        if "director_segment_ref" in payload:
            parent = payload["director_segment_ref"]
            refs.append(dict(scope=parent["scope"],artifact_id=parent["artifact_id"],
                             record_id=parent["storyboard_id"],revision=parent["revision"]))
        if isinstance(segment, dict):
            refs.extend(segment[k] for k in ("entry_state_ref", "exit_state_ref", "reference_plan_ref")
                        if isinstance(segment.get(k), dict))
            refs.extend(item["ref"] for item in segment.get("reference_plan", [])
                        if isinstance(item, dict) and isinstance(item.get("ref"), dict))
    return list({json.dumps(r,sort_keys=True,ensure_ascii=False):r for r in refs}.values())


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
             package=None, selector=None, *, selection=None):
    grants = {}
    try:
        data, root, rows, diagnostics = records(config, workline, grants=grants, check_panels=True)
    except (ConfigError, OSError) as exc:
        if not selection or package is not None:
            raise
        # A remote missing pair prevents complete reverse lookup, not local diagnosis.
        data, root = load_config(config)
        rows = selection.rows
        grants = selection.grants
        diagnostics = [dict(code="REVERSE_SCOPE_UNVERIFIED", reason=getattr(exc, "code", "UNREADABLE"),
                            detail=str(exc))]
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
    if record_id is not None and any(r["kind"] == "image_target" for r in candidates):
        # A selector describes a proposed edit, not proof that the other blocks are unchanged.
        owners = {r["scope"]["workline"] for r in candidates}
        siblings = {(r["scope"]["workline"], r["id"]) for r in rows
                    if r["scope"]["workline"] in owners and r["source_locator"]["artifact_id"] == artifact_id}
        rebound = [r for r in rows if r["kind"] == "inventory" and any(
            f["image_target_ref"]["artifact_id"] == artifact_id and
            f["image_target_ref"]["scope"].get("workline") in owners for f in r["payload"]["image_figures"])]
        rebound.extend(r for r in rows if (r["scope"]["workline"], r["id"]) in siblings
                       or graph[r["scope"]["workline"], r["id"]] & siblings)
        units = next((r["payload"]["unit_ids"] for r in rows if r["kind"] == "inventory"
                      and r["scope"]["workline"] == workline), [])
        def impact(items):
            used = {_unit_of(r, units) for r in items}
            return dict(units=[u for u in units if u in used],
                        sources=[r["source_locator"] for r in items])
        result["asset_impact"] = dict(basis="DECLARED_RECORD", file_rebind=impact(rebound if changed else []),
                                      content_review=impact(changed))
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
    if selection:
        result["coverage"]["projection"] = selection.report
        result["diagnostics"].extend(selection.issues)
        result["outside_selection"] = [r["source_locator"] for r in changed
                                       if (r["scope"]["workline"], r["id"]) not in selection.ids]
        result["records"] = [r for r in changed if (r["scope"]["workline"], r["id"]) in selection.ids]
        result["coverage"]["matched"] = len(result["records"])
    return result


def asset_index(data, root, wl, rows, diagnostics, key=None, at=None):
    """Build a read-only view over registered figures. A usage is never a release."""
    from audit_contract import catalog
    from production_records import require_matching_white, white_state_at
    scope = dict(project=data["production_project_id"], workline=wl)
    local = [r for r in rows if r["scope"] == scope]
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"), None)
    if not inventory:
        raise ConfigError("INVENTORY_REQUIRED", wl)
    registered = inventory["unit_ids"]
    state = read_json(root / data["state_file"])
    try:
        roster = list(catalog(data, state, wl)[0])
    except ConfigError as exc:
        diagnostics.append(dict(code=exc.code, detail=str(exc)))
        roster = []
    units = [u for u in roster if u in registered] + [u for u in registered if u not in roster]
    if at is not None:
        if len(_selection(roster or units, at)) != 1:
            raise ConfigError("INVALID_UNIT_SELECTION", at)
    by_id = {r["id"]: r for r in local}
    figures, index, history = {}, {}, []
    def issue(target, code, **location):
        target["issues"].append(dict(code=code, figure_number=target["figure_number"], **location))

    for item in sorted(inventory["image_figures"], key=lambda x: x["figure_number"]):
        if item["state"] != "active":
            history.append(item)
            continue
        ref = item["image_target_ref"]
        row = by_id.get(ref["record_id"])
        if not row or ref["scope"] != scope or row["source_locator"]["artifact_id"] != ref["artifact_id"]:
            raise ConfigError("IMAGE_FIGURE_MISMATCH", item)
        p = row["payload"]
        n = item["figure_number"]
        target = dict(item, id=row["id"], kind=row["kind"], scope=scope, version=row["version"],
                      source_locator=row["source_locator"], record_sha256=row["record_sha256"],
                      category=p.get("category", row["kind"]), asset_id=p.get("asset_id"),
                      identity_id=p.get("identity_id"), template_id=p.get("template_id"),
                      status=p.get("status"), reference_roles=p.get("reference_roles", []),
                      candidates=[u for u in units if u in p.get("unit_ids", units)],
                      declared=p.get("usage_units", []), usages=[], issues=[], sources=[],
                      release="NOT_EVALUATED")
        if any(ref[k] != row["version"][k] for k in ("revision", "sha256") if k in ref):
            issue(target, "STALE_REFERENCE", ref=ref)
        if p.get("template_id") in ("CHAR-4", "CHAR-8", "SCENE-MASTER", "WHITE-EMPTY"):
            target["restriction"] = "SOURCE_ONLY"
        figures[n] = target
        index[row["id"], ref.get("page")] = target

    def resolve(ref):
        if ref.get("scope") == scope:
            target = index.get((ref.get("record_id"), ref.get("page")))
            if target and target["source_locator"]["artifact_id"] == ref.get("artifact_id"):
                return target

    for target in figures.values():
        row = by_id[target["id"]]
        if row["kind"] != "image_target":
            continue
        p = row["payload"]
        target["asset_ref"] = p["asset_ref"]
        parent = by_id.get(p["asset_ref"]["record_id"])
        if parent:
            target["asset_name"] = parent["payload"].get("asset_name")
            target["parent_asset_ref"] = parent["payload"].get("parent_asset_ref")
        target["source_refs"] = p["source_refs"]
        for ref in build_refs(row):
            source = resolve(ref)
            if source and source["figure_number"] not in target["sources"]:
                target["sources"].append(source["figure_number"])
        for d in diagnostics:
            if d.get("id") == row["id"]:
                issue(target, d["code"], ref=d.get("ref"))
        if p.get("creation_mode") == "derivative" and not any(resolve(r) for r in p["source_refs"]):
            issue(target, "DERIVATIVE_MASTER_REQUIRED")

    _check_cycles({n: set(t["sources"]) for n, t in figures.items()})

    def trace(target, usage, chain):
        n = target["figure_number"]
        unit = usage["unit"]
        if not chain and any(usage["ref"].get(k, target["version"][k]) != target["version"][k]
                             for k in ("revision", "sha256")):
            issue(target, "STALE_REFERENCE", unit=unit, ref=usage["ref"])
        if unit not in target["candidates"]:
            issue(target, "ASSET_UNIT_EXCLUDED", unit=unit, source=usage["source"])
        if usage["relation"] == "direct" and "usage_units" in by_id[target["id"]]["payload"] and unit not in target["declared"]:
            issue(target, "ASSET_DECLARATION_CONFLICT", unit=unit, scene=usage["scene"])
        target["usages"].append(dict(usage, chain=chain + [n]))
        for base in target["sources"]:
            trace(figures[base], dict(usage, relation="indirect"), chain + [n])

    # Iterate the approved order, never invent a shot from a scene-level use.
    def position(row):
        uid = _unit_of(row, units)
        return (units.index(uid) if uid in units else len(units), _scene_of(row) or "", row["id"])
    for row in sorted(local, key=position):
        p = row["payload"]
        if row["kind"] not in ("storyboard", "reference_plan"):
            continue
        scene = _scene_of(row)
        unit = _unit_of(row, units) or inventory.get("scene_unit_map", {}).get(scene)
        if not unit and len(units) == 1:
            unit = units[0]
        pos = dict(unit=unit, scene=scene, source=row["source_locator"], version=row["version"])
        if row["kind"] == "storyboard":
            for ref in p["uses"]:
                target = resolve(ref)
                if target:
                    trace(target, dict(pos, relation="direct", ref=ref), [])
                elif ref.get("record_id") in by_id and by_id[ref["record_id"]]["kind"] == "image_target":
                    diagnostics.append(dict(code="INACTIVE_OR_MISMATCHED_FIGURE", id=row["id"], ref=ref))
            for shot in p["ordered_shots"]:
                ref = shot.get("entry_white_ref") or shot.get("entry_layout_ref")
                if not ref:
                    continue
                target = resolve(ref)
                if not target:
                    diagnostics.append(dict(code="UNRESOLVED_REFERENCE", id=row["id"], ref=ref))
                    continue
                point = dict(shot=shot["shot_id"], phase=(shot["phase_ids"] or [None])[0])
                try:
                    state_at_entry = white_state_at(p, dict(shot_ref=point["shot"],
                        phase_refs=shot["phase_ids"], source_interval=dict(start_ms=0)))
                    require_matching_white(state_at_entry, by_id[target["id"]]["payload"])
                except ConfigError as exc:
                    issue(target, exc.code, unit=unit, scene=scene, **point)
                trace(target, dict(pos, relation="direct", ref=ref, **point), [])
        else:
            for item in p["reference_plan"]:
                if item.get("media_type") != "image" or "source" in item:
                    continue
                target = figures[item["figure_number"]]
                if resolve(item["ref"]) is not target:
                    issue(target, "IMAGE_FIGURE_MISMATCH", unit=unit, source=row["id"])
                    continue
                if target.get("restriction") == "SOURCE_ONLY":
                    issue(target, "SOURCE_ONLY_REFERENCE", unit=unit, source=row["id"])
                    continue
                use = dict(pos, relation="execution", ref=item["ref"], status=item["status"],
                           segment=p.get("segment_ref"))
                trace(target, use, [])
                if item["status"] == "mounted":
                    from production_video import _media
                    segment = p["segment_ref"]
                    try:
                        owner = by_id[segment["record_id"]]
                        if (owner["source_locator"]["artifact_id"] != segment["artifact_id"]
                                or owner["version"]["revision"] != segment["revision"]
                                or segment["scope"] != scope or target["issues"]):
                            raise ConfigError("STALE_REFERENCE", row["id"])
                        _media(root, owner["id"], item["ref"], item, p["reference_bindings"],
                               owner["payload"]["model_key"], panel=item["representation"] == "CLEAN_GRID")
                    except (ConfigError, KeyError, OSError) as exc:
                        issue(target, getattr(exc, "code", "UNVERIFIED_MOUNT_CLAIM"), source=row["id"])
                        continue
                    target["usages"].append(dict(use, relation="mounted", evidence=item["mount_evidence"],
                                                slot=item["actual_slot"]))

    # Invalid registered sources cannot become current through an otherwise valid child.
    # A discrepancy at one occurrence does not invalidate the source for other uses.
    invalid = {n for n, t in figures.items() if any("unit" not in d for d in t["issues"])}
    while True:
        pending = {n for n, t in figures.items() if n not in invalid and invalid.intersection(t["sources"])}
        if not pending:
            break
        for n in pending:
            issue(figures[n], "ASSET_SOURCE_UNVERIFIED", sources=sorted(invalid.intersection(figures[n]["sources"])))
        invalid.update(pending)

    selected = []
    for t in figures.values():
        if key is not None and key not in ((t.get("parent_asset_ref") or {}).get("record_id"), t["id"], t["asset_id"], t["identity_id"], t.get("lookup_code"),
                                           str(t["figure_number"]), "图" + str(t["figure_number"])):
            continue
        if at is not None and at not in t["declared"] and not any(u["unit"] == at for u in t["usages"]):
            continue
        t["first_use"] = next((u for u in t["usages"] if u["relation"] in ("direct", "execution")), None)
        t["first_planned_unit"] = next((u for u in units if u in t["declared"]), None)
        if t["issues"]:
            t["release"] = "BLOCKED" if t["figure_number"] in invalid else "REVIEW_OCCURRENCE"
            diagnostics.extend(t["issues"])
        selected.append(t)
    if not selected:
        diagnostics.append(dict(code="NO_INDEXED_MATCH"))
    counts = {}
    for uid in units:
        counts[uid] = {rel: sum(any(u["unit"] == uid and u["relation"] == rel for u in t["usages"])
                                for t in figures.values()) for rel in ("direct", "indirect", "execution", "mounted")}
        counts[uid].update(candidates=sum(uid in t["candidates"] for t in figures.values()),
                           declared=sum(uid in t["declared"] for t in figures.values()),
                           used=sum(any(u["unit"] == uid for u in t["usages"]) for t in figures.values()))
    return dict(scope=scope, records=selected, diagnostics=diagnostics, retired=history,
                coverage=dict(matched=len(selected), indexed_records=len(rows), assets=len(inventory["asset_ids"]),
                              targets=len(figures), roster=roster, registered=units, by_unit=counts))


def _continuity(parts, previous=()):
    """Compare declared boundary facts only. A missing handover is not an inferred event."""
    provided, issues = {}, []
    units = {p["unit"] for p in parts}
    known = {(p["unit"], p["sha256"]): p for p in previous}
    for part in parts:
        key = part["unit"]
        prior = known.get((key, part["sha256"]))
        if prior and any(prior.get(k) != part.get(k) for k in ("requires", "provides", "joint")):
            issues.append(dict(code="SCRIPT_BOUNDARY_CHANGED", unit=key))
        for peer in part.get("joint", []):
            if peer not in units:
                issues.append(dict(code="SCRIPT_GROUP_MISSING", unit=key, peer=peer))
        for fact, value in part.get("requires", {}).items():
            if fact not in provided or provided[fact][1] != value:
                issues.append(dict(code="SCRIPT_CONTINUITY", unit=key, fact=fact,
                                   expected=value, upstream=provided.get(fact)))
        for fact, value in part.get("provides", {}).items():
            provided[fact] = [key, value]
    return issues


def _script_changes(before, after):
    from difflib import SequenceMatcher
    def split(script):
        lines, heads, episodes, _ = script_lines(script["content"])
        units = {o["lines"][0]: o["unit"] for o in script.get("origins", [])} or episodes
        unit, scene, result = None, None, {}
        for n, line in enumerate(lines, 1):
            if n in units and units[n] != unit:
                unit, scene = units[n], None
            if n in heads:
                scene = heads[n][0] or heads[n][1]
            result.setdefault((unit, scene), []).append((n, line))
        return result
    old, new = split(before), split(after)
    changes = []
    for unit, scene in dict.fromkeys([*old, *new]):
        a, b = old.get((unit, scene), []), new.get((unit, scene), [])
        for tag, i, j, k, m in SequenceMatcher(None, [v for _, v in a], [v for _, v in b],
                                                autojunk=False).get_opcodes():
            if tag != "equal":
                changes.append(dict(unit=unit, scene=scene, before=a[i:j], after=b[k:m]))
    return changes


def script_impact(data, before, after, rows, grants, diagnostics, boundaries=()):
    """Trace selected source lines and actual record dependencies, preserving unlocated edges."""
    changes = _script_changes(before, after)
    broken = {d["unit"] for d in boundaries if d["code"] == "SCRIPT_CONTINUITY"}
    seams = [o for o in before.get("origins", []) if o["unit"] in broken]
    project = data["production_project_id"]
    graph = build_graph(rows, project, diagnostics, grants=grants)
    direct, uncertain = {}, []
    lines = before["content"].split("\n")
    for row in rows:
        key = (row["scope"]["workline"], row["id"])
        shots = {s["shot_id"] for s in row["payload"].get("ordered_shots", [])}
        for ref, _ in _declared_refs(row):
            if not is_script_ref(ref, project):
                continue
            selector = ref.get("selector", {})
            span = selector.get("lines") if isinstance(selector, dict) else None
            if (ref.get("sha256") != before["sha256"] or ref.get("revision") != before["revision"]
                    or not isinstance(span, list) or len(span) != 2 or not all(type(n) is int for n in span)
                    or not 1 <= span[0] <= span[1] <= len(lines)
                    or selector.get("shot_id") and selector["shot_id"] not in shots):
                uncertain.append(dict(code="SCRIPT_REFERENCE_UNLOCATED", record=key))
                continue
            for origin in seams:
                if (origin["lines"][0] <= span[1] and origin["lines"][1] >= span[0]
                        and any(selector.get("aspect") == d.get("fact") for d in boundaries
                                if d["unit"] == origin["unit"] and d.get("fact"))):
                    direct.setdefault(key, []).append(dict(lines=span, scene=_scene_of(row), unit=origin["unit"],
                        shot=selector.get("shot_id"), responsibility=selector["aspect"], reason="SCRIPT_CONTINUITY"))
            for change in changes:
                if (any(span[0] <= n <= span[1] for n, _ in change["before"]) or
                        not change["before"] and change["scene"] and change["scene"] == _scene_of(row)):
                    direct.setdefault(key, []).append(dict(lines=span, scene=change["scene"],
                        unit=change["unit"], shot=selector.get("shot_id"), responsibility=selector.get("aspect")))
        scene = _scene_of(row)
        if scene and key not in direct and any(c["scene"] == scene for c in changes) and not any(
                is_script_ref(ref, project) for ref, _ in _declared_refs(row)):
            uncertain.append(dict(code="SCENE_REVIEW_REQUIRED", record=key, scene=scene,
                                  shots=sorted(shots)))
    affected = set(direct)
    while True:
        more = {key for key, deps in graph.items() if deps & affected} - affected
        if not more:
            break
        affected.update(more)
    order = list(dict.fromkeys(o["unit"] for o in after.get("origins", [])))
    changed = {c["unit"] for c in changes}
    indexed = {(r["scope"]["workline"], r["id"]): r for r in rows}
    return dict(changes=changes, adjacent=[[a, b] for a, b in zip(order, order[1:]) if {a, b} & changed],
                review=[dict(workline=w, record=k, references=direct.get((w,k), []),
                             locator=indexed[w,k]["source_locator"], version=indexed[w,k].get("version"))
                        for w,k in sorted(affected)], unverified=uncertain,
                dependencies=diagnostics, professional="NOT_EVALUATED")


def script_request(args, request):
    from pathlib import Path
    import tempfile
    from production_state import (inspect_sources, selected_script, _binding, _available, _preview,
                                  _refresh_questions, config, lock, atomic, schema, _snapshot,
                                  script_guards, verify_source_guards)
    from production_records import _commit_pairs, workline
    if args.action != "select" and args.apply:
        raise ConfigError("READ_ONLY", args.action)
    if args.action == "inspect":
        base = Path.cwd() if args.input == "-" else Path(args.input).resolve().parent
        result = inspect_sources(request, base)
        if "script_input" in result:
            result["diagnostics"].extend(_continuity(result["script_input"]["sources"]))
        return result
    if not args.config:
        raise ConfigError("CONFIG_REQUIRED", args.action)
    path = Path(args.config).absolute()
    root = path.parent
    wl = workline(args.workline)
    _available(root)
    data = read_json(path)
    schema(data, "project")
    if (path != root / "production-project.json" or path.is_symlink() or
            (root / data["production_root"]).resolve() != root or data["state_file"] != "production-state.json"):
        raise ConfigError("CONFIG_LOCATION", str(path))
    state_path = inside(root, data["state_file"])
    if state_path != root / data["state_file"]:
        raise ConfigError("STATE_LOCATION", str(state_path))
    state = checked_state(data, read_json(state_path))
    for pinned in (data["scope"].get("workline"), state.get("workline")):
        if pinned and pinned != wl:
            raise ConfigError("PROJECT_SCOPE_MISMATCH", wl)
    old = data["script_input"]
    if args.action == "read":
        if not isinstance(request.get("select"), list) or not request["select"]:
            raise ConfigError("SCRIPT_UNIT_REQUIRED", "select")
        if "sources" not in old:
            raise ConfigError("SCRIPT_INDEX_REQUIRED", "inspect or use project context")
        from production_state import _unit
        if old["scope"] not in _ALL:
            allowed = {_unit(s) for s in re.split(r"[,，、\s]+", old["scope"])}
            if not {_unit(s) for s in request["select"]} <= allowed:
                raise ConfigError("UNIT_NOT_AUTHORIZED", "use project context for narrower ranges")
        return selected_script(root, data, request["select"])
    config(path, data)
    checked_state(data, state, root, wl)
    before = read_script(root, data)
    ref = request["script_input"]
    proposal = dict(data, script_input=ref)
    schema(proposal, "project")
    if not ref.get("sources"):
        raise ConfigError("SCRIPT_INDEX_REQUIRED", "inspect")
    after = selected_script(root, proposal)
    guards = script_guards(root, data) + script_guards(root, proposal)
    grants = {}
    _, _, rows, diagnostics = records(path, wl, grants=grants)
    boundaries = _continuity(ref["sources"], old.get("sources", []))
    result = script_impact(data, before, after, rows, grants, diagnostics, boundaries)
    result.update(applied=False, previous=_snapshot([data, state]), candidate=_snapshot(ref),
                  diagnostics=boundaries)
    if args.action == "impact":
        return result
    if result["diagnostics"]:
        raise ConfigError("SCRIPT_CONTINUITY", str(result["diagnostics"]))
    if old.get("choice") and old["choice"]["decision_id"] == ref.get("choice", {}).get("decision_id"):
        raise ConfigError("SCRIPT_CHOICE_REQUIRED", "new selection needs its own decision")
    if ref["revision"] == old["revision"] or ref["scope"] != old["scope"]:
        raise ConfigError("SCRIPT_REVISION_OR_SCOPE", ref["revision"])
    if old.get("sources") and list(dict.fromkeys(s["unit"] for s in old["sources"])) != list(
            dict.fromkeys(s["unit"] for s in ref["sources"])):
        raise ConfigError("SCRIPT_GROUP_MISSING", old["scope"])
    config(path, proposal)
    if any(p["lifecycle"] == "accepted" for p in state["phases"]):
        raise ConfigError("ACCEPTED_RECHECK_REQUIRED", "reopen affected work before switching")
    new = dict(state, script_input=dict(path=ref["path"], revision=ref["revision"],
               sha256=after["sha256"], read_only=True, **_binding(proposal)))
    _refresh_questions(proposal, new)
    checked_state(proposal, new, root, wl)
    _preview(result, args.preview_id, args.apply)
    if not args.apply:
        return result
    def guard(final=False):
        verify_source_guards(guards)
        if read_json(path) != (proposal if final else data) or read_json(state_path) != state:
            raise ConfigError("PREVIEW_CHANGED", str(path))
    with lock(path), tempfile.TemporaryDirectory(dir=root.parent) as temp:
        stage = Path(temp) / "selection"
        stage.mkdir()
        atomic(stage / path.name, proposal)
        atomic(stage / state_path.name, new)
        _commit_pairs(path, stage, [path.name, state_path.name], guard,
                      confirm=lambda: verify_source_guards(guards))
    result["applied"] = True
    return result

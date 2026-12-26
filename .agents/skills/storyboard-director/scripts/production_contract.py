"""Task-level budget, evidence and recovery in the existing delivery register."""
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_contract import (Parser, INDEX, catalog, check_unit_decisions, evidence, cell,
                            BRIEF, managed, plan as opening_plan, safe, snapshot, table, unit_page)
from production_state import (Error, HORIZONTAL_ID, _refs, atomic, checked_state, load_config, lock, read,
                              read_script, _preview, _snapshot)
from production_resources import index, ROOT
from production_records import CATEGORIES, workline, locator_text, figure_lineage, figure_error
from slice_context import assemble, estimate, consume_readings

# Record kinds are the link to existing producers; conditions and methods stay in task().
OUTPUTS = {
    "P0-B": ("brief",) * 5,
    "P10": ("inventory", "style", "image_target", "image_target", "inventory style image_target"),
    "P11": ("storyboard", "storyboard", "storyboard", "storyboard panel panel_coverage", "storyboard"),
    "P12": ("generation_segment", "reference_plan", "generation_segment sound_event",
            "generation_segment reference_plan previs_prompt", "generation_segment reference_plan previs_prompt sound_event"),
    "P13": ("voice_profile", "utterance", "soundscape bgm_cue sound_event", "edit_link"),
    "P14": ("delivery_manifest", "delivery_review", "delivery_manifest", "delivery_review",
            "delivery_manifest delivery_review"),
}
RELEASE = {"P10": "T05", "P11": "T05", "P12": "T05", "P13": "T04", "P14": "T05"}


def definitions(phases):
    result = {}
    for tid, entry in index(ROOT, "task-definitions.json", "tasks").items():
        phase = entry["phase"]
        if phase != "P0-B" and phase not in phases:
            continue
        if HORIZONTAL_ID.fullmatch(tid):
            outputs = {"T01": "storyboard", "T02": "professional_review storyboard",
                       "T03": "professional_review"}[tid[-3:]]
        else:
            outputs = OUTPUTS[phase][int(tid[-2:])-1]
        result[tid] = (phase, outputs.split())
    return result


def belongs(row, uid, scenes, single):
    payload = row["payload"]
    if "unit_ids" in payload and uid not in payload["unit_ids"]:
        return False
    path = Path(row["source_locator"]["path"])
    phase = path.parts[0].split("-")[0]
    if phase in ("P10", "P13") and (phase == "P10" or row["kind"] in ("voice_profile", "soundscape")):
        return True
    if phase in ("P12", "P13"):
        return path.name.startswith(uid + "-")
    if phase == "P11":
        first = path.parts[2]
        if first.startswith(("EP", "SC")) and not first.endswith(".md"):
            return first == uid
        return path.stem in scenes or path.parent.name in scenes or single
    return path.parts[2] == uid or (single and len(path.parts) == 3)


def select(rows, uid, wl, single):
    local = [r for r in rows if r["scope"]["workline"] == wl]
    scenes = set()
    for row in local:
        if row["kind"] == "inventory":
            inv = row["payload"]
            if uid not in inv["unit_ids"]:
                raise Error("UNIT_NOT_IN_INVENTORY", uid)
            scenes.update(sc for sc in inv["scene_ids"] if inv.get("scene_unit_map", {}).get(sc, uid) == uid)
    return [r for r in local if belongs(r, uid, scenes, single)], scenes


BOARD_TASKS = ("N2D-P10-T03", "N2D-P10-T05")
BOARD_TYPES = ("CHAR-4", "CHAR-8")


def board_type(row):
    if row["kind"] == "image_target" and row["payload"]["template_id"] in BOARD_TYPES:
        return row["payload"]["template_id"].lower()


def board_binding(row):
    return dict(scope=row["scope"], artifact_id=row["source_locator"]["artifact_id"],
                path=row["source_locator"]["path"], record_id=row["id"], **row["version"],
                record_sha256=row["record_sha256"], template_id=row["payload"]["template_id"])


def current_board_source(obj, row):
    binding = board_binding(row)
    if "binding" in obj:
        return obj["binding"] == binding
    return "legacy_source" not in obj or obj["legacy_source"] == {
        key: binding[key] for key in ("path", "revision")}


def board_selection(tid, job, rows, figures):
    """Distinguish a misrouted real target from a missing obligation."""
    from production_gate_contract import enrich_envelope
    if tid not in BOARD_TASKS:
        return {}
    selected = job.get("context", {}).get("character_board")
    explicit = {(o["id"], o["kind"]): o for o in job.get("objects", [])}
    errors = {}
    for row in rows:
        obj = explicit.get((row["id"], row["kind"]))
        board = board_type(row)
        if not board or not obj:
            continue
        ident = row["id"]
        number = figures[ident]["number"]
        binding = board_binding(row)
        if board != selected:
            code, field, actual, required = "BOARD_SELECTION_MISMATCH", "character_board", selected, board
            reason = f"图{number} 请按 {board} 分查"
        elif not current_board_source(obj, row):
            code, field = "BOARD_SOURCE_CHANGED", "binding"
            actual, required = obj.get("binding", obj.get("legacy_source")), binding
            reason = f"图{number} 已换版，请重读当前图稿及母版后复验"
        else:
            continue
        errors[ident] = dict(code=code, field=field, actual=actual, limit=required, reason=reason,
                             evidence=dict(figure=number, source=binding), record_id=ident, task=tid)
    enrich_envelope(list(errors.values()))
    return errors


def request_targets(tid, kinds, rows, job):
    """An explicit request and its conditions must match the same object."""
    explicit = {(o["id"], o["kind"]): o for o in job.get("objects", [])}
    for row in outputs_for(tid, kinds, rows, job.get("context", {})):
        if explicit and (row["id"], row["kind"]) not in explicit:
            continue
        if tid in BOARD_TASKS and board_type(row):
            if board_type(row) != job.get("context", {}).get("character_board"):
                continue
            obj = explicit.get((row["id"], row["kind"]), {})
            if not current_board_source(obj, row):
                continue
        yield row


def outputs_for(tid, kinds, rows, context):
    for row in rows:
        kind, payload = row["kind"], row["payload"]
        if kind not in kinds:
            continue
        if kind == "professional_review" and payload["task_id"] != tid:
            continue
        if tid in BOARD_TASKS and board_type(row) and "character_board" in context:
            if board_type(row) != context["character_board"]:
                continue
        if kind == "image_target" and tid[-3:] in ("T03", "T04"):
            character = payload["category"] in CATEGORIES[:5]
            if (tid.endswith("T03")) != character:
                continue
            if character and payload["template_id"] == "GROUP-3" and context.get("group_board") is False:
                continue
        if kind == "sound_event" and not row["source_locator"]["path"].startswith(tid.split("-")[1] + "-"):
            continue
        if kind in ("panel", "panel_coverage") and (
                payload.get("selection_kind") == "manual_previs" or context.get("storyboard_artifact") is False):
            continue
        yield row


def routing(rows, phase, scenes, context, speakers=(), *, compiled_pairs=False):
    """Return independently anchored duties, including missing counterparts."""
    issues, routes = [], []
    def of(kind):
        return [r for r in rows if r["kind"] == kind]
    if phase == "P11":
        actual = {r["payload"]["scene_id"] for r in of("storyboard")}
        issues.extend("MISSING_STORYBOARD:" + s for s in sorted(scenes - actual))
        if context.get("storyboard_artifact") and not any(
                r["payload"].get("segment_plan") for r in of("storyboard")):
            issues.append("BOARD_PLAN_UNKNOWN")
    if phase in ("P11", "P12", "P13", "P14"):
        voices = {r["id"] for r in of("voice_profile")}
        profiles = {r["payload"]["speaker_id"] for r in of("voice_profile")}
        issues.extend("VOICE_BEFORE_BOARD:" + speaker for speaker in sorted(set(speakers) - profiles))
        for row in of("sound_event"):
            event = row["payload"]
            if not event.get("original_text"):
                continue
            voice = (event.get("voice_profile_ref") or {}).get("record_id")
            if voice not in voices:
                issues.append("VOICE_MISSING:" + row["id"])
            matches = [u["id"] for u in of("utterance")
                       if u["payload"]["sound_event_ref"]["record_id"] == row["id"]]
            routes.append([row["id"], event["owner"], matches, voice])
            if event["owner"] == "generation" and matches:
                issues.append("DUPLICATE_GENERATED_VOICE:" + row["id"])
            if phase in ("P13", "P14") and event["owner"] == "post" and not matches:
                issues.append("MISSING_POST_VOICE:" + row["id"])
    if phase in ("P12", "P13", "P14"):
        for segment in of("generation_segment"):
            for kind in ("reference_plan", "previs_prompt"):
                linked = [r["id"] for r in of(kind)
                          if r["payload"]["segment_ref"]["record_id"] == segment["id"]]
                routes.append([segment["id"], kind, linked])
                # The registered video validator resolves per-segment exemptions.
                if len(linked) != 1 and not (compiled_pairs and kind == "previs_prompt"):
                    issues.append("SEGMENT_PAIR:" + segment["id"] + ":" + kind)
    for r in of("edit_link"):
        routes.append([r["id"], r["payload"]["from_span"], r["payload"]["to_span"]])
    return issues, routes


def check_record(path, root, wl, state, row, source, *, current_job=None, draft_video=False):
    from production_compile import compile_registered
    loc, payload = row["source_locator"], row["payload"]
    kind = row["kind"]
    artifact = loc["artifact_id"]
    text, _ = locator_text((root / loc["path"]).read_text(encoding="utf-8"), loc["locator"])
    if not text.strip():
        raise Error("EMPTY_RECORD_BODY", row["id"])
    if kind == "voice_profile":
        body = (root / loc["path"]).read_text(encoding="utf-8")
        for key in ("description_locator", "lock_locator"):
            locator_text(body, payload[key])
        return "production_records.locator_text", {"speaker": payload["speaker_id"]}
    if kind == "professional_review":
        if payload["script_revision"] != source["revision"] or payload["script_sha256"] != source["sha256"]:
            raise Error("STALE_REVIEW", row["id"])
        _refs(root, dict(state, workline=wl), payload["source_refs"])
        return "production_records.read_pair", {k: payload[k] for k in
                ("instance_id", "mode", "target_locator", "conclusion", "findings")}
    command = {"image_target": "image", "storyboard": "storyboard", "generation_segment": "video",
               "panel": "preview", "previs_prompt": "preview", "utterance": "audio", "edit_link": "audio",
               "bgm_cue": "audio", "delivery_manifest": "package"}.get(kind)
    if command:
        result, _ = compile_registered(command, path, wl, artifact, row["id"], state_override=state, current_job=current_job,
                                       draft_video=draft_video)
        if command == "video":
            return "production.py compile video", {k: result["p12_contract"][k] for k in ("reference_usage", "previs_evidence")}
        audio = result.get("audio_validation")
        if audio and audio.get("status") not in ("OK", "PASS"):
            raise Error("AUDIO_UNVERIFIED", row["id"])
        return "production.py compile " + command, {k:result[k] for k in ("reading_evidence",) if k in result}
    return "production_records.read_pair + locator_text", {}


def expand(result, request, rows, scenes, previous, path, root, source, state):
    tid, phase, wl = result["task"], result["phase"], result["workline"]
    context = request.get("context", {})
    targets = list(outputs_for(tid, result["kinds"], rows, context))
    expected = dict(previous)
    objects = request.get("objects", [])
    if not isinstance(objects, list):
        raise Error("INVALID_OBJECTS", tid)
    seen = set()
    for obj in objects:
        if not isinstance(obj, dict) or not all(isinstance(obj.get(k), str) and obj[k].strip()
                                                 for k in ("id", "kind", "basis")):
            raise Error("INVALID_OBJECT", str(obj))
        key = obj["id"]
        if (key in seen or key.strip() != key or obj["kind"] not in result["kinds"]
                or any(c in key for c in "|\r\n<>")):
            raise Error("INVALID_OBJECT", key)
        seen.add(key)
        if key in expected and expected[key][0] != obj["kind"]:
            raise Error("OBJECT_KIND_CHANGED", key)
        expected[key] = (obj["kind"], obj["basis"])
    if phase == "P0-B":
        if seen - {tid}:
            raise Error("INVALID_OBJECT", f"{tid} requires its own brief")
        result["objects"] = [dict(id=tid, kind="brief", basis=expected.get(tid, (None, "核立项与集档"))[1],
                                  actual="交付/" + BRIEF, status="PENDING")]
        return
    split = board_selection(tid, request, rows, result.get("figure_scope", {}))
    if tid in BOARD_TASKS:
        # Old mixed requests remain in the register. Check their real duties
        # under the appropriate board, without manufacturing missing files.
        if seen:
            targets = [r for r in targets if not board_type(r) or r["id"] in seen]
        other = {r["id"] for r in rows if board_type(r)} - {r["id"] for r in targets}
        expected = {k: v for k, v in expected.items() if k not in other or k in seen}
    if tid == "N2D-P10-T05":
        for ident, figure in result["figure_scope"].items():
            if result["unit"] in figure["units"] and ident not in other:
                expected.setdefault(ident, ("image_target", "图" + str(figure["number"])))
    found = {r["id"]: r for r in targets}
    if not result["estimate"] and phase == "P12" and tid[-3:] in ("T02", "T04", "T05"):
        for kind in result["kinds"]:
            if kind in ("reference_plan", "generation_segment") and not any(row["kind"] == kind for row in targets):
                result["pending"].append("UNEXPANDED:" + kind)
    if HORIZONTAL_ID.fullmatch(tid) and seen:
        targets = [r for r in targets if r["id"] in expected]
    for r in targets:
        expected.setdefault(r["id"], (r["kind"], "已登记对象，源侧覆盖另核"))
    if HORIZONTAL_ID.fullmatch(tid) and not result["estimate"]:
        if not any(t["kind"] == "professional_review" for t in targets) and not request.get("review"):
            result["pending"].append("HORIZONTAL_RETURN_REQUIRED:" + tid)
    if not expected:
        result["pending"].append("UNEXPANDED:" + tid)
    if phase == "P11" and "speakers" not in request:
        result["pending"].append("SPEAKERS_UNVERIFIED")
    if tid in ("N2D-P13-T01", "N2D-P12-T01", "N2D-P12-T02"):
        issues, routes = [], []
    else:
        issues, routes = routing(rows, phase, scenes, context, request.get("speakers", []), compiled_pairs=True)
    result["routes"] = routes
    if not result["estimate"]:
        result["failures"].extend(issues)
    for key, (kind, basis) in expected.items():
        obj = {"id": key, "kind": kind, "basis": basis, "status": "PENDING"}
        result["objects"].append(obj)
        if key in split:
            detail = split[key]
            obj.update(status="FAIL", reason=detail["code"], detail=detail)
            result["failures"].append(f"{detail['code']}:{key} {detail['reason']}")
            continue
        row = found.get(key)
        if not row or row["kind"] != kind:
            if not result["estimate"]:
                obj["status"] = "MISSING"
                result["failures"].append("MISSING_OBJECT:" + key)
            continue
        obj.update(actual=row["source_locator"], version=row["version"])
        if tid in BOARD_TASKS and board_type(row):
            obj["binding"] = board_binding(row)
        if result["estimate"]:
            continue
        try:
            current = (result["unit"], tid, request) if HORIZONTAL_ID.fullmatch(tid) else None
            if tid == "N2D-P12-T01":
                from production_compile import consume_plan
                config, _ = load_config(path)
                consume_plan(row["payload"], key, row["scope"], config, state, rows)
                script, detail = "production_compile.consume_plan", {"shot_map": row["payload"]["shot_map"]}
            else:
                script, detail = check_record(path, root, wl, state, row, source, current_job=current,
                                              draft_video=tid == "N2D-P12-T03")
            obj.update(script=script, detail=detail, status="CHECKED")
            if detail.get("findings"):
                result["pending"].append("REVIEW_FINDINGS:" + key)
        except (Error, OSError) as exc:
            obj.update(status="FAIL", reason=str(exc))
            result["failures"].append(getattr(exc, "code", "UNREADABLE") + ":" + key)


def figure_scope(rows, units, state, wl):
    """Resolve the complete inventory before projecting any episode. Never join a bare id."""
    if state.get("open_questions"):
        from production_state import require_no_rebind
        require_no_rebind(state)
    scope = {"project": state["production_project_id"], "workline": wl}
    local = [r for r in rows if r["scope"] == scope]
    inventory = next((r for r in local if r["kind"] == "inventory"), None)
    if not inventory:
        if any(r["kind"] == "image_target" for r in local):
            raise Error("P10-FIGURE-UNIT", "inventory missing")
        return {}
    inv = inventory["payload"]
    roster = set(units)
    by_key = {(r["source_locator"]["artifact_id"], r["id"]): r for r in local}
    if len(by_key) != len(local) or set(inv["unit_ids"]) != roster:
        raise Error("P10-FIGURE-UNIT", f"inventory {inv['unit_ids']} / catalog {sorted(roster)}")

    def lookup(ref):
        target = by_key.get((ref["artifact_id"], ref["record_id"]))
        if ref["scope"] != scope or not target:
            raise Error("P10-FIGURE-UNIT", f"unresolved target {ref}")
        if any(ref[k] != target["version"][k] for k in ("revision", "sha256") if k in ref):
            raise Error("STALE_REFERENCE", str(ref))
        return target

    paths = figure_lineage(local, scope, roster)
    figures = {}
    for item in inv["image_figures"]:
        if item["state"] != "active":
            continue
        ref = item["image_target_ref"]
        target = lookup(ref)
        if target["kind"] == "panel":  # validated as a production panel by validate_links
            continue
        ident = target["id"]
        if target["kind"] != "image_target" or ident in figures:
            raise Error("P10-FIGURE-UNIT", f"ambiguous image {ref}")
        figures[ident] = dict(number=item["figure_number"], ref=ref, lineage=paths[ident],
                              units=sorted(target["payload"].get("unit_ids", roster)),
                              version=target["version"], record_sha256=target["record_sha256"])
    for row in local:
        if row["kind"] == "image_target" and row["id"] not in figures:
            figure_error("image_figures", row["source_locator"], "活跃图号", scope)
    # A narrowed target cannot remove a real, already recorded consuming occurrence.
    def require(ref, uid):
        if ref and (uid not in roster or uid not in figures.get(lookup(ref)["id"], {}).get("units", [])):
            figure_error("unit_ids", uid, figures.get(ref["record_id"], {}).get("units", []), ref)

    for row in local:
        if row["kind"] == "image_target":
            for source in row["payload"].get("source_refs", []):
                if source.get("record_id") in figures:
                    lookup(source)

    for check in inv["white_block_checks"]:
        uid = inv.get("scene_unit_map", {}).get(check["scene_id"],
                                                 next(iter(units)) if len(units) == 1 else check["scene_id"])
        for key in ("scene_ref", "entry_white_ref", "entry_layout_ref"):
            require(check.get(key), uid)
        for binding in check.get("entry_bindings", []):
            require(binding["entry_layout_ref"], uid)
    for row in local:
        if row["kind"] not in ("reference_plan", "generation_segment", "storyboard"):
            continue
        payload = row["payload"]
        uid = (inv.get("scene_unit_map", {}).get(payload.get("scene_id"), payload.get("scene_id"))
               if row["kind"] == "storyboard" else Path(row["source_locator"]["path"]).name.split("-")[0])
        if len(units) == 1:
            uid = next(iter(units))
        refs = list(payload.get("uses", []))
        if row["kind"] == "storyboard":
            for state_key in ("entry_state", "exit_state"):
                refs.extend(pos.get("prop_ref") for pos in payload.get(state_key, {}).get("prop_positions", []))
        refs.extend(i.get("ref") for i in payload.get("reference_plan", []))
        for check in payload.get("white_block_checks", []):
            refs.extend(check.get(k) for k in ("entry_white_ref", "entry_layout_ref"))
        for ref in refs:
            if ref and ref.get("record_id") in figures:
                require(ref, uid)
    return dict(sorted(figures.items(), key=lambda pair: pair[1]["number"]))


FIGURE_TASKS = ("N2D-P10-T04", "N2D-P10-T05", "N2D-P10-T03")
CORRECTION = "图号范围更正 · "
AUTO_REASON = "原请求未列此图，全片图号误入本集，按有效目标范围排除"


def reconcile(text, tid, uid, figures, state, *, context=None, output=None, reviews=None):
    """Replay append-only corrections against their exact source rows and current evidence."""
    import html
    history, fixed = {}, set()
    header = job_line = condition = ""
    job = None
    reviews = dict(reviews or {})
    kept = []
    for line in text.splitlines():
        if line.startswith("### N2D-"):
            header, job, job_line, condition = line, None, "", ""
        elif line.startswith("复算输入 · ") and header.startswith("### " + tid + " · "):
            job_line = line
            try:
                job = json.loads(line.split(" · ", 1)[1])
            except ValueError as exc:
                raise Error("INVALID_CONTRACT_ROW", header) from exc
            if not isinstance(job, dict) or not isinstance(job.get("objects", []), list) or not all(
                    isinstance(o, dict) for o in job.get("objects", [])):
                raise Error("INVALID_CONTRACT_ROW", header)
        elif line.startswith("条件 · "):
            condition = line
        if line.startswith(CORRECTION):
            try:
                entry = json.loads(line[len(CORRECTION):])
            except ValueError as exc:
                raise Error("INVALID_FIGURE_CORRECTION", uid) from exc
            if not isinstance(entry, dict) or entry.get("task") not in FIGURE_TASKS:
                raise Error("INVALID_FIGURE_CORRECTION", uid)
            if entry["task"] != tid:
                continue
            token = entry.get("replaces")
            if not isinstance(token, str) or token not in history or token in fixed:
                raise Error("INVALID_FIGURE_CORRECTION", str(token))
            prior = history[token]
            evidence = (job or {}).get("figure_reviews", {})
            if (not job or not header.startswith("### " + tid + " · ") or prior["condition"] != condition
                    or not isinstance(evidence, dict)
                    or not isinstance(entry.get("reason"), str) or not entry["reason"].strip()
                    or (prior["automatic"] and entry["reason"] != AUTO_REASON)
                    or (not prior["automatic"] and (not job.get("review") or evidence.get(token) != entry["reason"]))
                    or entry != dict(prior, reason=entry["reason"])):
                raise Error("STALE_FIGURE_CORRECTION", token)
            fixed.add(token)
            continue
        if not line.startswith("| " + tid + " | 对象 | "):
            continue
        cols = [html.unescape(s.strip()) for s in line.split("|")[1:-1]]
        if len(cols) != 8 or not all(cols[:5]):
            raise Error("INVALID_CONTRACT_ROW", line)
        ident, kind, basis = cols[2:5]
        fig = figures.get(ident)
        token = _snapshot([uid, header, job_line, condition, line])
        if (kind == "image_target" and fig and uid not in fig["units"]
                and header.startswith("### " + tid + " · ") and isinstance(job, dict)
                and condition == "条件 · " + cell(job.get("context", {}))):
            if token in history:
                raise Error("DUPLICATE_FIGURE_OBLIGATION", token)
            explicit = any(o.get("id") == ident for o in job.get("objects", []))
            automatic = (tid == "N2D-P10-T05" and not explicit and cols[5] == "待交"
                         and basis == "图" + str(fig["number"]))
            history[token] = dict(task=tid, unit=uid, id=ident, basis=basis, replaces=token,
                                  condition=condition, figure=fig, automatic=automatic,
                                  script=state["script_input"].get("sha256"))
        kept.append((token, line, condition))

    lines = []
    for token, line, cond in kept:
        if token in fixed or (context is not None and cond != "条件 · " + cell(context)):
            continue
        if token in history and output is not None:
            entry = history[token]
            if entry["automatic"] and not output.get("estimate"):
                reason = AUTO_REASON
            else:
                reason = reviews.pop(token, None)
                if not isinstance(reason, str) or not reason.strip():
                    output.setdefault("review_required", []).append(entry)
                    reason = None
            if reason:
                if entry["id"] in {o.get("id") for o in output.get("request", {}).get("objects", [])
                                   if isinstance(o, dict)}:
                    lines.append(line)
                    continue
                if any(p["phase"] == "P10" and p["lifecycle"] == "accepted" for p in state["phases"]):
                    raise Error("ACCEPTED_STATE_CHANGED", "reopen P10 before correction")
                output.setdefault("corrections", []).append(dict(entry, reason=reason))
                continue
        lines.append(line)
    if reviews:
        raise Error("INVALID_FIGURE_CORRECTION", str(list(reviews)))
    return previous_objects("\n".join(lines), tid)


def previous_objects(text, tid, context=None):
    """Only read obligations. Historical pass/fail values never supply current evidence."""
    import html
    result = {}
    selected = context is None
    for line in text.splitlines():
        if line.startswith("### N2D-"):
            selected = context is None
        if line.startswith("条件 · ") and context is not None:
            selected = line == "条件 · " + cell(context)
        if selected and line.startswith("| " + tid + " | 对象 | "):
            cols = [html.unescape(s.strip()) for s in line.split("|")[1:-1]]
            if len(cols) != 8 or not all(cols[:5]):
                raise Error("INVALID_CONTRACT_ROW", line)
            result[cols[2]] = (cols[3], cols[4])
    return result


def opening_receipt(tid, source, wl, unit, methods, request, ledger, data, state):
    """Bind the recheck to the authorized unit, not to later appended history."""
    from audit_contract import END
    basis, _, _ = evidence(data, state, wl)
    return _snapshot([tid, source["sha256"], state["script_input"], data["script_input"], wl, unit,
                      basis, methods, request,
                      ledger.split(END, 1)[0]])


def report(result, parents, old):
    tid = result["task"]
    label = "预算" if result["estimate"] else "复验"
    lines = []
    if "## 任务契约与核销历史" not in old:
        lines.extend(["## 任务契约与核销历史", "开工义务按启用阶段列出。横向任务按实际调用展开。以下仅记检查范围，未核不得签收。",
                      table(["完整任务", "预期记录", "开工状态"],
                            [[k, "、".join(v), "按调用" if HORIZONTAL_ID.fullmatch(k) else "待展开"]
                             for k, (_, v) in parents.items()])])
    lines.append(f'### {tid} · {label} · {result["status"]} · {datetime.now(timezone.utc).isoformat()}')
    lines.append(f'工作线 {result["workline"]} · {result["unit"]} · {result["phase"]} · 仅本任务范围')
    # JSON escapes keep Markdown delimiters and original literal entities distinct.
    for manifest in result.get("panel_manifest", []):
        for key, label in (("production","生产板"), ("story_deduction","剧情格"), ("exemptions","免交依据")):
            for entry in manifest[key]:
                lines.append(f"- {label} · {cell(entry)}")
    job = result["request"]
    request = json.dumps(job, ensure_ascii=False).replace("|", r"\u007c").replace("<", r"\u003c")
    lines.append("复算输入 · " + request)
    if "opening_receipt" in result:
        lines.append("开工依据 · " + result["opening_receipt"])
    budget = result.get("budget")
    if budget:
        lines.append("送读回执 · " + json.dumps(budget, ensure_ascii=False).replace("|", r"\u007c").replace("<", r"\u003c"))
        lines.append("预算报账 · {algorithm} · {unit} · 全读 {full_input} · 切片 {slice_input} · "
                     "每批上限 {limit} · 预留 {reserve} · 可用输入 {available} · 方法数 {resource_count} · "
                     "分批累计输入 {total_input} · 预计输出合计 {total_output}".format(**budget))
        lines.append(table(["分界", "原稿行", "字符"],
                           [[cell(x["id"]), "—".join(map(str, x["lines"])), str(x["size"])] for x in budget["spans"]]))
        lines.append(table(["批内单元", "共享", "输入", "预计输出", "余量"],
                           [[cell("、".join(b["parts"])), str(b["shared"]), str(b["input"]),
                             str(budget["output"]), str(b["remaining"])] for b in budget["batches"]]))
        if budget["oversize"]:
            lines.append("不可切分且超限 · " + cell("、".join(budget["oversize"])))
    if result.get("methods"):
        lines.append(table(["实读方法", "定位", "来源", "字符"],
                           [[cell(m["id"]), cell(m["path"] + "#" + (m["anchor"] or "")), m["source"], str(m["size"])]
                            for m in result["methods"]]))
    if result.get("inputs"):
        lines.append(table(["上游对象", "版本", "正文与行号", "配对记录"],
                           [[cell(x["record_id"]), cell(x["revision"]), cell(f'{x["path"]}:{x["line"]}'),
                             cell(x["record_path"])] for x in result["inputs"]]))
    for key, title in (("source", "原稿"), ("decisions", "决定"), ("context", "条件"), ("speakers", "发声身份"),
                       ("routes", "接线与承接"),
                       ("phase_status", "阶段门"), ("checks", "阶段检查"), ("professional", "专业复核状态"), ("warnings", "未明条件"), ("pending", "未核"),
                       ("failures", "失败"), ("review", "专业依据与回补")):
        if result.get(key) or key == "context":
            lines.append(title + " · " + cell(result[key]))
    rows = [[tid, "对象", cell(o["id"]), o["kind"], cell(o["basis"]),
             cell(o.get("actual", "待交")), cell(o.get("script", "未执行")),
             cell([o["status"], o.get("reason", ""), o.get("detail", {})])] for o in result["objects"]]
    if rows:
        lines.append(table(["任务", "类型", "对象", "应交", "依据", "实物", "执行", "结果"], rows))
    if result.get("figure_scope") and tid in FIGURE_TASKS:
        lines.append(table(["核销集", "对象", "图号", "适用集", "依据", "同版登记"],
            [[result["unit"], cell(key), str(f["number"]), cell(f["units"]),
              "本集适用" if result["unit"] in f["units"] else "他集专用，排除",
              cell(f["ref"])] for key, f in result["figure_scope"].items()]))
    for change in result.get("corrections", []):
        lines.append(CORRECTION + json.dumps(change, ensure_ascii=False).replace("<", r"\u003c").replace("|", r"\u007c"))
    lines.append(f"返回 {tid}，按失败对象复验。专业判断与阶段签收另核。")
    return old + "\n\n" + "\n\n".join(lines) + "\n"


def registered_duties(root, data, state, phase, wl, rows, audit_unit=None):
    try:
        return _registered_duties(root, data, state, phase, wl, rows, audit_unit)
    except Error as exc:
        if phase != "P10" or exc.code not in ("P10-FIGURE-UNIT", "INVALID_FIGURE_CORRECTION",
                "STALE_FIGURE_CORRECTION", "DUPLICATE_FIGURE_OBLIGATION", "STALE_REFERENCE"):
            raise
        from production_gate_contract import metadata_for_code
        gate = metadata_for_code("P10-FIGURE-UNIT")
        diag = {k:gate[k] for k in ("gate_id","requirement_source","responsible_owner","required_method")}
        diag.update(code=exc.code, status="FAIL", field="image_figures / unit_ids", actual=str(exc),
                    limit="active target in authorized scope with valid register evidence", reason=exc.code,
                    evidence={"workline": wl, "unit_filter": audit_unit})
        diag.update(exc.diagnostic)
        return [dict(id=gate["gate_id"], status="FAIL", diagnostic=diag)]


def _registered_duties(root, data, state, phase, wl, rows, audit_unit):
    """The ordinary stage gate also sees objects planned before they existed."""
    units, _ = catalog(data, state, wl)
    tasks = [t for t, (stage, _) in definitions([phase]).items() if stage == phase]
    checks = []
    figures = figure_scope(rows, units, state, wl) if phase == "P10" else {}
    for uid in units:
        if audit_unit and uid != audit_unit:
            continue
        text = snapshot(safe(root, f"交付/{wl}/分集登记/{uid}.md"))
        text = text or ""
        if phase != "P10" and "### N2D-" not in text:
            continue
        scoped, _ = select(rows, uid, wl, len(units) == 1)
        from audit_contract import replay_requests
        receipts = {}
        # The independent auditor replays the same jobs from its sealed unit
        # view below the phase checks. Ordinary check must do so here.
        from production_records import AuditView
        measured = {} if isinstance(state, AuditView) else replay_requests(text, tasks, receipts=receipts)
        for (task_id, _), job in measured.items():
            try:
                source = read_script(root, data)
                budget = measure(root, data, state, source, units, uid, wl, task_id, phase, scoped, job, text)[-1]
                consume_readings(budget)
                diag = verify_budget(task_id, uid, job, receipts, budget)
            except (ValueError, OSError) as exc:
                diag = budget_diagnostic("INPUT_BATCH_INVALID" if getattr(exc, "code", None) == "INPUT_BATCH_INVALID"
                                         else "INPUT_SLICE_INVALID", task_id, uid,
                                         detail=f"{getattr(exc, 'code', 'UNREADABLE')}: {exc}")
            if diag:
                checks.append(dict(id="TASK-INPUT-BUDGET", unit=uid, status=diag["status"], diagnostic=diag))
        actual = {(r["id"], r["kind"]) for r in scoped}
        if phase == "P10":
            from audit_contract import replay_requests
            jobs = replay_requests(text, BOARD_TASKS)
            invalid = set()
            for (task_id, _), job in jobs.items():
                for detail in board_selection(task_id, job, scoped, figures).values():
                    invalid.add((task_id, detail["record_id"]))
                    checks.append(dict(id=detail["code"], status="FAIL", diagnostic=dict(detail, unit=uid)))
            # A file may justify its template before the other task is run.
            # Its presence never discharges the other task.
            for task_id in BOARD_TASKS:
                requests = [job for (key, _), job in jobs.items() if key == task_id]
                if not requests and not any(board_type(r) == "char-8" for r in scoped):
                    continue
                kinds = OUTPUTS["P10"][int(task_id[-2:])-1].split()
                covered = {r["id"] for job in requests for r in request_targets(task_id, kinds, scoped, job)}
                for row in scoped:
                    if board_type(row) and row["id"] not in covered and (task_id, row["id"]) not in invalid:
                        checks.append(dict(id="TASK_REPLAY_REQUIRED", status="UNVERIFIED", diagnostic=dict(
                            code="TASK_REPLAY_REQUIRED", task=task_id, unit=uid, record_id=row["id"],
                            field="character_board", actual=None, limit=board_type(row),
                            evidence=board_binding(row), detail="需本集同版人物板复验输入")))
        for tid in tasks:
            expected = (reconcile(text, tid, uid, figures, state) if tid in FIGURE_TASKS
                        else previous_objects(text, tid))
            if tid == "N2D-P10-T05":
                for ident, fig in figures.items():
                    if uid in fig["units"]:
                        expected.setdefault(ident, ("image_target", "图" + str(fig["number"])))
            for key, (kind, basis) in expected.items():
                if (key, kind) not in actual:
                    checks.append({"id": "PLANNED_OBJECT_MISSING", "status": "FAIL",
                                   "diagnostic": {"code": "PLANNED_OBJECT_MISSING", "task": tid,
                                                  "unit": uid, "record_id": key, "detail": basis}})
    return checks


def budget_inputs(rows, request, tid, phase, *, previous=()):
    """Build roots from the authorized unit, before following versioned edges."""
    extra = request.get("inputs", [])
    if not isinstance(extra, list) or any(not isinstance(k, str) for k in extra):
        raise Error("INVALID_INPUT_RECORDS", tid)
    for ident in extra:
        if sum(r["id"] == ident for r in rows) != 1:
            raise Error("MISSING_INPUT", ident)
    objects = request.get("objects", [])
    if not isinstance(objects, list) or any(not isinstance(o, dict) or not isinstance(o.get("id"), str)
                                            for o in objects):
        raise Error("INVALID_OBJECTS", tid)
    named = set(previous) | {o["id"] for o in objects}
    horizontal = HORIZONTAL_ID.fullmatch(tid)
    scenes = {r["payload"]["scene_id"] for r in rows if r["kind"] == "storyboard" and r["id"] in named}

    def reason(row):
        stage, kind = row["source_locator"]["path"][:3], row["kind"]
        if row["id"] in extra:
            if stage > phase and not (phase in ("P11", "P12") and kind == "voice_profile"):
                raise Error("INPUT_SLICE_INVALID", "非获准上游 " + row["id"])
            return "显式增补"
        if any(o["id"] == row["id"] for o in objects) and stage == phase:
            return "原任务对象"
        if tid in ("N2D-P10-T01", "N2D-P10-T02"):
            if kind == "inventory" or (tid.endswith("T02") and kind == "style"):
                return "盘点与判型"
            return
        if horizontal and stage == "P11":
            if scenes and not any(s in Path(row["source_locator"]["path"]).parts or
                                  s == Path(row["source_locator"]["path"]).stem for s in scenes):
                return
            if kind == "professional_review":
                if row["payload"]["findings"] or row["payload"]["task_id"] == tid:
                    return "同场意见与返修依据"
                return
            if kind in ("storyboard", "sound_event"):
                return "原场与前后相位"
            return
        if phase == "P12" and tid.endswith(("T01", "T02", "T03")):
            if (stage < "P12" or kind == "voice_profile" or
                    (stage == "P12" and kind != "previs_prompt" and
                     (not tid.endswith("T01") or kind == "generation_segment"))):
                return "投喂依据"
        elif tid == "N2D-P13-T01":
            if stage == "P10" or kind == "voice_profile":
                return "声线依据"
        elif phase != "P0-B" and (stage <= phase or (phase in ("P11", "P12") and kind == "voice_profile")):
            return "本集有效图" if kind == "image_target" else "本集" + kind

    return [dict(row, reason=why) for row in rows if (why := reason(row))]


def dependencies(roots, available, returns):
    from production_project import _declared_refs, reference_targets, is_script_ref
    from slice_context import key
    selected, active = {}, set()

    def visit(row):
        k = key(row)
        if k in active:
            raise Error("INPUT_SLICE_INVALID", "循环引用 " + str(k))
        if k in selected:
            return
        active.add(k)
        selected[k] = row
        project = row["scope"]["project"]
        if row["kind"] == "professional_review":
            for ref in row["payload"]["source_refs"]:
                linked = [r for r in available if r["source_locator"]["artifact_id"] == ref["artifact_id"]
                          and all(r["version"][f] == ref[f] for f in ("revision", "sha256"))]
                if not linked:
                    raise Error("INPUT_SLICE_INVALID", "意见来源待核 " + ref["artifact_id"])
                for target in linked:
                    visit(dict(target, reason="意见来源 " + row["id"]))
        for ref, _ in _declared_refs(row):
            if is_script_ref(ref, project):
                continue
            matches, err = reference_targets(ref, project, available)
            if err:
                raise Error("INPUT_SLICE_INVALID", f'{row["id"]} {err} {ref}')
            for target in matches:
                if any(ref[f] != target["version"][f] for f in ("revision", "sha256") if f in ref):
                    raise Error("INPUT_SLICE_INVALID", "换版 " + target["id"])
                # The incoming placement is verified by occurrence. Never
                # resolve an arbitrary cycle by dropping a board dependency.
                if (row["id"], key(target)) in returns:
                    continue
                visit(dict(target, reason="依赖 " + row["id"]))
        active.remove(k)

    for row in roots:
        visit(row)
    return [selected[key(r)] for r in available if key(r) in selected]


def measure(root, data, state, source, units, uid, wl, tid, phase, rows, request, text):
    from production_records import AuditView
    from slice_context import key
    context = request.get("context", {})
    bodies, origins = [], {}
    methods, warnings, capacity = assemble(tid, context, data, state, wl, uid, bodies=bodies, origins=origins)
    previous = previous_objects(text, tid, context)
    roots = budget_inputs(rows, request, tid, phase, previous=previous)
    available, returns = list(rows), set()
    if phase == "P10" and tid in FIGURE_TASKS:
        view = state if isinstance(state, AuditView) else AuditView(state, wl, ["P10"], uid, len(units) > 1)
        if view.return_evidence is None:
            view.binding_evidence(data, root, rows)
        proof = view.return_evidence or {}
        from production_records import read_pair
        for art in proof.get("sources", []):
            if not belongs(dict(payload={}, source_locator=art), uid, set(), len(units) == 1):
                continue
            board = next((r for r in rows if r["source_locator"]["artifact_id"] == art["artifact_id"]), None)
            if not board:
                md, obj = read_pair(root, art)
                item = obj["records"][0]
                board = dict(id=item["id"], kind=item["kind"], scope=dict(project=data["production_project_id"], workline=wl),
                             source_locator=dict(artifact_id=art["artifact_id"], record_id=item["id"], path=art["path"],
                                                 record_path=art["record_path"], locator=item["locator"],
                                                 line=locator_text(md, item["locator"])[1]),
                             version=dict(revision=art["revision"], sha256=art["sha256"]),
                             record_sha256=art["record_sha256"], payload=dict(item["data"], uses=item["uses"]))
                available.append(board)
            roots.append(dict(board, reason="本集场稿回传"))
            for point in proof["points"]:
                if point["path"] == art["path"]:
                    returns.add((point["image"]["record_id"], key(board)))
        # A stage-only view hides the board until the return has been proven.
        # Use the same stable position in the full and restricted views.
        available.sort(key=lambda r: r["kind"] == "storyboard")
        roots.sort(key=lambda r: r["kind"] == "storyboard")
    upstream = roots
    groups = []
    if phase == "P10" or HORIZONTAL_ID.fullmatch(tid):
        upstream = dependencies(roots, available, returns)
        if tid in ("N2D-P10-T03", "N2D-P10-T04"):
            targets = list(outputs_for(tid, ["image_target"], roots, context))
            fixed = [r for r in roots if r not in targets or r["id"] in request.get("inputs", [])]
            if len(targets) > 1:
                def groups():
                    return [(r["id"], dependencies(fixed + [r], available, returns)) for r in targets]
    absent = {k: v for k,v in previous.items() if not any(r["id"] == k for r in rows)
              and not any(o["id"] == k for o in request.get("objects", []))}
    identity = dict(task=tid, workline=wl, unit=uid, pending=absent, revision=source["revision"],
                    path=data["script_input"]["path"], sha256=source["sha256"], scope=state["range"])
    budget = estimate(root, source["content"], units, uid, state["range"], methods, upstream, request,
                      bodies=bodies, identity=identity, groups=groups, origins=origins)
    return methods, warnings, capacity, upstream, budget


def budget_diagnostic(code, tid, uid, budget=None, detail=None):
    from production_gate_contract import enrich_envelope
    worst = max(budget["batches"], key=lambda b:b["input"]) if budget else {}
    diag = dict(code=code, field="budget.batches", actual=worst.get("input"), limit=(budget or {}).get("available"),
                status="UNVERIFIED" if code == "INPUT_REPLAY_REQUIRED" else "FAIL",
                evidence=dict(task=tid, unit=uid, parts=worst.get("parts"), objects=worst.get("objects"),
                              costs=worst.get("costs"), sha256=worst.get("sha256"),
                              shared=worst.get("shared"), largest=worst.get("largest"),
                              minimum_input=worst.get("minimum_input"), shortfall=worst.get("shortfall"),
                              origin_stamp=(budget or {}).get("origin_stamp")),
                reason=detail or worst.get("reason") or "缺少同版送读依据，不能核定预算")
    enrich_envelope([diag])
    return diag


def verify_budget(tid, uid, job, receipts, budget):
    if budget["oversize"]:
        return budget_diagnostic("PART_OVER_LIMIT", tid, uid, budget)
    stored = receipts.get((tid, _snapshot(job)))
    if _snapshot(stored) != _snapshot([budget]):
        return budget_diagnostic("INPUT_REPLAY_REQUIRED", tid, uid, budget,
                                 "无同版送读回执或批界、原件、额度、方法已变，回原对象复验")


def evaluate(path, wl, uid, tid, phase, request, planning):
    from production_project import records
    from production_validation import validate_configured
    data, root = load_config(path)
    state = checked_state(data, read(root / data["state_file"]))
    source = read_script(root, data)
    if state["script_input"].get("sha256", source["sha256"]) != source["sha256"]:
        raise Error("SCRIPT_CHANGED", source["path"])
    workline(wl)
    if (data["scope"].get("workline") or state.get("workline") or wl) != wl:
        raise Error("STATE_SCOPE_MISMATCH", wl)
    units, grant = catalog(data, state, wl, script=source)
    if uid not in units:
        raise Error("UNIT_NOT_AUTHORIZED", uid)
    basis, _, limit = evidence(data, state, wl)
    check_unit_decisions(data, state, wl, uid)
    parents = definitions(data["scope"]["enabled_phases"])
    if tid not in parents or (phase and phase != parents[tid][0]):
        raise Error("TASK_OUTSIDE_PHASE", tid)
    phase, kinds = parents[tid]
    rel = f"{wl}/分集登记/{uid}.md"
    dest = safe(root, "交付/" + rel)
    old = snapshot(dest)
    if not old:
        raise Error("INIT_REQUIRED", rel)
    refs = list(dict.fromkeys(d["decision_id"] for d in basis)) + [f"集目见全片 {wl} 工作线"]
    from production_decisions import board_scope
    phases = data["scope"]["enabled_phases"]
    boards = board_scope(data, state, wl, uid) if "P11" in phases else None
    managed(rel, old, unit_page(wl, units[uid], refs, limit, phases, boards))
    if not isinstance(request, dict) or set(request) - {"context", "objects", "inputs", "full_paths", "budget", "review", "speakers", "figure_reviews"}:
        raise Error("INVALID_CONTRACT_INPUT", tid)
    if "figure_reviews" in request and (tid not in FIGURE_TASKS or planning
            or not isinstance(request["figure_reviews"], dict) or not request.get("review")):
        raise Error("INVALID_FIGURE_CORRECTION", tid)
    if not isinstance(request.get("speakers", []), list) or any(
            not isinstance(k, str) or not k.strip() for k in request.get("speakers", [])):
        raise Error("INVALID_SPEAKERS", tid)
    if not isinstance(request.get("context", {}), dict):
        raise Error("INVALID_CONTEXT", tid)
    if "review" in request and (not isinstance(request["review"], str) or not request["review"].strip()):
        raise Error("INVALID_REVIEW", tid)
    result = {"task": tid, "phase": phase, "workline": wl, "unit": uid, "estimate": planning,
              "kinds": kinds, "request": request, "objects": [], "pending": [], "failures": [], "applied": False,
              "decisions": [d["decision_id"] for d in basis] + [grant["decision_id"]],
              "source": {k: source[k] for k in ("revision", "sha256", "path")},
              "speakers": request.get("speakers"), "context": request.get("context", {}), "review": request.get("review", ""),
              "inputs_version": _snapshot([data, state, request, old])}
    try:
        if tid == "N2D-P0B-T02" and boards:
            result["boards"] = boards
            if boards["status"] == "INVALID":
                result["failures"].append(boards["code"])
        if tid in ("N2D-P11-T04", "N2D-P11-T05", "N2D-P12-T01"):
            choice = boards or board_scope(data, state, wl, uid)
            result["boards"] = choice
            if choice["status"] == "INVALID":
                raise Error(choice["code"], "storyboard_artifact.selections")
            if choice["status"] != "READY":
                raise Error("NEEDS_DECISION", "storyboard_artifact")
            if phase == "P11" and "storyboard_artifact" not in result["context"]:
                result["context"] = dict(result["context"], storyboard_artifact=choice["panel_methods"])
                request = dict(request, context=result["context"])
        result["request"] = request
        _, _, all_rows, diagnostics = records(path, wl, include_reviews=True, state_override=state)
        if tid in FIGURE_TASKS:
            result["figure_scope"] = figure_scope(all_rows, units, state, wl)
        rows, scenes = select(all_rows, uid, wl, len(units) == 1)
        if phase == "P12" and not planning:
            from production_validation import board_plan
            board = next((r for r in rows if r["kind"] == "storyboard"), None)
            if board:
                segment_plan = board_plan(data, state, all_rows, board)[1]
                result["segments"] = list(segment_plan["segments"])
                for kind in ("reference_plan", "generation_segment"):
                    if kind not in kinds:
                        continue
                    actual = [r["id"] if kind == "generation_segment" else r["payload"]["segment_ref"]["record_id"]
                              for r in rows if r["kind"] == kind]
                    if actual != result["segments"]:
                        result["failures"].append("BOARD_PLAN_MISMATCH:" + kind)
        if tid in BOARD_TASKS and isinstance(request.get("objects"), list) and request["objects"]:
            bindings = {r["id"]:board_binding(r) for r in rows if board_type(r)}
            request = dict(request, objects=[dict(o, binding=bindings[o["id"]])
                           if isinstance(o, dict) and isinstance(o.get("id"), str) and o["id"] in bindings and "binding" not in o and "legacy_source" not in o else o
                           for o in request["objects"]])
            result["request"] = request
        methods, warnings, capacity, upstream, budget = measure(
            root, data, state, source, units, uid, wl, tid, phase, rows, request, old)
        result.update(methods=methods, warnings=warnings, budget=budget, readings=consume_readings(budget))
        if capacity and capacity != "satisfied":
            result["pending"].append("MODEL_CAPACITY:" + capacity)
        result["inputs"] = [dict(r["source_locator"], **r["version"], record_sha256=r["record_sha256"])
                            for r in upstream]
        if budget["oversize"]:
            result["failures"].append("PART_OVER_LIMIT")
            result["budget_issue"] = budget_diagnostic("PART_OVER_LIMIT", tid, uid, budget)
        if phase != "P0-B" and tid != "N2D-P10-T01":
            required = set()
            if "P10" in data["scope"]["enabled_phases"]:
                required.add("inventory")
                if tid != "N2D-P10-T02":
                    required.add("style")
            if phase == "P12" and "P11" in data["scope"]["enabled_phases"]:
                required.add("storyboard")
            if phase == "P13" and tid != "N2D-P13-T01" and "P12" in data["scope"]["enabled_phases"]:
                required.add("generation_segment")
            result["pending"].extend("INPUT_REQUIRED:" + k for k in sorted(required - {r["kind"] for r in rows}))
        if not planning:
            result["pending"].extend(d["code"] for d in diagnostics if d["code"] != "NO_INDEXED_RECORDS")
        if not result["failures"]:
            if tid in FIGURE_TASKS:
                prior = reconcile(old, tid, uid, result["figure_scope"], state, context=result["context"],
                                  output=result, reviews=request.get("figure_reviews"))
            else:
                prior = previous_objects(old, tid, result["context"])
            expand(result, request, rows, scenes, prior, path, root, source, state)
            if not planning and phase != "P0-B":
                from production_provenance import artifact_header_checks
                for check in artifact_header_checks(root, state, wl, phase, data=data,
                                                    rows=all_rows if phase == "P10" else rows, unit=uid, current=result):
                    result["provenance"] = check
                    if check["status"] != "PASS":
                        result["failures" if check["status"] == "FAIL" else "pending"].append(
                            check["id"] + ": " + check["diagnostic"]["detail"])
            if not planning and phase == "P12" and tid.endswith(("T01", "T02", "T03")):
                result["phase_status"] = "NOT_DUE"
            elif not planning and phase != "P0-B" and tid != "N2D-P13-T01":
                checks = validate_configured(path, "production", phase, wl, state_override=state)["checks"]
                if phase == "P11" and tid in ("N2D-P11-T04", "N2D-P11-T05"):
                    checks = [c for c in checks if c.get("unit") in (None, uid)]
                    result["panel_manifest"] = [c["manifest"] for c in checks
                                                if c.get("unit") == uid and "manifest" in c]
                    for c in checks:
                        diag = c.get("diagnostic") or {}
                        if tid == "N2D-P11-T04" and c.get("unit") == uid and c["id"] in (
                                "BOARD-PLAN", "BOARD-SCOPE", "P11-PANEL-DELIVERY") and c["status"] in ("FAIL", "UNVERIFIED"):
                            result["failures" if c["status"] == "FAIL" else "pending"].append(diag["code"])
                        if c["id"] == "P11-STORYBOARD-BODY" and diag.get("code") == "PANEL_DELIVERY_INVALID":
                            if c.get("record_id") in {r["id"] for r in rows}:
                                result["failures"].append(diag["code"] + ": " + str(diag.get("message")))
                if phase == "P14":
                    from production_package import quality_view
                    view = quality_view(tid, rows, checks, result["context"])
                    result["quality"] = view
                    if tid.endswith("T03") and view["target"] != "all" and view["target"] not in view["applicable"]:
                        result["pending"].append("MISSING_OBJECT:" + view["target"])
                    if tid.endswith("T05") and (result["pending"] or result["failures"]):
                        view["candidate"] = "BLOCKED"
                result["checks"] = [[c["id"], c["status"]] for c in checks]
                result["phase_status"] = ("BLOCKED" if any(c["status"] != "PASS" for c in checks)
                                          else "CHECKED")
                # A local read never claims phase acceptance.
                if tid == f"N2D-{phase}-{RELEASE[phase]}":
                    for c in checks:
                        if c["status"] != "PASS":
                            result["failures" if c["status"] == "FAIL" else "pending"].append(c["id"])
            if not planning and phase == "P0-B":
                from production_gate_contract import enrich_envelope
                opening, _ = opening_plan(path, wl, uid)
                # Bind even an unchanged plan to the files actually inspected.
                result["opening_version"] = opening["inputs"]
                obj = result["objects"][0]
                obj["script"] = "audit_contract.plan"
                changes = opening["changes"]
                if not (state["script_input"].get("sha256") or data["script_input"].get("sha256")):
                    result["pending"].append("OPENING_SOURCE_UNVERIFIED")
                if changes:
                    result["pending"].append("REFRESH_INIT")
                    obj["detail"] = dict(code="REFRESH_INIT", status="UNVERIFIED",
                                         field="changes", actual=changes, limit=[],
                                         reason="立项文件待刷新，先核差异再按原集复验",
                                         evidence=dict(task=tid, unit=uid, workline=wl, inputs=opening["inputs"]))
                    enrich_envelope([obj["detail"]])
                elif "OPENING_SOURCE_UNVERIFIED" in result["pending"]:
                    obj["detail"] = dict(code="OPENING_SOURCE_UNVERIFIED", status="UNVERIFIED",
                                         field="script_input.sha256", actual=None, limit=source["sha256"],
                                         reason="缺少建档时的剧本摘要，不能以当前文件自证同版",
                                         evidence=dict(task=tid, unit=uid, workline=wl))
                    enrich_envelope([obj["detail"]])
                elif not result["pending"]:
                    obj["status"] = "CHECKED"
                    result["opening_receipt"] = opening_receipt(
                        tid, source, wl, units[uid], methods, request, old, data, state)
    except (ValueError, OSError) as exc:
        code = getattr(exc, "code", "INPUT_UNREADABLE")
        if code in ("INPUT_SLICE_INVALID", "INPUT_BATCH_INVALID"):
            result["budget_issue"] = budget_diagnostic(code, tid, uid, detail=str(exc))
        key = "pending" if code in ("NEEDS_DECISION", "CONTEXT_REQUIRED", "BUDGET_REQUIRED", "LINES_REQUIRED") else "failures"
        result[key].append(f"{code}: {exc}")
    if not planning and not request.get("review"):
        result["professional"] = "UNVERIFIED"
    else:
        result["professional"] = "RECORDED" if request.get("review") else "NOT_EVALUATED"
    result["status"] = ("FAIL" if result["failures"] else "UNVERIFIED" if result["pending"]
                        else "ESTIMATED" if planning else "OBJECTS_CHECKED")
    return result, dest, old, parents


def execute(path, wl, uid, tid, phase, request, planning=False, apply=False, preview_id=None):
    from production_runtime import load_registered_modules
    load_registered_modules()
    path = Path(path).absolute()
    def preview():
        output = evaluate(path, wl, uid, tid, phase, request, planning)
        _preview(output[0], preview_id, apply)
        return output
    if not apply:
        return preview()[0]
    with lock(path):
        result, dest, old, parents = preview()
        updated = report(result, parents, old)
        if dest.is_symlink() or snapshot(dest) != old:
            raise Error("PREVIEW_CHANGED", str(dest))
        atomic(dest, updated, replace=True, markdown=True)
        result["applied"] = True
        # The register is authoritative. A failed refresh is recoverable via --init.
        try:
            refresh, original = opening_plan(path, wl, uid)
            if INDEX in refresh["changes"]:
                target = safe(path.parent, "交付/" + INDEX)
                if snapshot(target) != original[INDEX]:
                    raise Error("PREVIEW_CHANGED", INDEX)
                atomic(target, refresh["documents"][INDEX], replace=original[INDEX] is not None, markdown=True)
            result["index"] = "CURRENT"
        except (ValueError, OSError) as exc:
            result["index"] = "REFRESH_REQUIRED"
            result["pending"].append(str(exc))
            if result["status"] != "FAIL":
                result["status"] = "UNVERIFIED"
        return result


def main(argv=None, *, estimate_only=False):
    parser = Parser(allow_abbrev=False)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--estimate", action="store_true")
    if not estimate_only:
        group.add_argument("--phase")
    for key in ("config", "workline", "unit", "task", "input"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--preview-id")
    try:
        args = parser.parse_args(argv)
        result = execute(args.config, args.workline, args.unit, args.task, getattr(args, "phase", None),
                         read(args.input), args.estimate, args.apply, args.preview_id)
        print(json.dumps(result, ensure_ascii=False))
        return {"FAIL": 1, "UNVERIFIED": 2}.get(result["status"], 0)
    except (ValueError, OSError) as exc:
        code = getattr(exc, "code", "INVALID_INPUT")
        result = {"code": code, "message": str(exc), "applied": False}
        if code == "P10-FIGURE-UNIT":
            from production_gate_contract import error_diagnostic
            result["diagnostics"] = [error_diagnostic("task", exc, {})]
        print(json.dumps(result, ensure_ascii=False))
        return 2 if code in ("NEEDS_DECISION", "INVALID_ARGUMENTS", "PREVIEW_REQUIRED", "INVALID_INPUT") else 1

"""First scene preparation within the existing managed recovery slot."""
import json
import re
from pathlib import Path
from uuid import uuid4

from audit_contract import catalog
from production_contract import figure_scope
from production_decisions import decision_for, project_readiness, require_scene_scheme
from production_project import records, source_view
from production_records import confirmed_style_medium, digest, ref
from production_resources import model_capability, task, resource
from production_state import Error, RECOVERY_KIND, _managed, checked_state, inside, lock, read_script

FIRST = "first_entry"
DIRECTOR = "N2D-P11-T02"


def require(ok, field, actual, expected):
    if not ok:
        raise Error("BLOCKING_STATIC_INVALID", f"{field}: {actual} / {expected}",
                    diagnostic=dict(field=field, actual=actual, limit=expected, evidence=str(actual),
                                    reason=f"首次调度依据不足：{field}"))


def one(rows, field):
    values = list(rows)
    require(len(values) == 1, field, len(values), 1)
    return values[0]


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def reference(row):
    return dict(scope=row["scope"], artifact_id=row["source_locator"]["artifact_id"],
                record_id=row["id"], revision=row["version"]["revision"])


def static_basis(config, data, root, state, item, rows):
    from production_compile import compile_registered
    from production_validation import source_checks
    resource("n2d-p10-white-check")
    wl, unit, scene = item["workline"], item["unit"], item["scene_id"]
    scope = dict(project=data["production_project_id"], workline=wl)
    script = read_script(root, data)
    for key, value in dict(scope, revision=script["revision"], range=state["range"]).items():
        require(item.get(key) == value, key, item.get(key), value)
    for phase in ("P10", "P11"):
        phase_state = one((p for p in state["phases"] if p["phase"] == phase), phase)
        ready = project_readiness(data, state, phase, wl)
        require(phase_state["lifecycle"] not in ("accepted", "ready_for_review") and ready["status"] == "READY",
                phase, [phase_state, ready["status"]], "已授权、未签收")
    units, _ = catalog(data, state, wl)
    require(unit in units, "unit", unit, list(units))
    source = source_view(data, state, wl, script, "P10", unit)
    errors = source_checks(root, data, "P10", source, rows, only_scene=scene)
    errors = [c for c in errors if c["status"] != "PASS"]
    require(source["scenes"] and not errors, "source", errors or source["unresolved"], unit)
    inv = one((r["payload"] for r in rows if r["kind"] == "inventory"), "inventory")
    check = one((c for c in inv["white_block_checks"] if c["scene_id"] == scene), "scene_id")
    actual_unit = inv.get("scene_unit_map", {}).get(scene, inv["unit_ids"][0])
    require(unit == actual_unit and check.get("pending_entry") and check["required"],
            "pending_entry", check, unit)
    require_scene_scheme(state["decisions"], scope, dict(check, **{
        k:item[k] for k in ("geometry_revision", "scene_scheme", "decision_id")}))
    style = one((r for r in rows if r["kind"] == "style"), "style")
    medium = confirmed_style_medium(style["payload"])
    require(medium == ready["confirmed_spec"]["medium"], "medium", medium, ready["confirmed_spec"]["medium"])
    choice = decision_for(state["decisions"], "visual_style", dict(scope, phase="P10", revision=item["revision"]))
    value = choice and choice["value"]
    require(isinstance(value, dict) and all(value.get(k) == style["payload"]["style_ref"][k]
                                           for k in ("id", "version")), "visual_style", value, style["id"])
    figures = figure_scope(rows, units, state, wl)
    assets = {r["payload"]["asset_id"]:r["payload"] for r in rows if r["kind"] in ("asset","variant")}
    require(set(inv["asset_ids"]) <= assets.keys(), "asset_ids", inv["asset_ids"], sorted(assets))
    required = {key for key, asset in assets.items() if unit in asset.get("unit_ids", units)
                and asset["category"] != "scenes"}
    available = {r["id"]:r for r in rows if r["kind"] == "image_target" and unit in figures[r["id"]]["units"]
                 and r["payload"]["template_id"] not in ("WHITE-BLOCK", "SCENE-FUSED")}
    master = available.get(item["master"])
    require(master and master["payload"]["template_id"] == "SCENE-MASTER"
            and master["payload"].get("geometry_revision") == item["geometry_revision"],
            "master", item["master"], item["geometry_revision"])
    space = master["payload"]["asset_id"]
    selected = {key:r for key,r in available.items() if r["payload"]["asset_id"] in required}
    selected[master["id"]] = master
    anchors = master["payload"].get("geometry_anchors")
    if item["scene_scheme"] == "separate":
        for template in ("SCENE-5", "WHITE-EMPTY"):
            target = one((r for r in available.values() if r["payload"]["template_id"] == template
                          and r["payload"]["asset_id"] == space and
                          any(link["record_id"] == master["id"] for link in r["payload"]["source_refs"])), template)
            selected[target["id"]] = target
            if template == "WHITE-EMPTY":
                white = target["payload"]["white_block"]
                require(white["scene_ref"] == reference(master), "white_block.scene_ref", white["scene_ref"], master["id"])
                anchors = white["geometry_anchors"]
            else:
                require(target["payload"].get("geometry_revision") == item["geometry_revision"],
                        "SCENE-5", target["id"], item["geometry_revision"])
    require(isinstance(anchors, list) and all(isinstance(x, str) and x.strip() for x in anchors)
            and len(set(anchors)) >= 2, "geometry_anchors", anchors, "双地标")
    # A unit-specific image can narrow a project-wide asset (e.g. a later episode prop).
    targeted = {r["payload"]["asset_id"] for r in rows if r["kind"] == "image_target"}
    applicable = {r["payload"]["asset_id"] for r in available.values()}
    required -= targeted - applicable
    missing = required - {r["payload"]["asset_id"] for r in selected.values()}
    require(not missing, "static_assets", sorted(missing), "适用身份、道具和特效图")
    inventory = {}
    for key, row in selected.items():
        payload = row["payload"]
        for link in payload["source_refs"]:
            if link["record_id"] in figures:
                require(link["record_id"] in selected, "source_refs", link, unit)
        if payload.get("style_ref"):
            require(payload["style_ref"] == style["payload"]["style_ref"], "style_ref", key, style["id"])
        compile_registered("image", config, wl, row["source_locator"]["artifact_id"], key)
        inventory[key] = dict(number=figures[key]["number"], path=row["source_locator"]["path"],
                              locator=row["source_locator"]["locator"], ref=reference(row),
                              asset=payload["asset_ref"], template=payload["template_id"],
                              version=fingerprint([row["version"],row["record_sha256"]]))
    return dict(figures=inventory, anchors=anchors, style=reference(style), triggers=check["trigger_codes"],
                script_sha256=script["sha256"], settings=fingerprint([data, state["decisions"]]))


def draft_entries(data, root, state, item, basis, board):
    from production_storyboard import entry_points, segment_plan, storyboard_body, verify_plan_text
    payload = board["payload"]
    check = payload["white_block_check"]
    require(payload.get("blocking_draft") == item["recovery_id"] and payload["style_ref"] == basis["style"]
            and check["trigger_codes"] == basis["triggers"] and check.get("scene_scheme") == item["scene_scheme"]
            and not any(check.get(k) for k in ("entry_white_ref","entry_layout_ref")),
            "blocking_draft", board["id"], item["recovery_id"])
    source = inside(root, board["source_locator"]["path"]).read_text(encoding="utf8")
    bodies = {}
    storyboard_body(source, board, bodies=bodies)
    allowed = basis["figures"]
    numbers = {v["number"] for v in allowed.values()}
    cited = {int(n) for n in re.findall(r"图([1-9]\d*)", source)}
    require(cited <= numbers and allowed[item["master"]]["number"] in cited, "图号", sorted(cited), sorted(numbers))
    model = data["production_spec"].get("video_model") or {}
    cap = model_capability(model.get("model_key") or payload.get("model_key"))
    plan = segment_plan([board], cap and cap["max_duration_seconds"]*1000,
                        decisions=state["decisions"], unit=item["unit"])
    verify_plan_text([board], plan, bodies)
    entries = list(entry_points([board], plan["segments"], item["unit"]))
    require(entries, "segment_plan", board["id"], "实际入口")
    script = dict(scope=dict(project=item["project"]), artifact_id="script-input", record_id="SCRIPT",
                  revision=item["revision"], sha256=basis["script_sha256"])
    uses = payload["uses"]
    links = [link for v in allowed.values() for link in (v["asset"], v["ref"])]
    require(script in uses and allowed[item["master"]]["ref"] in uses
            and all(r in links or r in (script,basis["style"]) for r in uses), "uses", board["id"], "同版剧本与静态图")
    for point in entries:
        layout = point["state"]
        require(point["binding"] is None and point["phase_refs"] and
                layout["scene_ref"] == allowed[item["master"]]["ref"] and
                layout.get("geometry_revision") == item["geometry_revision"] and
                layout["geometry_anchors"] == basis["anchors"], "entry", point["shot_ref"], item["master"])
        for collection, field, categories in (("occupants","identity_ref",("CHAR","GROUP")),
                                               ("prop_positions","prop_ref",("PROP",))):
            for entity in layout[collection]:
                link = entity[field]
                ref(link)
                require(any(link in (v["ref"], v["asset"]) and v["number"] in cited
                            and (v["template"] or "").startswith(categories) for v in allowed.values()),
                        field, link, "同集静态来源及正文图号")
        if point["scheme"] == "fused" and point is not entries[0]:
            from production_records import binding_basis
            span = plan["segments"][point["segment_id"]]["spans"][point["occurrence"]-1]
            point["binding_basis"] = binding_basis(board, point, span)
        point.update(director_basis=director_basis(board, point), source=reference(board), path=board["source_locator"]["path"])
    return entries


def first_entry(config, wl, *, request=None, recovery_id=None, apply=False):
    from production_recovery import _state, _write_state
    opening = request is not None
    with lock(Path(config).absolute()):
        data, root, path, raw, state = _state(config, wl)
        managed = _managed(state)
        if opening:
            if managed:
                raise Error("RECOVERY_ALREADY_PENDING", wl)
            item = dict(request)
            keys = ("project", "workline", "range", "unit", "scene_id", "original_task", "revision",
                    "question", "completed_boundary", "master", "scene_scheme", "geometry_revision", "decision_id")
            require(all(isinstance(item.get(k), str) and item[k].strip() for k in keys)
                    and set(item) <= set(keys) | {"mode","upstream_authorized","camera","static_review","basis_id"},
                    "request", sorted(item), list(keys))
            if item.get("upstream_authorized") is not True or item["workline"] != wl:
                raise Error("UPSTREAM_AUTHORIZATION_REQUIRED", wl)
            if item["original_task"] not in ("N2D-P10-T04","N2D-P10-T05"):
                raise Error("UNSUPPORTED_ORIGINAL_TASK", item["original_task"])
            item.update(kind=RECOVERY_KIND, recovery_id="first:"+uuid4().hex, source_task=DIRECTOR)
        else:
            serialized, item = managed.get(RECOVERY_KIND, (None, {}))
            if item.get("mode") != FIRST or item.get("recovery_id") != recovery_id:
                raise Error("RECOVERY_CONTEXT_NOT_UNIQUE", recovery_id)
        expected = item["original_task"] if opening else DIRECTOR
        if state.get("current_task") != expected or state["status"] != "in_progress":
            raise Error("ACTIVE_TASK_MISMATCH", expected)
        _, _, rows, diagnostics = records(config, wl)
        blocked = [d for d in diagnostics if d["code"] != "DEPENDENCY_COVERAGE_UNVERIFIED"]
        if blocked:
            raise Error("PROJECT_INDEX_BLOCKED", str(blocked))
        rows = [r for r in rows if r["scope"]["workline"] == wl]
        boards = [r for r in rows if r["kind"] == "storyboard" and r["payload"]["scene_id"] == item["scene_id"]]
        require(len(boards) == int(not opening), "existing_board", len(boards), int(not opening))
        basis = static_basis(config, data, root, state, item, rows)
        methods = {}
        versions = {}
        for tid, context in ((DIRECTOR, {"complex_space":True}), ("N2D-P11-T03",item.get("camera")),
                             ("N2D-P11-T04",{})):
            result = task(tid, context=context, project_config=data, state=state, decisions=state["decisions"],
                          decision_scope=dict(workline=wl, unit=item["unit"]))
            methods[tid] = [r["id"] for r in result["resources"]]
            versions.update({r["id"]: fingerprint(r["content"]) for r in result["resources"]})
        basis["method_versions"] = versions
        entries = []
        if opening:
            expected_basis = fingerprint([basis, item["original_task"], item["scene_id"], item["unit"],
                                          item["master"], item["camera"], item["completed_boundary"]])
            if apply:
                require(item.get("basis_id") == expected_basis, "basis_id", item.get("basis_id"), expected_basis)
                review = item.get("static_review")
                require(isinstance(review, dict) and review.keys() == basis["figures"].keys()
                        and all(isinstance(v,str) and v.strip() for v in review.values()),
                        "static_review", item["scene_id"], sorted(basis["figures"]))
            item.update(basis_id=expected_basis, basis=basis, protected=fingerprint(state["artifacts"]), methods=methods)
            state["open_questions"].append(json.dumps(item, ensure_ascii=False, sort_keys=True))
            tid = DIRECTOR
        else:
            if basis != item["basis"] or methods != item["methods"]:
                raise Error("RECOVERY_SCOPE_MISMATCH", recovery_id)
            entries = draft_entries(data, root, state, item, basis, boards[0])
            state["open_questions"].remove(serialized)
            tid = item["original_task"]
        state.update(current_phase=tid.split("-")[1], current_task=tid)
        checked_state(data, state, root, wl)
        if apply:
            _write_state(path, raw, state)
        return dict(scope=dict(project=item["project"], workline=wl), records=boards,
                    coverage=dict(entries=len(entries), static=len(basis["figures"])), diagnostics=[],
                    applied=apply, recovery=item, checked_entries=entries, assembled_resources=methods,
                    resume_locator={k:item[k] for k in ("original_task","unit","scene_id","completed_boundary")},
                    active_task=dict(phase=state["current_phase"],task=tid))


def guard_registration(state, item):
    """Only the named pair may be added to the ordered handoff inventory."""
    from production_records import layout
    keys = ("workline", "unit", "scene_id", "completed_boundary", "master", "recovery_id")
    if (any(not isinstance(item.get(k), str) or not item[k].strip() for k in keys)
            or not re.fullmatch("first:[a-f0-9]{32}", item["recovery_id"])
            or item.get("source_task") != DIRECTOR or item.get("upstream_authorized") is not True
            or item.get("original_task") not in ("N2D-P10-T04", "N2D-P10-T05")
            or item.get("project") != state["production_project_id"]
            or item.get("revision") != state["script_input"]["revision"]
            or item.get("range") != state["range"]
            or state.get("workline") not in (None, item["workline"])
            or item.get("basis_id") != fingerprint([item.get(k) for k in (
                "basis", "original_task", "scene_id", "unit", "master", "camera", "completed_boundary")])):
        raise Error("BLOCKING_DRAFT_ONLY", "first_entry")
    expected = f'P11-storyboards/{item["workline"]}/{item["unit"]}/{item["scene_id"]}.md'
    protected = [a for a in state["artifacts"] if a["path"] != expected]
    extra = [a for a in state["artifacts"] if a["path"] == expected]
    if (state.get("current_task") != DIRECTOR or len(extra) > 1
            or fingerprint(protected) != item.get("protected")):
        raise Error("BLOCKING_DRAFT_ONLY", item["scene_id"])
    if extra:
        art = extra[0]
        if (art["kind"] != "storyboard" or art["workline"] != item["workline"]
                or any(a["workline"] == art["workline"] and a["artifact_id"] == art["artifact_id"]
                       for a in protected)):
            raise Error("BLOCKING_DRAFT_ONLY", expected)
        layout(art)
        return art


def guard_draft(state, root, item):
    from production_records import read_pair, AuditView
    if type(state) is AuditView:
        art = state.draft
    else:
        art = guard_registration(state, item)
    if art and art in state["artifacts"]:
        expected = art["path"]
        source, obj = read_pair(root, art)
        rows = obj["records"]
        if (len(rows) != 1 or rows[0]["data"]["scene_id"] != item["scene_id"]
                or rows[0]["data"].get("blocking_draft") != item["recovery_id"]):
            raise Error("BLOCKING_DRAFT_ONLY", expected)
        from production_storyboard import storyboard_body
        row = rows[0]
        storyboard_body(source, dict(id=row["id"], payload=row["data"],
                                     version=dict(revision=art["revision"]),
                                     source_locator=dict(path=expected, locator=row["locator"])))


def director_basis(board, point):
    """Pin physical facts, never the digest of a file that will later consume the image."""
    return dict(source=reference(board), state_version=fingerprint(point["state"]),
                **{k:point[k] for k in ("unit", "segment_id", "occurrence", "shot_ref", "phase_refs", "start_ms")})


def verify_returned_entry(board, check, target, unit):
    from production_records import require_matching_white
    from production_storyboard import entry_points
    payload = board["payload"]
    plans = payload.get("segment_plan")
    if not isinstance(plans, list) or not plans or any(not isinstance(s, dict) or
            not isinstance(s.get("id"), str) or not isinstance(s.get("spans"), list) for s in plans):
        raise Error("BOARD_PLAN_INVALID", check["scene_id"])
    segments = {s["id"]:s for s in plans}
    point = next(entry_points([board], segments, unit), None)
    if (not point or check.get("director_basis") != director_basis(board, point)
            or check.get("scene_scheme") != point["scheme"]
            or check.get("trigger_codes") != payload["white_block_check"]["trigger_codes"]
            or point["state"].get("geometry_revision") != check.get("geometry_revision")
            or unit not in target.get("unit_ids", [unit])):
        raise Error("WHITE_STATE_ENTRY_UNVERIFIED", check["scene_id"])
    require_matching_white(point["state"], target)

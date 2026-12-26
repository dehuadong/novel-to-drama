"""First scene preparation within the existing managed recovery slot."""
import json
import re
from pathlib import Path
from uuid import uuid4

from audit_contract import catalog
from production_contract import figure_scope
from production_decisions import visual_style, check_image_style, project_readiness, require_scene_scheme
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
    require(unit == actual_unit and (check.get("pending_entry") or item.get("previous")) and check["required"],
            "pending_entry", check, unit)
    require_scene_scheme(state["decisions"], scope, dict(check, **{
        k:item[k] for k in ("geometry_revision", "scene_scheme", "decision_id")}))
    style = one((r for r in rows if r["kind"] == "style"), "style")
    medium = confirmed_style_medium(style["payload"])
    require(medium == ready["confirmed_spec"]["medium"], "medium", medium, ready["confirmed_spec"]["medium"])
    choice = visual_style(data, state, wl, style)
    figures = figure_scope(rows, units, state, wl)
    # The business number can be shared. Only a resolved record owns a target.
    assets = {(r["source_locator"]["artifact_id"], r["id"]): r for r in rows
              if r["kind"] in ("asset", "variant") and r["scope"] == scope}
    business = {r["payload"]["asset_id"] for r in assets.values()}
    require(set(inv["asset_ids"]) <= business, "asset_ids", inv["asset_ids"], sorted(business))
    required = {key for key, row in assets.items() if unit in row["payload"].get("unit_ids", units)
                and row["payload"]["category"] != "scenes"}

    def owner(key):
        first = figures[key]["lineage"][0]
        return first["artifact_id"], first["record_id"]

    available = {r["id"]:r for r in rows if r["kind"] == "image_target" and r["scope"] == scope
                 and unit in figures[r["id"]]["units"]
                 and r["payload"]["template_id"] not in ("WHITE-BLOCK", "SCENE-FUSED")}
    master = available.get(item["master"])
    require(master and master["payload"]["template_id"] == "SCENE-MASTER"
            and master["payload"].get("geometry_revision") == item["geometry_revision"],
            "master", item["master"], item["geometry_revision"])
    space = owner(master["id"])
    master_ref = reference(master)
    selected = {key:r for key,r in available.items() if owner(key) in required}
    selected[master["id"]] = master
    anchors = master["payload"].get("geometry_anchors")
    if item["scene_scheme"] == "separate":
        for template in ("SCENE-5", "WHITE-EMPTY"):
            target = one((r for r in available.values() if r["payload"]["template_id"] == template
                          and owner(r["id"]) == space and
                          any(all(link.get(k) == v for k, v in master_ref.items())
                              for link in r["payload"]["source_refs"])), template)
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
    # A narrower target accounts only for its own record, never a sibling or parent.
    outside = {owner(key) for key, fig in figures.items() if unit not in fig["units"]}
    covered = {owner(key) for key in selected}
    missing = [dict(reference(assets[key]), parent=assets[key]["payload"].get("parent_asset_ref"))
               for key in sorted(required - covered)
               if key not in outside or scene in assets[key]["payload"].get("scene_refs", [])]
    require(not missing, "static_assets", missing, dict(unit=unit, scene=scene, required="适用身份、道具和特效图"))
    from production_records import person_figures
    people = person_figures(rows, inv, wl)
    inventory = {}
    for key in sorted(selected, key=lambda ident: figures[ident]["number"]):
        row = selected[key]
        payload = row["payload"]
        for link in payload["source_refs"]:
            if link["record_id"] in figures:
                require(link["record_id"] in selected, "source_refs", link, unit)
        check_image_style(row, style)
        compile_registered("image", config, wl, row["source_locator"]["artifact_id"], key)
        inventory[key] = dict(number=figures[key]["number"], path=row["source_locator"]["path"],
                              locator=row["source_locator"]["locator"], ref=reference(row),
                              asset=payload["asset_ref"], lineage=figures[key]["lineage"], template=payload["template_id"],
                              units=figures[key]["units"], sources=payload["source_refs"],
                              version=fingerprint([row["version"],row["record_sha256"]]))
        if key in people:
            inventory[key].update(people[key])
    return dict(figures=inventory, anchors=anchors, style=reference(style), style_decision=choice, triggers=check["trigger_codes"],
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
    from production_storyboard import check_entry_identities
    check_entry_identities(payload, allowed, item["unit"], cited=cited, locator=board["source_locator"])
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
                require(any((link == v["asset"] or field == "prop_ref" and link == v["ref"]) and v["number"] in cited
                            and (v["template"] or "").startswith(categories) for v in allowed.values()),
                        field, link, "同集静态来源及正文图号")
        if point["scheme"] == "fused" and point is not entries[0]:
            from production_records import binding_basis
            span = plan["segments"][point["segment_id"]]["spans"][point["occurrence"]-1]
            point["binding_basis"] = binding_basis(board, point, span)
        point.update(director_basis=director_basis(board, point), source=reference(board), path=board["source_locator"]["path"])
    return entries



def need(item, condition, field, actual, limit):
    if not condition:
        evidence = {k:item.get(k) for k in ("workline", "unit", "scene_id", "recovery_id",
                                           "revision", "original_task", "completed_boundary")}
        active = item.get("active") or {}
        evidence.update(instance=active.get("instance_id"), before=active.get("before"),
                        proposed=active.get("mapping_revision"))
        raise Error("ENTRY_EXECUTION_INVALID", f"{field}: {actual} / {limit}",
                    diagnostic=dict(field=field, actual=actual, limit=limit, evidence=evidence,
                                    reason=f"首次调度未满足 {field}"))


def text(value):
    return isinstance(value, str) and bool(value.strip())


def method_spec(tid, context):
    from production_state import _horizontal_definition
    result = _horizontal_definition(tid, context)
    return dict(version=result["definition_version"], context=context,
                methods={m["id"]:fingerprint([m["version"], m["content"]]) for m in result["resources"]})


def route(data, root, state, item, basis, apply, rows):
    source = source_view(data, state, item["workline"], read_script(root, data), "P10", item["unit"])
    inv = next(r["payload"] for r in rows if r["kind"] == "inventory")
    from production_validation import _source_map, _source_notes
    errors = []
    notes = _source_notes(root, [r for r in rows if r["source_locator"]["path"].startswith("P10")])
    assigned = _source_map(source, inv, set(inv["scene_ids"]), notes, lambda *args: errors.append(args))
    require(not errors, "source", errors, "原文定位")
    scenes = [s for s in assigned if s["scene_id"] == item["scene_id"]]
    scene = one({(v["first_line"],v["last_line"]):v for v in scenes}.values(), "scene_id")
    locator = f'{item["scene_id"]}/L{scene["first_line"]}-{scene["last_line"]}'
    lines = any(scene["first_line"] <= u["first_line"] <= scene["last_line"] for u in source["utterances"])
    actors = [v for v in basis["figures"].values() if (v["template"] or "").startswith(("CHAR-", "GROUP"))]
    required = {"BLOCK":["spatial_layout","prop_interaction","spatial_continuity"], "CAM":["camera_geometry"]}
    if lines or actors:
        required["ACT"] = ["dialogue_or_listening"] if lines else []
    if len({fingerprint(v["asset"]) for v in actors}) >= 3 or any((v["template"] or "").startswith("GROUP") for v in actors):
        required["BLOCK"].append("crowd_behavior")
    if len(catalog(data, state, item["workline"])[0]) > 1:
        required["EDIT"] = ["continuity_boundary"]
    for key, name in (("real_action","REAL"), ("martial_action","MARTIAL"), ("fantasy_action","FANTASY")):
        if item["camera"].get(key):
            required[name] = ["spell_energy"] if name == "FANTASY" else ["body_motion"]
    required = {f"N2D-P11-{k}-T01":v for k,v in required.items()}
    plans = item.get("required_tasks", {})
    need(item, isinstance(plans, dict), "required_tasks", plans, "按任务登记触发事实")
    if apply:
        need(item, required.keys() <= plans.keys(), "required_tasks", sorted(plans), sorted(required))
    result = {}
    for tid in sorted(required.keys() | plans.keys()):
        plan = plans.get(tid, {})
        need(item, isinstance(plan, dict) and tid.endswith("-T01"), "design", tid, "T01")
        context = plan.get("context", dict.fromkeys(required.get(tid, []), True))
        need(item, isinstance(context, dict) and all(context.get(k) is True for k in required.get(tid, [])),
             "context", context, [tid, required.get(tid)])
        if apply:
            need(item, text(plan.get("reason")) and "context" in plan, "reason", tid, "触发事实与条件")
        result[tid] = dict(method_spec(tid, context), locator=locator, reason=plan.get("reason"))
    return result


def refresh(data, root, state, item):
    from production_state import _refs
    need(item, item.get("required_tasks"), "required_tasks", None, "revalidate")
    basis = item["basis"]
    if (fingerprint([data, state["decisions"]]) != basis["settings"]
            or read_script(root, data)["sha256"] != basis["script_sha256"]):
        raise Error("RECOVERY_SCOPE_MISMATCH", item["recovery_id"])
    if project_readiness(data, state, "P10", item["workline"])["missing"]:
        raise Error("UPSTREAM_AUTHORIZATION_REQUIRED", item["workline"])
    for tid, spec in item["required_tasks"].items():
        now = method_spec(tid, spec["context"])
        need(item, all(spec[k] == v for k,v in now.items()), "methods", tid, "重新核验版本")
    for tid, context in ((DIRECTOR, {"complex_space":True}), ("N2D-P11-T03", item["camera"]), ("N2D-P11-T04", {})):
        methods = task(tid, context=context, project_config=data, state=state, decisions=state["decisions"],
                       decision_scope=dict(workline=item["workline"], unit=item["unit"]))["resources"]
        need(item, [m["id"] for m in methods] == item["methods"][tid] and all(
            fingerprint(m["content"]) == basis["method_versions"].get(m["id"]) for m in methods),
            "methods", tid, "重新核验装配")
    active = item.get("active")
    from production_state import _context_identity
    for child in [*item.get("parked", []), *item.get("awaiting_impact", []), active]:
        if child:
            _context_identity(data, root, state, child)
            if child.get("repair_methods"):
                need(item, method_spec(child["task_id"], child["context"]) == child["repair_methods"],
                     "methods", child["task_id"], "重新核验修订依据")
    for instance in [*item["contributions"].values(), active]:
        if instance and instance["mode"] == "design":
            _refs(root, state, instance["source_refs"])


POSITION = ("shot", "phase", "event", "event_id", "column", "field")


def scene_columns(source, row, art):
    from production_storyboard import storyboard_body
    bodies = {}
    storyboard_body(source, dict(id=row["id"], payload=row["data"], version=dict(revision=art["revision"]),
                                 source_locator=dict(path=art["path"], locator=row["locator"])), bodies=bodies)
    return bodies


def locate_column(item, link, bodies, *, legacy=False):
    from production_storyboard import SHOT_FIELDS
    field = link["field"]
    columns = bodies.get(link["shot"], {})
    names = SHOT_FIELDS if legacy else (link["column"],)
    hits = [k for k in names if k in SHOT_FIELDS and field in columns.get(k, "")]
    need(item, len(hits) == 1 and columns[hits[0]].find(field) == columns[hits[0]].rfind(field),
         "column", {k:link.get(k) for k in POSITION}, "指定镜行唯一实栏及摘句")
    return hits[0]


def check_excerpt(item, proposal, old, tid):
    from production_storyboard import SHOT_FIELDS
    field = proposal["field"]
    need(item, fingerprint(old) == proposal["mapping_sha256"] and proposal["column"] in SHOT_FIELDS
         and field.strip(" ：:。") not in (*SHOT_FIELDS, "导演叙事", "人物表演", "场面调度", "写实动作",
                                      "武打动作", "幻想动作", "剪辑衔接", "摄影设计")
         and not re.fullmatch(r"(?:N2D-P11-)?(?:ACT|CAM|DIR|BLOCK|EDIT|REAL|MARTIAL|FANTASY)(?:-T0[123])?",
                              field.strip(" ：:。"), re.I),
         "mapping_revision", proposal, [tid, fingerprint(old), "具体镜栏正文"])


def stage_location(root, item, active, art, req):
    from production_records import read_pair
    proposal = req["mapping_revision"]
    need(item, active.get("revision_authorized") and active.get("before") == art
         and req.get("record_sha256") == art["record_sha256"] and isinstance(proposal, dict)
         and set(proposal) == {*POSITION, "mapping_sha256", "reason", "impact"}
         and all(text(v) for k,v in proposal.items() if k != "event")
         and type(proposal["event"]) is int and proposal["event"] >= 0,
         "mapping_revision", active["instance_id"], "受权子实例、当前稿与完整定位")
    tid = active["parent"]["task_id"]
    source, obj = read_pair(root, art)
    row = obj["records"][0]
    old = row["data"]["entry_methods"][tid]
    check_excerpt(item, proposal, old, tid)
    active["original_column"] = locate_column(item, old, scene_columns(source, row, art), legacy="column" not in old)
    active["mapping_revision"] = proposal


def derive_revision(root, old, new):
    """Derive only after protecting external state. checked_state validates the candidate in staging."""
    from production_records import read_pair
    raw, item = _managed(old).get(RECOVERY_KIND, (None, {}))
    active = item.get("active")
    if item.get("mode") != FIRST or not active or active["mode"] != "revision":
        return new
    before, after = guard_registration(old, item), guard_registration(new, item)
    if before == after:
        return new
    parked = item.pop("parked", [])
    need(item, before["sha256"] != after["sha256"] and (not parked or active.get("mapping_revision"))
         and active.get("position", len(parked)) == len(parked),
         "publication", after["revision"], "同批受权修订和新的正文")
    links = read_pair(root, before)[1]["records"][0]["data"]["entry_methods"]
    parts = item["contributions"]
    history = dict(before=before, after=after, links=links, repairs=[], reviews={})
    for tid, part in parts.items():
        history["reviews"][tid] = {k:part.pop(k) for k in ("verified","judgment") if k in part}
    for child in [*parked, active]:
        parent = child["parent"]
        tid = parent["task_id"]
        proposal = child.get("mapping_revision")
        need(item, child["before"] == before and child["revision_authorized"]
             and parent["instance_id"] == parts[tid]["instance_id"] and parent["mapping"] == parts[tid]["mapping"]
             and (not proposal or proposal["mapping_sha256"] == fingerprint(links[tid])),
             "mapping_sha256", tid, before["record_sha256"])
        parent.pop("verified", None)
        parent.pop("judgment", None)
        if proposal:
            parts[tid]["mapping"].update({k:proposal[k] for k in POSITION})
            parent["mapping"] = parts[tid]["mapping"]
        history["repairs"].append(dict(task=tid, instance=child["instance_id"], proposal=proposal,
                                       original_column=child.get("original_column")))
    item.setdefault("revision_history", []).append(history)
    if parked:
        item["awaiting_impact"] = parked
    questions = list(new["open_questions"])
    questions[questions.index(raw)] = json.dumps(item, ensure_ascii=False, sort_keys=True)
    return dict(new, open_questions=questions)


def mapped(item, board, source, bodies):
    methods = board.get("entry_methods")
    parts = item.get("contributions", {})
    need(item, isinstance(methods, dict) and methods.keys() == parts.keys() == item.get("required_tasks", {}).keys()
         and parts, "entry_methods", list(parts), "本场全部专业实例")
    shots = {s["shot_id"]:s for s in board["ordered_shots"]}
    if len(board.get("segment_plan", [])) > 1:
        need(item, "N2D-P11-EDIT-T01" in methods, "segment_plan", len(board["segment_plan"]), "跨段剪辑")
    for tid, part in parts.items():
        link = methods[tid]
        need(item, isinstance(link, dict) and set(link) == part["mapping"].keys() | {"shot","phase","event"}
             and all(link.get(k) == v for k,v in part["mapping"].items()), "entry_methods", tid, part["instance_id"])
        shot = shots.get(link["shot"]) if text(link["shot"]) else None
        n = link["event"]
        need(item, shot and link["phase"] in shot["phase_ids"] and type(n) is int
             and 0 <= n < len(board["state_events"]), "event", [tid, n], "实际镜、相位和事件")
        ref = board["state_events"][n]["shot_or_phase_ref"]
        need(item, ref["id"] in (link["shot"],link["phase"]), "shot_or_phase_ref", ref, link["phase"])
        if "column" in link:
            event = board["state_events"][n]
            need(item, event.get("id") == link["event_id"]
                 and ref.get("kind") in ("shot","phase") and ref["id"] == link[ref["kind"]],
                 "event_id", [tid, n, event.get("id"), ref], [link["event_id"], link["shot"], link["phase"]])
            locate_column(item, link, bodies)
            continue
        from production_records import locator_text
        body, _ = locator_text(source, shot["locator"])
        need(item, any(link["field"] in line and not line.lstrip().startswith("#")
                       for line in body.splitlines()), "field", [tid,link["field"]], shot["locator"])


def transition(data, root, state, parent, action, req):
    from production_state import _new_horizontal, _refs
    raw, item = parent
    refresh(data, root, state, item)
    active = item.get("active")
    parts = item["contributions"]
    ident = req.get("instance_id")
    art = guard_registration(state, item)
    old = item.get("previous")
    published = art and art != old
    scope = {k:item[k] for k in ("recovery_id","unit","scene_id","workline")}
    need(item, all(req.get(k) == v for k,v in scope.items()), "scope", ident, scope)
    parked = item.get("parked", [])
    if "mapping_revision" in req or "defer_publication" in req:
        need(item, action == "checkpoint" and published and active and active.get("parent")
             and "mapping_revision" in req and "submit_for_review" not in req
             and type(req.get("defer_publication", False)) is bool, "mapping_revision", ident, "受权修订 checkpoint")
    if "submit_for_review" in req:
        need(item, action == "checkpoint" and req["submit_for_review"] is True, "submission", action, "checkpoint")
    if action == "start":
        tid = req.get("task_id")
        need(item, text(tid) and text(ident), "task_id", tid, "任务与实例标识")
        spec = item["required_tasks"].get(tid)
        need(item, not active and not published and spec and tid not in parts and
             ident not in {c["instance_id"] for c in parts.values()}, "instance", ident, "空闲且未启动的本场设计")
        child = _new_horizontal(data, root, state, req)
        allowed = {a["artifact_id"] for a in state["artifacts"] if a["phase_anchor"] == "N2D-P10"}
        need(item, child["mode"] == "design" and spec["context"] == child["context"]
             and child["locator"] == spec["locator"] and child["source_refs"]
             and {r["artifact_id"] for r in child["source_refs"]} <= allowed,
             "source_refs", tid, spec["locator"])
        active = dict(child, **scope)
    elif action == "resume" and not active and any(c["instance_id"] == ident for c in parked):
        position = next(i for i,c in enumerate(parked) if c["instance_id"] == ident)
        need(item, req.get("record_sha256") == art["record_sha256"] and parked[position]["before"] == art,
             "record_sha256", ident, art["revision"])
        active = parked.pop(position)
        active["position"] = position
        active["lifecycle"] = "in_progress"
    elif action == "resume" and not active:
        need(item, ident not in [c["parent"]["instance_id"] for c in parked],
             "instance_id", ident, "先恢复暂挂子实例")
        part = one((c for c in parts.values() if c["instance_id"] == ident), "instance_id")
        active = dict(part)
        if published:
            need(item, req.get("record_sha256") == art["record_sha256"], "record_sha256", ident, art["revision"])
            active["review_version"] = art["record_sha256"]
        else:
            del parts[active["task_id"]]
            stale = {active["task_id"]}
            for _ in range(len(parts)):
                stale.update(k for k,c in parts.items() if stale.intersection(c["dependencies"]))
            for k in stale:
                parts.pop(k, None)
    else:
        need(item, active and active["instance_id"] == ident, "active", ident, "原活动实例")
        tid = active["task_id"]
        paused = active["lifecycle"] == "blocked"
        need(item, paused == (action in ("resume","repair")), "lifecycle", action, active["lifecycle"])
        if action in ("checkpoint","pause"):
            need(item, text(req.get("completed_boundary")), "completed_boundary", ident, "当前已完成位置")
            active["completed_boundary"] = req["completed_boundary"]
            if action == "pause":
                need(item, text(req.get("question")), "question", ident, "待补事项")
                active.update(question=req["question"], lifecycle="blocked")
            elif "mapping_revision" in req:
                stage_location(root, item, active, art, req)
                if req.get("defer_publication"):
                    active["lifecycle"] = "blocked"
                    item.setdefault("parked", []).insert(active.pop("position", len(parked)), active)
                    active = None
            elif req.get("submit_for_review") is True:
                deps = req.get("dependencies", [])
                need(item, not published and active["mode"] == "design" and text(req.get("decision"))
                     and text(req.get("field")) and isinstance(deps,list) and all(text(k) and k in parts for k in deps),
                     "submission", ident, "真实设计、拟落栏与已提交依赖")
                active.update(dependencies=deps, decision=req["decision"], mapping=dict(
                    item["required_tasks"][tid], instance_id=ident, field=req["field"],
                    decision=req["decision"], source_refs=active["source_refs"], dependencies=deps))
                parts[tid] = active
                active = None
        elif action == "repair":
            need(item, published and not active.get("parent") and isinstance(req.get("repair"),dict),
                 "repair", ident, "限一层本场退修")
            dependents = {tid}
            for _ in parts:
                dependents.update(k for k,c in parts.items() if dependents.intersection(c["dependencies"]))
            need(item, not active.get("needs_recheck") and not item.get("awaiting_impact")
                 and all(c["parent"]["task_id"] not in dependents for c in parked)
                 and all(req["repair"].get(k,v) == v for k,v in scope.items()),
                 "repair", tid, "按依赖先后、同场、先核销上轮影响")
            child = _new_horizontal(data, root, state, req["repair"])
            need(item, child["mode"] == "revision" and child["task_id"] == tid[:-1]+"2"
                 and child["instance_id"] not in {c["instance_id"] for c in parts.values()}
                 and child["instance_id"] not in {c["instance_id"] for c in parked}
                 and child["locator"] == active["locator"] and len(child["source_refs"]) == 1
                 and child["source_refs"][0]["artifact_id"] == art["artifact_id"],
                 "repair", child["locator"], art["path"])
            active = dict(child, parent=active, before=art, **scope,
                          repair_methods=method_spec(child["task_id"], child["context"]))
        elif action == "resume":
            need(item, req.get("resolved") is True and (not active.get("needs_recheck")
                 or req.get("impact_reviewed") is True and req.get("reviewed") is True),
                 "resolved", ident, "复验返修影响")
            active.pop("question", None)
            active.pop("needs_recheck", None)
            active["lifecycle"] = "in_progress"
        elif action == "complete":
            need(item, published and req.get("record_sha256") == art["record_sha256"]
                 and req.get("reviewed") is True and req.get("impact_reviewed") is True
                 and text(req.get("judgment")), "review", ident, "当前版本落栏、判断和影响")
            refs = _refs(root, state, req.get("evidence"))
            need(item, [r["artifact_id"] for r in refs] == [art["artifact_id"]], "evidence", refs, art["path"])
            if "parent" in active:
                before = active["before"]
                need(item, before["artifact_id"] == art["artifact_id"] and before["revision"] != art["revision"]
                     and before["sha256"] != art["sha256"] and text(req.get("affected")),
                     "affected", ident, "修前、修后与实际影响范围")
                from production_project import affected
                impact = affected(root / "production-project.json", item["workline"], before["artifact_id"],
                                  before["revision"], before["sha256"])
                need(item, isinstance(req.get("affected_records"), list) and all(text(k) for k in req["affected_records"])
                     and sorted(req["affected_records"]) == sorted(r["id"] for r in impact["records"]),
                     "affected_records", ident, [r["id"] for r in impact["records"]])
                if item.get("revision_history"):
                    impacts = item["revision_history"][-1].setdefault("impacts", {})
                    impacts[tid] = {k:req[k] for k in ("affected", "judgment", "record_sha256",
                                                      "evidence", "affected_records")}
                active = dict(active["parent"], needs_recheck=True, review_version=art["record_sha256"])
            else:
                need(item, active.get("review_version") == art["record_sha256"], "resume", ident, art["revision"])
                parts[tid].update(verified=art["record_sha256"], judgment=req["judgment"])
                queue = item.get("awaiting_impact", [])
                active = queue.pop(0) if queue else None
                if active:
                    active["lifecycle"] = "in_progress"
        else:
            raise Error("INVALID_ARGUMENTS", action)
    if active:
        item["active"] = active
    else:
        item.pop("active", None)
    state["open_questions"][state["open_questions"].index(raw)] = json.dumps(item, ensure_ascii=False, sort_keys=True)
    state.update(current_task=active["task_id"] if active else DIRECTOR,
                 status="blocked" if active and active["lifecycle"] == "blocked" else "in_progress")
    return checked_state(data, state, root)

def protect_entry(old, new):
    parent = _managed(old).get(RECOVERY_KIND, (None, {}))[1]
    if parent.get("mode") != FIRST:
        return
    need(parent, old["decisions"] == new["decisions"] and old["open_questions"] == new["open_questions"],
         "decisions", parent["scene_id"], "交接期间不得替换决定或父项")
    before, after = guard_registration(old, parent), guard_registration(new, parent)
    if before == after:
        return
    active = parent.get("active")
    initial = not active and before == parent.get("previous")
    revising = (active and active["mode"] == "revision" and active["lifecycle"] == "in_progress"
                and before == active["before"])
    need(parent, after and (initial or revising) and parent.get("required_tasks")
         and parent["required_tasks"].keys() == parent["contributions"].keys()
         and (not before or after["artifact_id"] == before["artifact_id"] and after["revision"] != before["revision"]),
         "publication", parent["scene_id"], "仅可暂存一次同场设计或授权修订")


def publication(data, root, stage, old, new, changed):
    from production_records import read_pair
    parent = _managed(old).get(RECOVERY_KIND, (None, {}))[1]
    if parent.get("mode") == FIRST:
        refresh(data, root, old, parent)
    for art in changed:
        if art["kind"] == "asset_inventory":
            obj = read_pair(stage, art)[1]
            inventory = one((r["data"] for r in obj["records"] if r["kind"] == "inventory"), "inventory")
            prior = next((a for a in old["artifacts"] if a["path"] == art["path"]), None)
            retained = [c for r in read_pair(root, prior)[1]["records"] if r["kind"] == "inventory"
                        for c in r["data"]["white_block_checks"]] if prior else []
            for check in inventory["white_block_checks"]:
                if check in retained:
                    continue
                pin = check.get("director_basis")
                if not pin:
                    continue
                source = pin.get("source", {})
                registered = next((a for a in new["artifacts"] if a["workline"] == art["workline"]
                                   and a["artifact_id"] == source.get("artifact_id")), {})
                if registered.get("kind") == "storyboard":
                    payload = read_pair(stage, registered)[1]["records"][0]["data"]
                    if payload.get("blocking_draft"):
                        receipt = registered.get("entry_return", {})
                        need(check, receipt.get("record_sha256") == registered["record_sha256"]
                             and pin.get("methods_sha256") == receipt.get("methods_sha256")
                             and source.get("revision") == registered["revision"],
                             "director_basis", source, "已回传同版场稿与方法摘要")
    for art in changed:
        if art["kind"] != "storyboard":
            continue
        prior = next((a for a in old["artifacts"] if a["path"] == art["path"]), None)
        board = read_pair(stage, art)[1]["records"][0]["data"]
        if board.get("blocking_draft"):
            need(parent, parent.get("mode") == FIRST and parent.get("required_tasks")
                 and board["blocking_draft"] == parent["recovery_id"] and not art.get("entry_return"),
                 "blocking_draft", art["path"], "仅限已登记的首次交接")
            from production_storyboard import check_entry_identities
            source, pair = read_pair(stage, art)
            check_entry_identities(dict(board, uses=pair["records"][0]["uses"]), parent["basis"]["figures"],
                                   parent["unit"], cited={int(n) for n in re.findall(r"图([1-9]\d*)", source)},
                                   locator=art["path"])
        elif prior and read_pair(root, prior)[1]["records"][0]["data"].get("blocking_draft"):
            accepted = any(p["phase"] == "P10" and p["lifecycle"] == "accepted" for p in old["phases"])
            need(parent, accepted and prior.get("entry_return") and not art.get("entry_return")
                 and "entry_methods" not in board and prior["revision"] != art["revision"],
                 "promotion", art["path"], "先回传并签收资产，再按正式契约升版")


def incomplete(config, wl, recovery_id, req, apply):
    from production_state import load_config, read_json
    from production_recovery import _write_state
    with lock(Path(config).absolute()):
        data, root = load_config(config)
        path = inside(root, data["state_file"])
        raw = path.read_bytes()
        state = checked_state(data, read_json(path))
        serialized, parent = _managed(state).get(RECOVERY_KIND, (None, {}))
        need(parent, parent.get("mode") == FIRST and parent["workline"] == wl
             and parent["recovery_id"] == recovery_id and isinstance(req, dict)
             and req.get("state_digest") == fingerprint(state) and text(req.get("reason"))
             and req.get("scene_id") == parent["scene_id"] and req.get("unit") == parent["unit"],
             "return_incomplete", recovery_id, "同一现场摘要、集场及未完成原因")
        guard_registration(state, parent)
        ready = project_readiness(data, state, "P10", wl)
        if "authorization" in ready["missing"]:
            raise Error("UPSTREAM_AUTHORIZATION_REQUIRED", wl)
        locator = {k:parent[k] for k in ("recovery_id","workline","original_task","unit","scene_id","completed_boundary")}
        state["open_questions"].remove(serialized)
        state["open_questions"].append(json.dumps(dict(locator, kind="first_entry_incomplete",
            reason=req["reason"]), ensure_ascii=False, sort_keys=True))
        state.update(current_task=parent["original_task"], current_phase="P10", status="blocked")
        checked_state(data, state)
        if apply:
            _write_state(path, raw, state)
        return dict(scope=dict(project=parent["project"],workline=wl), records=[], coverage=dict(entries=0),
                    diagnostics=[], applied=apply, resume_locator=locator, status="blocked")


def first_entry(config, wl, *, request=None, recovery_id=None, apply=False, review=None):
    from production_recovery import _state, _write_state
    opening = request is not None
    with lock(Path(config).absolute()):
        data, root, path, raw, state = _state(config, wl)
        managed = _managed(state)
        serialized, previous = managed.get(RECOVERY_KIND, (None, {}))
        revalidate = opening and request.get("revalidate") is True
        reentry = opening and request.get("reentry") is True
        if opening:
            if managed and not revalidate:
                raise Error("RECOVERY_ALREADY_PENDING", wl)
            item = dict(request)
            keys = ("project", "workline", "range", "unit", "scene_id", "original_task", "revision",
                    "question", "completed_boundary", "master", "scene_scheme", "geometry_revision", "decision_id")
            require(all(isinstance(item.get(k), str) and item[k].strip() for k in keys)
                    and set(item) <= set(keys) | {"mode","upstream_authorized","camera","static_review","basis_id",
                                                   "required_tasks","revalidate","reentry","recovery_id"},
                    "request", sorted(item), list(keys))
            if item.get("upstream_authorized") is not True or item["workline"] != wl:
                raise Error("UPSTREAM_AUTHORIZATION_REQUIRED", wl)
            if item["original_task"] not in ("N2D-P10-T04","N2D-P10-T05"):
                raise Error("UNSUPPORTED_ORIGINAL_TASK", item["original_task"])
            if revalidate:
                need(item, previous.get("mode") == FIRST and not previous.get("active")
                     and not previous.get("contributions") and not reentry
                     and all(item.get(k) == previous.get(k) for k in (*keys, "recovery_id","camera")),
                     "revalidate", wl, "同一未交稿交接")
                state["open_questions"].remove(serialized)
            elif not reentry:
                item["recovery_id"] = "first:"+uuid4().hex
            item.update(kind=RECOVERY_KIND, source_task=DIRECTOR)
        else:
            serialized, item = managed.get(RECOVERY_KIND, (None, {}))
            if item.get("mode") != FIRST or item.get("recovery_id") != recovery_id:
                raise Error("RECOVERY_CONTEXT_NOT_UNIQUE", recovery_id)
        expected = item["original_task"] if opening and not revalidate else DIRECTOR
        pending = []
        for q in state["open_questions"]:
            try:
                mark = json.loads(q)
            except ValueError:
                continue
            if isinstance(mark,dict) and mark.get("kind") == "first_entry_incomplete":
                pending.append((q,mark))
        if pending:
            q,mark = one(pending,"first_entry_incomplete")
            need(item, opening and all(mark[k] == item.get(k) for k in
                 ("workline","unit","scene_id","original_task","completed_boundary")),
                 "return_incomplete", mark["scene_id"], "返回原位置")
            state["open_questions"].remove(q)
            state["status"] = "in_progress"
        if state.get("current_task") != expected or state["status"] != "in_progress":
            raise Error("ACTIVE_TASK_MISMATCH", expected)
        from production_records import _repair_draft
        repair_token = None
        if reentry:
            previous_art = one((a for a in state["artifacts"] if a["path"] ==
                f'P11-storyboards/{wl}/{item["unit"]}/{item["scene_id"]}.md'), "previous")
            need(item, text(item.get("recovery_id")) and not previous_art.get("entry_return"),
                 "reentry", item["scene_id"], "同场未核旧稿")
            repair_token = _repair_draft.set((wl, item["scene_id"], item["recovery_id"], previous_art["record_sha256"]))
        try:
            _, _, rows, diagnostics = records(config, wl)
            blocked = [d for d in diagnostics if d["code"] != "DEPENDENCY_COVERAGE_UNVERIFIED"
                       and not (item.get("previous") and d["code"] == "SCENE_ENTRY_PENDING"
                                and d["id"] == item["scene_id"])]
            if blocked:
                raise Error("PROJECT_INDEX_BLOCKED", str(blocked))
            rows = [r for r in rows if r["scope"]["workline"] == wl]
            boards = [r for r in rows if r["kind"] == "storyboard" and r["payload"]["scene_id"] == item["scene_id"]]
            require(len(boards) == int(not opening or reentry), "existing_board", len(boards), int(not opening or reentry))
            if reentry:
                board = boards[0]
                need(item, text(item.get("recovery_id")) and board["payload"].get("blocking_draft") == item["recovery_id"]
                     and not previous_art.get("entry_return"), "reentry", item["scene_id"], "同场未核旧稿")
                item["previous"] = previous_art
            basis = static_basis(config, data, root, state, item, rows)
        finally:
            if repair_token is not None:
                _repair_draft.reset(repair_token)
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
            plans = route(data, root, state, item, basis, apply, rows)
            if revalidate:
                need(item, all(basis.get(k) == v for k,v in previous["basis"].items()
                               if k not in ("method_versions","route_version")),
                     "basis", wl, "静态依据不变")
            basis["route_version"] = fingerprint(plans)
            item.update(required_tasks=plans, contributions={})
            item["preview_state"] = fingerprint(json.loads(raw))
            expected_basis = fingerprint([basis, item["original_task"], item["scene_id"], item["unit"],
                                          item["master"], item["camera"], item["completed_boundary"],
                                          item["preview_state"]])
            if apply:
                require(item.get("basis_id") == expected_basis, "basis_id", item.get("basis_id"), expected_basis)
                review = item.get("static_review")
                require(isinstance(review, dict) and review.keys() == basis["figures"].keys()
                        and all(isinstance(v,str) and v.strip() for v in review.values()),
                        "static_review", item["scene_id"], sorted(basis["figures"]))
            protected = fingerprint([a for a in state["artifacts"] if a != item.get("previous")])
            item.update(basis_id=expected_basis, basis=basis, protected=protected, methods=methods)
            state["open_questions"].append(json.dumps(item, ensure_ascii=False, sort_keys=True))
            tid = DIRECTOR
        else:
            refresh(data, root, state, item)
            basis["route_version"] = fingerprint(item["required_tasks"])
            art = guard_registration(state, item)
            parts = item["contributions"]
            opinions = review.get("independent_review") if isinstance(review, dict) else None
            need(item, not item.get("parked") and not item.get("awaiting_impact"),
                 "repair", recovery_id, "完成全部受权修订与影响复验")
            need(item, art and not item.get("active") and parts.keys() == item["required_tasks"].keys()
                 and all(c.get("verified") == art["record_sha256"] for c in parts.values()),
                 "verified", recovery_id, "同版逐项复验")
            need(item, isinstance(opinions, dict) and opinions.keys() == parts.keys()
                 and all(text(v) for v in opinions.values()) and review.get("record_sha256") == art["record_sha256"],
                 "independent_review", recovery_id, "同版逐项复读意见")
            if basis != item["basis"] or methods != item["methods"]:
                raise Error("RECOVERY_SCOPE_MISMATCH", recovery_id)
            entries = draft_entries(data, root, state, item, basis, boards[0])
            art["entry_return"] = dict(record_sha256=art["record_sha256"],
                methods_sha256=fingerprint(boards[0]["payload"]["entry_methods"]), independent_review=opinions)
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
                "basis", "original_task", "scene_id", "unit", "master", "camera", "completed_boundary")]
                + ([item["preview_state"]] if "preview_state" in item else []))):
        raise Error("BLOCKING_DRAFT_ONLY", "first_entry")
    expected = f'P11-storyboards/{item["workline"]}/{item["unit"]}/{item["scene_id"]}.md'
    protected = [a for a in state["artifacts"] if a["path"] != expected]
    extra = [a for a in state["artifacts"] if a["path"] == expected]
    active = item.get("active")
    if "required_tasks" in item:
        need(item, item["basis"].get("route_version") == fingerprint(item["required_tasks"]),
             "required_tasks", item["scene_id"], "预检任务与方法版本")
    if active:
        need(item, all(active.get(k) == item[k] for k in ("workline","unit","scene_id","recovery_id")),
             "active", active.get("instance_id"), "同一父项")
    if (state.get("current_task") != (active["task_id"] if active else DIRECTOR) or len(extra) > 1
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
        bodies = scene_columns(source, rows[0], art)
        if item.get("required_tasks") and art != item.get("previous"):
            mapped(item, rows[0]["data"], source, bodies)


def director_basis(board, point):
    """Pin physical facts, never the digest of a file that will later consume the image."""
    mapping = board["payload"].get("entry_methods")
    return dict(source=reference(board), **({"methods_sha256":fingerprint(mapping)} if mapping else {}),
                state_version=fingerprint(point["state"]),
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

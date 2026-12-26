"""Rebind returned blocking drafts under the production recovery lock."""
import json
import shutil
import tempfile
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from production_blocking import (fingerprint, static_basis, route, draft_entries, mapped, scene_columns,
                                 method_spec, text, POSITION, locate_column, check_excerpt)
from production_project import records
from production_records import (read_pair, _tree_snapshot, _digest, _swap_project, verify_figure_history,
                                require_matching_white)
from production_state import (Error, RECOVERY_KIND, _managed, _refs, _publication_view, inside, load_config,
                              lock, read_json, read_script, checked_state, atomic)

MODE = "rebind_entry"


def require(ok, field, actual, limit, **evidence):
    if not ok:
        raise Error("ENTRY_REBIND_REQUIRED", f"{field}: {actual} / {limit}",
                    diagnostic=dict(field=field, actual=actual, limit=limit, evidence=evidence or {"field":field},
                                    reason="回填闭环未核清，返回原资产任务核对 " + field))


def edges(obj):
    if isinstance(obj, list):
        for value in obj:
            yield from edges(value)
    elif isinstance(obj, dict):
        if "artifact_id" in obj and "revision" in obj:
            yield obj
        for value in obj.values():
            yield from edges(value)


def key(link):
    return link["artifact_id"], link.get("record_id"), fingerprint(link.get("scope"))


def inventory(state, wl):
    return {a["artifact_id"]:a for a in state["artifacts"] if a["workline"] == wl}


def closure(root, arts, seeds):
    """Expand through paired siblings, including source pins outside the explicit build graph."""
    affected = set(seeds)
    refs = {}
    stale = []
    for ident, art in arts.items():
        refs[ident] = set()
        for row in read_pair(root, art)[1]["records"]:
            for link in edges(row):
                target = arts.get(link["artifact_id"])
                if not target or link.get("scope", {}).get("workline", art["workline"]) != art["workline"]:
                    continue
                refs[ident].add(target["artifact_id"])
                if any(link[k] != target[k] for k in ("revision","sha256") if k in link):
                    stale.append(dict(owner=ident, record=row["id"], old=link, current=target["revision"]))
    while True:
        more = {k for k,v in refs.items() if v & affected} - affected
        if not more:
            return affected, stale
        affected.update(more)


def guard_publish(root, old, changed):
    for wl in {a["workline"] for a in changed if a["phase_anchor"] == "N2D-P10"}:
        arts = inventory(old, wl)
        returned = {k for k,a in arts.items() if a.get("entry_return")}
        if returned:
            hits, _ = closure(root, arts, {a["artifact_id"] for a in changed if a["workline"] == wl})
            require(not hits & returned, "affected", sorted(hits & returned), MODE, workline=wl,
                    paths=[arts[k]["path"] for k in sorted(hits & returned)])


def snapshot(root):
    return fingerprint({str(k):v for k,v in _tree_snapshot(root).items()})


def facts(rows):
    clean = deepcopy(rows)
    for link in edges(clean):
        for field in ("sha256", "revision"):
            link.pop(field, None)
    return clean


def voice_body(md):
    lines = md.splitlines(keepends=True)
    for index, line in enumerate(lines[:6]):
        if line.startswith("输入来源："):
            lines[index] = "输入来源："
            break
    return lines


def original_figures(root, old, project, wl):
    """Read the protected pairs without accepting a historic draft as a current consumer."""
    from production_records import person_figures
    rows = []
    inventory = {}
    for ident, art in old.items():
        if art["phase_anchor"] != "N2D-P10":
            continue
        for row in read_pair(root, art)[1]["records"]:
            if row["kind"] == "inventory":
                inventory = row["data"]
            rows.append(dict(id=row["id"], kind=row["kind"], payload=row["data"],
                             scope=dict(project=project, workline=wl), source_locator=dict(artifact_id=ident),
                             version=dict(revision=art["revision"], sha256=art["sha256"])))
    return person_figures(rows, inventory, wl)


def historical_sources(row, other, people, unit):
    """Project only proven person slots for comparison. Never rewrite a stored record or a prop."""
    before = deepcopy(row["data"])
    after = other["data"]
    mapping = {}

    def actor(link):
        image = people.get(link["record_id"])
        if not image:
            return link
        require(link == image["ref"] and unit in image["units"]
                and any(key(x) == key(link) for x in other["uses"]),
                "identity_source", link, "同集有效人物图且新版仍取用", scene=row["id"])
        mapping[link["record_id"]] = image["asset"]["record_id"]
        return image["asset"]

    for label in ("entry_state", "exit_state"):
        for item in before[label].get("occupants", []):
            item["identity_ref"] = actor(item["identity_ref"])
        for prop in before[label].get("prop_positions", []):
            if prop.get("holder_ref"):
                prop["holder_ref"] = actor(prop["holder_ref"])
    revised = {e["id"]:e for e in after["state_events"]}
    for event in before["state_events"]:
        for name in ("identity_ref", "holder_ref"):
            for side, value in event["changes"].get(name, {}).items():
                if side in ("from", "to") and value:
                    event["changes"][name][side] = actor(value)
        if event["instance_ref"] in mapping:
            expected = mapping[event["instance_ref"]]
            require(revised.get(event["id"], {}).get("instance_ref") == expected,
                    "instance_ref", event["id"], expected, scene=row["id"])
    return before


def preserve_sources(ident, before, after, people=None, unit=None):
    """Compare after the controller has reconstructed omitted director back-edges."""
    current = {row["id"]:row for row in after}
    for row in before:
        other = current.get(row["id"])
        require(other and other["kind"] == row["kind"], "history", ident, "保留同档原记录")
        if row["kind"] == "storyboard" and people:
            row = dict(row, data=historical_sources(row, other, people, unit))
        for field in ("uses", "data"):
            require({key(x) for x in edges(row.get(field))} <= {key(x) for x in edges(other.get(field))},
                    "dependencies", row["id"], "保留实际取用及嵌套来源", artifact=ident, section=field)


def comparable(rows, proofs):
    """Ignore a derived method digest only when separately bound to the matching scene."""
    result = facts(rows)
    for row in result:
        if row["kind"] == "storyboard":
            for seg in row["data"]["segment_plan"]:
                seg.pop("revision", None)
        if row["kind"] == "inventory":
            for check in row["data"]["white_block_checks"]:
                pin = check.get("director_basis") or {}
                source = pin.get("source", {})
                expected = proofs.get((check["scene_id"], source.get("artifact_id")))
                if expected and expected == pin.get("methods_sha256"):
                    del pin["methods_sha256"]
    return result


def stage_pairs(root, stage, source, old, new):
    changed = set()
    expected = set()
    for ident, a in new.items():
        paths = [a["path"], a["record_path"]]
        if not any((source / p).exists() for p in paths):
            continue
        require(not a.get("shared_with") and (a["phase_anchor"] == "N2D-P10" or a["path"].endswith("/voice-profiles.md") or a.get("entry_return")),
                "scope", ident, "本工作线未共享的资产或已回传稿")
        for path in paths:
            origin = inside(source, path)
            require(origin.is_file() and origin == source / path, "pair", path, "同路径完整配对")
            shutil.copyfile(origin, inside(stage, path))
            expected.add(Path(path))
        obj = read_json(stage / a["record_path"])
        revision = obj.get("revision")
        require(text(revision) and revision != a["revision"], "revision", ident, "新版本")
        a.update(revision=revision, sha256=_digest(stage / a["path"]), record_sha256=_digest(stage / a["record_path"]))
        a.pop("entry_return", None)
        md, pair = read_pair(stage, a)
        prior, prior_pair = read_pair(root, old[ident])
        if a["path"].endswith("/voice-profiles.md"):
            require(voice_body(md) == voice_body(prior) and facts(pair["records"]) == facts(prior_pair["records"]),
                    "voice", ident, "仅更新实用引用")
        changed.add(ident)
    require(expected and expected == {k for k,v in _tree_snapshot(source).items() if v is not None},
            "staging", sorted(changed), "仅受影响的登记配对")
    return changed


def verify_scene(config, data, state, rows, req, board, before, art, root):
    from production_resources import task
    stage = config.parent
    payload = board["payload"]
    scene = payload["scene_id"]
    plan = req["scenes"][scene]
    require(isinstance(plan, dict) and set(plan) <= {"unit","recovery_id","camera","targets","mapping_revisions"},
            "scene_request", scene, "原场范围、条件与定位")
    require(isinstance(payload.get("entry_methods"), dict) and payload.get("blocking_draft"),
            "entry_methods", scene, "原首次稿及专业映射")
    old_source, obj = read_pair(root, before)
    prior = obj["records"][0]
    original = prior["data"]
    require(payload["blocking_draft"] == original["blocking_draft"] == plan.get("recovery_id")
            and payload["scene_id"] == original["scene_id"] and prior["id"] == board["id"]
            and all(seg["revision"] == art["revision"] for seg in payload["segment_plan"]),
            "scene", scene, "原场、恢复号与新版段计划")
    inv = next(r["payload"] for r in rows if r["kind"] == "inventory")
    check = next((c for c in inv["white_block_checks"] if c["scene_id"] == scene), None)
    require(check and all(k in check for k in ("decision_id","scene_scheme","geometry_revision")),
            "check", scene, "原决定、方案及几何版")
    unit = inv.get("scene_unit_map", {}).get(scene, inv["unit_ids"][0])
    require(unit == plan.get("unit") and not check.get("pending_entry") and check.get("director_basis"),
            "unit", scene, unit)
    links = payload["entry_methods"]
    old = original["entry_methods"]
    require(all(isinstance(link, dict) and isinstance(link.get("dependencies"), list)
                and all(text(x) for x in link["dependencies"])
                and isinstance(link.get("context"), dict) and isinstance(link.get("source_refs"), list)
                and text(link.get("shot")) and text(link.get("phase")) and type(link.get("event")) is int
                for link in links.values()), "entry_methods", scene, "同版专业、依赖与定位")
    order = []
    while len(order) < len(links):
        ready = sorted(k for k,v in links.items() if k not in order and all(d in order for d in v["dependencies"]))
        require(ready, "dependencies", scene, "专业依赖可串行复核")
        order.extend(ready)
    require(old.keys() <= links.keys() and isinstance(plan.get("camera"), dict), "tasks", scene, sorted(old))
    item = dict(workline=state["workline"], unit=unit, scene_id=scene, previous=before, project=data["production_project_id"],
                revision=state["script_input"]["revision"], range=state["range"], recovery_id=plan["recovery_id"],
                camera=plan["camera"], master=payload["entry_state"]["scene_ref"]["record_id"],
                required_tasks=links, **{k:check[k] for k in ("decision_id","scene_scheme","geometry_revision")})
    basis = static_basis(config, data, stage, state, item, rows)
    specs = route(data, stage, state, item, basis, True, rows)
    methods = {}
    for tid, context in (("N2D-P11-T02", {"complex_space":True}), ("N2D-P11-T03", item["camera"]), ("N2D-P11-T04", {})):
        methods[tid] = fingerprint(task(tid, context=context, project_config=data, state=state,
                                       decisions=state["decisions"], decision_scope=dict(workline=state["workline"],
                                       unit=unit))["resources"])
    parts = {}
    revisions = plan.get("mapping_revisions", {})
    require(isinstance(revisions, dict) and revisions.keys() <= old.keys(), "mapping_revisions", scene, sorted(old))
    instances = set()
    for tid, spec in specs.items():
        link = links[tid]
        require(all(link.get(k) == v for k,v in spec.items()) and text(link.get("decision"))
                and text(link.get("field")) and text(link.get("instance_id"))
                and all(k in links and k != tid for k in link["dependencies"]),
                "method", tid, spec["version"], scene=scene)
        require(link["instance_id"] not in instances and set(link) <=
                set(spec) | set(POSITION) | {"instance_id","dependencies","source_refs","decision"},
                "instance_id", tid, "唯一设计实例，不夹带核验结果")
        instances.add(link["instance_id"])
        _refs(stage, state, link["source_refs"])
        require(all(any(a["phase_anchor"] == "N2D-P10" and a["workline"] == state["workline"]
                        and a["artifact_id"] == ref["artifact_id"] for a in state["artifacts"])
                    for ref in link["source_refs"]), "source_refs", tid, "授权的同线静态来源")
        if tid in old:
            prev = old[tid]
            require(link["instance_id"] == prev["instance_id"] and link["dependencies"] == prev["dependencies"]
                    and {key(x) for x in link["source_refs"]} == {key(x) for x in prev["source_refs"]},
                    "instance", tid, prev["instance_id"])
            if any(link.get(k) != prev.get(k) for k in POSITION) or tid in revisions:
                change = revisions.get(tid, {})
                require(isinstance(change, dict) and isinstance(change.get("context"), dict)
                        and set(change) == set(POSITION) | {"context", "task_id", "instance_id", "parent",
                            "mapping_sha256", "reason", "impact", "revision_authorized"}
                        and change.get("instance_id") not in instances
                        and change.get("mapping_sha256") == fingerprint(prev)
                        and change.get("revision_authorized") is True
                        and change.get("task_id") == tid[:-1]+"2" and text(change.get("instance_id"))
                        and change.get("parent") == prev["instance_id"] and text(change.get("reason"))
                        and text(change.get("impact")) and all(k in link and change.get(k)==link[k] for k in POSITION),
                        "mapping_revision", tid, "受权同专业子项和同版提议")
                check_excerpt(item, change, prev, tid)
                instances.add(change["instance_id"])
                locate_column(item, prev, scene_columns(old_source, prior, before), legacy="column" not in prev)
                methods[change["task_id"]] = fingerprint(method_spec(change["task_id"], change["context"]))
        parts[tid] = dict(instance_id=link["instance_id"], mapping=link)
    source, pair = read_pair(stage, art)
    mapped(dict(item, contributions=parts), payload, source, scene_columns(source, pair["records"][0], art))
    points = draft_entries(data, stage, state, item, basis, board)
    if check["scene_scheme"] == "separate":
        ids = plan.get("targets", [])
        require(isinstance(ids, list) and ids and len(ids) == len(points) and ids[0] == check["entry_white_ref"]["record_id"],
                "targets", ids, [p["shot_ref"] for p in points])
        for ident, point in zip(ids, points):
            target = next((r for r in rows if r["id"] == ident and r["kind"] == "image_target"), None)
            require(target and unit in target["payload"].get("unit_ids", [unit]), "target", ident, unit)
            require_matching_white(point["state"], target["payload"])
    require(check["director_basis"] == points[0]["director_basis"], "director_basis", scene, points[0]["director_basis"])
    return dict(scene_id=scene, unit=unit, recovery_id=item["recovery_id"], tasks=order,
                record_sha256=art["record_sha256"], methods_sha256=fingerprint(links), methods=methods,
                figures=sorted(basis["figures"]), entries=[p["director_basis"] for p in points])


def validate_candidate(config, state, wl):
    require(read_json(config.parent / "production-state.json") == state, "state", wl, "同版登记")
    data, root, rows, issues = records(config, wl)
    require(not issues, "references", issues, "逐边同版，禁止遗留错误", workline=wl)
    for row in rows:
        for ref in edges(row["payload"]):
            if ref.get("scope", {}).get("workline") != wl:
                continue
            targets = [a for a in state["artifacts"] if a["workline"] == wl and a["artifact_id"] == ref["artifact_id"]]
            require(len(targets) == 1 and all(ref[k] == targets[0][k] for k in ("revision","sha256") if k in ref)
                    and ("record_id" not in ref or any(r["id"] == ref["record_id"]
                         and r["source_locator"]["artifact_id"] == ref["artifact_id"] for r in rows)),
                    "nested_reference", ref, row["id"])
    return data, rows


def derive_pins(root, stage, old, arts, boards, changed, project, wl):
    """Derive inventory back-edges from the final segment order, never from a supplied receipt."""
    from production_storyboard import entry_points
    from production_blocking import director_basis
    by_scene = {}
    for ident in boards:
        art = arts[ident]
        row = read_pair(stage, art)[1]["records"][0]
        by_scene[row["data"]["scene_id"]] = dict(id=row["id"], payload=row["data"],
            scope=dict(project=project, workline=wl), version=dict(revision=art["revision"]),
            source_locator=dict(artifact_id=ident))
    for ident in changed:
        art = arts[ident]
        if art["kind"] != "asset_inventory":
            continue
        obj = read_pair(stage, art)[1]
        previous = read_pair(root, old[ident])[1]
        prior = {c["scene_id"]:c for r in previous["records"] if r["kind"] == "inventory"
                 for c in r["data"]["white_block_checks"]}
        dirty = False
        for row in obj["records"]:
            if row["kind"] != "inventory":
                continue
            inv = row["data"]
            for check in inv["white_block_checks"]:
                scene = check["scene_id"]
                if scene not in by_scene:
                    continue
                board = by_scene[scene]
                unit = inv.get("scene_unit_map", {}).get(scene, inv["unit_ids"][0])
                segments = {s["id"]:s for s in board["payload"]["segment_plan"]}
                point = next(entry_points([board], segments, unit), None)
                require(point, "entry", scene, unit)
                pin = director_basis(board, point)
                if check.get("director_basis") != pin:
                    require(check.get("director_basis") in (None, prior[scene].get("director_basis")),
                            "director_basis", scene, pin)
                    check["director_basis"] = pin
                    dirty = True
        if dirty:
            path = stage / art["record_path"]
            atomic(path, obj, replace=True)
            art["record_sha256"] = _digest(path)


def candidate(root, stage, data, state, req, source):
    from production_compile import compile_registered
    from production_resources import resource
    wl = state["workline"]
    old = inventory(state, wl)
    new = deepcopy(state)
    arts = inventory(new, wl)
    config = stage / "production-project.json"
    changed = stage_pairs(root, stage, source, old, arts)
    returned = {k for k,a in old.items() if a.get("entry_return")}
    affected, stale = closure(root, old, changed - returned)
    boards = returned & affected
    require(boards and boards == changed & returned and affected <= changed, "closure",
            sorted(affected), sorted(changed), workline=wl)
    require(all(e["owner"] in changed for e in stale), "stale", stale, "全部受影响旧边")
    for k in changed - returned:
        linked, _ = closure(root, old, {k})
        if not linked & boards:
            impacted, _ = closure(root, old, changed - {k})
            require(k in impacted and arts[k]["path"].endswith("/voice-profiles.md"),
                    "unrelated", k, sorted(boards))
    derive_pins(root, stage, old, arts, boards, changed, req["project"], wl)
    verify_figure_history(root, state["artifacts"], stage, new["artifacts"])
    atomic(stage / data["state_file"], new, replace=True)
    _, rows = validate_candidate(config, new, wl)
    local = [r for r in rows if r["scope"]["workline"] == wl]
    targets = [r for r in local if r["kind"] == "storyboard" and r["source_locator"]["artifact_id"] in boards]
    require(isinstance(req.get("scenes"), dict) and req["scenes"].keys() == {r["payload"]["scene_id"] for r in targets}
            and len(targets) == len(boards), "scenes", sorted(boards), "受影响全部原场")
    checks = []
    from audit_contract import catalog
    units, _ = catalog(data, new, wl)
    order = {uid:i for i,uid in enumerate(units)}
    for row in sorted(targets, key=lambda r:(order.get(r["source_locator"]["path"].split("/")[2], len(order)),
                                             r["source_locator"]["path"])):
        k = row["source_locator"]["artifact_id"]
        checks.append(verify_scene(config, data, new, local, req, row, old[k], arts[k], root))
    for row in local:
        if row["kind"] == "image_target" and row["source_locator"]["artifact_id"] in changed:
            compile_registered("image", config, wl, row["source_locator"]["artifact_id"], row["id"])
    people = original_figures(root, old, req["project"], wl)
    changes = {}
    references = []
    prior_methods = {}
    final_methods = {}
    for row in targets:
        k = row["source_locator"]["artifact_id"]
        locator = row["payload"]["scene_id"], k
        prior_methods[locator] = old[k]["entry_return"]["methods_sha256"]
        final_methods[locator] = fingerprint(row["payload"]["entry_methods"])
    for k in sorted(changed):
        prior, left = read_pair(root, old[k])
        current, right = read_pair(stage, arts[k])
        for pair, version in ((left, "before"), (right, "after")):
            for row in pair["records"]:
                references.extend(dict(owner=k, record=row["id"], version=version, target=edge)
                                  for edge in edges(row))
        unit = req["scenes"][left["records"][0]["data"]["scene_id"]]["unit"] if k in boards else None
        preserve_sources(k, left["records"], right["records"], people, unit)
        original = comparable(left["records"], prior_methods)
        updated = comparable(right["records"], final_methods)
        same = current.startswith(prior) and updated[:len(original)] == original
        changes[k] = dict(before=old[k], after=arts[k], classification="append_or_revision" if same else "full")
    full = stale or any(c["classification"] == "full" for c in changes.values())
    return new, dict(changes=changes, references=references, stale=stale, scenes=checks, contract=fingerprint(resource("n2d-first-entry")),
                     classification="full" if full else "append_or_revision")


def rebind(config, wl, req, apply, recovery_id=None):
    from production_recovery import _write_state
    from production_decisions import project_readiness
    config = Path(config).absolute()
    with lock(config):
        data, root = load_config(config)
        path = inside(root, data["state_file"])
        raw = path.read_bytes()
        state = read_json(path)
        checked_state(data, state)
        managed = _managed(state)
        opening = recovery_id is None
        if opening:
            require(not managed and isinstance(req, dict) and req.get("state_digest") == fingerprint(state)
                    and req.get("upstream_authorized") is True and text(req.get("completed_boundary"))
                    and state["status"] == "in_progress" and state["current_phase"] == "P10"
                    and not any(p["phase"]=="P10" and p["lifecycle"]=="accepted" for p in state["phases"])
                    and req.get("original_task") == state["current_task"]
                    and state["current_task"] in ("N2D-P10-T04","N2D-P10-T05"), "start", wl, "授权原断点、状态摘要")
            fields = {"project","range","workline","revision","upstream_authorized","original_task",
                      "state_digest","completed_boundary","mode","scenes","staging_dir"}
            require(set(req) - {"preview_id"} == fields and text(req["staging_dir"])
                    and Path(req["staging_dir"]).is_absolute(), "request", sorted(req), sorted(fields))
            request = {k:v for k,v in req.items() if k != "preview_id"}
            item = dict(kind=RECOVERY_KIND, mode=MODE, workline=wl, original_task=state["current_task"],
                        completed_boundary=request["completed_boundary"], request=request, recovery_id="rebind:"+uuid4().hex,
                        reviewed={})
        else:
            saved, item = managed.get(RECOVERY_KIND, (None, {}))
            require(item.get("mode") == MODE and item.get("recovery_id") == recovery_id and item["workline"] == wl
                    and isinstance(req, dict), "recovery_id", recovery_id, "同一受管交接")
            request = item["request"]
            state["open_questions"].remove(saved)
        require(wl == state["workline"] and request.get("project") == data["production_project_id"]
                and request.get("workline") == wl and request.get("range") == state["range"]
                and request.get("revision") == state["script_input"]["revision"]
                and request["state_digest"] == fingerprint(state)
                and project_readiness(data, state, "P10", wl)["status"] == "READY",
                "scope", wl, "原决定和授权范围")
        checked_state(data, state, root, wl)
        result = dict(scope=dict(project=request["project"], workline=wl), records=[], diagnostics=[],
                      coverage={}, applied=apply, resume_locator=dict(task=item["original_task"], boundary=item["completed_boundary"]))
        if not opening and req.get("cancel") is True:
            token = fingerprint([sha256(raw).hexdigest(), recovery_id, "cancel"])
            require(set(req) <= {"cancel","preview_id"} and (not apply or req.get("preview_id")==token),
                    "cancel", recovery_id, "同版取消预检")
            result["preview_id"] = token
            if apply:
                _write_state(path, raw, state)
            return result
        source = Path(request["staging_dir"]).absolute()
        require(source == source.resolve() and source.is_dir() and not source.is_relative_to(root)
                and not root.is_relative_to(source), "staging_dir", str(source), "工程外独立暂存")
        original, inputs = _tree_snapshot(root), _tree_snapshot(source)
        script = read_script(root, data)["sha256"]
        def unchanged():
            require(_tree_snapshot(root)==original and _tree_snapshot(source)==inputs
                    and read_script(root, data)["sha256"]==script, "snapshot", wl, "未漂移")
        with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            stage = Path(tmp)/root.name
            shutil.copytree(root, stage, symlinks=True)
            require(_tree_snapshot(stage)==original, "snapshot", wl, "完整副本")
            with _publication_view(root, stage, data):
                new, proof = candidate(root, stage, data, state, request, source)
            baseline = {str(k):v for k,v in original.items() if k != Path(data["state_file"])}
            token = fingerprint([request, proof, baseline, script, snapshot(source)])
            if not opening:
                require(item["preview_id"] == token, "preview_id", token, "重新预检")
            item.update(preview_id=token, proof=proof, candidate_digest=snapshot(source))
            action_token = token if opening else fingerprint([token, sha256(raw).hexdigest(), {
                k:v for k,v in req.items() if k != "preview_id"}])
            result["preview_id"] = action_token
            pending = [s for s in proof["scenes"] if s["scene_id"] not in item["reviewed"]]
            if not opening and pending:
                scene = pending[0]
                require(set(req) - {"preview_id"} == {"scene_id","unit","record_sha256","recovery_id","judgments",
                        "independent_review","static_review","impact"}, "review", sorted(req), "本场复读")
                for field in ("scene_id","unit","record_sha256","recovery_id"):
                    require(req.get(field) == scene[field], field, req.get(field), scene[field])
                for field, keys in (("judgments",scene["tasks"]),("independent_review",scene["tasks"]),
                                    ("static_review",scene["figures"])):
                    values = req.get(field)
                    require(isinstance(values, dict) and set(values)==set(keys) and all(text(x) for x in values.values()),
                            field, scene["scene_id"], keys)
                before = next(c["before"] for c in proof["changes"].values()
                              if c["after"]["record_sha256"] == scene["record_sha256"])
                require(text(req.get("impact")) and req["judgments"] != req["independent_review"]
                        and req["independent_review"] != before["entry_return"]["independent_review"],
                        "impact", scene["scene_id"], "影响与独立意见")
                item["reviewed"][scene["scene_id"]] = {k:v for k,v in req.items() if k != "preview_id"}
                pending.pop(0)
            elif not opening:
                require(req.get("publish") is True and set(req) <= {"publish","preview_id"},
                        "publish", wl, "全部复验后独立整体应用")
            item["remaining_references"] = [s["entries"] for s in pending]
            item["current_tasks"] = pending[0]["tasks"] if pending else []
            item["pending"] = [s["scene_id"] for s in pending]
            result.update(recovery=item, coverage=dict(scenes=len(proof["scenes"]), remaining=len(pending)))
            if not opening and not pending and req.get("publish") is True:
                require("scene_id" not in req, "publish", wl, "独立整体应用")
                for scene in proof["scenes"]:
                    a = next(a for a in new["artifacts"] if a["workline"]==wl and a["record_sha256"]==scene["record_sha256"])
                    a["entry_return"] = dict(record_sha256=a["record_sha256"], methods_sha256=scene["methods_sha256"],
                        independent_review=item["reviewed"][scene["scene_id"]]["independent_review"])
                atomic(stage / data["state_file"], new, replace=True)
                with _publication_view(root, stage, data):
                    validate_candidate(stage / config.name, new, wl)
                prepared = _tree_snapshot(stage)
                def reopen():
                    validate_candidate(config, new, wl)
                    require(_tree_snapshot(root)==prepared and read_script(root,data)["sha256"]==script
                            and _tree_snapshot(source)==inputs, "swap", wl, "同版实物")
                unchanged()
                if apply:
                    require(req.get("preview_id")==action_token, "preview_id", wl, action_token)
                    _swap_project(root, stage, reopen)
                result.update(published=apply)
            else:
                unchanged()
                if apply:
                    require(req.get("preview_id")==action_token, "preview_id", wl, action_token)
                    state["open_questions"].append(json.dumps(item, ensure_ascii=False, sort_keys=True))
                    checked_state(data, state)
                    _write_state(path, raw, state)
            return result

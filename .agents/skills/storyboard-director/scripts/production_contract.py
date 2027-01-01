"""Task-level budget, evidence and recovery in the existing delivery register."""
import json
import re
from datetime import datetime, timezone
from functools import lru_cache
from math import gcd
from pathlib import Path

from audit_contract import (Parser, INDEX, catalog, check_unit_decisions, evidence, cell,
                            managed, plan, safe, snapshot, table, unit_page, has_task, required_register, END)
from production_state import (Error, HORIZONTAL_ID, _refs, atomic, checked_state, load_config, lock, read,
                              read_script, _preview, _snapshot)
from production_resources import index, ROOT
from production_records import CATEGORIES, workline, locator_text
from slice_context import assemble, estimate
from production_state import unit_basis, with_basis, publish_basis


@lru_cache(maxsize=1)
def board_layouts():
    """One installed contract per CLI process. Index by actual cell count minus one."""
    from production_resources import resource
    body = resource("n2d-board-layout")["content"]
    counts = re.findall(r"^\|本页格数\|([0-9|]+)\|$", body, re.M)
    rows = re.findall(r"^\|逐行格数\|([0-9/|]+)\|$", body, re.M)
    try:
        if len(counts) == len(rows) == 1:
            layouts = tuple(tuple(map(int, col.split("/"))) for col in rows[0].split("|"))
            if (list(map(int, counts[0].split("|"))) == list(range(1, 13))
                    and len(layouts) == 12
                    and all(min(row) > 0 and sum(row) == n for n, row in enumerate(layouts, 1))):
                return layouts
    except ValueError:
        pass
    raise Error("BOARD_LAYOUT_INVALID", "N2D-BOARD-LAYOUT 逐行表缺失或与格数不符")


def _ratio(value, where):
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", value):
        try:
            w, h = map(int, value.split(":"))
            unit = gcd(w, h)
            return f"{w//unit}:{h//unit}"
        except ValueError:
            pass
    raise Error("BOARD_LAYOUT_INVALID", f"{where} 需要正整数宽高比，实际 {value!r}")


def read_board_pages(source, pages, panel_ids, *, owner, revision, frame_ratio, first_cell=1,
                     canvas_ratio=None, workline_ratio=None, page_ratios=None):
    """Read one scoped attachment/interval. Expected order and settings come from its consumer."""
    from production_records import markdown_index

    def require(ok, where, field, actual, expected):
        if not ok:
            raise Error("BOARD_LAYOUT_INVALID", f"{where} {field} 应为 {expected}，实际 {actual}",
                        diagnostic=dict(field=field, actual=actual, limit=expected, evidence=where,
                                        requirement_source="N2D-BOARD-LAYOUT"))

    layouts = board_layouts()
    capacity = len(layouts)
    require(isinstance(source, str) and isinstance(owner, str) and owner.strip()
            and isinstance(revision, str) and revision.strip(), owner, "revision", revision, "有效对象与版本")
    require(type(first_cell) is int and first_cell > 0, owner, "first_cell", first_cell, "正整数")
    require(isinstance(panel_ids, list) and panel_ids
            and all(isinstance(key, str) and key.strip() for key in panel_ids)
            and len(set(panel_ids)) == len(panel_ids), owner, "panels", panel_ids, "有序唯一格引用")
    count = (len(panel_ids) + capacity - 1) // capacity
    require(isinstance(pages, list) and len(pages) == count, owner, "pages",
            len(pages) if isinstance(pages, list) else None, count)
    lines, headings, blocks = markdown_index(source, owner)
    titles = [(i, title) for i, level, title in headings if level == 3]
    # A second-level heading starts another attachment, even if that heading has no block.
    require(all(level == 3 or (level < 3 and titles and i < titles[0][0])
                for i, level, _ in headings) and len({h for _, _, h in headings}) == len(headings),
            owner, "locator", "标题越界或重复", "同一对象内唯一页标题")
    require(len(titles) == len(blocks) == count, owner, "标题及代码块", (len(titles), len(blocks)), count)
    frame = _ratio(frame_ratio, owner)
    ratios = {} if page_ratios is None else page_ratios
    require(isinstance(ratios, dict) and all(type(i) is int and 1 <= i <= count for i in ratios),
            owner, "page_ratios", ratios, "本板有效页号")
    default = canvas_ratio if canvas_ratio is not None else workline_ratio
    prompts = []
    for index, page in enumerate(pages):
        number = index + 1
        offset = index * capacity
        ids = panel_ids[offset:offset + capacity]
        start = first_cell + offset
        end = start + len(ids) - 1
        rows = list(layouts[len(ids) - 1])
        heading = f"{owner}｜第{number:02}页"
        canvas = _ratio(ratios.get(number, default if default is not None else "16:9"), heading)
        require(isinstance(page, dict), heading, "page", page, "页记录")
        for field, expected in (("page", number), ("first_cell", start), ("last_cell", end)):
            require(type(page.get(field)) is int and page[field] == expected,
                    heading, field, page.get(field), expected)
        require(page.get("row_counts") == rows and all(type(n) is int for n in page["row_counts"]),
                heading, "row_counts", page.get("row_counts"), rows)
        for field, expected in (("panels", ids), ("revision", revision)):
            require(page.get(field) == expected, heading, field, page.get(field), expected)
        for field, expected in (("canvas_ratio", canvas), ("frame_ratio", frame)):
            require(_ratio(page.get(field), heading) == expected, heading, field, page.get(field), expected)
        locator = page.get("locator")
        require(locator == {"heading": heading, "block": 1} and type(locator["block"]) is int,
                heading, "locator", locator, "本页标题首块")
        pos, title = titles[index]
        a, b, lang = blocks[index]
        limit = titles[index + 1][0] if number < count else len(lines)
        require(title == heading and pos < a < b < limit and lang == "text",
                heading, "text", title, "本页唯一 text 块")
        prompt = "".join(lines[a+1:b]).strip()
        header = f"恰好{len(ids)}格，逐行{'/'.join(map(str, rows))}，画布{canvas}，成片{frame}"
        declared, _, rest = prompt.partition("\n")
        require(declared == header, heading, "版式声明", declared, header)
        require(not re.search(r"(?m)^恰好[0-9]+格，逐行", rest),
                heading, "版式声明", "重复", "只在首行声明")
        cells = re.findall(r"^第([0-9]+)格[：:]([^\n]*)$", prompt, re.M)
        require([n for n, _ in cells] == list(map(str, range(start, end + 1)))
                and len(re.findall(r"第\s*\d+\s*格\s*[：:]", prompt)) == len(ids)
                and all(body.strip() and body.strip() not in ("空格", "占位", "待补") for _, body in cells),
                heading, "格行", [n for n, _ in cells], f"{start}—{end} 逐格非空")
        prompts.append(prompt)
    return prompts


# Record kinds are the link to existing producers; conditions and methods stay in task().
OUTPUTS = {
    "P0-B": ("brief",) * 5,
    "P10": ("inventory", "style", "image_target", "image_target", "inventory style image_target"),
    "P11": ("storyboard", "storyboard", "storyboard trajectory_prompt",
            "storyboard panel panel_coverage", "storyboard trajectory_prompt", "storyboard"),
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


def registered_units(rows, units, wl, unit):
    """Look up existing artifact consumers only. Obligations still come from catalog."""
    if unit:
        return [unit] if unit in units else []
    inventory = next((r["payload"] for r in rows if r["kind"] == "inventory"
                      and r["scope"]["workline"] == wl), None)
    return [u for u in units if inventory is None or u in inventory["unit_ids"]]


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


def outputs_for(tid, kinds, rows, context):
    for row in rows:
        kind, payload = row["kind"], row["payload"]
        if tid == "N2D-P11-T06" and payload.get("planning_contract") != "director_segments_v1":
            continue
        if kind not in kinds:
            continue
        if kind == "professional_review" and payload["task_id"] != tid:
            continue
        if kind == "image_target" and tid[-3:] in ("T03", "T04"):
            character = payload["category"] in CATEGORIES[:5]
            if (tid.endswith("T03")) != character:
                continue
            board = context.get("character_board")
            if character and board in ("char-4", "char-8") and payload["template_id"] != board.upper():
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
        if context.get("storyboard_artifact") and not of("panel") and not any(
                r["payload"].get("segment_plan") for r in of("storyboard")):
            issues.append("MISSING_PANEL")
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
    command = {"image_target": "image", "trajectory_prompt": "image", "storyboard": "storyboard", "generation_segment": "video",
               "panel": "preview", "previs_prompt": "preview", "utterance": "audio", "edit_link": "audio",
               "bgm_cue": "audio", "delivery_manifest": "package"}.get(kind)
    if command:
        result, _ = compile_registered(command, path, wl, artifact, row["id"], state_override=state, current_job=current_job,
                                       draft_video=draft_video)
        if command == "video":
            return "production.py compile video", {k: result["p12_contract"][k] for k in ("feed_sha256","reference_usage","previs_evidence")}
        audio = result.get("audio_validation")
        if audio and audio.get("status") not in ("OK", "PASS"):
            raise Error("AUDIO_UNVERIFIED", row["id"])
        return "production.py compile " + command, {k:result[k] for k in ("reading_evidence",) if k in result}
    return "production_records.read_pair + locator_text", {}


def expand(result, request, rows, scenes, previous, path, root, source, state):
    tid, phase, wl = result["task"], result["phase"], result["workline"]
    context = request.get("context", {})
    targets = list(outputs_for(tid, result["kinds"], rows, context))
    if result.get("boards", {}).get("director_previs"):
        targets = [r for r in targets if r["payload"].get("selection_kind") != "production"]
    expected = dict(previous)
    if "trajectory_prompt" in result["kinds"]:
        retired = {f["image_target_ref"]["record_id"] for r in rows if r["kind"] == "inventory"
                   for f in r["payload"]["image_figures"] if f["state"] == "retired"}
        targets = [r for r in targets if r["kind"] != "trajectory_prompt" or r["id"] not in retired]
        expected = {key: value for key, value in expected.items()
                    if value[0] != "trajectory_prompt" or key not in retired}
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
        result["objects"] = [{"id": tid, "kind": "brief", "basis": "已核立项与集档",
                              "actual": "交付/00_立项包.md", "status": "PENDING" if result["estimate"] else "CHECKED", "script": "audit_contract.plan"}]
        return
    if tid == "N2D-P10-T05":
        p11_files = {a["artifact_id"] for a in state["artifacts"]
                       if a["workline"] == wl and a["kind"] in ("storyboard_panels", "storyboard")}
        for row in rows:
            if row["kind"] == "inventory":
                for figure in row["payload"]["image_figures"]:
                    ref = figure["image_target_ref"]
                    if ref["scope"]["workline"] == wl and ref["artifact_id"] in p11_files:
                        continue
                    if figure["state"] == "active":
                        expected.setdefault(figure["image_target_ref"]["record_id"],
                                            ("image_target", "图" + str(figure["figure_number"])))
    found = {r["id"]: r for r in targets}
    if not result["estimate"] and phase == "P12" and tid[-3:] in ("T02", "T04", "T05"):
        for kind in result["kinds"]:
            if kind in ("reference_plan", "generation_segment") and not any(row["kind"] == kind for row in targets):
                result["pending"].append("UNEXPANDED:" + kind)
    for r in targets:
        basis = "已登记对象，源侧覆盖另核"
        if result.get("boards", {}).get("director_previs") and r["kind"] in ("panel", "panel_coverage"):
            basis = "按当前场稿与专项决定复算 " + r["source_locator"]["path"]
        expected.setdefault(r["id"], (r["kind"], basis))
    if HORIZONTAL_ID.fullmatch(tid) and not result["estimate"]:
        if not any(t["kind"] == "professional_review" for t in targets) and not request.get("review"):
            result["pending"].append("HORIZONTAL_RETURN_REQUIRED:" + tid)
    if not expected and not (result["estimate"] and (result.get("director_plan") or result.get("video_model"))):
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
    ordered = list(expected.items())
    if tid == "N2D-P12-T05" and result.get("director_execution"):
        ordered.reverse()
    for key, (kind, basis) in ordered:
        obj = {"id": key, "kind": kind, "basis": basis, "status": "PENDING"}
        result["objects"].append(obj)
        row = found.get(key)
        if not row or row["kind"] != kind:
            if not result["estimate"]:
                obj["status"] = "MISSING"
                result["failures"].append("MISSING_OBJECT:" + key)
            continue
        obj.update(actual=row["source_locator"], version=row["version"])
        if result["estimate"]:
            continue
        try:
            current = (result["unit"], tid, request) if HORIZONTAL_ID.fullmatch(tid) else None
            if tid == "N2D-P12-T01" and result.get("video_model") and row["payload"].get("execution_draft"):
                script, detail = "production_video.verified_execution", {"director_interval":row["payload"]["director_interval"]}
            elif tid == "N2D-P12-T01":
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


def previous_objects(text, tid, context=None, *, rows=(), facts=None):
    """Only read obligations. Historical pass/fail values never supply current evidence."""
    import html
    result = {}
    revisions = {r["payload"].get("plan_revision") for r in rows
                 if tid.startswith("N2D-P12-") and r["kind"] == "generation_segment"}
    active = next(iter(revisions)) if len(revisions) == 1 else None
    if facts is not None:
        for fact in facts:
            if fact["task"] != tid or (context is not None and context != fact["context"]):
                continue
            for obj in fact.get("objects", []):
                if (fact.get("execution") and str(active).startswith("exec-") and fact["execution"] != active
                        and obj["kind"] in ("generation_segment", "reference_plan", "previs_prompt")):
                    continue
                if obj["id"] in result and result[obj["id"]][0] != obj["kind"]:
                    raise Error("BASIS_CONFLICT", obj["id"])
                result[obj["id"]] = obj["kind"], obj["basis"]
        return result
    selected = context is None
    revision = None
    for line in text.splitlines():
        if line.startswith("### N2D-"):
            selected, revision = context is None, None
        if line.startswith("执行计划版本 · "):
            revision = line.split(" · ",1)[1]
        if line.startswith("条件 · ") and context is not None:
            selected = line == "条件 · " + cell(context)
        if selected and line.startswith("| " + tid + " | 对象 | "):
            cols = [html.unescape(s.strip()) for s in line.split("|")[1:-1]]
            if len(cols) != 8 or not all(cols[:5]):
                raise Error("INVALID_CONTRACT_ROW", line)
            # Retire only version-bound generated outputs. Keep explicit obligations
            # without a version and all sound, source and specialist evidence.
            if (revision and str(active).startswith("exec-") and revision != active
                    and cols[3] in ("generation_segment","reference_plan","previs_prompt")):
                continue
            # Generated cells are re-expanded by director_delivery from the live
            # source and grant. Keep explicitly planned objects and old receipts.
            if (tid == "N2D-P11-T04" and cols[3] in ("panel", "panel_coverage")
                    and cols[4].startswith("按当前场稿与专项决定复算 P11-storyboards/")):
                continue
            result[cols[2]] = (cols[3], cols[4])
    return result


def director_review_key(root, boards, rows, state):
    """T05 covers the source and visual evidence, never its later T06 appendix."""
    from production_storyboard import director_documents, director_payload, director_record, director_source
    texts, _ = director_documents(root, boards)
    sources = [director_source(b, texts[director_payload(b)["scene_id"]]) for b in boards]
    scope = boards[0]["scope"]
    owners = {(b["source_locator"]["artifact_id"], b["id"]): b["version"]["revision"] for b in boards}
    panels = []
    for row in rows:
        if row["kind"] not in ("panel", "panel_coverage") or row["scope"] != scope:
            continue
        if director_payload(row).get("selection_kind") in ("production", "manual_previs"):
            continue
        item = director_record(row)
        links = item["uses"]
        local = [r for r in links if r["scope"] == scope and (r["artifact_id"], r["record_id"]) in owners]
        if not local and Path(item["source_locator"]["path"]).parent.name not in texts:
            continue
        # Rebinding a panel to the same scene after publication changes the
        # file reference only. Stale links are never normalized as current.
        item["uses"] = sorted((_snapshot({k:v for k,v in r.items() if k != "revision"})
                              if r in local and r["revision"] == owners[r["artifact_id"], r["record_id"]]
                              else _snapshot(r)) for r in links)
        panels.append(_snapshot([item, row["version"]]))
    return _snapshot([scope, state["script_input"], sources, sorted(panels)])


def has_director_review(text, key, facts=None):
    if facts is not None:
        latest = next((f for f in reversed(facts)
                       if f["task"] == "N2D-P11-T05" and not f.get("planned")), None)
        return bool(latest and latest.get("review") and latest.get("director") == key)
    blocks = [b for b in text.split("\n### ") if b.startswith("N2D-P11-T05 · 复验 · ")]
    return bool(blocks and blocks[-1].startswith("N2D-P11-T05 · 复验 · OBJECTS_CHECKED · ")
                and "导演源镜复核 · " + key in blocks[-1].splitlines()
                and any(line.startswith("专业依据与回补 · ") and line.partition(" · ")[2].strip()
                        for line in blocks[-1].splitlines()))


def report(result, parents, old):
    tid = result["task"]
    label = "预算" if result["estimate"] else "复验"
    # The preview binds the old register. Exclude that moving input only
    # from receipt equality, never from the lock-protected preview check.
    facts = {k: v for k, v in result.items() if k not in ("inputs_version", "preview_id", "applied")}
    marker = "任务摘要 · " + _snapshot(facts)
    prefix = f"### {tid} · {label} · "
    _, found, latest = old.rpartition("\n" + prefix)
    if found and marker in latest.partition("\n### ")[0].splitlines():
        return old
    lines = []
    if "## 任务契约与核销历史" not in old:
        lines.extend(["## 任务契约与核销历史", "开工义务按启用阶段列出。横向任务按实际调用展开。以下仅记检查范围，未核不得签收。",
                      table(["完整任务", "预期记录", "开工状态"],
                            [[k, "、".join(v), "按调用" if HORIZONTAL_ID.fullmatch(k) else "待展开"]
                             for k, (_, v) in parents.items()])])
    lines.append(f'{prefix}{result["status"]} · {datetime.now(timezone.utc).isoformat()}')
    lines.append(f'工作线 {result["workline"]} · {result["unit"]} · {result["phase"]} · 仅本任务范围')
    # JSON escapes keep Markdown delimiters and original literal entities distinct.
    if (tid == "N2D-P11-T05" and result.get("director_review_key") and result["review"].strip()
            and result["status"] == "OBJECTS_CHECKED"):
        lines.append("导演源镜复核 · " + result["director_review_key"])
    if result.get("director_plan", {}).get("director_revision"):
        lines.append("导演生成段版本 · " + result["director_plan"]["director_revision"])
    if result.get("plan_revision"):
        lines.append("执行计划版本 · " + result["plan_revision"])
    for manifest in result.get("panel_manifest", []):
        if result.get("boards", {}).get("director_previs"):
            for scene, sheets in manifest.items():
                lines.append(f"- {scene} · {cell(sheets)}")
            continue
        for key, label in (("production","生产板"), ("story_deduction","剧情格"), ("exemptions","免交依据")):
            for entry in manifest[key]:
                lines.append(f"- {label} · {cell(entry)}")
    request = json.dumps(result["request"], ensure_ascii=False).replace("|", r"\u007c").replace("<", r"\u003c")
    lines.append("复算输入 · " + request)
    lines.append(marker)
    for key, title in (("failures", "失败摘要"), ("pending", "未核摘要")):
        reasons = result.get(key, [])
        if reasons:
            lines.append(f"{title} · {len(reasons)} 项 · {cell(reasons[0])[:160]}")
    for key, title in (("source", "原稿"), ("decisions", "决定"), ("context", "条件"), ("speakers", "发声身份"),
                       ("routes", "接线与承接"),
                       ("phase_status", "阶段门"), ("professional", "专业复核状态"), ("warnings", "未明条件"),
                       ("review", "专业依据与回补")):
        if result.get(key) or key == "context":
            lines.append(title + " · " + cell(result[key]))
    rows = [[tid, "对象", cell(o["id"]), o["kind"], cell(o["basis"]),
             cell(o.get("actual", "待交")), cell(o.get("script", "未执行")),
             cell([o["status"], o.get("reason", ""), o.get("detail", {})])] for o in result["objects"]]
    if rows:
        lines.append(table(["任务", "类型", "对象", "应交", "依据", "实物", "执行", "结果"], rows))
    lines.append(f"返回 {tid}，按失败对象复验。专业判断与阶段签收另核。")
    return old + "\n\n" + "\n\n".join(lines) + "\n"


def registered_duties(root, data, state, phase, wl, rows, audit_unit=None):
    """The ordinary stage gate also sees objects planned before they existed."""
    units, _ = catalog(data, state, wl)
    tasks = [t for t, (stage, _) in definitions([phase]).items() if stage == phase]
    checks = []
    for uid in units:
        if audit_unit and uid != audit_unit:
            continue
        text = snapshot(safe(root, f"交付/{wl}/分集登记/{uid}.md"))
        facts = unit_basis(state, wl, uid, text)
        if facts is None and (not text or "## 任务契约与核销历史" not in text):
            continue
        scoped, _ = select(rows, uid, wl, len(units) == 1)
        actual = {(r["id"], r["kind"]) for r in scoped}
        for tid in tasks:
            expected = previous_objects(text, tid, rows=scoped, facts=facts)
            for key, (kind, basis) in expected.items():
                if (key, kind) not in actual:
                    checks.append({"id": "PLANNED_OBJECT_MISSING", "status": "FAIL",
                                   "diagnostic": {"code": "PLANNED_OBJECT_MISSING", "task": tid,
                                                  "unit": uid, "record_id": key, "detail": basis}})
    return checks


def budget_inputs(rows, request, tid, phase, *, pool, units, state, uid):
    """Resolve selected inputs without narrowing the list of deliverables."""
    extra = request.get("inputs", [])
    if not isinstance(extra, list) or any(not isinstance(k, str) for k in extra):
        raise Error("INVALID_INPUT_RECORDS", tid)
    missing = set(extra) - {r["id"] for r in rows}
    if missing:
        raise Error("MISSING_INPUT", str(sorted(missing)))
    from production_project import task_records, shared_with, _scene_of
    objects = request.get("objects", [])
    if not isinstance(objects, list) or any(not isinstance(o, dict) or not isinstance(o.get("id"), str)
                                           for o in objects):
        raise Error("INVALID_OBJECTS", tid)
    wanted = {o["id"] for o in objects}
    context = request.get("context", {})
    scene = context.get("scene")
    if scene is not None and (not isinstance(scene, str) or not scene.strip()):
        raise Error("INVALID_CONTEXT", tid)
    speakers = request.get("speakers", [])

    def needed(row):
        stage = row["source_locator"]["path"][:3]
        if row["id"] in extra:
            return True
        if row["kind"] in ("inventory", "style") and phase != "P0-B":
            return True
        if row["kind"] == "voice_profile" and row["payload"].get("speaker_id") in speakers:
            return True
        if wanted:
            if row["id"] in wanted and scene and _scene_of(row) not in (None, scene):
                raise Error("SCENE_NOT_AUTHORIZED", row["id"])
            return row["id"] in wanted
        if scene and _scene_of(row) != scene:
            return False
        if uid not in row["payload"].get("usage_units", [uid]):
            return False
        if tid in ("N2D-P10-T03", "N2D-P10-T04"):
            return any(outputs_for(tid, ["image_target"], [row], context))
        if phase == "P12" and tid.endswith(("T01", "T02", "T03")):
            return (stage < "P12" or row["kind"] == "voice_profile" or
                    (stage == "P12" and row["kind"] != "previs_prompt" and
                     (not tid.endswith("T01") or row["kind"] == "generation_segment")))
        if tid == "N2D-P13-T01":
            return stage == "P10" or row["kind"] == "voice_profile"
        return phase != "P0-B" and (stage <= phase or
                (phase in ("P11", "P12") and row["kind"] == "voice_profile"))
    roots = [r for r in rows if needed(r)]
    grants = {(a["workline"], a["artifact_id"]): shared_with(a) for a in state["artifacts"]}
    scenes = {_scene_of(r) for r in roots} - {None}
    if scene:
        scenes.add(scene)
    return task_records(roots, pool, units, grants, wanted | set(extra) | scenes, scenes)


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
    units, grant = catalog(data, state, wl)
    if uid not in units:
        raise Error("UNIT_NOT_AUTHORIZED", uid)
    basis, _, limit = evidence(data, state, wl)
    check_unit_decisions(data, state, wl, uid)
    parents = definitions(data["scope"]["enabled_phases"])
    from production_decisions import director_contract
    if not director_contract(data):
        parents.pop("N2D-P11-T06", None)
    if tid not in parents or (phase and phase != parents[tid][0]):
        raise Error("TASK_OUTSIDE_PHASE", tid)
    phase, kinds = parents[tid]
    rel = f"{wl}/分集登记/{uid}.md"
    dest = safe(root, "交付/" + rel)
    old = snapshot(dest)
    if not has_task(old) and required_register(state, wl, uid, snapshot(safe(root, "交付/" + INDEX))):
        raise Error("MISSING_UNIT_REGISTER", rel)
    facts = unit_basis(state, wl, uid, old)
    refs = list(dict.fromkeys(d["decision_id"] for d in basis)) + [f"集目见全片 {wl} 工作线"]
    from production_decisions import board_scope
    phases = data["scope"]["enabled_phases"]
    boards = board_scope(data, state, wl, uid) if "P11" in phases else None
    if old is not None:
        managed(rel, old, unit_page(wl, units[uid], refs, limit, phases, boards,
                                    legacy="\n## " in old.partition(END)[0]))
    if not isinstance(request, dict) or set(request) - {"context", "objects", "inputs", "budget", "review", "speakers"}:
        raise Error("INVALID_CONTRACT_INPUT", tid)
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
        if tid in ("N2D-P11-T04", "N2D-P11-T05") and boards and boards.get("director_previs"):
            from production_decisions import storyboard_extras
            extras = storyboard_extras(data, state, wl, uid, result["context"].get("scene"))
            result["boards"] = dict(boards, storyboard_extras=extras)
            result["decisions"].extend(g["decision_id"] for g in extras["grants"])
            if extras["status"] != "READY":
                result["pending"].append("NEEDS_DECISION:storyboard_extras")
        elif tid == "N2D-P11-T05" and boards and boards["status"] == "READY":
            result["context"] = dict(result["context"], storyboard_artifact=boards["panel_methods"])
            request = dict(request, context=result["context"])
        elif tid == "N2D-P12-T01" and director_contract(data):
            # Method provenance replays the saved context without the CLI selector.
            if result["context"].get("unit",uid) != uid:
                raise Error("INVALID_TASK_CONTEXT","unit")
            result["context"] = dict(result["context"],unit=uid)
            request = dict(request,context=result["context"])
            from production_resources import resolve_execution_model
            selection = resolve_execution_model(data,state["decisions"],state,wl,unit=uid,
                                                explicit_key=result["context"].get("model_adapter"))
            result["video_model"] = selection["video_model"]
            result["decisions"].append(selection["video_model"]["decision_id"])
            from production_records import plan_boards
            from production_validation import require_director_inputs
            _, _, all_rows, diagnostics = records(path,wl,include_reviews=True,state_override=state)
            rows, scenes = select(all_rows,uid,wl,len(units)==1)
            board = next((r for r in rows if r["kind"]=="storyboard"),None)
            if not board:
                raise Error("BOARD_PLAN_UNKNOWN", f"{uid} 缺导演场稿")
            owner, sources = plan_boards(all_rows,board["scope"],board["payload"]["scene_id"])
            if owner != uid:
                raise Error("BOARD_PLAN_MISMATCH",uid)
            require_director_inputs(sources,rows,uid)
            parents_in_order = [p for b in sources for p in b["payload"]["director_segments"]]
            if (len(sources)>1 or len(parents_in_order)>1 or result["context"].get("capacity_reviews")
                    or any(p["cost_ms"]>selection["capabilities"]["max_duration_seconds"]*1000
                           for p in parents_in_order)
                    or board["payload"]["white_block_check"]["required"]):
                result["context"] = dict(result["context"],execution_boundary=True)
                request = dict(request,context=result["context"])
        elif tid in ("N2D-P11-T04","N2D-P12-T01"):
            choice = boards or board_scope(data, state, wl, uid)
            result["boards"] = choice
            if choice.get("director_previs"):
                raise Error("BOARD_SCOPE_PENDING", "director_segments_v1 暂不开放下游执行")
            if choice["status"] != "READY":
                raise Error("NEEDS_DECISION", "storyboard_artifact")
            if tid == "N2D-P11-T04" and "storyboard_artifact" not in result["context"]:
                result["context"] = dict(result["context"], storyboard_artifact=choice["panel_methods"])
                request = dict(request, context=result["context"])
        if phase=="P12" and director_contract(data) and tid!="N2D-P12-T01":
            result["director_execution"] = True
            ctx = result["context"]
            if ctx.get("unit",uid)!=uid:
                raise Error("INVALID_TASK_CONTEXT","unit")
            ctx = dict(ctx,unit=uid)
            if tid=="N2D-P12-T04":
                _,_,indexed,_ = records(path,wl,state_override=state)
                local,_ = select(indexed,uid,wl,len(units)==1)
                videos = [r["payload"] for r in local if r["kind"]=="generation_segment"]
                scenes_in_use = {s["shot_ref"].split("-SH")[0] for v in videos for s in v["ordered_spans"]}
                cross = (len(videos)>1 or len(scenes_in_use)>1 or any(x.get("execution_order",1)>1
                         or any(c.get("required") for c in x.get("white_block_checks",[])) for x in videos)
                         or any("source" in i for r in local if r["kind"]=="reference_plan" for i in r["payload"]["reference_plan"])
                         or any("反打" in (shot.get("relation") or "") for r in local if r["kind"]=="storyboard"
                                for shot in r["payload"]["ordered_shots"]))
                ctx.update(model_capacity=True,reference_mapping=True,segment_boundaries=True,
                           seven_section_body=True,audio_dialogue_sync=True,
                           cross_segment_continuity=bool(cross or ctx.get("cross_segment_continuity")))
            result["context"] = ctx
            request = dict(request,context=ctx)
        result["request"] = request
        blocks = []
        methods, warnings, capacity = assemble(tid, result["context"], data, state, wl, uid, blocks=blocks)
        result.update(methods=methods, warnings=warnings)
        if capacity and capacity != "satisfied" and not (
                tid == "N2D-P12-T01" and director_contract(data) and capacity == "not_evaluated"):
            result["pending"].append("MODEL_CAPACITY:" + capacity)
        if not (tid == "N2D-P12-T01" and director_contract(data)):
            _, _, all_rows, diagnostics = records(path, wl, include_reviews=True, state_override=state)
            rows, scenes = select(all_rows, uid, wl, len(units) == 1)
        if tid == "N2D-P11-T06" and not (boards and boards.get("director_previs")):
            raise Error("TASK_OUTSIDE_PHASE", "N2D-P11-T06 仅供新版导演段")
        if boards and boards.get("director_previs") and tid in ("N2D-P11-T05", "N2D-P11-T06"):
            from production_records import plan_boards
            from production_validation import read_storyboard_body
            from production_storyboard import registered_director_plan
            from production_state import inside
            first = next((r for r in rows if r["kind"] == "storyboard"), None)
            if not first:
                result["pending"].append("INPUT_REQUIRED:storyboard")
            elif tid == "N2D-P11-T06" or not planning:
                owner, sources = plan_boards(all_rows, first["scope"], first["payload"]["scene_id"])
                if owner != uid or (scenes and scenes != {r["payload"]["scene_id"] for r in sources}):
                    raise Error("BOARD_PLAN_INVALID", "授权单元、完整源场序不符")
                key = director_review_key(root, sources, all_rows, state)
                if tid == "N2D-P11-T05":
                    if not result["context"].get("scene") or len(sources) == 1:
                        result["director_review_key"] = key
                elif not has_director_review(old or "", key, facts):
                    result["pending"].append("REVIEW_REQUIRED:N2D-P11-T05")
                else:
                    source_text = inside(root, first["source_locator"]["path"]).read_text(encoding="utf-8")
                    read_storyboard_body(root, data, state, all_rows, first, source_text)
                    if not planning and not result["review"].strip():
                        result["pending"].append("REVIEW_REQUIRED:N2D-P11-T06")
                    result["director_plan"] = registered_director_plan(root, data, state, uid, sources, review_key=key, verify=not planning)
                    result["decisions"].extend(result["director_plan"]["decision_ids"])
                    if result["director_plan"]["pending"]:
                        result["pending"].append("REVIEW_REQUIRED:N2D-P11-T04")
        if tid == "N2D-P12-T01" and director_contract(data):
            from production_video import director_execution
            result["generation_plan"] = director_execution(sources,uid,selection,
                reviews=result["context"].get("capacity_reviews"))
            result["plan_revision"] = result["generation_plan"]["plan_revision"]
        elif tid == "N2D-P12-T01" and planning:
            from production_video import plan_generation
            from production_records import plan_boards
            from production_resources import model_capability
            board = next((r for r in rows if r["kind"] == "storyboard"), None)
            if board and "source_intents" in board["payload"]:
                _, sources = plan_boards(all_rows, board["scope"], board["payload"]["scene_id"])
                model = data["production_spec"]["video_model"]["model_key"]
                seconds = (model_capability(model) or {}).get("max_duration_seconds")
                result["generation_plan"] = plan_generation(sources, model, seconds and seconds*1000)
        if phase == "P12" and not planning:
            from production_validation import board_plan
            board = next((r for r in rows if r["kind"] == "storyboard"), None)
            if board:
                plan = board_plan(data, state, all_rows, board, execution=True)[1]
                if tid=="N2D-P12-T02" and plan.get("director"):
                    from production_video import production_feed, parse_wiring_table, _ref_points_to
                    from production_records import plan_boards
                    _, sources = plan_boards(all_rows,board["scope"],board["payload"]["scene_id"])
                    videos = {r["id"]:r for r in rows if r["kind"]=="generation_segment"}
                    for wire in (r for r in rows if r["kind"]=="reference_plan"):
                        payload = wire["payload"]
                        video = videos.get(payload["segment_ref"]["record_id"])
                        loc = wire["source_locator"]
                        if (not video or not _ref_points_to(payload["segment_ref"],video)
                                or not loc["path"].endswith("/"+uid+"-wiring.md")
                                or loc["locator"]["block"] or loc["locator"]["heading"].split("｜")[0]!=video["id"]):
                            raise Error("P12_WIRING_SEGMENT_MISMATCH",wire["id"])
                        text,_ = locator_text(safe(root,loc["path"]).read_text(encoding="utf-8"),loc["locator"])
                        production_feed(root,data,state,all_rows,sources,
                                        video,payload,text,parse_wiring_table(text))
                result["segments"] = list(plan["segments"])
                if plan.get("execution"):
                    actual_revision = next(iter(plan["segments"].values()))["revision"]
                    if result.get("plan_revision",actual_revision) != actual_revision:
                        raise Error("BOARD_PLAN_MISMATCH","执行草稿与当前复算不一致")
                    result["plan_revision"] = actual_revision
                for kind in ("reference_plan", "generation_segment"):
                    if kind not in kinds:
                        continue
                    actual = [r["id"] if kind == "generation_segment" else r["payload"]["segment_ref"]["record_id"]
                              for r in rows if r["kind"] == kind]
                    if actual != result["segments"]:
                        result["failures"].append("BOARD_PLAN_MISMATCH:" + kind)
        upstream = budget_inputs(rows, request, tid, phase, pool=all_rows, units=units, state=state, uid=uid)
        result["inputs"] = [dict(r["source_locator"], **r["version"], record_sha256=r["record_sha256"])
                            for r in upstream]
        decisions = {d["decision_id"]: d["value"] for d in basis}
        decisions[grant["decision_id"]] = units[uid]
        for d in state["decisions"]:
            if d["decision_id"] in result["decisions"]:
                decisions.setdefault(d["decision_id"], d["value"])
        result["budget"] = estimate(root, source["content"], units, uid, state["range"], methods,
                                    upstream, request, blocks=blocks, task_id=tid, decisions=decisions)
        if result["budget"]["oversize"]:
            result["failures"].append("PART_OVER_LIMIT")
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
            expand(result, request, rows, scenes, previous_objects(old or "", tid, result["context"], rows=rows, facts=facts), path, root, source, state)
            if not planning and phase != "P0-B":
                from production_provenance import artifact_header_checks
                for check in artifact_header_checks(root, state, wl, phase, data=data, rows=rows,
                                                    unit=uid, current=result):
                    result["provenance"] = check
                    if check["status"] != "PASS":
                        result["failures" if check["status"] == "FAIL" else "pending"].append(
                            check["id"] + ": " + check["diagnostic"]["detail"])
            if not planning and phase == "P12" and tid.endswith(("T01", "T02", "T03")):
                result["phase_status"] = "NOT_DUE"
            elif not planning and phase != "P0-B" and tid != "N2D-P13-T01":
                checks = validate_configured(path, "production", phase, wl, state_override=state)["checks"]
                if phase == "P11" and tid in ("N2D-P11-T04", "N2D-P11-T05"):
                    result["panel_manifest"] = [c["manifest"] for c in checks
                                                if c.get("unit") == uid and "manifest" in c]
                    for c in checks:
                        diag = c.get("diagnostic") or {}
                        if c["id"] == "P11-STORYBOARD-BODY" and diag.get("code") in ("PANEL_DELIVERY_INVALID", "BOARD_LAYOUT_INVALID"):
                            if c.get("record_id") in {r["id"] for r in rows}:
                                result["failures"].append(diag["code"] + ": " + str(diag.get("message")))
                if phase == "P14":
                    from production_package import quality_view
                    view = quality_view(tid, rows, checks, result["context"])
                    if director_contract(data) and "plans" in view:
                        # Extend the existing execution view without another persisted plan.
                        executions = {r["id"]: r["payload"] for r in rows if r["kind"] == "generation_segment"}
                        for entry in view["plans"]:
                            segment = executions.get(entry.get("segment"))
                            if segment:
                                entry.update(director_segment_ref=segment["director_segment_ref"],
                                             director_interval=segment["director_interval"],
                                             sound_refs=segment.get("sound_refs", []),
                                             reference_plan_ref=segment.get("reference_plan_ref"))
                    result["quality"] = view
                    if tid.endswith("T03") and view["target"] != "all" and view["target"] not in view["applicable"]:
                        result["pending"].append("MISSING_OBJECT:" + view["target"])
                    if tid.endswith("T05") and (result["pending"] or result["failures"]):
                        view["candidate"] = "BLOCKED"
                result["checks"] = [[c["id"], c["status"]] for c in checks]
                result["phase_status"] = ("BLOCKED" if any(c["status"] != "PASS" for c in checks)
                                          else "CHECKED")
                # A local read never claims phase acceptance.
                if phase == "P11" and boards and boards.get("director_previs") and tid == "N2D-P11-T05":
                    result["phase_status"] = "NOT_DUE"
                    for c in checks:
                        if c["status"] != "PASS" and not (c["id"] == "BOARD-PLAN" and "manifest" in c):
                            result["failures" if c["status"] == "FAIL" else "pending"].append(c["id"])
                elif tid == f"N2D-{phase}-{RELEASE[phase]}" or tid == "N2D-P11-T06":
                    for c in checks:
                        if c["status"] != "PASS":
                            result["failures" if c["status"] == "FAIL" else "pending"].append(c["id"])
            if not planning and phase == "P0-B":
                opening, _ = plan(path, wl, uid)
                if opening["changes"]:
                    result["pending"].append("REFRESH_INIT")
    except (ValueError, OSError) as exc:
        code = getattr(exc, "code", "INPUT_UNREADABLE")
        if tid in ("N2D-P11-T06","N2D-P12-T01"):
            from production_gate_contract import error_diagnostic
            operation = "compile.video" if tid == "N2D-P12-T01" else "compile.storyboard"
            result["diagnostic"] = error_diagnostic(operation, exc, {})
            if tid == "N2D-P12-T01":
                from production_gate_contract import _decorate
                result["diagnostic"].update(getattr(exc, "diagnostic", {}), unit=uid, task=tid)
                _decorate(result["diagnostic"])
        key = "pending" if code in ("NEEDS_DECISION", "CONTEXT_REQUIRED", "BUDGET_REQUIRED", "LINES_REQUIRED", "BOARD_PLAN_UNKNOWN") else "failures"
        result[key].append(f"{code}: {exc}")
    if not planning and not request.get("review"):
        result["professional"] = "UNVERIFIED"
    else:
        result["professional"] = "RECORDED" if request.get("review") else "NOT_EVALUATED"
    result["status"] = ("FAIL" if result["failures"] else "UNVERIFIED" if result["pending"]
                        else "ESTIMATED" if planning else "OBJECTS_CHECKED")
    return result, dest, old, parents



def task_fact(tid, job, *, planned=False):
    """Only explicit commitments and non-inferable conditions survive execution."""
    fact = dict(task=tid, context=job.get("context", {}))
    if planned:
        fact["planned"] = True
    for field in ("inputs", "speakers", "objects"):
        if field in job:
            fact[field] = job[field]
    if job.get("review") and not planned:
        fact["review"] = _snapshot(cell(job["review"]))
    return fact


def identity(fact):
    instances = tuple(o["instance_id"] for o in fact.get("objects", []) if o.get("instance_id"))
    return fact["task"], instances or _snapshot(fact["context"]), fact.get("planned", False)


def revise_facts(facts, result):
    tid = result["task"]
    new = task_fact(tid, result["request"], planned=result["estimate"])
    if result["estimate"] and not new.get("objects"):
        return facts
    if not result["estimate"]:
        if result.get("director_review_key") and new.get("review") and result["status"] == "OBJECTS_CHECKED":
            new["director"] = result["director_review_key"]
        if result.get("director_plan", {}).get("director_revision") and result["status"] == "OBJECTS_CHECKED":
            new["plan"] = result["director_plan"]["director_revision"]
        if result.get("plan_revision"):
            new["execution"] = result["plan_revision"]
    revised = []
    for prior in facts:
        if identity(prior) != identity(new):
            revised.append(prior)
            continue
        # Omission is never revocation. Keep independent plans, even after delivery.
        targets = {o["id"]:o for o in prior.get("objects", [])}
        targets.update({o["id"]:o for o in new.get("objects", [])})
        if targets:
            new["objects"] = list(targets.values())
        if new == prior:
            return facts
    return revised + [new]


def import_facts(text, tasks, rows):
    """Check each historical source before any last-write legacy reduction."""
    from audit_contract import replay_requests
    facts, lines, problems = {}, [], []
    for match in re.finditer(r"^### (N2D-[^ \n]+) · (复验|预算) · .*?(?=^### |\Z)", text, re.M | re.S):
        tid, mode = match.groups()
        line = text.count("\n", 0, match.start()) + 1
        block = match[0].splitlines()
        raw = [s.partition(" · ")[2] for s in block if s.startswith("复算输入 · ")]
        if tid not in tasks or len(raw) != 1:
            problems.append([line, tid, "TASK_BASIS_UNRESOLVED"])
            continue
        try:
            job = json.loads(raw[0])
            if not isinstance(job, dict) or not isinstance(job.get("context", {}), dict):
                raise ValueError(tid)
            if any(not isinstance(o, dict) or not all(isinstance(o.get(k), str) and o[k].strip()
                   for k in ("id", "kind", "basis")) for o in job.get("objects", [])):
                raise ValueError(tid)
            fact = task_fact(tid, job, planned=mode == "预算")
            if fact.get("review") and "专业依据与回补 · " + cell(job["review"]) not in block:
                problems.append([line, tid, "REVIEW_SOURCE_MISSING"])
            if mode == "预算" and not fact.get("objects"):
                continue
            if mode == "复验":
                for label, key in (("导演源镜复核", "director"), ("导演生成段版本", "plan"), ("执行计划版本", "execution")):
                    values = [s.partition(" · ")[2] for s in block if s.startswith(label + " · ")]
                    if len(values) > 1:
                        problems.append([line, tid, label])
                    if values and (key not in ("plan", "director") or " · OBJECTS_CHECKED · " in block[0]):
                        fact[key] = values[0]
            if "director" in fact and (tid != "N2D-P11-T05" or not fact.get("review")):
                problems.append([line, tid, "REVIEW_SOURCE_MISSING"])
            key = identity(fact)
            if key in facts and facts[key] != fact:
                problems.append([line, tid, "BASIS_CONFLICT", next(n for n,k in lines if k == key)])
            facts.pop(key, None)
            facts[key] = fact
            lines.append((line, key))
        except (ValueError, KeyError, AttributeError, TypeError):
            problems.append([line, tid, "INVALID_TASK_CONTEXT"])
    selected = list(facts.values())
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("| N2D-") and " | 对象 | " in line and line.split("|")[1].strip() not in tasks:
            problems.append([number, "UNMAPPED_DUTY"])
    if not problems:
        old = replay_requests(text, tasks)
        new = replay_requests(text, tasks, facts=selected)
        if {k:task_fact(k[0], v) for k,v in old.items()} != {k:task_fact(k[0], v) for k,v in new.items()}:
            problems.append(["TASK_CONTEXT_MISMATCH"])
        for tid in tasks:
            legacy = previous_objects(text, tid, rows=rows)
            active = previous_objects(text, tid, rows=rows, facts=selected)
            # Generated rows have no independent commitment. Account for each
            # before dropping the duplicate; unknown or missing rows block.
            for ident, (kind, reason) in legacy.items():
                if ident in active and active[ident][0] == kind:
                    continue
                if (reason == "已登记对象，源侧覆盖另核" or re.fullmatch(r"图[0-9]+", reason)) and any(
                        r["id"] == ident and r["kind"] == kind for r in rows):
                    continue
                problems.append([tid, ident, "UNMAPPED_DUTY"])
    return selected, [[n, k[0]] for n,k in lines], problems


def switch_basis(path, wl, uid, apply=False, preview_id=None):
    """Explicit single-unit handoff. Reading never upgrades a ledger."""
    from production_project import records
    from production_runtime import load_registered_modules
    load_registered_modules()
    path = Path(path).absolute()

    def inspect():
        data, root = load_config(path)
        state = checked_state(data, read(root / data["state_file"]))
        units, _ = catalog(data, state, wl)
        if uid not in units:
            raise Error("UNIT_NOT_AUTHORIZED", uid)
        check_unit_decisions(data, state, wl, uid)
        source = read_script(root, data)
        if source["sha256"] != state["script_input"].get("sha256", source["sha256"]):
            raise Error("SCRIPT_CHANGED", uid)
        ledger = safe(root, f"交付/{wl}/分集登记/{uid}.md")
        old = snapshot(ledger)
        if not has_task(old):
            raise Error("TASK_BASIS_REQUIRED", uid)
        current = unit_basis(state, wl, uid, old, raw=True)
        plan(path, wl, uid, single=True)
        _, _, pool, diagnostics = records(path, wl, include_reviews=True, state_override=state)
        rows, _ = select(pool, uid, wl, len(units) == 1)
        lines, problems = [], []
        switching = current is None
        if switching:
            current, lines, problems = import_facts(old, definitions(data["scope"]["enabled_phases"]), rows)
            if not current and ("## 任务契约与核销历史" in old or rows):
                problems.append(["TASK_BASIS_REQUIRED", uid])
        candidate = with_basis(state, wl, uid, old, current) if switching and not problems else state
        if not problems:
            checked_state(data, candidate)
            if lines and unit_basis(candidate, wl, uid, old, raw=True) != current:
                raise Error("BASIS_READBACK_FAILED", uid)
        actual = {(r["id"], r["kind"]) for r in rows}
        missing = [[f["task"], o["id"]] for f in current for o in f.get("objects", [])
                   if (o["id"], o["kind"]) not in actual]
        result = dict(workline=wl, unit=uid, archive=_snapshot(old), sources=lines, conflicts=problems,
                      missing=missing, authorization=[d["decision_id"] for d in state["decisions"]
                      if d["scope"].get("workline", wl) == wl and d["scope"].get("unit", uid) == uid
                      and d["key"] in ("scope", "authorization", "delivery_units", "task_obligation")],
                      resume=[state["current_phase"], state.get("current_task")],
                      facts=current, changed=candidate != state, applied=False,
                      inputs=_snapshot([data, state, source["sha256"], pool, diagnostics]))
        _preview(result, preview_id, apply)
        return result, state, candidate, ledger, old

    if not apply:
        return inspect()[0]
    with lock(path):
        result, state, candidate, ledger, old = inspect()
        if result["conflicts"]:
            raise Error("BASIS_CONFLICT", str(result["conflicts"]))
        publish_basis(path, state, candidate, ledger, old, old, inspect)
        return dict(result, applied=True)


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
        data, root = load_config(path)
        state = read(root / data["state_file"])
        facts = unit_basis(state, wl, uid, old, raw=True)
        first = facts is None and not has_task(old)
        if first or facts is not None:
            facts = facts or []
            revised = revise_facts(facts, result)
            if first and not revised:
                return dict(result, applied=True)
            updated = old
            if first:
                rel = f"{wl}/分集登记/{uid}.md"
                units, _ = catalog(data, state, wl)
                updated = old or managed(rel, None, unit_page(wl, units[uid]))
                updated += f"\n任务依据 · {tid} · 详见制作状态\n"
                for manifest in result.get("panel_manifest", []):
                    for entry in manifest.get("production", []):
                        updated += f"- 生产板 · {cell(entry)}\n"
            review = result.get("review")
            if review and not planning:
                note = "专业依据与回补 · " + cell(review)
                if note not in updated.splitlines():
                    updated += f"\n### 专业复核 · {tid}\n{note}\n"
            candidate = state if revised == facts else with_basis(state, wl, uid, updated, revised)
            publish_basis(path, state, candidate, dest, old, updated, preview)
            if not first:
                return dict(result, applied=True)
        else:
            updated = report(result, parents, old)
            if dest.is_symlink() or snapshot(dest) != old:
                raise Error("PREVIEW_CHANGED", str(dest))
            if updated != old:
                atomic(dest, updated, replace=True, markdown=True)
        result["applied"] = True
        # The committed evidence survives a failed index refresh. Rebuild via --init.
        try:
            refresh, original = plan(path, wl, uid)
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
        print(json.dumps({"code": code, "message": str(exc), "applied": False}, ensure_ascii=False))
        return 2 if code in ("NEEDS_DECISION", "INVALID_ARGUMENTS", "PREVIEW_REQUIRED", "INVALID_INPUT") else 1

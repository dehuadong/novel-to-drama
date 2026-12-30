"""Assemble professionally selected storyboard panels, not media."""
from production_state import ConfigError
from production_storyboard import validate
from production_validation import check_prompt_references


def compile_preview(data):
    def require(ok, code, detail):
        if not ok:
            raise ConfigError(code, detail)

    def body(value, field):
        require(isinstance(value, str) and bool(value.strip()), "INVALID_PREVIEW_TEXT", field)
        return value

    require(data.get("schema_version") == 1, "INVALID_SCHEMA", "preview schema_version")
    board = data.get("storyboard")
    require(isinstance(board, dict), "MISSING_STORYBOARD", "explicit storyboard required")
    if isinstance(board.get("panels"), list) and any(isinstance(p, dict) and p.get("selection_kind") == "manual_previs"
           for p in board["panels"]):
        raise ConfigError("PANEL_HISTORY_ONLY", "通用人工预演仅查历史")
    validation = validate(board)
    require(validation["status"] == "OK", "INVALID_STORYBOARD",
            str(validation["diagnostics"]))
    require(isinstance(data.get("source_versions"), dict) and bool(data["source_versions"].get("storyboard")),
            "MISSING_SOURCE_VERSION", "storyboard")
    header = data.get("page_header")
    require(isinstance(header, dict), "INVALID_PAGE_HEADER", "page_header")
    for key in ("rows", "columns"):
        require(type(header.get(key)) is int and header[key] > 0, "INVALID_LAYOUT", key)
    for key in ("reading_order", "page_aspect", "panel_aspect"):
        body(header.get(key), key)
    panels = data.get("ordered_panels")
    require(isinstance(panels, list) and bool(panels), "MISSING_PANELS", "ordered_panels")
    require(len(panels) <= header["rows"] * header["columns"], "PAGE_CAPACITY", "too many panels")
    order = header.get("cell_order", list(range(1, len(panels) + 1)))
    require(isinstance(order, list) and len(order) == len(panels)
            and all(type(c) is int for c in order) and len(set(order)) == len(order),
            "INVALID_CELL_ORDER", "explicit reading sequence")
    require([p.get("cell") if isinstance(p, dict) else None for p in panels] == order,
            "PANEL_ORDER_MISMATCH", "ordered_panels must follow cell_order")
    known = {p["id"]: p for p in board.get("panels", [])}
    seen, cells, mapping, descriptions = set(), set(), [], []
    for item in panels:
        require(isinstance(item, dict), "INVALID_PANEL", "panel object")
        pid, cell = item.get("panel_id"), item.get("cell")
        require(isinstance(pid, str) and pid in known and pid not in seen, "INVALID_PANEL_ID", str(pid))
        require(type(cell) is int and 1 <= cell <= header["rows"] * header["columns"] and cell not in cells,
                "INVALID_PANEL_CELL", str(cell))
        seen.add(pid)
        cells.add(cell)
        descriptions.append("第" + str(cell) + "格：" + body(item.get("text"), pid))
        mapping.append({"panel_id": pid, "cell": cell, "source_refs": known[pid]["source_refs"],
                        "selection_kind": known[pid]["selection_kind"],
                        "projection_ref": known[pid].get("projection_ref")})
    prompt = "\n".join([
        f"生成一张由{len(panels)}个独立电影画面组成的故事板，{header['rows']}行{header['columns']}列，"
        f"阅读顺序：{header['reading_order']}；整图画幅：{header['page_aspect']}；单格画幅：{header['panel_aspect']}。各格边界清晰。",
        body(data.get("shared_constraints"), "shared_constraints"),
        *descriptions,
        body(data.get("continuity_constraints"), "continuity_constraints"),
        body(data.get("negative_constraints"), "negative_constraints"),
        "画面内不加入字幕、编号、水印、箭头或对白框。"
    ])
    checks = check_prompt_references(prompt, data.get("references", []))
    require(all(c["status"] == "PASS" for c in checks), "PREVIEW_REFERENCE_INVALID", str(checks))
    return {"prompt": prompt, "panel_mapping": mapping, "reference_checks": checks,
            "coverage": {"panels": len(mapping), "page_capacity": header["rows"] * header["columns"]},
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE",
            "acceptance_status": "NOT_ACCEPTED"}


def _need(ok, where, detail):
    if not ok:
        raise ConfigError("PANEL_DELIVERY_INVALID", f"{where} · {detail}",
                          diagnostic=dict(field="panel_coverage", evidence=where, reason=detail))


def _text(value):
    return isinstance(value, str) and value.strip() not in ("", "待补", "未知", "待定", "无")


def read_panel_pages(source, coverage, cells, *, scene, kind, revision, frame_ratio, **canvas):
    """Page-level evidence for one P11 attachment, independent of selection or approval."""
    from production_contract import read_board_pages
    owner = f"{scene}｜{kind}"
    _need(kind in ("director_previs", "story_deduction", "line_art", "action_previs")
          and isinstance(coverage, dict) and coverage.get("selection_kind") == kind,
          owner, "附件类型不符")
    _need("first_cell" not in canvas and isinstance(cells, list)
          and all(isinstance(row, dict) and isinstance(row.get("payload"), dict)
                  and isinstance(row.get("version"), dict) and isinstance(row.get("source_locator"), dict)
                  for row in cells), owner, "场级附件须从第一格开始并配对登记")
    ids = [row.get("id") for row in cells]
    pages = coverage.get("pages")
    prompts = read_board_pages(source, pages, ids, owner=owner, revision=revision,
                               frame_ratio=frame_ratio, **canvas)
    for page in pages:
        for number in range(page["first_cell"], page["last_cell"] + 1):
            row = cells[number - 1]
            data = row["payload"]
            _need(data.get("selection_kind") == kind and row["version"].get("revision") == revision
                  and row["source_locator"].get("locator") == page["locator"]
                  and type(data.get("cell")) is int and data["cell"] == number
                  and data.get("creates_cut", False) is False, owner, f"第{number}格引用、版次或顺序")
    return prompts


def _grid(source, cells, layout, where, production):
    """Bind each mapping to a numbered line inside one actual text block."""
    import re
    from production_records import locator_text, markdown_index
    _need("pages" not in layout and not re.search(r"(?m)^恰好[0-9]+格，逐行", source),
          where, "分页稿不可按旧版单块核验")
    height, width = layout.get("rows"), layout.get("columns")
    _need(cells and all(type(n) is int and n > 0 for n in (height, width))
          and (height-1)*width < len(cells) <= height*width, where, "行列与实际格数")
    loc = cells[0]["source_locator"]["locator"]
    _need(loc["block"] == 1 and all(r["source_locator"]["locator"] == loc for r in cells),
          where, "每板独立标题及一个纯图块")
    section = locator_text(source, dict(loc, block=0))[0]
    prompt = locator_text(source, loc)[0]
    blocks = markdown_index(section, loc["heading"])[2]
    _need(sum(lang in ("", "text", "plaintext") for _, _, lang in blocks) == 1
          and not re.search(r"待补|待填|\{\{|〔|N2D-RECORD|\[REF:", prompt), where, "提示词缺失或占位")
    lines = re.findall(r"(?m)^第([0-9]+)格[：:][ \t]*(.*)$", prompt)
    images = [line.strip() for _, line in lines]
    _need([i for i, _ in lines] == list(map(str, range(1, len(cells)+1)))
          and all(map(_text, images)) and len(set(images)) == len(cells), where, "实际逐格正文缺漏、重复或错序")
    for i, row in enumerate(cells, 1):
        p = row["payload"]
        _need(type(p.get("cell")) is int and p["cell"] == i and p.get("creates_cut", False) is False,
              where, f"第{i}格定位或越权切镜")
    _need(re.findall(r"([0-9]+)行([0-9]+)列", prompt) == [(str(height),str(width))], where, "版式不一致")
    if production:
        _need(where in loc["heading"] and all(x in prompt for x in (
            "16:9", "#FFFFFF", "纯黑极细线", "从左到右", "从上到下", "无灰洗", "无色彩",
            "无排线阴影", "无渐变", "无泛黄纹理", "无对话框", "无文字", "无数字", "无箭头", "无标签", "无水印")),
            where, "CLEAN_GRID 版式、底色、线条、阅读顺序及禁绘项")
    return dict(path=cells[0]["source_locator"]["path"], heading=loc["heading"],
                revision=cells[0]["version"]["revision"], rows=height, columns=width,
                panels=[r["id"] for r in cells], count=len(cells))


def _source_grid(source, cells, layout, scene):
    """Cover source shots in order. Multiple instants may come from one shot."""
    sid = scene["id"]
    _need(layout.get("revision") == scene["revision"] and layout.get("panels") == [r["id"] for r in cells]
          and "segment_id" not in layout, sid, "源格顺序或场稿修订")
    result = _grid(source, cells, layout, sid, True)
    _source_moments(cells, scene)
    return dict(result, scene_id=sid, shots=len(scene["spans"]))


def _director_check(ok, where, detail, actual, limit, field="panel_coverage"):
    if not ok:
        raise ConfigError("PANEL_DELIVERY_INVALID", f"{where} · {detail}",
                          diagnostic=dict(field=field, actual=actual, limit=limit, evidence=where, reason=detail,
                              requirement_source="storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08-DIRECTOR",
                              required_method="先核同版源镜与有效专项决定，只修受影响的场、页和格，复读原格与邻格。"))


def _source_moments(cells, scene, *, director=False):
    def check(ok, where, detail, actual, limit, field="occurrences"):
        if director:
            _director_check(ok, where, detail, actual, limit, field)
        else:
            _need(ok, where, detail)

    sid = scene["id"]
    expected = {s["shot_ref"]: s for s in scene["spans"]}
    seen, last = {}, {}
    for row in cells:
        p = row["payload"]
        items = p.get("occurrences")
        check("segment_id" not in p and isinstance(items, list) and 1 <= len(items) <= 2,
              row["id"], "源格须定位镜内瞬间", items, "1–2 个源镜瞬间")
        keys, phases = [], []
        for item in items:
            check(isinstance(item, dict), row["id"], "源格瞬间", item, "镜号、时间、相位")
            key, t = item.get("shot_ref"), item.get("key_ms")
            refs = item.get("phase_refs")
            span = expected.get(key) if isinstance(key, str) else None
            valid = (span and type(t) is int and last.get(key, -1) < t < span["end_ms"]
                     and (key not in seen or key == next(reversed(seen))) and isinstance(refs, list) and refs
                     and all(x in span["phase_refs"] for x in refs))
            check(valid, row["id"], "瞬间越界或相位错序", item, span or list(expected))
            keys.append(key)
            phases.extend(refs)
            seen.setdefault(key, []).extend(refs)
            last[key] = t
        check(p["shot_ref"] == keys[0] and p["phase_refs"] == list(dict.fromkeys(phases))
              and p["source_refs"] == [dict(kind="shot", id=k) for k in dict.fromkeys(keys)]
              and (len(items) == 1 or _text(p.get("merge_reason"))), row["id"], "源格引用或合格依据",
              p["source_refs"], keys, "source_refs")
    complete = list(seen) == list(expected) and all(list(dict.fromkeys(seen[k])) == s["phase_refs"]
                                                    for k, s in expected.items())
    check(complete, sid, "漏镜、漏相位或顺序错误", seen, scene["spans"], "phase_refs")


def _production(source, cells, layout, segment):
    sid, spans = segment["id"], segment["spans"]
    _need(layout.get("revision") == segment["revision"] and layout.get("segment_id") == sid
          and layout.get("panels") == [r["id"] for r in cells], sid, "段、版次或格序")
    result = _grid(source, cells, layout, sid, True)
    cursor = 0
    for row in cells:
        p = row["payload"]
        items = p.get("occurrences")
        pos = f"{sid}/{row['id']}"
        _need(p.get("segment_id") == sid and isinstance(items, list) and 1 <= len(items) <= 2,
              pos, "跨段或无源镜出现项")
        expected = spans[cursor:cursor+len(items)]
        _need(all(isinstance(x, dict) and type(x.get("start_ms")) is int and type(x.get("end_ms")) is int
                  for x in items) and items == [{key: span[key] for key in ("shot_ref", "start_ms", "end_ms", "phase_refs")}
                        for span in expected], pos, "镜序、时间或相位与当前段不符")
        shots = [s["shot_ref"] for s in expected]
        phases = list(dict.fromkeys(x for s in expected for x in s["phase_refs"]))
        _need(p["shot_ref"] == shots[0] and p["phase_refs"] == phases
              and p["source_refs"] == [dict(kind="shot", id=x) for x in dict.fromkeys(shots)],
              pos, "源镜、相位与格引用不符")
        if len(items) > 1:
            _need(shots[0].split("-")[0] == shots[1].split("-")[0], pos, "跨场不可合格")
            _need(_text(p.get("merge_reason")) and p["merge_reason"].strip() not in ("凑格", "版式"),
                  pos, "连续两拍合格须注明动作与可见性依据")
        cursor += len(items)
    _need(cursor == len(spans), sid, f"实际覆盖 {cursor}/{len(spans)} 镜")
    return dict(result, segment_id=sid, shots=cursor)


def _story(source, cells, coverage, scene):
    stages = {4: ["建立","触发","转折","结果"],
              6: ["建立","触发","行动","受阻","转折","结果"],
              9: ["空间","建立","触发","行动","对抗","强化","转折","结果","余波"]}
    _need(len(cells) in stages and [r["payload"].get("stage") for r in cells] == stages[len(cells)],
          scene, "剧情格阶段与因果顺序")
    _need(all(any(x["kind"] == "beat" for x in r["payload"]["source_refs"]) for r in cells),
          scene, "剧情格缺节拍")
    return _grid(source, cells, coverage, scene, False)


def panel_delivery(root, boards, plan, duties, rows, decisions):
    """Derive obligations from the unit, never from the files that happen to exist."""
    from production_state import inside
    from production_validation import _scope_ref_key
    from production_records import panel_selection_kind, markdown_index
    owners = {s["shot_id"]: b["payload"]["scene_id"] for b in boards for s in b["payload"]["ordered_shots"]}
    scenes = {b["payload"]["scene_id"]: b for b in boards}
    beats_by_scene = {r["payload"]["scene_id"]: {
        beat.get("id") if isinstance(beat, dict) else beat for beat in r["payload"].get("beats", [])}
        for r in rows if r["kind"] == "storyboard" and r["scope"] == boards[0]["scope"]}
    known_beats = set().union(*beats_by_scene.values())
    required = {sc: [] for sc in scenes}
    active, requested = {}, {}
    summary = dict(production=[], story_deduction=[], exemptions=[], semantic_status="NEEDS_REVIEW")
    for sid, seg in plan["segments"].items():
        choice = duties[sid]
        dec = next(d for d in decisions if d["decision_id"] == choice["decision_id"])
        value = dec["value"]
        selections = value.get("selections", []) if isinstance(value, dict) else []
        _need(isinstance(selections, list) and all(isinstance(s, dict)
              and s.get("selection_kind") in ("production", "story_deduction", "line_art", "action_previs")
              and _scope_ref_key(s.get("scope_refs")) for s in selections), sid, "决定范围")
        for selection in selections:
            if selection["selection_kind"] != "story_deduction":
                continue
            targets = selection["scope_refs"]
            _need(all(x["kind"] == "beat" for x in targets), sid, "点名剧情格必须引用节拍")
            named = {x["id"] for x in targets}
            missing = named - known_beats
            _need(not missing, sid, f"正式场稿缺点名节拍 {sorted(missing)}")
            for sc in scenes:
                if named & beats_by_scene[sc]:
                    requested[sc] = dec
        if choice["production"]:
            required[owners[seg["spans"][0]["shot_ref"]]].append(seg)
            for sc in dict.fromkeys(owners[s["shot_ref"]] for s in seg["spans"]):
                active.setdefault(sc, []).append(dec)
        else:
            summary["exemptions"].append(dict(segment_id=sid, decision_ref=dec["decision_id"],
                basis=[x for x in seg.get("exemptions", []) if x["kind"] == "production"] or "用户关闭"))
    files = {}
    for row in rows:
        if row["kind"] not in ("panel", "panel_coverage") or row["scope"] != boards[0]["scope"]:
            continue
        path = row["source_locator"]["path"]
        scene = path.split("/")[-2]
        kind = panel_selection_kind(path)
        if scene not in scenes:
            _need(any(r["kind"] == "storyboard" and r["scope"] == row["scope"]
                      and r["payload"]["scene_id"] == scene for r in rows), path, "无正式场稿")
            continue
        _need(kind and kind == row["payload"].get("selection_kind"), path, "按类型和场号登记")
        if kind not in ("production", "story_deduction"):
            continue  # local diagnostics and history cannot discharge a sheet
        files.setdefault((scene, kind), []).append(row)
    for scene, board in scenes.items():
        payload = board["payload"]
        enabled = active.get(scene, [])
        if scene in requested:
            enabled = enabled + [requested[scene]]
        story = payload.get("story_deduction")
        needs_story = False
        if enabled:
            _need(isinstance(story, dict) and _text(story.get("reason"))
                  and story.get("trigger") in ("重场","多人互动","点名","纯过渡","空镜","无人转场","非触发"),
                  scene, "逐场登记剧情格触发或豁免依据")
            interaction = any(shot.get("relation") in ("过肩反打","双人同框")
                              and len(set(shot.get("present", []))) >= 2 for shot in payload["ordered_shots"])
            needs_story = interaction or scene in requested or story["trigger"] in ("重场","多人互动","点名")
            if not needs_story:
                summary["exemptions"].append(dict(scene_id=scene, basis=story))
        for kind, due in (("production", required[scene]), ("story_deduction", needs_story)):
            group = files.get((scene, kind), [])
            where = f"{scene}/{kind}"
            _need(bool(group) == bool(due), where, "缺交或超出范围 " + str([s["id"] for s in required[scene]]))
            if not group:
                continue
            declarations = [r for r in group if r["kind"] == "panel_coverage"]
            _need(len(declarations) == 1, where, "每文件一份覆盖声明")
            cover = declarations[0]["payload"]
            cells = [r for r in group if r["kind"] == "panel"]
            source = inside(root, declarations[0]["source_locator"]["path"]).read_bytes().decode("utf-8")
            _need(any(cover["decision_ref"] == d["decision_id"] and cover["basis"] == d["value"].get("basis")
                      for d in enabled), where, "决定或依据失效")
            if kind == "story_deduction":
                named = {x["id"] for d in enabled for s in d["value"]["selections"]
                         if s["selection_kind"] == kind for x in s["scope_refs"] if x["kind"] == "beat"}
                declared = {x["id"] for x in cover["scope_refs"] if x["kind"] == "beat"}
                local = beats_by_scene[scene]
                _need(named & local <= declared and declared and declared <= local, scene, "点名节拍未覆盖")
                summary["story_deduction"].append(dict(_story(source, cells, cover, scene), scene_id=scene))
                continue
            layouts = [cover.get("source_grid")] if plan.get("source_only") else cover.get("segments")
            shots = dict.fromkeys(span["shot_ref"] for seg in due for span in seg["spans"])
            _need(cover["scope_refs"] == [dict(kind="shot", id=s) for s in shots]
                  and isinstance(layouts, list) and len(layouts) == len(due), where, "应交段或完整镜序不符")
            # Check the physical order too. An old sheet left outside the
            # registered locators is still visible to a human reader.
            _, titles, blocks = markdown_index(source, where)
            actual = [next((h for n, _, h in reversed(titles) if n < start), "")
                      for start, _, lang in blocks if lang in ("", "text", "plaintext")]
            _need(len(actual) == len(due), where, "正文板数不符或有未登记块")
            offset, headings = 0, set()
            for seg, layout, heading in zip(due, layouts, actual):
                sid = seg["id"]
                _need(isinstance(layout, dict) and isinstance(layout.get("panels"), list)
                      and layout.get("decision_ref") == duties[sid]["decision_id"], sid, "段决定与布局")
                end = offset + len(layout["panels"])
                validate = _source_grid if plan.get("source_only") else _production
                entry = validate(source, cells[offset:end], layout, seg)
                _need(entry["heading"] == heading and heading not in headings, sid, "跨段共板或正文错序")
                headings.add(entry["heading"])
                summary["production"].append(entry)
                offset = end
            _need(offset == len(cells), where, "额外格")
    return summary


def _check_extra(cells, selection, scene):
    refs = selection["scope_refs"]
    kind = selection["selection_kind"]
    shots = {s["shot_ref"]: s for s in scene["spans"]}
    seen = []
    last = {}
    for row in cells:
        p = row["payload"]
        shot = shots.get(p["shot_ref"])
        targets = p["source_refs"]
        _director_check(shot and targets and all(ref in refs for ref in targets)
              and all(x in shot["phase_refs"] for x in p["phase_refs"]), row["id"], "专项越出所选范围",
                        targets, refs)
        seen.extend(targets)
        if kind == "line_art":
            _director_check(targets == [dict(kind="shot", id=p["shot_ref"])], row["id"], "线稿投影镜不符",
                            targets, p["shot_ref"])
        if kind == "action_previs":
            span = selection.get("interval", shot)
            t = p.get("key_ms")
            _director_check([ref["id"] for ref in targets] == p["phase_refs"]
                            and span["shot_ref"] == p["shot_ref"] and type(t) is int
                            and last.get(p["shot_ref"], -1) < t
                            and span["start_ms"] <= t < span["end_ms"] <= shot["end_ms"], row["id"], "动作相位或区间不符",
                            dict(key_ms=t, phase_refs=p["phase_refs"]), span, "key_ms")
            last[p["shot_ref"]] = t
    _director_check(all(ref in seen for ref in refs), scene["id"], "漏交专项范围",
                    seen, refs)


def director_delivery(root, data, state, rows, boards, plan, unit):
    """Read paired scene attachments against the current text, never a P12 plan."""
    from production_decisions import storyboard_extras
    from production_records import digest, panel_selection_kind
    from production_state import inside
    scope = boards[0]["scope"]
    wl = scope["workline"]
    _director_check(plan.get("source_only"), unit, "人工预演必须查导演源镜",
                    plan.get("source_only"), True)
    groups = {}
    for row in rows:
        if row["scope"] != scope or row["kind"] not in ("panel", "panel_coverage"):
            continue
        path = row["source_locator"]["path"]
        scene = path.split("/")[-2]
        kind = panel_selection_kind(path)
        if scene in plan["segments"] and kind not in ("manual_previs", "production"):
            groups.setdefault(scene, {}).setdefault(kind, []).append(row)
    manifest = {}
    for board in boards:
        scene = board["payload"]["scene_id"]
        source = plan["segments"][scene]
        revision = source["revision"]
        choice = storyboard_extras(data, state, wl, unit, scene)
        grant = next(iter(choice["grants"]), {})
        selected = grant.get("selections", {})
        files = groups.get(scene, {})
        due = {"director_previs", *selected}
        _director_check(set(files) == due, scene, f"应交 {sorted(due)}，实交 {sorted(files)}",
                        sorted(files), sorted(due), "selection_kind")
        manifest[scene] = {}
        for kind, group in files.items():
            where = f"{scene}｜{kind}"
            declarations = [r for r in group if r["kind"] == "panel_coverage"]
            cells = [r for r in group if r["kind"] == "panel"]
            _director_check(len(declarations) == 1 and cells, where, "每类一份非空附件与覆盖声明",
                            [len(declarations), len(cells)], "1 声明且至少 1 格")
            record = declarations[0]
            cover = record["payload"]
            path = record["source_locator"]["path"]
            raw = inside(root, path).read_bytes()
            _director_check(record["version"] == dict(revision=revision, sha256=digest(raw))
                  and all(r["version"] == record["version"] and r["source_locator"]["path"] == path
                          for r in cells), where, "源稿、附件版次或摘要不符",
                        record["version"], dict(revision=revision, sha256=digest(raw)), "version")
            ratios = cover.get("page_ratios", {})
            _director_check(isinstance(ratios, dict) and all(isinstance(k, str) and k.isascii() and k.isdigit()
                  and len(k) <= len(str(len(cells))) and not k.startswith("0") for k in ratios), where, "画布页号",
                        ratios, "正整数页号")
            pages = read_panel_pages(raw.decode("utf-8"), cover, cells, scene=scene, kind=kind,
                                     revision=revision, frame_ratio=data["production_spec"].get("aspect_ratio"),
                                     canvas_ratio=cover.get("canvas_ratio"),
                                     workline_ratio=cover.get("workline_ratio"),
                                     page_ratios={int(k): v for k, v in ratios.items()})
            _director_check(record["source_locator"]["locator"] == cover["pages"][0]["locator"],
                            where, "首块定位", record["source_locator"]["locator"], cover["pages"][0]["locator"])
            for row in cells:
                payload = row["payload"]
                _director_check(payload.get("creates_cut") is False, row["id"], "不得新增切点",
                                payload.get("creates_cut"), False, "creates_cut")
                uses = payload.get("uses", [])
                bound = any(ref.get("scope") == scope and ref.get("record_id") == board["id"]
                            and ref.get("artifact_id") == board["source_locator"]["artifact_id"]
                            and ref.get("revision") == revision for ref in uses)
                _director_check(bound, row["id"], "缺少同版场稿 Ref", uses, board["id"], "uses")
            if kind == "director_previs":
                _director_check(cover["basis"] == "default" and "decision_ref" not in cover
                                and cover["scope_refs"] == [dict(kind="shot", id=s["shot_ref"]) for s in source["spans"]],
                                where, "默认人工预演按场覆盖完整镜序",
                                cover["scope_refs"], [s["shot_ref"] for s in source["spans"]])
                beats = [b["id"] if isinstance(b, dict) else b for b in board["payload"].get("beats", [])]
                for row in cells:
                    p = row["payload"]
                    _director_check(_text(p.get("purpose")), row["id"], "缺选格理由",
                                    p.get("purpose"), "有效理由", "purpose")
                    _director_check(_text(p.get("beat_ref")) and p["beat_ref"] in beats,
                                    row["id"], "核同场节拍", p.get("beat_ref"), beats, "beat_ref")
                _source_moments(cells, source, director=True)
            else:
                _director_check(cover["basis"] == "user_confirmed" and cover.get("decision_ref") in grant["decision_refs"][kind]
                                and cover["scope_refs"] == selected[kind]["scope_refs"], where, "专项决定或范围不符",
                                [cover.get("decision_ref"), cover["scope_refs"]], [grant["decision_refs"][kind], selected[kind]["scope_refs"]])
                _check_extra(cells, selected[kind], source)
            manifest[scene][kind] = dict(panels=[r["id"] for r in cells], pages=len(pages), revision=revision)
    return manifest


def registered_grid(root, project, state, rows, row):
    from production_decisions import board_duties
    from production_records import plan_boards
    from production_validation import board_plan, require_entries
    kind = row["payload"].get("selection_kind")
    from production_decisions import director_contract
    if director_contract(project):
        if kind in ("production", "manual_previs"):
            return dict(status="HISTORY_ONLY")
        scene = row["source_locator"]["path"].split("/")[-2]
        unit, boards = plan_boards(rows, row["scope"], scene)
        _, plan = board_plan(project, state, rows, boards[0])
        require_entries(plan)
        return director_delivery(root, project, state, rows, boards, plan, unit)
    if kind == "manual_previs":
        return dict(status="HISTORY_ONLY")
    if kind not in ("production", "story_deduction"):
        return dict(status="DIAGNOSTIC_ONLY")
    scene = row["source_locator"]["path"].split("/")[-2]
    unit, boards = plan_boards(rows, row["scope"], scene)
    wl = row["scope"]["workline"]
    if not any(d["key"] == "storyboard_artifact" for d in state.get("decisions", [])):
        if any("source_grid" in r["payload"] or "segment_id" in r["payload"] or "segments" in r["payload"] for r in rows
               if r["source_locator"]["path"] == row["source_locator"]["path"]):
            raise ConfigError("BOARD_SCOPE_PENDING", "正式交付缺当前决定")
        return dict(status="NEEDS_DECISION")
    _, plan = board_plan(project, state, rows, boards[0])
    require_entries(plan)
    duties = {sid: board_duties(project, state, wl, unit, seg, boards)
              for sid, seg in plan["segments"].items()}
    summary = panel_delivery(root, boards, plan, duties, rows, state["decisions"])
    _need(any(row["id"] in item["panels"] for item in summary[kind]), row["id"], "未列入交付")
    return summary

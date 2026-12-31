"""Rebuildable, read-only production views. Only paired sources provide evidence."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import quote

from production_project import records, asset_index, build_refs, _pair_rows, _unit_of, shared_with
from production_records import locator_text, workline
from production_state import ConfigError, checked_state, inside, load_config, read_json, read_script

HOME = "00_全剧资产索引.md"
SEAMS = "01_接缝素材单.md"
NAV = "00_制作导航.md"
WIRE = "01_素材接线单.md"
FORMAT = 1


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def field(value):
    if not isinstance(value, str) or not re.fullmatch(r"[\w-][\w.-]*", value):
        raise ConfigError("INVALID_VIEW_KEY", str(value))
    return value


def key(row):
    return {**row["scope"], **{k: row["source_locator"][k] for k in ("artifact_id", "record_id")},
            "revision": row["version"]["revision"]}


def snapshot(config, root, data, state, wl):
    files = [Path(config), inside(root, data["state_file"])]
    for a in state["artifacts"]:
        if a["workline"] == wl or wl in shared_with(a):
            files.extend(inside(root, a[k]) for k in ("path", "record_path"))
    return [read_script(root, data)["sha256"]] + [sha(p.read_bytes()) if p.is_file() else None for p in files]


def sources(config, root, data, state, wl):
    """Isolate a damaged pair for browsing only. Never use reduced evidence for approval."""
    try:
        return records(config, wl)[2:]
    except ConfigError as failure:
        if failure.code not in ("SOURCE_MISSING", "ARTIFACT_DIGEST_MISMATCH", "INVALID_LOCATOR", "EMPTY_PROMPT"):
            raise
        checked_state(data, state)
        if data["scope"].get("workline") not in (None, wl):
            raise ConfigError("PROJECT_SCOPE_MISMATCH", wl)
        rows, errors = [], []
        for a in state["artifacts"]:
            if a["workline"] != wl or a["kind"] == "professional_review":
                continue
            try:
                group = list(_pair_rows(root, data, wl, a))
            except ConfigError as exc:
                errors.append(dict(code=exc.code, artifact_id=a["artifact_id"], path=a["record_path"]))
                continue
            if not any(r["kind"] == "reference_plan" for r in group):
                rows.extend(group)
        if not errors:
            raise
        ids = {r["id"] for r in rows}
        if len(ids) != len(rows):
            raise ConfigError("DUPLICATE_RECORD", wl)
        bad = {e["artifact_id"] for e in errors}
        for r in rows:
            if r["kind"] == "image_target":
                for ref in build_refs(r):
                    if ref["artifact_id"] in bad:
                        errors.append(dict(code="ASSET_SOURCE_UNVERIFIED", id=r["id"], ref=ref))
        for r in rows:
            if r["kind"] == "inventory":
                figures = r["payload"]["image_figures"]
                for f in figures[:]:
                    if f["state"] == "active" and f["image_target_ref"]["record_id"] not in ids:
                        errors.append(dict(code="TARGET_MISSING", figure_number=f["figure_number"],
                                           ref=f["image_target_ref"]))
                        figures.remove(f)
        return rows, errors


def card(t):
    page = t["image_target_ref"].get("page")
    name = field(t["id"]) + (f"-{field(str(page))}" if page is not None else "") + ".md"
    kind = t.get("template_id")
    if kind == "WHITE-BLOCK" or t["kind"] in ("panel", "reference_plan", "trajectory_prompt"):
        unit = (t["first_use"] or {}).get("unit") or t["first_planned_unit"]
        if unit:
            category = "站位" if kind == "WHITE-BLOCK" or t["kind"] == "trajectory_prompt" else "生产板"
            return f"分集/{field(unit)}/资产卡/{category}/{name}"
        return None
    category = {"scenes": "场景", "props": "道具", "white-blocks": "空镜",
                "static-vfx": "静态特效"}.get(t["category"])
    if not category:
        category = "角色/" + field(t.get("identity_id") or t["asset_id"])
    return f"资产卡/{category}/{name}"


def endpoint(board, seg, side):
    p = board["payload"]
    i = 0 if side == "entry" else -1
    if not seg.get("ordered_spans") or not seg.get("unit_interval"):
        return None
    span = seg["ordered_spans"][i]
    shot = next((s for s in p["ordered_shots"] if s["shot_id"] == span["shot_ref"]), None)
    if not shot or not span.get("phase_refs") or not seg.get(side) or not p.get("director_revision"):
        return None
    phase = span["phase_refs"][i]
    if phase not in shot["phase_ids"]:
        return None
    return dict(segment=seg["id"], revision=p["director_revision"], scene=p["scene_id"],
                shot=span["shot_ref"], phase=phase, shot_ms=span["start_ms" if i == 0 else "end_ms"],
                unit_ms=seg["unit_interval"][i], source_refs=[key(board)], side=side)


def adjacent(units, plans, diagnostics):
    seams = []
    last = None
    for unit in units:
        uid = unit["id"]
        ordered = sorted(plans.get(uid, []), key=lambda pair: pair[1]["order"])
        unit["segments"] = [s["id"] for _, s in ordered]
        if not ordered:
            if last or unit["registered"]:
                diagnostics.append(dict(code="OPEN_DIRECTOR_BOUNDARY", unit=uid))
            last = None
            continue
        for board, seg in ordered:
            right = endpoint(board, seg, "entry")
            left = endpoint(board, seg, "exit")
            if not (right and left):
                diagnostics.append(dict(code="MISSING_SEGMENT_ENDPOINT", unit=uid, source_refs=[key(board)]))
                last = None
                continue
            right["unit"] = left["unit"] = uid
            cross = last and last[0]["unit"] != uid
            if last:
                prev, order = last
                linked = (seg["order"] == 1 and right["unit_ms"] == 0 and not unit["gaps"] if cross else
                          seg["order"] == order + 1 and seg["handoff"]["from_segment"] == prev["segment"]
                          and prev["unit_ms"] == right["unit_ms"] and prev["revision"] == right["revision"])
                if linked:
                    seams.append(dict(layer="director_candidate", left=prev, right=right,
                                      status="unverified", owner=uid, mode="跨集" if cross else seg["handoff"]["mode"],
                                      source_refs=prev["source_refs"] + right["source_refs"]))
                else:
                    diagnostics.append(dict(code="OPEN_DIRECTOR_BOUNDARY", unit=uid, segment=seg["id"]))
            elif seg["order"] != 1:
                diagnostics.append(dict(code="OPEN_DIRECTOR_BOUNDARY", unit=uid, segment=seg["id"]))
            last = (left, seg["order"])
        if unit["scenes"] and unit["scenes"][-1] in unit["gaps"]:
            diagnostics.append(dict(code="OPEN_DIRECTOR_BOUNDARY", unit=uid))
            last = None
    return seams


def project(data, root, state, wl, rows, diagnostics, digest):
    from audit_contract import catalog
    roster, grant = catalog(data, state, wl)
    local = [r for r in rows if r["scope"]["workline"] == wl]
    inventory = next((r for r in local if r["kind"] == "inventory"), None)
    if not inventory:
        raise ConfigError("INVENTORY_REQUIRED", wl)
    lookup = asset_index(data, root, wl, rows, diagnostics)
    coverage = lookup["coverage"]
    if set(coverage["registered"]) - roster.keys():
        raise ConfigError("DELIVERY_SCOPE_MISMATCH", wl)
    source_rows, targets, usages, units, plans, blocks = [], [], [], [], {}, {}
    by_id = {r["id"]: r for r in local}
    for row in sorted(rows, key=lambda r: (r["scope"]["workline"], r["source_locator"]["path"], r["id"])):
        source_rows.append(dict(**key(row), kind=row["kind"], locator=row["source_locator"],
                                sha256=row["version"]["sha256"], record_sha256=row["record_sha256"]))
    invalid_blocks = set()
    for t in lookup["records"]:
        loc = t["source_locator"]["locator"]
        if t["kind"] == "image_target" and (not loc["heading"].startswith(f"图{t['figure_number']}｜") or loc["block"] != 1):
            invalid_blocks.add(t["figure_number"])
    for t in lookup["records"]:
        n = t["figure_number"]
        ref = key(by_id[t["id"]])
        t["source_refs"] = [ref, key(inventory)] + t.get("source_refs", [])
        t["card"] = card(t)
        if t["card"]:
            t["card"] = f"查阅/{wl}/" + t["card"]
        if not t["card"]:
            diagnostics.append(dict(code="CARD_UNIT_UNKNOWN", figure_number=n, source_refs=[ref]))
        loc = t["source_locator"]
        t["title"] = loc["locator"]["heading"]
        if t["kind"] == "image_target":
            if n in invalid_blocks or invalid_blocks.intersection(t["sources"]):
                diagnostics.append(dict(code="TARGET_BLOCK_MISMATCH", figure_number=n, source_refs=[ref]))
            elif not t["issues"]:
                text, line = locator_text(inside(root, loc["path"]).read_text(encoding="utf8"), loc["locator"])
                if line == loc["line"]:
                    blocks[n] = text
                    t["block_sha256"] = sha(text.encode())
        t["copyable"] = n in blocks
        for relation, ids in (("candidate", t["candidates"]), ("declared", t["declared"])):
            usages.extend(dict(figure_number=n, unit=u, relation=relation, source_refs=[ref]) for u in ids)
        for use in t.pop("usages"):
            owner = by_id[use["source"]["record_id"]]
            usages.append(dict(use, figure_number=n, source_refs=[ref, key(owner)]))
        targets.append(t)
    targets.extend(dict(t, source_refs=[key(inventory)]) for t in lookup["retired"])
    for pos, (uid, entry) in enumerate(roster.items(), 1):
        registered = uid in coverage["registered"]
        scoped = [r for r in local if _unit_of(r, roster) == uid]
        scenes = [p["id"] for p in entry.get("parts", []) if p["kind"] == "scene"]
        boards = [r for r in scoped if r["kind"] == "storyboard"]
        boards.sort(key=lambda r: (scenes.index(r["payload"]["scene_id"]) if r["payload"]["scene_id"] in scenes
                                   else len(scenes), r["id"]))
        gaps = [s for s in scenes if not any(b["payload"]["scene_id"] == s for b in boards)]
        u = dict(id=uid, order=pos, title=entry.get("title", ""), scenes=scenes, registered=registered,
                 gaps=gaps, boards=[], counts=coverage["by_unit"].get(uid, {}),
                 source_refs=[key(r) for r in scoped if r["kind"] != "panel"])
        if registered:
            u.update(navigation=f"查阅/{wl}/分集/{uid}/{NAV}", wiring=f"查阅/{wl}/分集/{uid}/{WIRE}")
            if gaps or not boards:
                diagnostics.append(dict(code="INCOMPLETE_STORYBOARD", unit=uid, scenes=gaps))
        for row in boards:
            p = row["payload"]
            shots = p["ordered_shots"]
            u["boards"].append(dict(scene=p["scene_id"], shots=[s["shot_id"] for s in shots],
                                    speech=sum(len(s.get("speech", [])) for s in shots), source_refs=[key(row)]))
            plans.setdefault(uid, []).extend((row, s) for s in p.get("director_segments", []))
        units.append(u)
    seams = adjacent(units, plans, diagnostics)
    for d in diagnostics:
        owner = by_id.get(d.get("id"))
        if not owner and isinstance(d.get("source"), str):
            owner = by_id.get(d["source"])
        target = next((t for t in targets if t["figure_number"] == d.get("figure_number")), None)
        anchors = [key(owner)] if owner else []
        if target:
            anchors.extend(target["source_refs"][:1])
        d.setdefault("source_refs", anchors)
        d.setdefault("owner", "P11" if "unit" in d or "SEGMENT" in d["code"] else "登记与资产")
    order = {u["id"]: u["order"] for u in units}
    usages.sort(key=lambda x: (order.get(x.get("unit"), len(order)+1), x.get("scene") or "", x.get("shot") or "",
                               x["figure_number"], x["relation"]))
    index = dict(format_version=FORMAT, generator_version="1.0", scope=lookup["scope"], input_sha256=digest,
                 authorization=grant["decision_id"], script=state["script_input"]["revision"], phases=state["phases"], sources=source_rows, targets=targets,
                 units=units, usages=usages, seams=seams, diagnostics=diagnostics)
    for row in targets + usages:
        for k in [k for k, v in row.items() if v is None]:
            del row[k]
    return index, blocks


def clean(value):
    return re.sub(r"([\\`*<>\[\]|])", r"\\\1", str(value).replace("\n", " "))


def join(items):
    return "、".join(str(i) for i in items if i) or "—"


def where(use):
    return " / ".join(str(use[k]) for k in ("unit", "scene", "shot", "phase") if use.get(k))


def purpose(t):
    return clean(join(t["reference_roles"])) if t["reference_roles"] else "用途待核"


def limit(t):
    if t.get("restriction") == "SOURCE_ONLY":
        return "仅作来源，禁止直接投喂"
    if t.get("template_id") == "WHITE-BLOCK":
        return "只控入口位置、朝向与遮挡，不控材质、终态与运动"
    return "仅限登记用途，不授权其他状态或实际挂载"


def reason(d):
    return {"WHITE_BLOCK_ENTRY_STATE_MISMATCH": "入口人物、持物或姿态不符，复核动作前态",
            "WHITE_BLOCK_GEOMETRY_MISMATCH": "入口几何不符，复核地标和空间版本",
            "ASSET_DECLARATION_CONFLICT": "分镜引用超出使用声明，核对两侧原件",
            "OPEN_DIRECTOR_BOUNDARY": "相邻端未齐，接缝未核",
            "INCOMPLETE_STORYBOARD": "分镜缺件，回查场次登记"}.get(d["code"], clean(d["code"]))


def render(index, blocks, rows, root, base):
    """Render from one snapshot. Paths in the index stay relative to the production root."""
    files, links = {}, []
    wl = index["scope"]["workline"]
    by_id = {r["id"]: r for r in rows if r["scope"]["workline"] == wl}
    figures = {t["figure_number"]: t for t in index["targets"] if t["state"] == "active"}
    units = {u["id"]: u for u in index["units"] if u["registered"]}
    seams = index["seams"]
    labels = dict(direct="指定", indirect="支撑", declared="声明", candidate="候选",
                  execution="执行引用", mounted="已核挂载")

    def link(label, dest, anchor=""):
        if isinstance(dest, str):
            dest = dest.removeprefix(f"查阅/{wl}/")
            links.append((dest, anchor))
            dest = base / dest
        if not dest.is_relative_to(base) and not dest.is_file():
            raise ConfigError("VIEW_LINK_MISSING", str(dest))
        path = Path(os.path.relpath(dest, (base / page).parent)).as_posix()
        return f"[{clean(label)}]({quote(path, safe='/.-_')}"+ (f"#{anchor}" if anchor else "") + ")"

    def source(loc, label="原文"):
        return link(label, inside(root, loc["path"]), "L" + str(loc["line"]))

    def fig(n, full=False):
        t = figures[n]
        label = t["title"] if full else f"图{n}"
        return link(label, t["card"]) if t.get("card") else clean(label)

    def save(lines):
        if page in files:
            raise ConfigError("DUPLICATE_VIEW", page)
        footer = [link("全剧索引", HOME), link("接缝单", SEAMS), link("机器索引", "index.json")]
        lines.insert(1, " · ".join(footer) + "\n\n> 只读快照 · " + wl + " · 离线未比对 · 不作签收依据  \n> 输入 " + index["input_sha256"])
        files[page] = ("\n\n".join(lines) + "\n").encode()

    def table(columns, body):
        return "\n".join([" | ".join(columns), " | ".join(["---"]*len(columns))] +
                         [" | ".join(map(str, row)) for row in body])

    def navigation(uid):
        return link(uid, units[uid]["navigation"]) if uid in units else uid

    def refs(t):
        return join(fig(n) for n in t["sources"]) if t["sources"] else "独立来源" if not t["issues"] else "来源待核"

    def uses(n):
        return [u for u in index["usages"] if u["figure_number"] == n and u["relation"] not in ("candidate", "declared")]

    def notices(uid=None):
        items = []
        for d in index["diagnostics"]:
            if uid and d.get("unit") not in (None, uid):
                continue
            n = d.get("figure_number")
            title = fig(n) if n in figures else clean(d.get("artifact_id", f"图{n}" if n else ""))
            items.append(f"- {title} {clean(where(d))} · {reason(d)} · 交{d['owner']}复核")
        return "\n".join(items) or "未检出登记差异，仍须核实实际素材。"

    stages = {"pending": "未开始", "in_progress": "进行中", "accepted": "已验收", "planned": "计划"}
    page = HOME
    names = {"scenes": "场景", "props": "道具", "static-vfx": "静态特效", "white-blocks": "白模"}
    lines = ["# 全剧资产索引", f"授权 {len(index['units'])} 集 · 盘点登记 {len(units)} 集 · "
             f"资产 {len({t['asset_id'] for t in figures.values() if t['asset_id']})} 项 · 当前目标 {len(figures)} 个",
             "## 待核与缺件", notices(), "## 分集查阅"]
    lines.append(table(["集次", "标题", "登记", "候选", "声明", "指定", "支撑", "挂载"],
                       [(navigation(u["id"]), clean(u["title"]), "已登记" if u["registered"] else "未登记",
                         *(u["counts"].get(k, "—") for k in ("candidates", "declared", "direct", "indirect", "mounted")))
                        for u in index["units"]]))
    lines += ["## 按图号查阅", "指定和支撑可能重叠。未登记集不计为零需求。"]
    body = []
    for n, t in figures.items():
        relation = sorted({u["unit"] + " " + labels[u["relation"]] for u in uses(n) if u.get("unit")})
        body.append((fig(n, True), clean(t.get("lookup_code", t["id"])), names.get(t["category"], "生产板" if t["kind"] == "panel" else "角色"),
                     clean(stages.get(t.get("status"), t.get("status") or "待核")) if t["copyable"] else "待核",
                     clean(where(t["first_use"])) if t.get("first_use") else "未引用",
                     t.get("first_planned_unit") or "—", refs(t), join(relation), source(t["source_locator"])))
    lines.append(table(["目标", "查找键", "类别", "状态", "首次引用", "计划首集", "来源", "分集用途", "回查"], body))
    for t in index["targets"]:
        if t["state"] != "active":
            lines.append(f"图{t['figure_number']} · 已停用 · {clean(t.get('lookup_code',''))}")
    save(lines)

    for n, t in figures.items():
        if not t.get("card"):
            continue
        page = t["card"].removeprefix(f"查阅/{wl}/")
        loc = t["source_locator"]
        lines = ["# " + clean(t["title"]), f"{clean(t['id'])} · {clean(t.get('identity_id') or t.get('asset_id') or '')} · "
                 f"版本 {clean(t['version']['revision'])} · {clean(t.get('status') or '待核')}",
                 source(loc, f"正文第{loc['line']}行") + " · " + link("登记记录", inside(root, loc["record_path"])),
                 "来源 " + refs(t) + "　派生 " + join(fig(i) for i, x in figures.items() if n in x["sources"]),
                 "用途 " + purpose(t), "限制 " + limit(t), "声明集 " + join(navigation(uid) for uid in t["declared"])]
        if n in blocks:
            fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", blocks[n])), default=0))
            lines += ["## 出图提示词原块", fence + "text\n" + blocks[n] + "\n" + fence]
        else:
            lines.append("**待核，禁止复制**　" + ("。".join(map(reason, t["issues"])) or "来源、正文块或授权未核齐，回原件复查。"))
        lines.append("## 使用位置")
        if not uses(n):
            lines.append("未引用")
        for use in uses(n):
            uid = use.get("unit")
            entry = link("接线", units[uid]["wiring"], f"fig-{n}") if uid in units else "未定位"
            lines.append(f"- {labels[use['relation']]} · {source(use['source'], where(use))} · {entry} · "
                         + " → ".join(fig(x) for x in use["chain"]))
        save(lines)

    page = SEAMS
    lines = ["# 接缝素材单", f"导演规划 {sum(len(u['segments']) for u in units.values())} 段 · 候选 {len(seams)} 对。"
             "仅列导演证据，执行、媒体和声桥均未核。缺端不补造。", notices()]
    for number, seam in enumerate(seams, 1):
        lines.append(f'<a id="seam-{number}"></a>\n\n## {number} · {clean(seam["mode"])} · {seam["left"]["shot"]} → {seam["right"]["shot"]}')
        for side, label in (("left", "交出"), ("right", "接入")):
            node = seam[side]
            row = by_id[node["source_refs"][0]["record_id"]]
            p = row["payload"]
            s = next(s for s in p["director_segments"] if s["id"] == node["segment"])
            shot = next(v for v in p["ordered_shots"] if v["shot_id"] == node["shot"])
            wiring = link("本场接线", units[node["unit"]]["wiring"], "scene-" + node["scene"])
            loc = row["source_locator"]
            text, line = locator_text(inside(root, loc["path"]).read_text(encoding="utf8"), shot["locator"])
            lines.append(f"### {label} · {navigation(node['unit'])} / {node['segment']} · {wiring}")
            span_links = [source(dict(loc, line=locator_text(inside(root, loc["path"]).read_text(encoding="utf8"), x["locator"])[1]), x["shot_id"])
                          for x in p["ordered_shots"] if any(z["shot_ref"] == x["shot_id"] for z in s["ordered_spans"])]
            lines.append("段内回查 " + join(span_links))
            lines.append(source(dict(loc, line=line), node["phase"]) + f" · 集内 {node['unit_ms']} ms · 镜内 {node['shot_ms']} ms · "
                         + ("已核导演版本" if row.get("verified_director_revision") == node["revision"] else "导演候选，未核冻结"))
            point = s[node["side"]]
            scene_ref = point.get("scene_ref", {}).get("record_id")
            location = [fig(n, True) for n, t in figures.items() if t["id"] == scene_ref]
            for instance in point.get("instances", {}).values():
                prop = instance.get("prop_ref", {}).get("record_id")
                location.extend(fig(n, True) for n, t in figures.items() if t["id"] == prop)
            lines.append("空间与持物 " + join(location))
            review = s.get("review", {})
            lines.append(clean(join([review.get("interface" if side == "left" else "inherit"),
                                     shot.get("cut_basis") if side == "left" else review.get("change"), review.get("risk")])))
            lines.extend(clean(x) for x in text.splitlines() if x.startswith(("调度：", "光影：", "声音：", "表演与动作：", "剪辑：")))
        lines.append("复核所需素材、出入点和声桥依据，缺证退两端分镜复核。")
    save(lines)

    for uid, u in units.items():
        page = u["navigation"].removeprefix(f"查阅/{wl}/")
        lines = [f"# {uid} · {clean(u['title'])}", link("素材接线单", u["wiring"]),
                 " · ".join(f"{x['phase']} {stages.get(x['lifecycle'], x['lifecycle'])}" for x in index["phases"]),
                 f"{len(u['boards'])} 场 · {sum(len(b['shots']) for b in u['boards'])} 镜 · "
                 f"{sum(b['speech'] for b in u['boards'])} 次发言 · {len(u['segments'])} 个导演规划段",
                 "缺场 " + join(u["gaps"]), notices(uid)]
        for b in u["boards"]:
            row = by_id[b["source_refs"][0]["record_id"]]
            loc = row["source_locator"]
            lines.append("## " + source(loc, loc["locator"]["heading"]) + " · " +
                         link("接线", u["wiring"], "scene-" + b["scene"]))
            text = inside(root, loc["path"]).read_text(encoding="utf8")
            for shot in row["payload"]["ordered_shots"]:
                _, line = locator_text(text, shot["locator"])
                lines.append("- " + source(dict(loc, line=line), shot["shot_id"]) + " · " +
                             clean(join(shot.get("present", []))) + " · " + clean(shot.get("cut_basis", "")) +
                             " · 发言 " + clean(join(x.get("speaker") for x in shot.get("speech", []))))
            attachments = [r for r in by_id.values() if r["kind"] == "panel_coverage"
                           and any(x["record_id"] == row["id"] for x in r["payload"]["uses"])]
            lines.append("预演附件 " + join(source(r["source_locator"], r["payload"]["selection_kind"]) for r in attachments))
        lines += ["## 前置声音资料", join(source(r["source_locator"], r["source_locator"]["locator"]["heading"])
                                      for r in by_id.values() if r["kind"] in ("voice_profile", "soundscape"))]
        lines.append("## 相邻接缝")
        lines.extend("- " + link(s["left"]["shot"] + " → " + s["right"]["shot"], SEAMS, f"seam-{i}")
                     for i, s in enumerate(seams, 1) if uid in (s["left"]["unit"], s["right"]["unit"]))
        save(lines)

        page = u["wiring"].removeprefix(f"查阅/{wl}/")
        items = [x for x in index["usages"] if x.get("unit") == uid]
        plans = [x for x in items if x["relation"] in ("execution", "mounted")]
        lines = ["# " + uid + " · 素材接线单", navigation(uid),
                 "未形成执行接线" if not plans else "仅列已登记执行引用，实际绑定须核挂载凭据。",
                 "## P10 共享候选", join(fig(x["figure_number"]) for x in items if x["relation"] == "candidate"),
                 "## P10 使用声明", join(fig(x["figure_number"]) for x in items if x["relation"] == "declared"),
                 "## 待核、排除与缺件", notices(uid)]
        for b in u["boards"]:
            scene = b["scene"]
            lines.append(f'<a id="scene-{scene}"></a>\n\n## P11 · {scene}')
            for rel in ("direct", "indirect"):
                lines.append("### " + labels[rel])
                lines.extend("- " + fig(x["figure_number"], True) + " · " + source(x["source"], where(x)) +
                             " · " + " → ".join(fig(i) for i in x["chain"])
                             for x in items if x["relation"] == rel and x.get("scene") == scene)
        lines.append("## 用途与限制")
        lines.append("已指定图仍需核对成图、版本与选用许可。仅有支撑关系的图不得当作本场已选素材。")
        for n in sorted({x["figure_number"] for x in items if x["relation"] not in ("candidate", "declared")}):
            t = figures[n]
            lines.append(f'<a id="fig-{n}"></a>\n\n' + fig(n, True) + " · " + purpose(t) + " · " + limit(t))
        for x in plans:
            lines.append(fig(x["figure_number"]) + " · " + labels[x["relation"]] + " · " + source(x["source"]))
        save(lines)

    for dest, fragment in links:
        if dest != "index.json" and (dest not in files or fragment and f'id="{fragment}"'.encode() not in files[dest]):
            raise ConfigError("VIEW_LINK_MISSING", dest)
    return files


def inspect_tree(base, files, scope):
    """Only unchanged, previously listed files can be replaced or retired."""
    if not base.exists():
        return {}, {}
    if not base.is_dir():
        raise ConfigError("VIEW_PATH_COLLISION", base.name)
    actual = {}
    for item in base.rglob("*"):
        if item.is_symlink() or not (item.is_file() or item.is_dir()):
            raise ConfigError("UNSAFE_VIEW_PATH", item.name)
        if item.is_file():
            actual[item.relative_to(base).as_posix()] = sha(item.read_bytes())
    owned = {}
    if "index.json" in actual:
        existing = read_json(base / "index.json")
        if not isinstance(existing, dict) or existing.get("format_version") != FORMAT or existing.get("scope") != scope:
            raise ConfigError("INCOMPATIBLE_VIEW", "从正式文件重建到空目录")
        seal = existing.pop("index_sha256", None)
        if seal != sha(encode(existing)):
            raise ConfigError("VIEW_INDEX_EDITED", "index.json")
        owned = dict(existing["generated"], **{"index.json": actual["index.json"]})
    for name, checksum in actual.items():
        if name in owned and checksum != owned[name]:
            raise ConfigError("VIEW_EDITED", name)
        if name in files and name not in owned and ("index.json" in actual or sha(files[name]) != checksum):
            raise ConfigError("VIEW_PATH_COLLISION", name)
    return actual, owned


def publish(base, files, scope, verify, apply):
    actual, owned = inspect_tree(base, files, scope)
    changes = [name for name, content in files.items() if actual.get(name) != sha(content)]
    obsolete = sorted((owned.keys() & actual.keys()) - files.keys())
    if apply and (changes or obsolete):
        base.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=base.parent) as tmp:
            stage, old = Path(tmp) / "candidate", Path(tmp) / "old"
            stage.mkdir()
            for name in sorted(actual.keys() - owned.keys() - files.keys()):
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(base / name, dest)
            for name, raw in files.items():
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(raw)
            expected = {n: h for n, h in actual.items() if n not in owned}
            expected.update({n: sha(raw) for n, raw in files.items()})
            if inspect_tree(stage, files, scope)[0] != expected:
                raise ConfigError("VIEW_OUTPUT_MISMATCH", base.name)
            if inspect_tree(base, files, scope)[0] != actual or not verify():
                raise ConfigError("VIEW_INPUT_CHANGED", base.name)
            if base.exists():
                os.replace(base, old)
            try:
                os.replace(stage, base)
            except OSError:
                if old.exists():
                    os.replace(old, base)
                raise
    return sorted(changes), obsolete


def generate(config, wl, output, apply=False):
    workline(wl)
    if not output:
        raise ConfigError("MISSING_FIELD", "--views-root")
    data, root = load_config(config)
    dest = Path(output).resolve()
    base = dest / "查阅" / wl
    if (root == dest or root in dest.parents or base == root or base in root.parents
            or base.resolve() != base or base.is_symlink() or base.parent.is_symlink()):
        raise ConfigError("UNSAFE_VIEW_PATH", "选择作品外的独立临时目录")
    state = read_json(inside(root, data["state_file"]))
    before = snapshot(config, root, data, state, wl)
    rows, diagnostics = sources(config, root, data, state, wl)
    index, blocks = project(data, root, state, wl, rows, diagnostics, sha(encode(before)))
    files = render(index, blocks, rows, root, base)
    index["generated"] = {name: sha(raw) for name, raw in files.items()}
    index["index_sha256"] = sha(encode(index))
    files["index.json"] = encode(index)

    def verify():
        return before == snapshot(config, root, data, state, wl)

    if not verify():
        raise ConfigError("VIEW_INPUT_CHANGED", wl)
    changed, obsolete = publish(base, files, index["scope"], verify, apply)
    if not apply and (changed or obsolete):
        diagnostics.append(dict(code="VIEW_REBUILD_REQUIRED", owner="查阅", files=changed, obsolete=obsolete))
    return dict(scope=index["scope"], records=[], diagnostics=diagnostics, input_sha256=index["input_sha256"],
                entry=f"查阅/{wl}/{HOME}", applied=apply, changed=changed, obsolete=obsolete,
                coverage=dict(files=len(files), units=len(index["units"]), targets=len(index["targets"]),
                              segments=sum(len(u["segments"]) for u in index["units"]), seams=len(index["seams"])))

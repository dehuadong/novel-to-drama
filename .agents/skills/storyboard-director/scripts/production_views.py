"""Rebuildable, read-only production views. Only paired sources provide evidence."""
import hashlib
import json
import os
from base64 import b64encode
from html import escape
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
    index = dict(format_version=FORMAT, generator_version="1.1", title=data.get("title") or data["production_project_id"], scope=lookup["scope"], input_sha256=digest,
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
    files, links, shot_text = {}, [], {}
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
        if t["copyable"] and n in blocks and sha(blocks[n].encode()) == t["block_sha256"]:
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
                excerpt, line = locator_text(text, shot["locator"])
                shot_text[shot["shot_id"]] = (uid, b["scene"], dict(loc, line=line), excerpt, shot.get("cut_basis"))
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
    for selected in [None, *units]:
        name, content = reader(index, blocks, shot_text, base, root, selected)
        files[name] = content
    return files


# Keep all project text in escaped HTML nodes. Only the constant controller is executable.
_READER_CSS = """
*{box-sizing:border-box}body{margin:0;background:#f5f4ee;color:#1a332e;font:15px/1.65 system-ui,sans-serif}
[hidden]{display:none!important}header{background:#113e36;color:#fff;border-bottom:3px solid #bc7444}
.wrap{max-width:1420px;padding:0 4vw;margin:auto}.row,nav,.tools,.meta{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
header .row{padding-block:16px}h1,h2{font-family:serif;line-height:1.4;margin:0}h1{font-size:25px;letter-spacing:2px}
.mark{background:#ac472f;border:1px solid #efbca6;outline:1px solid #ac472f;padding:0 6px;font:bold 22px/1.5 serif}
header details{margin-left:auto;font-size:13px;color:#f2dab1}summary{cursor:pointer}code{overflow-wrap:anywhere}
a{color:#08665b;text-underline-offset:4px}button,select,input{font:inherit;font-size:14px;background:white;color:inherit;
 border:1px solid #cdd7d0;border-radius:6px;padding:7px 12px;max-width:100%}button,select{cursor:pointer}
button:hover,a:hover{color:#ab4326}button:disabled{opacity:.6;cursor:default}button[aria-pressed=true],.copy{color:white;background:#13554a}
:focus-visible{outline:3px solid #da7628;outline-offset:2px}header select{background:#245449;color:white;border-color:#578178}
.meta{font-size:14px;margin:16px 0;gap:7px 20px}.meta a:first-of-type{margin-left:auto}nav{gap:6px}
nav button{font-weight:600}.tip,small{font-size:13px;color:#596d66}.tip{margin:10px 0 15px}
main{display:grid;grid-template-columns:minmax(300px,31%) minmax(0,1fr);gap:18px;padding-bottom:24px}
aside,article{background:white;border:1px solid #d6ded8;border-radius:10px;overflow:hidden}
.tools{padding:14px;gap:8px;background:#fbfcfa}input{width:100%}.tools select{flex:1;min-width:0}
#list,article{overflow:auto;scrollbar-width:thin}aside{display:flex;flex-direction:column}#list{flex:1}
#list a{display:block;padding:11px 15px;text-decoration:none;color:inherit;border-top:1px solid #e6ebe7}
#list a:hover{background:#f7f6ed}#list a[aria-current]{box-shadow:inset 4px 0 #137262;background:#e6f2ec}
#list small{display:block}#list strong{font-weight:550}article{padding:clamp(16px,2vw,32px);overflow-wrap:anywhere}
h2{font-size:24px;margin-bottom:6px}h3{font-size:16px;border-top:1px solid #dfe6e2;padding-top:16px;margin:18px 0 6px}
p{margin:8px 0}.warn{background:#fff0e4;color:#913d20;padding:8px 12px;border-radius:6px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0;font:16px/1.9 system-ui,sans-serif;background:#f6f6ef;
 padding:16px;border-left:3px solid #c09158;user-select:text}article .row{margin:12px 0}.copy{margin-left:auto}
footer{padding:10px 0 24px}#nothing{padding:20px}noscript{display:block;padding:12px}
@media(min-width:801px){aside,article{height:max(480px,calc(100dvh - 248px))}}
@media(max-width:800px){main{display:block}aside{margin-bottom:12px}#list{flex:auto;max-height:200px}
 header details,.meta a:first-of-type{margin-left:0}h2{font-size:20px}nav button{padding:6px 9px}.wrap{padding-inline:14px}}
"""

_READER_JS = """
const $=id=>document.getElementById(id), list=$('list'), q=$('search'), scene=$('scene'), category=$('category');
const entries=Array.from(list.querySelectorAll('a')), tabs=Array.from(document.querySelectorAll('nav button'));
let group='asset', shown=[], current=null;
function choose(a,focus=false){
  if(current){current.removeAttribute('aria-current');$(current.hash.slice(1)).hidden=true}
  current=a;
  $('nothing').hidden=!!a;
  if(!a)return;
  a.setAttribute('aria-current','true');
  const panel=$(a.hash.slice(1));
  panel.hidden=false;panel.scrollTop=0;
  if(focus){panel.focus({preventScroll:true});if(innerWidth<=800)panel.scrollIntoView()}
  if(a.offsetTop-list.scrollTop<list.offsetTop || a.offsetTop+a.offsetHeight>list.offsetTop+list.scrollTop+list.clientHeight)
    list.scrollTop=a.offsetTop-list.offsetTop;
}
function filter(wanted,focus=false){
  tabs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.group===group));
  category.hidden=group!=='asset';
  const term=q.value.trim().toLowerCase();
  shown=entries.filter(a=>{
    const match=a.dataset.group===group && (!scene.value||a.dataset.scenes.split(' ').includes(scene.value))
      && (category.hidden||!category.value||a.dataset.kind===category.value)
      && (/^图[0-9]+$/.test(term)?a.hash==='#fig-'+term.slice(1):
        (a.textContent+' '+$(a.hash.slice(1)).textContent).toLowerCase().includes(term));
    a.hidden=!match;return match;
  });
  $('count').textContent=shown.length+' 项';
  choose(shown.includes(wanted)?wanted:shown[0],focus);
}
function go(a,focus=true){
  if(!a)return;
  if(a.hidden){group=a.dataset.group;q.value=scene.value=category.value='';filter(a,focus)}
  else choose(a,focus);
}
function route(){
  const a=entries.find(x=>x.hash===location.hash);
  if(a)go(a);else{group='asset';q.value=category.value=scene.value='';filter()}
}
function move(step){
  const a=shown[shown.indexOf(current)+step];
  if(a){history.pushState(null,'',a.hash);go(a)}
}
$('unit').onchange=e=>{if(e.target.value)location.href=e.target.value};
tabs.forEach(b=>b.onclick=()=>{group=b.dataset.group;q.value=scene.value=category.value='';filter()});
for(const el of [q,scene,category])el.oninput=()=>filter();
window.addEventListener('popstate',route);
document.addEventListener('click',async e=>{
  const a=e.target.closest('a[href^="#"]');
  if(a){
    const target=entries.find(x=>x.hash===a.hash);
    if(target){e.preventDefault();history.pushState(null,'',a.hash);go(target)}
  }
  if(e.target.dataset.step)move(Number(e.target.dataset.step));
  if(e.target.classList.contains('copy')){
    const button=e.target, block=button.closest('article').querySelector('pre');
    try{await navigator.clipboard.writeText(block.textContent);button.textContent='已复制'}
    catch{
      const selection=getSelection(), range=document.createRange();
      range.selectNodeContents(block);selection.removeAllRanges();selection.addRange(range);
      button.textContent='已选中，请手动复制';
    }
  }
});
document.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
  if(e.key==='Escape'){e.preventDefault();if(q.value){q.value='';filter(current)}(current||q).focus();return}
  if(['INPUT','SELECT'].includes(e.target.tagName))return;
  if(e.key==='/'){e.preventDefault();q.focus();q.select()}
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();move(e.key==='ArrowRight'?1:-1)}
});
route();
"""


def reader(index, blocks, shots, base, root, uid=None):
    """Render escaped, local-only pages from the same resolved rows and prompt blocks as MD."""
    scope = index["scope"]
    units = {u["id"]: u for u in index["units"] if u["registered"]}
    unit = units.get(uid)
    page = f"分集/{field(uid)}/index.html" if uid else "index.html"
    current = (base / page).parent
    title = index["title"]
    refs = {s["record_id"]: s for s in index["sources"] if s["workline"] == scope["workline"]}
    figures = {t["figure_number"]: t for t in index["targets"] if t["state"] == "active"}
    boards = [b for u in ([unit] if unit else units.values()) for b in u["boards"]]
    shot_ids = [sid for b in boards for sid in b["shots"]]
    first_shot = {b["scene"]: b["shots"][0] for u in units.values() for b in u["boards"] if b["shots"]}
    scene_ids = [b["scene"] for b in boards]
    usages = [u for u in index["usages"] if not uid or u.get("unit") == uid]
    entries, panels, sizes = [], [], {}

    def url(path, original=False):
        if re.search(r"[:\\\x00-\x1f]", path) or path.startswith("/") or ".." in Path(path).parts:
            raise ConfigError("UNSAFE_VIEW_PATH", path)
        dest = inside(root, path) if original else base / path.removeprefix(f"查阅/{scope['workline']}/")
        if original and (not dest.is_file() or dest.suffix.lower() not in (".md", ".json")):
            raise ConfigError("VIEW_LINK_MISSING", path)
        return quote(Path(os.path.relpath(dest, current)).as_posix(), safe="/.-_")

    def link(label, href):
        return f'<a href="{escape(href)}">{escape(str(label))}</a>'

    def original(loc):
        return (link(f"原文 · 第{loc['line']}行", url(loc["path"], True) + "#L" + str(loc["line"])) + "　"
                + link("机器记录", url(loc["record_path"], True)))

    def add(group, ident, name, note, content, scenes=(), category=""):
        ident = field(ident)
        sizes[group] = sizes.get(group, 0) + 1
        entries.append(f'<a href="#{ident}" data-group="{group}" data-kind="{escape(category)}" '
                       f'data-scenes="{escape(" ".join(sorted(set(scenes))))}" hidden>'
                       f'<strong>{escape(name)}</strong><small>{escape(note)}</small></a>')
        panels.append(f'<article tabindex="-1" id="{ident}" hidden><h2>{escape(name)}</h2>'
                      f'<small>{escape(note)}</small>{content}</article>')

    def fig(n):
        return link("图"+str(n), "#fig-"+str(n) if n in visible else url("index.html")+"#fig-"+str(n))

    def shot_link(sid, owner):
        path = "" if sid in shot_ids else url(f"分集/{field(owner)}/index.html")
        return link(sid, path + "#shot-" + field(sid))

    def related(scene, sid):
        return "　".join(fig(x["figure_number"]) + (" 支撑" if x["relation"] == "indirect" else " 场级指定" if not x.get("shot") else " 镜头指定")
                        for x in usages if x.get("scene") == scene and x.get("shot", sid) == sid
                        and x["relation"] in ("direct", "indirect"))

    used = {x["figure_number"] for x in usages if x["relation"] != "candidate"}
    visible = used if unit else set(figures)
    categories = set()
    for n, t in figures.items():
        if n not in visible:
            continue
        category = Path(t["card"]).parent.name if t.get("card") else "未归属"
        if t.get("card") and "/角色/" in t["card"]:
            category = "角色"
        categories.add(category)
        loc = t["source_locator"]
        body = '<p>' + original(loc)
        if t.get("card"):
            body += "　" + link("资产卡 MD", url(t["card"]))
        body += "</p><p>用途　" + escape(join(t["reference_roles"])) + "</p><p>限制　" + escape(limit(t)) + "</p>"
        body += "<p>声明　" + escape(join(t["declared"])) + "　来源　" + join(fig(i) for i in t["sources"]) + "</p>"
        children = [fig(i) for i, target in figures.items() if n in target["sources"]]
        if children:
            body += "<p>派生　" + join(children) + "</p>"
        if t["copyable"] and n in blocks and sha(blocks[n].encode()) == t["block_sha256"]:
            body += ('<div class="row"><b>出图提示词 · 原块</b><button class="copy" aria-live="polite">复制原文</button></div>'
                     '<pre tabindex="0">' + escape(blocks[n]) + '</pre>')
        else:
            why = join(reason(d) for d in t["issues"]) if t["issues"] else "来源、正文块或授权未核齐"
            body += '<p class="warn">待核 · 禁止复制　' + escape(why) + '</p>'
        body += "<h3>场镜反查</h3>"
        uses = [x for x in index["usages"] if x["figure_number"] == n and x["relation"] in ("direct", "indirect")]
        for use in uses:
            owner = use.get("unit")
            sid = use.get("shot") or first_shot.get(use.get("scene"))
            target = original(use["source"])
            if sid in shots:
                target = ("" if use.get("shot") else "场首 ") + shot_link(sid, shots[sid][0])
            body += "<p>" + ("支撑" if use["relation"] == "indirect" else "指定") + " · " + escape(where(use)) + "　" + target
            if owner in units:
                body += "　" + link("本集接线", url(units[owner]["wiring"]) + f"#fig-{n}")
            body += "</p>"
        if not uses:
            body += "<p>未引用</p>"
        note = " · ".join(str(x) for x in (category, t["id"], t.get("identity_id") or t.get("asset_id"),
                           t.get("lookup_code"), "版本 "+t["version"]["revision"], "待核" if not t["copyable"] else "") if x)
        add("asset", f"fig-{n}", t["title"], note, body,
            [x["scene"] for x in uses if x.get("scene") in scene_ids], category)

    for sid in shot_ids:
        owner, scene, loc, excerpt, cut = shots[sid]
        body = ('<div class="row"><button data-step="-1">← 前镜</button><button data-step="1">后镜 →</button>'
                + original(loc) + link("本场接线", url(units[owner]["wiring"])+"#scene-"+scene) + "</div>"
                + "<p>" + related(scene, sid) + "</p><pre>" + escape(excerpt) + "</pre>")
        for i, seam in enumerate(index["seams"], 1):
            if sid in (seam["left"]["shot"], seam["right"]["shot"]):
                body += "<p>" + link("候选接缝 · " + seam["left"]["shot"]+" → "+seam["right"]["shot"], f"#seam-{i}") + "</p>"
        add("shot", "shot-"+sid, sid, cut or scene, body, [scene])

    for i, seam in enumerate(index["seams"], 1):
        left, right = seam["left"], seam["right"]
        if uid and uid not in (left["unit"], right["unit"]):
            continue
        body = "<p>导演候选 · 执行、媒体和声桥未核　" + link("接缝原表", url(SEAMS)+f"#seam-{i}") + "</p>"
        for label, node in (("交出", left), ("接入", right)):
            sid = node["shot"]
            body += (f"<h3>{label}　" + shot_link(sid, node["unit"]) + "</h3><p>"
                     + escape(f"{node['segment']} · {node['phase']} · 集内 {node['unit_ms']} ms") + "　"
                     + original(shots[sid][2]) + "</p>")
            facts = [line for line in shots[sid][3].splitlines() if line.startswith(("表演与动作：", "声音：", "剪辑："))]
            body += "".join("<p>" + escape(line) + "</p>" for line in facts)
        add("seam", f"seam-{i}", left["shot"]+" → "+right["shot"], seam["mode"], body, [left["scene"], right["scene"]])

    cells = [r for r in refs.values() if r["kind"] == "panel"]
    attachments = grid_count = 0
    for row in refs.values():
        if row["kind"] not in ("panel_coverage", "voice_profile", "soundscape"):
            continue
        loc = row["locator"]
        scenes = [s for s in scene_ids if s in Path(loc["path"]).parts]
        if row["kind"] == "panel_coverage":
            if uid and not scenes:
                continue
            attachments += 1
            total = sum(c["artifact_id"] == row["artifact_id"] for c in cells)
            grid_count += total
            note = f"{total} 格 · 预演附件"
        else:
            note = "前置声线" if row["kind"] == "voice_profile" else "前置声景"
        add("extra", "ref-"+str(len(entries)), loc["locator"]["heading"], note, "<p>"+original(loc)+"</p>", scenes)

    options = [f'<option value="{url("index.html")}">全剧 · {len(units)} / {len(index["units"])} 集已登记</option>']
    for u in index["units"]:
        name = f"第 {u['order']} 集　{u['title']}"
        if u["registered"]:
            dest = url("分集/" + field(u["id"]) + "/index.html")
            selected = " selected" if u == unit else ""
            options.append(f'<option value="{dest}"{selected}>{escape(name)}</option>')
        else:
            options.append(f'<option disabled>{escape(name)} · 未登记</option>')
    nav = link("全剧索引 MD", url(HOME)) + link("接缝单", url(SEAMS)) + link("JSON", url("index.json"))
    for u in ([unit] if unit else units.values()):
        nav += link(f"第{u['order']}集导航", url(u["navigation"])) + link(f"第{u['order']}集接线", url(u["wiring"]))
    counts = unit["counts"] if unit else {}
    banner = (f"共享候选 {counts.get('candidates', '—')} · 声明 {counts.get('declared', '—')} · "
              f"指定 {counts.get('direct', '—')} · 支撑 {counts.get('indirect', '—')}" if unit else
              f"现行 {len(figures)} 个目标 · 不含历史稿")
    banner += f"　{len(boards)} 场 · {len(shot_ids)} 镜 · {sum(b['speech'] for b in boards)} 次发言 · {attachments} 份附件"
    banner += f" {grid_count} 格"
    if not any(u["relation"] in ("execution", "mounted") for u in usages):
        banner += "　未形成执行接线"
    counts = [sum(r["kind"] == k for r in refs.values()) for k in ("voice_profile", "soundscape")]
    sound = f"全剧前置资料 · {counts[0]} 条声线 / {counts[1]} 份声景"
    gaps = [d for d in index["diagnostics"] if not uid or d.get("unit") in (uid, None)]
    alerts = "".join("<li>" + (fig(d["figure_number"]) if d.get("figure_number") in figures else "")
                     + " " + escape(where(d) + " · " + reason(d)) + "</li>" for d in gaps)
    tabs = "".join(f'<button data-group="{k}">{label}　{sizes.get(k, 0)}</button>'
                   for k, label in (("asset", "资产"), ("shot", "分镜"), ("seam", "接缝"), ("extra", "附件与声音")))
    categories_html = "".join("<option>"+escape(c)+"</option>" for c in sorted(categories))
    scenes_html = "".join("<option>"+escape(s)+"</option>" for s in scene_ids)
    policy = b64encode(hashlib.sha256(_READER_JS.encode()).digest()).decode()
    return page, f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'sha256-{policy}';base-uri 'none';form-action 'none'">
<title>{escape(title)} · 制作查阅</title><style>{_READER_CSS}</style>
<header><div class="wrap row"><span class="mark" aria-hidden="true">映</span><h1>{escape(title)}</h1>
<select id="unit" aria-label="切换集次">{''.join(options)}</select>
<details><summary>离线未比对 · {index['input_sha256'][:10]}</summary><code>{index['input_sha256']}</code></details></div></header>
<div class="wrap"><div class="meta">{banner} {link('资产索引 MD',url(HOME))} {link('接缝单',url(SEAMS))}</div>
<nav aria-label="查阅类别">{tabs}<small>{sound}</small></nav>
<details><summary>待核与缺件 · {len(gaps)}</summary><ul>{alerts}</ul></details><div class="tip">/ 搜索　← → 前后项　Esc 返回列表　·　计划仅供查阅，复制出图原块不授权投喂或签收。</div>
<noscript>脚本已禁用，沿下方文档回查原件。<div class="row">{nav}</div></noscript>
<main><aside><div class="tools"><input id="search" type="search" placeholder="在当前栏目搜索图号、角色或镜号" aria-label="搜索">
<select id="category" aria-label="资产类别"><option value="">全部资产</option>{categories_html}</select>
<select id="scene" aria-label="场次"><option value="">全部场次</option>{scenes_html}</select><small id="count" aria-live="polite"></small></div>
<div id="list">{''.join(entries)}</div></aside>
<div id="nothing" hidden>未找到匹配条目，请调整筛选条件或核对登记范围。</div>{''.join(panels)}</main>
<footer class="row">{nav}</footer></div><script>{_READER_JS}</script></html>""".encode()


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
        diagnostics.append(dict(code="VIEW_REBUILD_REQUIRED", owner="查阅", files=changed, obsolete=obsolete,
                                message="查阅件缺失或过期，重建前禁用当前版复制"))
    return dict(scope=index["scope"], records=[], diagnostics=diagnostics, input_sha256=index["input_sha256"],
                entry=f"查阅/{wl}/{HOME}", html_entry=f"查阅/{wl}/index.html" if apply or not (changed or obsolete) else None,
                applied=apply, changed=changed, obsolete=obsolete,
                coverage=dict(files=len(files), units=len(index["units"]), targets=len(index["targets"]),
                              segments=sum(len(u["segments"]) for u in index["units"]), seams=len(index["seams"])))

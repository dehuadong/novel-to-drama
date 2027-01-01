"""Screenplay development, review and explicit publication."""
import argparse
from graphlib import TopologicalSorter
import hashlib
import json
import os
import tempfile
from decimal import Decimal, InvalidOperation
import re
import sys
from pathlib import Path

RESOURCES = Path(__file__).resolve().parent.parent / "references"
METHODS = {"source": "source-development.md", "external": "external-script.md",
           "dialogue": "dialogue.md", "character": "character-development.md",
           "story": "story-bible.md", "plan": "episode-planning.md",
           "write": "script-writing.md", "shootability": "shootability.md",
           "review": "roundtable.md", "revision": "revision.md", "publish": "delivery.md"}
DIGITS = "零一二三四五六七八九"
EP = re.compile(r"^(?:第\s*([0-9零〇一二两三四五六七八九十百千]+)\s*集|EP0*(\d+)(?![-_]SC\d))(?=$|[\s｜|·：:._、—\-（(])", re.I)
FILE = re.compile(r"(?:ep|第)?0*(\d+)(?:集|_script)?", re.I)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def present(s):
    return isinstance(s, str) and bool(s.strip())


def issue(status, field, actual, limit, reason, gate="SOURCE"):
    method = "external" if gate == "AUTHORIZATION" else gate.lower()
    return dict(status=status, gate_id="SCREENPLAY-" + gate, field=field, actual=actual,
                limit=limit, evidence=field, reason=reason, responsible_owner="screenplay-engine",
                requirement_source="references/" + ("six-stage-pipeline.md" if gate == "PIPELINE" else METHODS[method]),
                required_method="核对所指原件、范围和用户决定，修复后按原请求复验")


def number(s):
    if s.isdecimal():
        return str(int(s))
    s = s.replace("两", "二").replace("〇", "零")
    if all(c in DIGITS for c in s):
        return str(int("".join(str(DIGITS.index(c)) for c in s)))
    total = place = 0
    for c in s:
        if c in DIGITS:
            place = DIGITS.index(c)
        else:
            total += (place or 1) * {"千": 1000, "百": 100, "十": 10}[c]
            place = 0
    return str(total + place)


def read(item, root):
    require(isinstance(item, dict) and (("file" in item) != ("text" in item)),
            "每项指定 file 或 text，二选一")
    require("revision" not in item or present(item["revision"]), "材料版本不能为空")
    if "file" in item:
        require(present(item["file"]), "file 不能为空")
        path = root / item["file"]
        require(path.is_file(), "请指定普通文件，目录先盘点并选取实际材料")
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        name = str(path.resolve())
    else:
        text = item["text"]
        require(isinstance(text, str), "text 须为字符串")
        raw = text.encode()
        name = item.get("name", "消息")
        require(present(name), "材料名称无效")
    require("\0" not in text, "二进制素材需提供可核对片段")
    lines = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    start, end = item.get("lines", [1, len(lines)])
    require(type(start) is type(end) is int and 1 <= start <= end <= len(lines),
            "核对原件行区间，首尾均从 1 起")
    sha = hashlib.sha256(raw).hexdigest()
    require(item.get("sha256", sha) == sha, "原件内容已变，请重新定位")
    return lines[start-1:end], dict(name=name, sha256=sha, first=start, last=end,
                                     revision=item.get("revision", sha)), len(raw)


def spans(item, lines, origin):
    if "unit" in item:
        require(present(item["unit"]), "unit 须为非空字符串")
        yield item["unit"], 0, len(lines)
        return
    heads = []
    fence = False
    for i, line in enumerate(lines):
        title = line.strip().lstrip("#").strip().strip("*").strip()
        if title.startswith(chr(96) * 3):
            fence = not fence
        match = None if fence else EP.match(title)
        if match:
            heads.append((i, number(match[1] or match[2])))
    if not heads:
        hint = FILE.fullmatch(Path(origin["name"]).stem)
        # Nested episode folders are hints only for the actual script.
        if not hint and "file" in item and Path(item["file"]).stem == "剧本":
            hint = next((m for part in reversed(Path(item["file"]).parts[:-1])
                         if (m := re.fullmatch(r"EP0*(\d+)", part, re.I))), None)
        yield str(int(hint[1])) if hint else origin["name"], 0, len(lines)
        return
    if any(x.strip() for x in lines[:heads[0][0]]):
        yield origin["name"] + "/前置", 0, heads[0][0]
    for (i, unit), (end, _) in zip(heads, heads[1:] + [(len(lines), None)]):
        yield unit, i, end


def labels(req, key):
    values = req.get(key, [])
    require(isinstance(values, list) and all(present(x) for x in values)
            and len(values) == len(set(values)), key + " 须为不重复的范围字符串列表")
    return values


def resolve(req, root):
    selected = labels(req, "select")
    expected = labels(req, "expected")
    sources = req.get("sources", [])
    require(isinstance(sources, list), "sources 须为数组")
    if "idea" in req:
        require(present(req["idea"]), "创作目标须为非空文字")
    units, issues, blocked = {}, [], set()
    scanned = 0
    for pos, item in enumerate(sources):
        field = f"sources[{pos}]"
        try:
            lines, origin, size = read(item, root)
            scanned += size
            if "text" in item and "name" not in item and "unit" not in item and pos:
                origin["name"] = f"消息[{pos}]"

            part, count = item.get("part", 1), item.get("parts", 1)
            require(type(part) is type(count) is int and 1 <= part <= count
                    and (count == 1 or "unit" in item), "分片须指定 unit、part 及 parts")
            for key, first, last in spans(item, lines, origin):
                content = "\n".join(lines[first:last]).strip("\n")
                if not content.strip():
                    blocked.add(key)
                    issues.append(issue("UNKNOWN", field, key, "非空原文", "空材料，核实缺页"))
                    continue
                loc = dict(origin, source=pos, first=origin["first"] + first,
                           last=origin["first"] + last - 1, part=part, parts=count)
                loc["first"] += next(i for i, line in enumerate(lines[first:last]) if line)
                loc["last"] = loc["first"] + content.count("\n")
                loc["fragment_sha256"] = digest(content)
                variants = units.setdefault(key, {}).setdefault(part, {})
                record = variants.setdefault(loc["fragment_sha256"], {"text": content, "origins": []})
                record["origins"].append(loc)
        except (OSError, ValueError, TypeError) as exc:
            if isinstance(item, dict) and present(item.get("unit")):
                blocked.add(item["unit"])
            issues.append(issue("UNKNOWN", field, str(exc), "可读授权范围", "查原件或提供可读摘录"))

    ids = sorted(int(k) for k in units if k.isdecimal())
    for a, b in zip(ids, ids[1:]):
        if b > a + 1:
            issues.append(issue("WARN", "sources", [a, b], "核对指定范围", "编号不连续，可能是选集"))
    for k in sorted(set(expected + selected) - units.keys()):
        issues.append(issue("UNKNOWN", k, None, "所需材料", "指定范围缺失"))
    results = []
    for key in sorted(units, key=lambda k: (0, int(k)) if k.isdecimal() else (1, 0)):
        if selected and key not in selected:
            continue
        parts = units[key]
        origins = [loc for i in sorted(parts) for v in parts[i].values() for loc in v["origins"]]
        if any(len(v) > 1 for v in parts.values()):
            issues.append(issue("UNKNOWN", key, origins, "每段唯一版本", "同范围异稿，按用户决定消歧"))
            continue
        if key in blocked or any(loc["parts"] != len(parts) for loc in origins):
            issues.append(issue("UNKNOWN", key, origins, "完整有序片段", "片段缺失或总数不符"))
            continue
        # Overlap used to inspect a boundary must not duplicate evidence.
        if len(parts) > 1 and any(a["part"] != b["part"] and a["name"] == b["name"] and
               a["sha256"] == b["sha256"] and max(a["first"], b["first"]) <= min(a["last"], b["last"])
               for i, a in enumerate(origins) for b in origins[:i]):
            issues.append(issue("UNKNOWN", key, origins, "不重复的正文行域", "分片重叠，核对承接后重选范围"))
            continue
        body = "\n".join(next(iter(parts[i].values()))["text"] for i in sorted(parts))
        results.append(dict(unit=key, origins=origins, sha256=digest(body), text=body))
    if not sources and not present(req.get("idea")):
        issues.append(issue("UNKNOWN", "sources", None, "材料或创作目标", "缺少可定位输入"))
    return dict(units=results, diagnostics=issues, scanned_bytes=scanned,
                returned_chars=sum(len(u["text"]) for u in results))


def pipeline_text(task, full, creative):
    """Read the whole initial brief or just the handoff around the current task."""
    path = RESOURCES / "six-stage-pipeline.md"
    text = path.read_text(encoding="utf-8")
    stages = ("source", "character", "story", "plan", "write", "review")
    stage = {"external": "source", "dialogue": "write", "shootability": "write",
             "revision": "review", "publish": "review"}.get(task, task)
    current = stages.index(stage)
    wanted = {"二、两种制作模式", "项目状态与同版恢复", "九、全链禁止越界"}
    for index, mark in enumerate("①②③④⑤⑥"):
        if full or abs(index - current) <= 1:
            wanted.add("阶段" + mark)
    if full or creative:
        wanted.add("十、反捧杀原则与创作笔记")
    if full:
        wanted.update(("一、六阶段总览", "全程路由与规则库索引"))
    selected = {}
    for block in re.split(r"(?m)(?=^## )", text):
        if not block.startswith("## "):
            continue
        title, _, body = block[3:].partition("\n")
        key = title.split(" ", 1)[0]
        if key in wanted:
            require(body.strip(), f"{path.name} 缺少正文 {title}")
            require(key not in selected, f"{path.name} 重复交接段 {key}")
            selected[key] = block
    missing = wanted - selected.keys()
    require(not missing, f"{path.name} 缺少交接段 {sorted(missing)}")
    return text if full else "".join(selected.values())


def count_choice(req, question, method):
    """Interpret a count answer only in the planning conversation."""
    mode = req.get("mode", "STEPWISE")
    require(mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"), "核对逐步或完整委托")
    text = req.get("reply", req.get("idea", "")).strip().rstrip("。！")
    if req.get("format") in ("电影", "单篇") or text.startswith(("电影", "单篇")):
        return dict(status="SEQUENCE")
    text = re.sub(r"^(?:一步步来|逐步|全部自动做)[，, ]+", "", text)
    choice = req.get("episode_count_mode")
    require(choice in (None, "SMART_RECOMMENDED", "USER_DEFINED"), "集数方式未识别")
    total = req.get("user_requested_episode_count")
    custom = choice == "USER_DEFINED" or ("总集数" in question and "分集方式" not in question) or "自定义" in text
    ask = "请告诉我想制作的总集数，例如：60集"
    if total is None and choice != "SMART_RECOMMENDED":
        if text in ("1", "智能推荐", "智能推荐集数") and not custom:
            choice = "SMART_RECOMMENDED"
        elif text in ("2", "自定义", "用户自定义集数") and not (custom and text == "2"):
            custom = True
        else:
            answer = re.sub(r"^(?:2[,，]|自定义|共|总计|全剧|总集数[为：:]?|制作)\s*", "", text)
            match = re.fullmatch(r"([0-9]+|[零〇一二两三四五六七八九十百千]+)集?", answer)
            if match:
                total = int(number(match[1]))
            elif custom or (re.search(r"^[-+0-9]|[0-9一二两三四五六七八九十百千]+集", text)
                            and not re.fullmatch(r"(?:第|先写|每批)?[0-9一二两三四五六七八九十百千]+(?:秒|分钟)|"
                                                 r"(?:第|先写|每批)[0-9一二两三四五六七八九十百千]+集", text)):
                return dict(status="AWAITING_CONFIRMATION", question=ask)
    if total is not None:
        if type(total) is not int or total < 1 or choice == "SMART_RECOMMENDED":
            return dict(status="AWAITING_CONFIRMATION", question=ask)
        choice = "USER_DEFINED"
    elif custom:
        return dict(status="AWAITING_CONFIRMATION", episode_count_mode="USER_DEFINED", question=ask)
    elif not choice and mode == "STEPWISE":
        menu = method.split("```text\n", 1)[1].split("\n```", 1)[0]
        return dict(status="AWAITING_CONFIRMATION", question=menu)
    return dict(episode_count_mode=choice or "SMART_RECOMMENDED", user_requested_episode_count=total)


def count_gate(choice, capacity):
    """Compare the selected target with the actual story, never infer consent."""
    mode = choice["episode_count_mode"]
    target = choice.get("user_requested_episode_count")
    smart = mode == "SMART_RECOMMENDED"
    require((smart and target is None) or (mode == "USER_DEFINED" and type(target) is int and target > 0),
            "核对集数方式与用户目标")
    low, mid, high = (capacity[k] for k in ("episode_range_min", "recommended_episode_count", "episode_range_max"))
    exact = choice.get("exact_episode_count", mid if smart else target)
    require(type(exact) is int and (low <= exact <= high if smart else exact == target), "精确集数与选择不符")
    result = dict(episode_count_mode=mode, user_requested_episode_count=target)
    if low <= exact <= high:
        return dict(result, status="WITHIN_RANGE", exact_episode_count=exact)
    audit = choice.get("capacity_conflict_audit", {})
    status = "BELOW_RANGE" if exact < low else "ABOVE_RANGE"
    result.update(conflict_status=status, nearest=min(high, max(low, exact)))
    if audit.get("feasible") is False:
        return dict(result, status="BLOCKED_REPORT")
    fields = ("compression_or_expansion_cost", "must_keep_protection", "decision")
    if not present(choice.get("source_scope")) or audit.get("feasible") is not True or not all(present(audit.get(k)) for k in fields):
        return dict(result, status="CAPACITY_CONFLICT_AUDIT")
    proposal = dict(target=target, capacity=[low, mid, high, capacity["revision"], capacity["excerpt"]],
                    uses=capacity["uses"], scope=choice.get("source_scope"), **{k: audit[k] for k in fields})
    decision = choice.get("confirmation", {})
    if (decision.get("source") == "user" and decision.get("key") == "CONFIRMED_OVERRIDE"
            and present(proposal["scope"]) and present(decision.get("evidence"))
            and decision.get("scope") == proposal["scope"] and identity(decision.get("value")) == identity(proposal)):
        return dict(result, status="CONFIRMED_OVERRIDE", exact_episode_count=exact)
    return dict(result, status="AWAITING_CONFIRMATION", proposal=proposal)


def section(text, start, end=None):
    require(text.count(start) == 1 and (not end or text.count(end) == 1),
            f"核对 {start} 的起止标题")
    body = text[text.index(start):text.index(end) if end else None]
    require(body.count("\n") > 1, f"缺少 {start} 正文")
    return body


def external_methods(req, methods, data):
    """Only the dependencies of the requested external-script work."""
    methods["external"] = (RESOURCES / "external-script.md").read_text(encoding="utf-8")
    for flag in ("dialogue", "timing", "transition"):
        require(type(req.get(flag, False)) is bool, flag + " 须为布尔值")
    keys = {d["key"] for d in req.get("decisions", [])
            if d["scope"] == "*" or not req.get("select") or d["scope"] in req["select"]}

    if req.get("dialogue") or "permission" in keys:
        methods["dialogue"] = (RESOURCES / "dialogue.md").read_text(encoding="utf-8")
    elif req.get("protect") or "accept" in keys:
        methods["dialogue"] = section(
            (RESOURCES / "dialogue.md").read_text(encoding="utf-8"),
            "# 对白权限、保护与回签", "## 台词与人物表达")
    if req.get("transition"):
        methods["transition"] = section(
            (RESOURCES / "episode-planning.md").read_text(encoding="utf-8"),
            "### ★ TRANSITION_AS_BEAT", "## 四、观众理解")
    if req.get("timing") or "duration" in keys or "duration" in req:
        methods["shootability"] = section(
            (RESOURCES / "shootability.md").read_text(encoding="utf-8"),
            "## 有要求才估时")
    data["professional"] = "NOT_EVALUATED"


def assemble(req, root):
    task = req["task"]
    require(task in METHODS, "未知任务，请核对入口")
    for flag in ("pipeline", "creative", "adaptation"):
        require(type(req.get(flag, False)) is bool, flag + " 须为布尔值")
    resume = req.get("resume")
    if "resume" in req:
        require(isinstance(resume, dict) and all(present(resume.get(k))
                for k in ("unit", "revision", "sha256")), "resume 需范围 unit、revision 和原件 sha256")
        require(not (task == "review" and "round" in req), "隔离首读不能夹带待答意见")
        try:
            lines, origin, _ = read(resume, root)
            question = "\n".join(lines)
            require(present(question), "resume 缺少当前问题原段")
        except (OSError, TypeError, ValueError) as exc:
            return dict(diagnostics=[issue("UNKNOWN", "resume", str(exc),
                         [resume["unit"], resume["revision"], resume["sha256"]],
                         "回查对应范围的待答原段，不沿用异版回复", "PIPELINE")])
    if task == "review" and "round" in req:
        project = (root / req["project"]).resolve(strict=True)
        data = review_request(req, inside(project, "剧本创作"), "assemble")
    elif ((resume or (task == "plan" and "reply" in req) or (task in ("character", "story", "plan") and "facts" in req))
          and not {"idea", "sources", "expected", "select"}.intersection(req)):
        data = dict(diagnostics=[], units=[])
    else:
        data = resolve(req, root)
    if resume:
        data["resume"] = dict(unit=resume["unit"], origin=origin, text=question)
    methods = {}
    if task == "review":
        method = (RESOURCES / "roundtable.md").read_text(encoding="utf-8")
        if "seat" in req:
            role = req["seat"]
            require("round" in req and role in SEATS and not resume, "首读需指定本轮和单席，不附旧问答")
            sections = re.split(r"^### (?:EDITOR|VIEWER)-[0-9]+ ", method, flags=re.M)
            require(len(sections) == 6, "核对五席任务")
            brief = sections[1 + SEATS.index(role)].split("\n## ")[0].strip()
            require("\n" in brief and role in brief.splitlines()[0], "核对席位与任务正文")
            return dict(bodies=data["bodies"], seat=role, brief=brief,
                        instructions="只凭全文独立复述，记录强弱各三点、至少三处集场短引、追看与弃看位置和原因、三项改法。封存后再回源。",
                        diagnostics=[])
        methods[task] = method
        if "round" in req:
            writing = (RESOURCES / "script-writing.md").read_text(encoding="utf-8")
            data["recheck"] = section(writing, "### 反碎片化标记总表", "### SOURCE_BOUNDED_CLOSURE") + section(
                writing, "### METADATA_STRIPPED_READ", "### 锁稿质量合同") + section(
                writing, "## 从逐集到批末", "### 创作笔记、五视角与交回")
    elif task == "publish":
        methods[task] = (RESOURCES / "delivery.md").read_text(encoding="utf-8")
    elif task in ("write", "revision"):
        if task == "write" or "episode" in req:
            writing_context(req, root, data)
            if "batch" in req:
                batch_read(req, root, data)
        if task == "revision":
            require("episode" in req or not any(k in req for k in ("batch", "previous", "facts")),
                    "返修批次与相邻材料需要指定起集")
            if "before" in req:
                project = (root / req["project"]).resolve(strict=True)
                folder = inside(project, "剧本创作")
                grant, _ = revision_grant(req, folder)
                data["before"] = review_bodies(req["before"], folder)
                if "readthrough" in data:
                    window = data["readthrough"][-len(req["batch"]["drafts"]):]
                    require({f"EP{int(u['unit']):04d}": u["text"] for u in window} == data["before"],
                            "返修连读正文与授权旧版不符")
                data["protect"] = grant.get("protect", {})
                data["ranges"] = grant.get("ranges", {})
                data["professional"] = "NOT_EVALUATED"
            methods[task] = (RESOURCES / "revision.md").read_text(encoding="utf-8")
        methods["write"] = (RESOURCES / "script-writing.md").read_text(encoding="utf-8")
        methods["dialogue"] = (RESOURCES / "dialogue.md").read_text(encoding="utf-8")
        methods["shootability"] = (RESOURCES / "shootability.md").read_text(encoding="utf-8")
        if task == "revision" and req.get("review_last"):
            require(req.get("before") and req["review_last"] is True and not data["diagnostics"],
                    "先核本轮前稿、保护和上游，再看意见")
            data["review_last"] = document(grant["review"], folder)[0]
    elif task in ("dialogue", "shootability"):
        if task == "dialogue":
            # An unclassified brief without a selected excerpt still needs intake.
            if req.get("mode") == "外稿" or ("mode" not in req and not req.get("sources")):
                methods["external"] = (RESOURCES / "external-script.md").read_text(encoding="utf-8")
            methods[task] = (RESOURCES / "dialogue.md").read_text(encoding="utf-8")
        else:
            methods[task] = (RESOURCES / "shootability.md").read_text(encoding="utf-8")
        if "facts" in req:
            context = records(req["facts"], root, include_text=True)
            kinds = {row["kind"] for row in context.values()}
            stage = "plan" if "scene" in kinds else "story" if "event" in kinds else "character"
            checked = audit(dict(req, task=stage), context)
            data["diagnostics"].extend(checked["diagnostics"])
            data.update(context=context, professional=checked["professional"])
    elif task in ("character", "story", "plan"):
        if task == "character":
            methods[task] = (RESOURCES / "character-development.md").read_text(encoding="utf-8")
        elif task == "story":
            methods[task] = (RESOURCES / "story-bible.md").read_text(encoding="utf-8")
        else:
            methods[task] = (RESOURCES / "episode-planning.md").read_text(encoding="utf-8")
        if task != "plan" and (req.get("pipeline") or resume):
            methods["source"] = (RESOURCES / "source-development.md").read_text(encoding="utf-8")
        if "facts" in req:
            context = records(req["facts"], root, include_text=True)
            # Before any scene exists, the input to planning is the story itself.
            handoff = task == "plan" and not any(v["kind"] == "scene" for v in context.values())
            checked = audit(dict(req, task="story") if handoff else req, context)
            data["diagnostics"].extend(checked["diagnostics"])
            data.update(context=context, identities=checked["identities"], professional=checked["professional"])
    elif task == "source":
        methods["source"] = (RESOURCES / "source-development.md").read_text(encoding="utf-8")
    else:
        external_methods(req, methods, data)
    if (req.get("adaptation") or (task == "write" and req.get("mode") == "改编")) and "source" not in methods:
        methods["source"] = (RESOURCES / "source-development.md").read_text(encoding="utf-8")
    if req.get("pipeline") or resume or req.get("creative") or task in ("write", "revision"):
        try:
            data["pipeline"] = pipeline_text(task, req.get("pipeline") and not resume,
                                             req.get("creative") or task in ("write", "revision"))
        except (OSError, ValueError) as exc:
            data["diagnostics"].append(issue("UNKNOWN", "pipeline", str(exc), task,
                                             "补齐当前交接段后再推进，已定位原件仍可核对", "PIPELINE"))
    if task == "plan" and not data["diagnostics"]:
        facts = data.get("context", {})
        contracts = [v for v in facts.values() if v["kind"] == "contract"]
        if contracts and not any(v["kind"] == "scene" for v in facts.values()):
            contract, = contracts
            key = contract["capacity_id"]
            require(key in contract["uses"] and facts[key]["kind"] == "capacity", "规划约定未绑定容量")
            data["planning"] = count_gate(contract, facts[key])
        elif not contracts:
            choice = count_choice(req, question if resume else "", methods["plan"])
            if "status" not in choice:
                capacities = [v for v in facts.values() if v["kind"] == "capacity"]
                if len(capacities) == 1:
                    choice = count_gate({**req, **choice}, capacities[0])
                else:
                    choice["status"] = "NEED_CAPACITY"
            data["planning"] = choice
    data["methods"] = methods
    require(all(x.strip() for x in data["methods"].values()), "专业方法为空")
    data["idea"] = None if "bodies" in data else req.get("idea")
    return data


MODES = ("原文锁定", "轻度润色", "导演式影视化改编", "深度改编", "自定义")
SCENE = re.compile(r"^(?:场景[：:]|第.+?场|(?:EP\d+[-_])?SC\d+|\d+[-–]\d+)", re.I)
SPEECH = re.compile(r"([^：:\n]+)[：:](.*)")


SCRIPT_LABEL = re.compile(r"^(?:出场(?:人物)?|环境氛围|【?音效】?|【?动作描述】?)\s*[:：]")


def dialogue(text):
    """Conservative candidates, not a claim that every spoken line was recognized."""
    rows = []
    scene = ""
    for n, line in enumerate(text.split("\n"), 1):
        title = line.lstrip("# ").strip()
        if SCENE.match(title):
            scene = title
        elif title.startswith(("△", "▲")) or SCRIPT_LABEL.match(title) or EP.match(title):
            continue
        elif (match := SPEECH.fullmatch(line.lstrip())):
            speaker, words = match[1].strip(), match[2]
            label = speaker.upper().replace(".", "")
            if label.startswith(("字幕", "画面字幕", "屏显", "屏幕文字")):
                channel = "屏显"
            elif label.startswith(("旁白", "VO", "画外·旁白")) or re.search(r"[（(]VO\b", label):
                channel = "旁白"
            elif label.startswith(("独白", "内心", "心声", "OS", "画外·内心")) or re.search(r"[（(](?:OS[·、， ]*)?内心", label):
                channel = "内心"
            elif re.search(r"[（(].*(?:门外|场外|电话|听筒|画外实声)", label):
                channel = "场外实声"
            elif label.startswith("画外音") or re.search(r"[（(](?:OS|画外)", label):
                channel = "待辨"
            else:
                channel = "开口"
            # Preserve the original label and words for exact comparisons.
            spoken = re.sub(r"^[（(][^）)]*[）)]", "", words.strip())
            breaths = [sum(c.isalnum() for c in part)
                       for part in re.split(r"[，,。！？；、…—!?;.]", spoken)]
            rows.append(dict(line=n, scene=scene, speaker=speaker, words=words, separator=match[0][len(match[1])],
                             channel=channel, breaths=[] if channel == "屏显" else list(filter(None, breaths))))
    return rows


def decisions(req, source, candidate):
    """Resolve each key separately. Positions always refer to the original."""
    unit = source["unit"]
    require(unit != "*", "核对范围不能使用通配符")
    old, new = source["text"].split("\n"), candidate.split("\n")
    # A changed line count requires an explicit correspondence for local edits.
    counts = req.get("line_counts", {})
    require(isinstance(counts, dict) and all(k.isdecimal() and k == str(int(k))
            and 1 <= int(k) <= len(old) and type(v) is int and v >= 0 for k, v in counts.items()),
            "line_counts 须按原行号给出对应候选行数")
    cuts = [0]
    scenes = {}
    for idx, line in enumerate(old):
        cuts.append(cuts[-1] + counts.get(str(idx + 1), 1))
        title = line.lstrip("# ").strip()
        if SCENE.match(title):
            scenes.setdefault(title, []).append(idx)
    heads = sorted(n for group in scenes.values() for n in group)
    layers, proofs, timings = {}, [], []
    for choice in req.get("decisions", []):
        require(isinstance(choice, dict) and present(choice.get("scope")), "决定缺适用范围")
        scope = choice["scope"]
        if scope not in ("*", unit):
            continue
        require(choice.get("source") == "user" and all(present(choice.get(k)) for k in
                ("decision_id", "key", "evidence", "decided_at")), "缺用户决定原话、来源、时间或标识")
        require(choice.get("revoked", False) is False and choice["decision_id"] not in proofs,
                "决定已撤回或标识重复，须核实原始授权")
        key = choice["key"]
        require(choice.get("value") is not None, "用户决定缺值")
        require(key in ("action", "permission", "duration", "accept"), "未知决定字段")
        require(scope != "*" or (key != "accept" and "scene" not in choice and "line" not in choice),
                "局部决定和回签必须指定单位")
        rank, a, b = int(scope == unit), 0, len(old)
        if "scene" in choice:
            found = scenes.get(choice["scene"], [])
            require(len(found) == 1, "场头不存在或重名，请缩小输入范围")
            rank, a = 2, found[0]
            b = next((n for n in heads if n > a), len(old))
        if "line" in choice:
            n = choice["line"]
            require(type(n) is int and a < n <= b, "决定行号须落在所指原场或单位内")
            rank, a, b = 3, n - 1, n
        if rank >= 2:
            require(cuts[-1] == len(new), "局部修改增删行须用 line_counts 对齐原件与候选全文")
        if rank >= 2 and key == "duration":
            require(cuts[b] > cuts[a], "局部时长缺候选对应行")
            timings.append(dict(lines=[cuts[a]+1, cuts[b]], duration=choice["value"]))
        ref = choice["revision"]
        if isinstance(ref, dict):
            ref = ref.get(unit)
        expected = source["sha256"]
        if key == "accept":
            expected = digest("\n".join(new[cuts[a]:cuts[b]])) if rank >= 2 else digest(candidate)
        require(ref == expected, f"{key} 与 {unit} 第{a+1}至{b}行版本不符，须核对原决定")
        layer = layers.setdefault((rank, a, b), {})
        require(key not in layer, f"{scope} 第{a+1}至{b}行的 {key} 决定冲突，先消歧")
        layer[key] = choice
        proofs.append(choice["decision_id"])
    base = {}
    local = []
    for (rank, a, b), layer in sorted(layers.items()):
        if rank < 2:
            base.update(layer)
        else:
            local.append((a, b, layer))
    if not local:
        return base, proofs, [(0, len(old), 0, len(new), base)], timings
    effective = [base] * len(old)
    for a, b, layer in local:
        for n in range(a, b):
            effective[n] = {**effective[n], **layer}
    ranges = []
    a = 0
    for b in range(1, len(old) + 1):
        if b == len(old) or effective[b] != effective[a]:
            ranges.append((a, b, cuts[a], cuts[b], effective[a]))
            a = b
    return base, proofs, ranges, timings


def duration(value):
    def seconds(x):
        return type(x) is int and x > 0
    return (value == "自然" or seconds(value) or
            (isinstance(value, list) and len(value) == 2 and all(map(seconds, value))
             and value[0] <= value[1]))


def check_protection(rules, before, after, flag, constraints=None):
    require(isinstance(rules, list), "保护项须为数组")
    for i, rule in enumerate(rules):
        kind = rule["kind"]
        require(kind in ("逐字", "语义", "揭示时点"), "未知保护类型")
        target = rule["quote"]
        require(present(target) and present(rule.get("speaker")) and isinstance(rule.get("scene"), str),
                "保护须有场次、说话人和原句")

        def matches(rows):
            return [r for r in rows if r["scene"] == rule["scene"] and
                    r["speaker"] == rule["speaker"] and r["words"] == target]

        protected = matches(before)
        if not protected:
            flag(f"protect[{i}]", rule, "原句、场次和说话人", "保护原文未定位", "UNKNOWN")
        elif kind == "逐字":
            if ([r["separator"] for r in matches(after)] != [r["separator"] for r in protected] or
                    sum(r["words"] == target for r in after) != sum(r["words"] == target for r in before)):
                flag(f"protect[{i}]", matches(after), protected, "逐字保护位置或次数不符")
        else:
            require(present(rule["constraint"]), "语义及时点保护须说明不可改变的事实或条件")
            if constraints is not None:
                constraints.append(rule["constraint"])
            else:
                flag(f"protect[{i}]", protected, rule["constraint"], "须逐项回读新稿与前后场", "UNKNOWN")


def check(req, root):
    if req.get("task") == "publish":
        return dict(diagnostics=[], revision=identity(req["items"]))
    if req.get("task") == "write":
        return check_writing(req, root)
    if req.get("task") in ("character", "story", "plan"):
        return examine(req, root)
    require(len(labels(req, "select")) == 1, "每次核对一个明确范围")
    data = resolve(req, root)
    issues = data["diagnostics"]
    data.update(professional="NOT_EVALUATED", signed=False)
    if not data["units"]:
        return data
    source = data["units"][0]
    original = source["text"]
    if "candidate" in req:
        lines, loc, _ = read(req["candidate"], root)
        candidate = "\n".join(lines).strip("\n")
    else:
        candidate, loc = original, source["origins"]
    require(present(candidate), "审读稿为空")
    sha = digest(candidate)
    before, after = dialogue(original), dialogue(candidate)
    data.update(candidate_sha256=sha, candidate_origin=loc, original_lines=before,
                candidate_lines=after)

    def flag(field, actual, limit, reason, status="FAIL"):
        issues.append(issue(status, field, actual, limit, reason, "AUTHORIZATION"))

    try:
        base, proofs, ranges, timings = decisions(req, source, candidate)
    except (ValueError, KeyError, TypeError) as exc:
        flag("decisions", str(exc), "同版同范围用户决定", "核实原话与版本", "UNKNOWN")
        return data
    policy = {k: d["value"] for k, d in base.items()}
    data.update(policy=policy, decisions=proofs, ranges=[], local_timing=timings)
    old, new = original.split("\n"), candidate.split("\n")
    edits = set()
    has_action = any("action" in r[-1] for r in ranges)
    for a, b, c, d, choices in ranges:
        values = {k: v["value"] for k, v in choices.items()}
        action, mode = values.get("action"), values.get("permission")
        permission = choices.get("permission", {})
        field = f"original:{a+1}-{b}"
        changed = old[a:b] != new[c:d]
        data["ranges"].append(dict(original=[a+1, b], candidate=[c+1, d] if c < d else None,
                                   policy=values, changed=changed,
                                   sha256=digest("\n".join(new[c:d]))))
        if "duration" in values and not duration(values["duration"]):
            flag(field + ".duration", values["duration"], "自然、正整数秒或闭区间", "无效时长")
        if action not in ("只补", "改写"):
            if changed:
                flag(field, new[c:d], old[a:b], "未授权范围须逐字保留",
                     "FAIL" if action == "沿用" or len(ranges) > 1 else "UNKNOWN")
            elif action != "沿用" and (action is not None or not has_action):
                flag(field + ".action", action, "沿用、只补或改写", "缺决定、退回或暂缓，不能改稿", "UNKNOWN")
            continue
        if "candidate" not in req:
            flag("candidate", None, field, "修改须另给候选，不能据许可选稿", "UNKNOWN")
        if "protect" not in req:
            flag("protect", None, field, "先提取候选句并随稿核对", "UNKNOWN")
        if action == "只补":
            mode = "原文锁定"
        elif mode == "原文锁定" and ("scene" in permission or "line" in permission):
            if changed:
                flag(field, new[c:d], old[a:b], "局部锁定优先，补充调度须另有只补决定")
            continue
        elif mode not in MODES[1:]:
            flag(field + ".permission", mode, list(MODES[1:]), "改写权限缺失或与原文锁定冲突", "UNKNOWN")
            continue
        if mode == "深度改编" and not present(permission.get("boundary")):
            flag(field + ".boundary", None, "约定的故事和人物边界", "深度改编缺边界", "UNKNOWN")
        if mode not in ("原文锁定", "轻度润色", "自定义"):
            continue
        left = [r for r in before if a < r["line"] <= b]
        right = [r for r in after if c < r["line"] <= d]
        if not before and (mode != "原文锁定" or req.get("silent") is not True):
            flag("original_lines", [], "可定位对白", "回原文核对格式或无对白场", "UNKNOWN")
        if len(left) != len(right):
            flag(field, len(right), len(left), "对白增删或无法逐句对应")
        if mode == "原文锁定":
            # Additional directions may surround, but cannot replace, original lines.
            rest = iter(new[c:d])
            if not all(line in rest for line in old[a:b]):
                flag(field, new[c:d], old[a:b], "只补不得删除、改写或调换原有行")
            if [x for x in new[c:d] if SCENE.match(x.lstrip("# "))] != [
                    x for x in old[a:b] if SCENE.match(x.lstrip("# "))]:
                flag(field, new[c:d], old[a:b], "只补不得新增场次")
        else:
            allowed = {r["line"] for r in left}
            if mode == "自定义":
                limits = permission.get("limits", {})
                require(present(limits.get("forbid")) and present(limits.get("allow")),
                        "自定义须同时明确允许项和禁区")
                allowed = set(limits["lines"])
                require(allowed and all(type(n) is int for n in allowed)
                        and allowed <= {r["line"] for r in before}, "授权行须能定位到原稿对白")
            if b-a != d-c or any(old[i] != new[c+i-a] for i in range(a, b) if i+1 not in allowed):
                flag(field, new[c:d], old[a:b], "句内改写不得变更授权外正文、动作或场次")
        for prior, current in zip(left, right):
            keys = ["scene", "speaker", "separator"]
            if mode == "原文锁定":
                keys.append("words")
            elif current["line"]-c != prior["line"]-a or not present(current["words"]):
                flag(field, current, prior, "须保持原句所在行与发话内容")
            for key in keys:
                if prior[key] != current[key]:
                    flag(f"candidate:{current['line']}.{key}", current[key], prior[key],
                         f"与原稿第{prior['line']}行不符")
            pair = prior["words"], current["words"]
            if pair[0] != pair[1] and pair[::-1] in edits:
                flag(field, current, prior, "原句可能互换，逐句复核顺序", "UNKNOWN")
            edits.add(pair)

    check_protection(req.get("protect", []), before, after, flag)

    # A local signature never signs the entire candidate.
    if ("candidate" not in req and policy.get("action") == "沿用" and
            all("accept" not in r["policy"] for r in data["ranges"])):
        data["reuse_original"] = not issues
    elif policy.get("accept") != "确认" or any(
            r["policy"].get("accept") != "确认" for r in data["ranges"]):
        flag("accept", policy.get("accept"), sha, "待签或拒签，保留原有效版", "UNKNOWN")
    else:
        data["signed"] = not any(x["status"] in ("FAIL", "UNKNOWN") for x in issues)
    return data


def records(items, root, *, include_text=False):
    require(isinstance(items, dict) and items, "需提供有标识的事实片段")
    result = {}
    for key, row in items.items():
        require(present(key) and isinstance(row, dict), "请核对事实标识和内容")
        require(row.get("kind") in ("source", "character", "rule", "event", "scene", "promise", "capacity", "contract")
                and present(row.get("loc")) and present(row.get("revision")), key + " 缺类型、位置或版本")
        try:
            lines, origin, _ = read(row, root)
        except (OSError, ValueError, TypeError) as exc:
            raise ValueError(f"{key} {row['loc']} {exc}") from exc
        require(any(s.strip() for s in lines), key + " 缺正文")
        uses = row.get("uses", {})
        require(isinstance(uses, dict) and all(present(k) and present(v) for k, v in uses.items()),
                key + " 需按标识绑定采用版本")
        body = "\n".join(lines)
        if include_text or (row["kind"] == "source" and "quote" in row):
            row = dict(row, text=body)
        result[key] = dict(row, excerpt=digest(body), origin=origin, uses=uses)
    return result


def examine(req, root):
    return audit(req, records(req["facts"], root))


def audit(req, facts):
    task = req["task"]
    require(task in ("character", "story", "plan"), "请指定人物、故事或分集任务")
    partial = req.get("partial", False)
    require(type(partial) is bool, "partial 须为布尔值")
    problems, landing, identities = [], {}, {}
    expected = {"character": "character", "story": "event", "plan": "scene"}[task]

    def report(field, actual, limit, reason, status="FAIL"):
        problems.append(issue(status, field, actual, limit, reason, task.upper()))

    if task in ("character", "story") and partial:
        report("partial", True, "全部已提供来源", "局部试读只覆盖所选片段", "UNKNOWN")

    anchored = {k for k, v in facts.items() if v["kind"] == "source"}
    while True:
        more = {k for k, v in facts.items() if anchored.intersection(v["uses"])} - anchored
        if not more:
            break
        anchored.update(more)
    if not any(row["kind"] == expected for row in facts.values()):
        report("facts", list(facts), expected, "缺当前目标", "UNKNOWN")

    def ref(key, target, kind, field):
        require(present(target), key + "." + field + " 缺引用标识")
        if target not in facts[key]["uses"]:
            report(key + "." + field, target, "uses 中绑定采用版本", "引用未绑定", "UNKNOWN")
        other = facts.get(target)
        if other and other["kind"] != kind:
            report(key + "." + field, target, kind, "引用类型不符")
            return None
        return other

    def order(key, earlier, later, axis):
        if earlier not in facts or later not in facts:
            return
        pair = [facts[x].get(axis) for x in (earlier, later)]
        if not all(type(x) is int for x in pair):
            report(key + "." + axis, pair, [earlier, later], "先后未明确", "UNKNOWN")
        elif pair[0] >= pair[1]:
            report(key + "." + axis, pair, [earlier, later], "应严格先于后项，核实际发生与观众获知顺序")

    for key, row in facts.items():
        kind = row["kind"]
        if key not in anchored:
            report(key, row["loc"], "上游版本与片段", "无法追到来源或已选前提", "UNKNOWN")
        for target, rev in row["uses"].items():
            if target not in facts:
                report(key + ".uses", target, rev, "缺引用片段", "UNKNOWN")
            elif rev != facts[target]["revision"]:
                report(key + ".uses." + target, rev, facts[target]["revision"], "版本不符，核用户指定版")
        for person in labels(row, "actors"):
            ref(key, person, "character", "actors")
        if kind == "source" and any(k in row for k in ("character_id", "quote", "alias")):
            # Start from each source occurrence, including those omitted by the character.
            person, quote, alias = (row.get(k) for k in ("character_id", "quote", "alias"))
            field = key + ".character_id"
            if not present(person) or person not in facts:
                report(field, person, row["loc"], "原句对应人物未定或缺失，保留候选", "UNKNOWN")
                continue
            profile = facts[person]
            if profile["kind"] != "character":
                report(field, person, "character", "来源指向的对象不是人物")
                continue
            if key not in profile["uses"]:
                report(person + ".uses", key, row["loc"], "遗漏人物证据或别名，回读该处", "UNKNOWN")
                continue
            if profile["uses"][key] != row["revision"]:
                continue  # The version check on the consuming profile reports this mismatch.
            if not present(quote):
                report(key + ".quote", quote, row["loc"], "缺原句，先定位来源", "UNKNOWN")
                continue
            first = row["text"].find(quote)
            if first < 0:
                report(key + ".quote", quote, row["loc"], "指定范围没有该原句")
            elif row["text"].find(quote, first + 1) >= 0:
                report(key + ".quote", quote, row["loc"], "多处同句，缩小行域或补上下文", "UNKNOWN")
            elif "alias" in row and (not present(alias) or alias not in quote):
                report(key + ".alias", alias, quote, "原称与所引原句不符")
            else:
                identities.setdefault(person, {})[key] = dict(
                    alias=alias, quote=quote, loc=row["loc"], revision=row["revision"])
        if kind == "event":
            require(type(row.get("must_keep", False)) is bool, key + " must_keep 须为布尔值")
            require(type(row.get("selected", True)) is bool, key + " selected 须为布尔值")
            for rule in labels(row, "rules"):
                ref(key, rule, "rule", "rules")
            for person in labels(row, "informs"):
                ref(key, person, "character", "informs")
            for cause in labels(row, "after"):
                ref(key, cause, "event", "after")
                order(key, cause, key, "time")
            for person, origins in row.get("knows", {}).items():
                ref(key, person, "character", "knows")
                require(isinstance(origins, list) and origins, key + " 缺获知事件")
                for origin in origins:
                    prior = ref(key, origin, "event", "knows")
                    order(key, origin, key, "time")
                    if prior and person not in prior.get("informs", []):
                        report(key + ".knows." + person, origin, person, "回查谁实际获得信息",
                               "FAIL" if "informs" in prior else "UNKNOWN")
        elif kind == "scene":
            for field in ("primary", "echo"):
                events = row.get(field, [])
                require(isinstance(events, list), key + "." + field + " 须为数组")
                for event in events:
                    ref(key, event, "event", field)
                    if field == "primary":
                        landing.setdefault(event, []).append(key)
                    elif event in row.get("primary", []):
                        report(key + ".echo", event, "主落点或回响", "同处重复归属")
        if kind in ("event", "scene"):
            for prop, previous in row.get("carry", {}).items():
                prior = ref(key, previous, kind, "carry")
                if prior:
                    order(key, previous, key, "time")
                    a = prior.get("outgoing", {}).get(prop)
                    b = row.get("incoming", {}).get(prop)
                    if not (present(a) and present(b)):
                        report(key + ".carry." + prop, [a, b], previous, "缺交接状态", "UNKNOWN")
                    elif a != b:
                        report(key + ".incoming." + prop, b, [previous, a], "核实中间转手或修正入口")
        elif kind == "promise":
            unit = "event" if task == "story" else None
            for field in ("seed", "payoff"):
                if not row.get(field):
                    report(key + "." + field, row["loc"], "承诺与兑现位置", "缺事件或场次",
                           "UNKNOWN" if partial else "FAIL")
                else:
                    target = row[field]
                    require(present(target), key + "." + field + " 缺引用标识")
                    if unit is None and target in facts:
                        unit = "event" if facts[target]["kind"] == "event" else "scene"
                    ref(key, target, unit, field)
            if row.get("seed") and row.get("payoff") and row["seed"] != row["payoff"]:
                order(key, row["seed"], row["payoff"], "show")
        elif kind == "capacity":
            if not any(facts.get(k, {}).get("kind") == "event" for k in row["uses"]):
                report(key + ".uses", list(row["uses"]), "事件负荷依据", "缺容量所据事件", "UNKNOWN")
            counts = [row.get(k) for k in ("episode_range_min", "recommended_episode_count",
                                            "episode_range_max")]
            if any(n is None for n in counts):
                report(key + ".range", counts, "下限、建议、上限", "缺容量判断", "UNKNOWN")
            elif not all(type(n) is int and n > 0 for n in counts) or counts != sorted(counts):
                report(key + ".range", counts, "正整数且下限 ≤ 建议 ≤ 上限", "回查不可拆事件及可用断点")
            if row.get("exact_count_locked") is not False:
                report(key + ".exact_count_locked", row.get("exact_count_locked"), False,
                       "故事诊断不能锁定集数", "FAIL" if "exact_count_locked" in row else "UNKNOWN")

    for key, row in facts.items():
        if row["kind"] != "event":
            continue
        places = landing.get(key, [])
        wanted = int(row.get("selected", True) or row.get("must_keep", False))
        if len(places) > wanted or (task == "plan" and len(places) < wanted):
            report(key + ".primary", places, wanted, "核总表与各场的主事件",
                   "UNKNOWN" if partial and not places else "FAIL")
    contracts = [k for k, v in facts.items() if v["kind"] == "contract"]
    if task == "plan" and not contracts and any(
            v["kind"] == "scene" and "episode" in v for v in facts.values()):
        report("contract", None, "规划约定", "已编号，缺精确数及同版容量", "UNKNOWN")
    if task == "plan" and contracts:
        require(len(contracts) == 1, "只采用同一版规划约定")
        name, = contracts
        contract = facts[name]
        capacity = ref(name, contract.get("capacity_id"), "capacity", "capacity_id")
        exact = contract.get("exact_episode_count")
        require(type(exact) is int and exact > 0, name + " 缺正整数总集数")
        if capacity and not any(d["field"].startswith(contract["capacity_id"] + ".") for d in problems):
            gate = count_gate(contract, capacity)
            conflict = contract.get("capacity_conflict_audit", {})
            expected = gate.get("conflict_status", gate["status"])
            if conflict.get("conflict_status", expected) != expected:
                report(name + ".conflict_status", conflict["conflict_status"], expected, "回查容量区间")
            if "exact_episode_count" not in gate:
                report(name + ".capacity", gate, "同版二次决定及可行解", "回容量损益审计")
        first, covered, order_by_show = {}, set(), []
        for key, row in facts.items():
            if row["kind"] != "scene":
                continue
            if name not in row["uses"]:
                report(key + ".uses", name, "规划约定版本", "场次未绑定采用的总数", "UNKNOWN")
            ep = row.get("episode")
            require(type(ep) is int and 1 <= ep <= exact and type(row.get("show")) is int,
                    key + " 核集号与呈现次序")
            order_by_show.append((row["show"], ep))
            if row.get("primary"):
                covered.add(ep)
            if ep not in first or row["show"] < facts[first[ep]]["show"]:
                first[ep] = key
        if not partial:
            ordered = sorted(order_by_show)
            if any(x >= y or a > b for (x, a), (y, b) in zip(ordered, ordered[1:])):
                report(name + ".show", ordered, "按集推进", "核逐集首场与呈现次序")
        if len(covered) != exact:
            report(name + ".episodes", sorted(covered), exact, "逐集核主事件和总数",
                   "UNKNOWN" if partial else "FAIL")
        for key, row in facts.items():
            if row["kind"] != "promise":
                continue
            seed, pay = (facts.get(row.get(k), {}) for k in ("seed", "payoff"))
            if seed.get("kind") != "scene" or pay.get("kind") != "scene":
                continue  # Story-level candidate or missing reference, checked above.
            ep = seed["episode"]
            if row.get("status") == "BROKEN":
                report(key + ".status", "BROKEN", "可兑现", "退回分集重排")
            if row.get("hook_type") == "CLOSURE":
                if ep != exact or pay["episode"] != ep or row.get("payoff_episode") != "SELF":
                    report(key + ".payoff_episode", ep, exact, "终局须在末集闭合")
            elif "hook_type" in row or pay["episode"] != ep:
                if (type(row.get("payoff_episode")) is not int or row["payoff_episode"] != pay["episode"]
                        or pay["episode"] <= ep):
                    report(key + ".payoff_episode", row.get("payoff_episode"), pay["episode"], "兑现集与实际场次冲突")
                opening = first.get(ep + 1)
                if not opening or row.get("next_scene") != opening or opening not in row["uses"]:
                    report(key + ".next_scene", row.get("next_scene"), opening, "核次集首场承接")
                elif not present(row.get("next_action")) or row["next_action"] != facts[opening].get("first_action"):
                    report(key + ".next_action", row.get("next_action"), opening, "承诺未落到次集首动")
    return dict(diagnostics=problems, primary=landing, identities=identities, professional="NOT_EVALUATED",
                evidence={k: [v["loc"], v["revision"], v["excerpt"]] for k, v in facts.items()})


def impact(req, root):
    before = records(req["before"], root)
    now = records(req["facts"], root)
    result = audit(req, now)
    consumers = {}
    for group in (before, now):
        for key, row in group.items():
            for source in row["uses"]:
                consumers.setdefault(source, set()).add(key)

    def signature(row):
        if row:
            return {k: row[k] for k in ("kind", "revision", "loc", "excerpt", "uses", "actors",
                    "after", "informs", "knows", "selected", "must_keep", "time", "show", "primary", "echo",
                    "carry", "incoming", "outgoing", "seed", "payoff", "rules",
                    "episode_range_min", "recommended_episode_count", "episode_range_max",
                    "exact_count_locked", "capacity_id", "episode_count_mode", "user_requested_episode_count",
                    "exact_episode_count", "capacity_conflict_audit", "confirmation", "episode", "first_action",
                    "next_action", "next_scene", "payoff_episode", "hook_type", "status", "source_scope",
                    "character_id", "alias", "quote") if k in row}

    changed = {k for k in before.keys() | now.keys()
               if signature(before.get(k)) != signature(now.get(k))}
    seen, todo = set(changed), list(changed)
    while todo:
        for user in consumers.get(todo.pop(), ()):
            if user not in seen:
                todo.append(user)
                seen.add(user)
    if changed - consumers.keys():
        result["diagnostics"].append(issue("WARN", "unlinked", sorted(changed - consumers.keys()),
                                           "查使用范围", "无已知使用方，不能推断全局无影响", req["task"].upper()))
    removed_events = [k for k in changed if k not in now and before[k]["kind"] == "event"
                      and (before[k].get("selected", True) or before[k].get("must_keep"))]
    if removed_events:
        result["diagnostics"].append(issue("UNKNOWN", "before", sorted(removed_events),
                                           "核删减依据及替代位置", "原选定事件被删除，需核后文损失", req["task"].upper()))
    result.update(changed=sorted(changed), affected=sorted(seen - changed),
                  unlinked=sorted(changed - consumers.keys()), outside=sorted(now.keys() - seen))
    return result


def bound_unit(ref, episode, root, diagnostics, field):
    """Resolve the whole selected unit, including collections and ordered fragments."""
    key = str(episode)
    result = resolve(dict(sources=ref.get("sources", []), select=[key]), root)
    for problem in result["diagnostics"]:
        problem["field"] = problem["evidence"] = field + "." + problem["field"]
        diagnostics.append(problem)
    unit = next(iter(result["units"]), None)
    headings = [label for label, _, _ in spans({}, unit["text"].split("\n"),
                                               {"name": "正文"}) if label.isdecimal()] if unit else []
    if not unit or unit["sha256"] != ref.get("sha256") or (headings and headings != [key]):
        diagnostics.append(issue("UNKNOWN", field + ".sha256", unit and unit["sha256"], ref.get("sha256"),
                                 f"按选定第{key}集完整原件核对，不能用摘要替代", "WRITE"))
    elif not any(x["status"] in ("UNKNOWN", "FAIL") for x in result["diagnostics"]):
        return unit


def batch_read(req, root, data):
    """Read the review window, never infer production progress from filenames."""
    first, batch = req["episode"], req["batch"]
    total, drafts = batch["total"], batch["drafts"]
    require(type(first) is type(total) is int and isinstance(drafts, list) and drafts
            and first + len(drafts) - 1 <= total, "batch 核对起集、总集数和连续正文")
    issues = data["diagnostics"]
    window = []
    if first > 1 and "previous" in data:
        window.append(data["previous"])
    for n, ref in enumerate(drafts, first):
        unit = bound_unit(ref, n, root, issues, f"batch.drafts.{n}")
        if unit:
            window.append(unit)
    following = first + len(drafts)
    if following <= total:
        card = bound_unit(batch.get("next_card", {}), following, root, issues, "batch.next_card")
        if card:
            data["next_card"] = card
    else:
        require("next_card" not in batch, "末批核结局，不接不存在的后卡")
    if any(x["status"] in ("FAIL", "UNKNOWN") for x in issues):
        return
    data["readthrough"] = window
    if "continuity" not in batch:
        return
    prior = None
    for unit in window:
        key = unit["unit"]
        field = "batch.continuity." + key
        try:
            ref = batch["continuity"][key]
            require(present(ref.get("sha256")), "缺连续性原件摘要")
            lines, origin, _ = read(ref, root)
            state = json.loads("\n".join(lines), object_pairs_hook=unique)
            require(state["script_sha256"] == unit["sha256"], "连续性所据正文已变")
            for side in ("entry", "exit"):
                require(isinstance(state[side], dict) and state[side]
                        and all(present(v) for v in state[side].values()), side + " 缺交接事实")
            unit["continuity"] = dict(origin=origin, state=state)
        except (KeyError, OSError, ValueError, TypeError, AttributeError) as exc:
            issues.append(issue("UNKNOWN", field, str(exc), unit["sha256"], "回查同版连续性及正文", "WRITE"))
            prior = None
            continue
        if prior:
            for name, value in prior.items():
                actual = state["entry"].get(name)
                if actual != value:
                    issues.append(issue("FAIL" if actual else "UNKNOWN", field + ".entry." + name,
                                        actual, value, "核前集出口，跳时或转手从承接前态起写变化", "WRITE"))
        prior = state["exit"]


def writing_context(req, root, data):
    """Return the actual adjacent text and planning evidence to the writer."""
    diagnostics = data["diagnostics"]
    data["professional"] = "NOT_EVALUATED"
    episode = req.get("episode")
    require(episode == "standalone" or (type(episode) is int and episode > 0),
            "episode 须为正整数，独立作品或局部诊断用 standalone")
    if episode != "standalone" and episode > 1:
        unit = bound_unit(req.get("previous", {}), episode - 1, root, diagnostics, "previous")
        if unit:
            data["previous"] = unit
    if "facts" in req:
        facts = records(req["facts"], root, include_text=True)
        plan = audit(dict(task="plan", partial=req.get("partial", False)), facts)
        diagnostics.extend(plan["diagnostics"])
        data["context"] = facts
        data["primary"] = plan["primary"]


def table_read(entries, lines, rows):
    """Union timed spans per successive scene. Gaps need their own evidence."""
    groups = {}
    scene = 0
    scene_at = {}
    required, covered = set(), set()
    estimates = {}
    speech = {row["line"]: row for row in rows}
    for i, line in enumerate(lines, 1):
        if SCENE.match(line.lstrip("# ")):
            scene = i
            groups[scene] = []
        elif line.strip() and not re.match(r"^(?:出场(?:人物)?)[:：]", line.strip()) and not EP.match(line.lstrip("# ")):
            required.add(i)
        scene_at[i] = scene
    require(isinstance(entries, list) and entries, "须给出桌读区间")
    for i, entry in enumerate(entries):
        n, start, stop = entry["line"], entry["start_ms"], entry["end_ms"]
        require(all(type(v) is int for v in (n, start, stop)) and
                1 <= n <= len(lines) and present(lines[n-1]) and 0 <= start < stop,
                f"reading[{i}] 核对正文行和起止毫秒")
        require(n in required, f"reading[{i}] 须指向实际表演行")
        covered.add(n)
        groups.setdefault(scene_at[n], []).append((start, stop))
        extras = ("pause_ms", "stress_ms", "tail_ms")
        if "rate" in entry or any(k in entry for k in extras):
            row = speech.get(n)
            require(row and row["breaths"] and row["channel"] != "待辨" and str(n) not in estimates,
                    f"第{n}行须为可辨的发声行，每行仅估读一次")
            rate = entry.get("rate")
            require(type(rate) in (int, float) and 0 < rate < float("inf"), f"第{n}行核每秒字数")
            delay = [entry.get(k, 0) for k in extras]
            require(all(type(x) is int and x >= 0 for x in delay), f"第{n}行核停顿、重音和拖尾毫秒")
            net = sum(row["breaths"])
            ms = (Decimal(net * 1000) / Decimal(str(rate))).to_integral_value(rounding="ROUND_CEILING")
            estimates[str(n)] = dict(chars=net, rate=rate, estimate_ms=int(ms) + sum(delay),
                                     available_ms=stop-start)
    uncovered = required - covered
    require(not uncovered, f"正文行 {sorted(uncovered)} 未排入桌读，核同步动作、停顿或独立反应")
    missing = [i for i, intervals in groups.items() if not intervals]
    require(not missing, f"场头行 {missing} 缺桌读区间")
    totals = {}
    for scene, spans_ms in sorted(groups.items()):
        end = 0
        for start, stop in sorted(spans_ms):
            require(start <= end, f"场头行 {scene} 在 {end} 毫秒后缺区间，核反应、静默或转场")
            end = max(end, stop)
        totals[str(scene)] = end
    return totals, estimates


E41_HOMOGENEOUS_TITLE_WORDS = (
    "霸总", "霸道总裁", "龙王", "战神归来", "神豪", "重生", "逆袭", "甜宠", "穿越",
    "闪婚豪门", "娇妻", "嫩模", "一夜情", "跪舔"
)
E42_MINOR_REDLINE_WORDS = (
    "校霸", "校园霸凌", "逼小学生下跪", "逼初中生下跪", "初中生怀孕",
    "高中生怀孕", "殴打小学生", "校园暴力", "带人堵厕所", "扒校服"
)
E43_OLD_TROPE_WORDS = (
    "武装直升机", "九龙令", "九龙玄铁令", "泔水桶", "从我胯下爬", "胯下之辱",
    "狗食盆", "黑卡无限", "十个亿零花钱", "亿万黑卡"
)
OPEN_BAN_WORDS = ["早晨起床", "起床", "拉窗帘", "太阳升起", "醒过来", "走在路上",
                  "整理衣服", "开车上班", "喝咖啡闲聊", "悠闲的清晨", "阳光明媚的早晨"]

CONFLICT_SIGNALS = ["！?", "！", "枪", "刀", "巴掌", "扔", "砸", "吼",
                    "逼", "跪", "撕", "拍在", "顶在", "推", "踹", "骂", "羞辱", "退婚",
                    "病危", "签字", "死", "滚", "住手", "救", "断裂", "炸", "烧", "血", "休书"]
ACTION_SIGNALS = ["囤", "搬", "扛", "抬", "焊", "封", "锁", "插销", "装箱", "码",
                  "发电机", "钢板", "密封", "加固", "抢购", "屯", "备货", "储", "水桶",
                  "断电", "停水", "挖", "砌", "钻", "拧", "钉", "背", "贴", "算"]
REDLINE_WORDS = ["断肢", "开膛", "破肚", "身首异处", "凌迟", "活埋", "注射死刑", "吸毒",
                 "制毒", "自杀方法", "下蛊害人", "蛊毒害人", "真实的国家机关"]


def format_observations(body, prior, market):
    """Reproduce the annotated format's measurements, never gate a free-form script."""
    require(market in ("domestic", "overseas"), "核对题材参照市场")
    lines = body.splitlines()
    header = "\n".join(lines[:3])
    long, anime = "长档" in header, "漫剧" in header
    mode = re.search(r"【冲突形态】[：:]\s*([^\n【]{1,30})", body)
    tag = re.split(r"[／/\s、,，]", mode[1].strip())[0] if mode else ""
    action, mixed = "行动" in tag, "混合" in tag
    lo, hi = ((660, 1150) if anime else (820, 1400)) if long else ((330, 620) if anime else (480, 850))
    seconds = re.search(r"【本集时长】[：:]?\s*(\d+)", body)
    if seconds and int(seconds[1]):
        rates = (3.5, 5.5) if action else (4.2, 6.5) if mixed else (5, 7.6)
        lo, hi = (round(int(seconds[1]) * k) for k in rates)
    cap_time = re.search(r"【本集时长】[：:]\s*(\d+)", body)
    cap = max(3 if long else 2, round(int(cap_time[1]) / 75) if cap_time else 0)
    scenes = len(re.findall(r"^\[场景\]|^【场景】|^##?\s*场景", body, re.M))
    minimum = 8 if long else 4
    floor = max(3, minimum // 2) if action else max(4, minimum - 2) if mixed else minimum
    speech = re.compile(r"^([\u4e00-\u9fa5A-Za-z0-9]{1,8})(?:（[^）]*）|\([^)]*\))?\s*[:：]\s*(.+)$")
    voices = {"内心独白", "独白", "心声", "旁白", "画外音", "画面字幕", "字幕"}
    strip = re.compile(r"""[\s，。！？；：、…—\-·“”"'‘’（）()《》!?.]""")
    # E20 keeps straight apostrophes. N12–14 keep ASCII hyphens.
    note_strip = re.compile(strip.pattern.replace(r"\-", "－"))
    action_strip = re.compile(strip.pattern.replace("'", ""))
    actions, opening, repeats = {}, [], []
    note_lengths = []
    count = net = run = peak = 0
    previous = {"".join(m[2].split()) for line in prior.splitlines()
                if (m := speech.match(line.strip())) and m[1] not in voices}
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        if len(opening) < 3 and not line.startswith(("#", ">", "第", "【", "[", "-", "*", "|", "===")):
            opening.append(line)
        if line.startswith(("△", "▲")):
            value = line[1:]
            actions[n] = len(action_strip.sub("", value))
            note_lengths.append(len(note_strip.sub("", value)))
        elif line.startswith("【本集断章卡点】"):
            value = re.sub(r"^【本集断章卡点】\s*[:：]?\s*", "", line)
        elif m := speech.match(line):
            value = m[2]
            if m[1] not in voices:
                count += 1
                normalized = "".join(value.split())
                if len(normalized) >= 8 and normalized in previous:
                    repeats.append(n)
                run = run + 1 if len(note_strip.sub("", value)) <= 4 else 0
                peak = max(run, peak)
        else:
            continue
        net += len(strip.sub("", value))
    head = "".join(opening)
    banned = [w for w in OPEN_BAN_WORDS if w in head]
    end = re.search(r"【本集断章卡点】(.{0,200})", body, re.S)
    tail = re.search(r"【本集断章卡点】\s*[:：]?\s*(.*)", body)
    question = re.search(r"【质疑者配角】[：:]\s*([^\n]*)", body)
    risks = {"E10": REDLINE_WORDS, "E42": E42_MINOR_REDLINE_WORDS}
    if market == "domestic":
        risks.update(E41=E41_HOMOGENEOUS_TITLE_WORDS, E43=E43_OLD_TROPE_WORDS)
    notes = {key: [i for i, line in enumerate(lines[:5] if key == "E41" else lines, 1)
                   if any(word in line for word in words)] for key, words in risks.items()}
    notes.update(E1=net < lo or net > hi, E3=not scenes or scenes > cap,
                 E4=bool(banned) or not any(w in head for w in CONFLICT_SIGNALS + (ACTION_SIGNALS if action else [])),
                 E5=banned, E6=not re.search(r"【本集断章卡点】|\[本集断章", body)
                 or bool(end and not re.search("黑屏|悬念|下滑|解锁", end[1])),
                 E7=not re.search(r"【情绪流变】.*(->|➔|→)", body), E8=repeats, E9=count < floor,
                 E20=[i for i, size in actions.items() if size > 40],
                 E23=bool(action and question and question[1].strip() in ("", "无", "无。", "—", "-")),
                 N12=peak >= 5, N13=not (action or mixed) and len(actions) >= 12
                 and sum(note_lengths) <= 14 * len(actions) and count <= minimum,
                 N14=net <= lo + 15 and (not tail or len(note_strip.sub("", tail[1])) < 20))
    return dict(net=net, band=[lo, hi], below_half=net < lo / 2, scenes=scenes, cap=cap,
                dialogue=count, minimum=floor, opening=opening,
                observations={k: v for k, v in notes.items() if v})


def check_labels(lines, problems):
    for n, line in enumerate(lines, 1):
        label = line.strip().lstrip("# -*")
        if re.match(r"^(?:【D1[~～—-]D5 落位核销】|【创作笔记】|【导演戏核思考单】|"
                    r"(?:SOURCE_TRACE|BEAT|SCENE_OBJECTIVE|DIALOGUE_FUNCTION|SCRIPT_VERSION|"
                    r"EPISODE_ID|DURATION_TARGET|机位|运镜|景别|剪辑指令)\s*[:：])", label):
            problems.append(issue("FAIL", f"candidate:{n}", line, "仅可表演正文",
                                  "把工作字段移回依据，制作指令不入净稿", "WRITE"))


def check_page(req, body, rows, problems):
    """Check explicit evidence against the actual page, not the quality of the scene."""
    lines = body.split("\n")
    check_labels(lines, problems)
    for row in rows:
        if re.fullmatch(r"(?:人物|角色|主角|VO|OS|.+\s+(?:VO|OS))", row["speaker"], re.I):
            problems.append(issue("UNKNOWN", f"candidate:{row['line']}.speaker", row["speaker"],
                                  "具体人物和括号声道", "核对发声人和听者，不把通道当角色", "WRITE"))
    for label, refs in req.get("evidence", {}).items():
        require(present(label) and isinstance(refs, list) and refs, "核对正文引文组和落点")
        for ref in refs:
            n, text = ref["line"], ref["quote"]
            require(type(n) is int and present(text), "引文需要行号和原文")
            actual = lines[n-1] if 1 <= n <= len(lines) else None
            if not actual or text not in actual:
                problems.append(issue("FAIL", f"evidence.{label}:{n}", actual, text,
                                      "回读同版正文，核引文位置或补回缺失的戏", "WRITE"))


def check_writing(req, root):
    require("batch" not in req, "批末连读用 assemble，check 逐集核对")
    mode = req.get("mode")
    require(mode in ("原创", "改编", "外稿"), "核对 mode 与实际材料，成稿须按外稿授权")
    lines, origin, _ = read(req["candidate"], root)
    body = "\n".join(lines).strip("\n")
    require(present(body), "剧本正文为空")
    if mode == "外稿":
        data = check(dict(req, task="external", candidate={"text": body}), root)
    else:
        data = resolve(req, root)
        if mode == "改编":
            require(data["units"], "改编须有实际原文")
        require(not req.get("decisions") and not req.get("protect"),
                "外稿决定及保护请走外稿模式，创作逐字原句用 key_lines")
    writing_context(req, root, data)
    problems = data["diagnostics"]
    rows = data["candidate_lines"] if "candidate_lines" in data else dialogue(body)
    data.update(candidate_sha256=digest(body), candidate_origin=origin, candidate_lines=rows)
    check_page(req, body, rows, problems)
    if req["episode"] != "standalone":
        titles = [u for u, _, _ in spans({}, body.split("\n"), {"name": "正文"}) if u.isdecimal()]
        if titles and titles != [str(req["episode"])]:
            problems.append(issue("FAIL", "candidate.episode", titles, req["episode"],
                                  "按本集范围重选正文，合集须先分集", "WRITE"))
    for row in rows:
        if row["channel"] == "待辨":
            problems.append(issue("UNKNOWN", f"candidate:{row['line']}.channel", row["speaker"],
                                  "内心或真实场外发声", "回查谁听见及后果，不改原件", "WRITE"))
        elif row["channel"] in ("开口", "场外实声") and max(row["breaths"], default=0) > 25:
            problems.append(issue("WARN", f"candidate:{row['line']}.breaths", row["breaths"], 25,
                                  "复读长气口，核宣判等例外，锁句不改", "WRITE"))
    previous = data.get("previous", {}).get("text", "")
    if "reference_market" in req or re.search(
            r"(?m)^(?:【(?:场景|冲突形态|本集时长|本集断章卡点)】|\[场景\]|##?\s*场景|[△▲])", body):
        data["reference"] = format_observations(body, previous, req.get("reference_market", "domestic"))
    prior = dialogue(previous)
    by_words = {}
    for row in prior:
        by_words.setdefault(row["words"], []).append(row)
    data["reprises"] = [dict(previous=by_words[r["words"]], current=r)
                        for r in rows if r["words"] in by_words]
    if data["reprises"]:
        problems.append(issue("WARN", "reprises", data["reprises"], "对读前后场功能",
                              "同句可能承接或复读，核指向、代价与许可", "WRITE"))

    sources = {u["unit"]: u["text"].split("\n") for u in data["units"]}
    rules = req.get("key_lines", [])
    require(isinstance(rules, list), "key_lines 须为数组")
    data["correspondence"] = []
    for i, rule in enumerate(rules):
        source = sources.get(rule["unit"], [])
        n, quote = rule["line"], rule["quote"]
        field = f"key_lines[{i}]"
        require(type(n) is int and present(quote) and present(rule["speaker"])
                and isinstance(rule["scene"], str), field + " 缺行、原句、说话人或场头")
        if not 1 <= n <= len(source) or quote not in source[n-1]:
            problems.append(issue("UNKNOWN", field, [rule["unit"], n], quote,
                                  "回查原文位置及版本", "WRITE"))
            continue
        hits = [r for r in rows if r["words"] == quote]
        data["correspondence"].append(dict(source=rule, matches=hits))
        expected = [(rule["scene"], rule["speaker"])]
        expected.extend((x["scene"], x["speaker"]) for x in rule.get("echoes", []))
        actual = [(r["scene"], r["speaker"]) for r in hits]
        if actual[:1] != expected[:1] or sorted(actual[1:]) != sorted(expected[1:]):
            problems.append(issue("FAIL", field, hits, expected,
                                  "先主用后回响，核逐字原句的场次、归属和次数", "WRITE"))

    target = data.get("policy", {}).get("duration") if mode == "外稿" else req.get("duration")
    require(mode != "外稿" or "duration" not in req, "外稿时长只取同版用户决定")
    local = data.get("local_timing", [])
    if target is not None or local:
        if (target is not None and not duration(target)) or any(not duration(x["duration"]) for x in local):
            problems.append(issue("UNKNOWN", "duration", target, "自然、正整数秒或闭区间",
                                  "核对桌读目标", "SHOOTABILITY"))
            return data
        try:
            totals, estimates = table_read(req.get("reading"), body.split("\n"), rows)
        except (ValueError, KeyError, TypeError) as exc:
            problems.append(issue("UNKNOWN", "reading", str(exc), target,
                                  "核实桌读片段后重算", "SHOOTABILITY"))
        else:
            total = sum(totals.values())
            data.update(scene_ms=totals, total_ms=total, estimates=estimates)
            for n, item in estimates.items():
                if item["rate"] > 7:
                    problems.append(issue("UNKNOWN", f"reading:{n}.rate", item["rate"],
                                          "仅限用户明确授权的特定短句", "回查原话与演法", "SHOOTABILITY"))
                if item["estimate_ms"] > item["available_ms"]:
                    problems.append(issue("WARN", f"reading:{n}", item, item["available_ms"],
                                          "按所选演法超出区间，复读停连，不自动加速删句", "SHOOTABILITY"))
            targets = [("total_ms", total, target)]
            for block in local:
                first, last = block["lines"]
                intervals = sorted((e["start_ms"], e["end_ms"]) for e in req["reading"]
                               if first <= e["line"] <= last)
                field = f"reading:{first}-{last}"
                if not intervals:
                    problems.append(issue("UNKNOWN", field, [], block["duration"],
                                          "局部时长未对应实际表演行", "SHOOTABILITY"))
                    continue
                elapsed = end = 0
                for start, stop in intervals:
                    elapsed += max(0, stop - max(start, end))
                    end = max(stop, end)
                block["total_ms"] = elapsed
                targets.append((field, elapsed, block["duration"]))
            for field, actual, limit in targets:
                if limit in (None, "自然"):
                    continue
                lo, hi = limit if isinstance(limit, list) else (limit, limit)
                gap = actual - min(max(actual, lo * 1000), hi * 1000)
                if gap:
                    problems.append(issue("WARN", field, actual, [lo * 1000, hi * 1000],
                                          f"与最近边界相差 {gap} 毫秒，按权限调整后复读", "SHOOTABILITY"))
    return data


SEATS = ("故事主编", "商业主编", "核心观众", "新观众", "连看观众")
WEIGHTS = (25, 25, 17, 17, 16)
CAPS = (12, 13, 10, 10, 10, 12, 10, 8, 8, 7)
GATES = {"来源", "叙事完整", "相邻连续", "独立理解", "钩子兑现", "价值与合规"}
WORKS = {"全剧/创意": "创意提案.md", "全剧/角色": "人物设定.md", "全剧/故事": "全剧圣经.md",
         "全剧/分集规划": "分集总表.md", "全剧/写作": "写作策略.md"}


def encoded(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2) + "\n"


def identity(obj):
    return digest(encoded(obj))


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def inside(base, name):
    path = base / name
    require(path.is_relative_to(base) and path.resolve() == path and ".." not in path.parts
            and path != base, f"路径越界或含链接 {name}")
    return path


def replace_file(path, text, *, immutable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if immutable and path.exists():
        require(path.read_bytes() == text.encode(), f"{path} 已冻结，另开版本")
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        stream.write(text.encode())
        stream.flush()
        os.fsync(stream.fileno())
    try:
        if immutable:
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def document(ref, root):
    require(present(ref.get("file")), "缺原件路径")
    path = root / ref["file"]
    require(path.is_file(), f"{path} 缺原件")
    lines, origin, size = read({k: ref[k] for k in ("file", "lines") if k in ref}, root)
    body = "\n".join(lines).strip("\n")
    require(present(body), f"{path} 片段为空")
    require(digest(body) == ref.get("sha256"), f"{path} 第{origin['first']}行起摘要不符，回查原件")
    return body, size


def decision(path, key, scope, revision, choices):
    proof = load_json(path)
    require(proof.get("source") == "user" and proof.get("revoked", False) is False and
            all(present(proof.get(k)) for k in ("evidence", "decision_id", "decided_at")) and
            proof.get("key") == key and proof.get("value") in choices and
            proof.get("scope") == sorted(scope) and proof.get("revision") == revision,
            f"{path} 核实用户原话、未撤回决定、范围和版本 {key}")
    return proof


def review_score(report, bodies):
    """Calculate a conditional recommendation. Independence is not machine-verifiable."""
    gates, seats = report["gates"], report["seats"]
    require(set(gates) == GATES and set(seats) == set(SEATS), "缺六项结论或五席原评")
    require(all(x in ("通过", "失败") for x in gates.values()), "硬门有未评项")
    require(type(report.get("blocking")) is bool and type(report.get("priority")) is bool,
            "核实阻断和最高优先问题")
    unit = report.get("score_unit", "折算分")
    require(unit in ("十分制", "折算分"), "十维须统一为十分制或折算分")
    totals, intentions, opinions = [], [], set()
    for role, weight in zip(SEATS, WEIGHTS):
        row = seats[role]
        require(row.get("panel_weight_percent", weight) == weight, role + " 席位权重不符")
        require(row.get("revision") == {k: digest(v) for k, v in bodies.items()},
                role + " 稿件版本或范围不符")
        require(row.get("score_unit", unit) == unit, role + " 评分单位不一致")
        require(not row.get("exposure") and not report.get("exposure"),
                "首读受到污染，另开轮次由未接触旧评的读者重读")
        for key, note in row["evidence"].items():
            n = note["line"]
            lines = bodies[key].splitlines()
            require(type(n) is int and 1 <= n <= len(lines) and present(note["quote"]) and
                    note["quote"] in lines[n-1], f"{role} {key} 第{n}行证据无法定位")
        require(set(row["evidence"]) == set(bodies) and present(row.get("opinion")),
                role + " 缺各集场句证据或原评")
        opinions.add("".join(row["opinion"].split()))
        points = row["scores"]
        require(isinstance(points, list) and len(points) == len(CAPS) and
                all(type(p) in (int, float) and 0 <= p <= (10 if unit == "十分制" else cap)
                    for p, cap in zip(points, CAPS)),
                role + " 维度分越界")
        values = [Decimal(str(p)) for p in points]
        if unit == "十分制":
            values = [v * cap / 10 for v, cap in zip(values, CAPS)]
        totals.append(sum(values))
        require(Decimal(str(row.get("weighted_total", totals[-1]))) == totals[-1], role + " 个人总分不符")
        if role in SEATS[2:]:
            require(row["watch"] in ("强烈追看", "愿看", "不愿看"), role + " 缺观众选择")
            intentions.append(row["watch"])
    require(len(opinions) == 5, "原评重复，退回独立复读")
    for dispute in report["disputes"]:
        require(present(dispute.get("evidence")) and present(dispute.get("ruling")),
                "异议缺依据或裁决")
    score = sum(p*w for p, w in zip(totals, WEIGHTS)) / 100
    willing = 3 - intentions.count("不愿看")
    if report["blocking"] or "失败" in gates.values() or score < 70:
        grade = "NOT_READY"
    elif (score >= 90 and min(totals[:2]) >= 88 and min(totals) >= 80 and
          intentions.count("强烈追看") >= 2 and willing == 3 and not report["priority"]):
        grade = "S"
    elif score >= 80 and min(totals[:2]) >= 78 and min(totals) >= 70 and willing >= 2:
        grade = "A"
    else:
        grade = "B"
    require(report.get("grade", grade) == grade and Decimal(str(report.get("total", score))) == score and
            Decimal(str(report.get("composite_score", score))) == score,
            "原等级或综合分与复算不符")
    return dict(grade=grade, total=str(score), scores=dict(zip(SEATS, map(str, totals))),
                decision="AWAITING_USER_DECISION", selected_action="NONE",
                allowed_user_actions=["PROCEED_CURRENT", "REFINE_OR_REWRITE"],
                risk_acceptance_required=grade in ("B", "NOT_READY"),
                independence="NOT_EVALUATED", professional="NOT_EVALUATED", diagnostics=[])


def review_bodies(frozen, root):
    require(frozen and all(re.fullmatch(r"(?:EP|SEQ)[0-9]{4,}", k) for k in frozen),
            "按集或序列冻结完整正文")
    numbers = sorted(int(k.lstrip("EPSEQ")) for k in frozen)
    require(len({k.rstrip("0123456789") for k in frozen}) == 1 and
            numbers == list(range(numbers[0], numbers[0] + len(numbers))), "送审范围须连续且同类")
    bodies, paths = {}, set()
    for key in sorted(frozen, key=lambda k: int(k.lstrip("EPSEQ"))):
        item = frozen[key]
        require(set(item) == {"file", "version", "sha256"} and present(item["version"]),
                f"{key} 需指定同版完整正文路径、版本和摘要")
        path = (root / item["file"]).resolve()
        require(path not in paths, key + " 不可重复送审同一份正文")
        paths.add(path)
        if path.is_relative_to(root) and not path.is_relative_to(root / "来源"):
            require(item["file"] == "草稿/" + location(key, item["version"]), key + " 草稿版本位置不符")
            inside(root, item["file"])
        body = document(item, root)[0]
        lines = body.split("\n")
        ids = [int(k) for k, _, _ in spans({}, lines, {"name": "正文"}) if k.isdecimal()]
        require(not ids or ids == [int(key.lstrip("EPSEQ"))], key + " 稿内集号或覆盖范围不符")
        problems = []
        check_labels(lines, problems)
        require(not problems, f"{key} 净稿含工作字段 {problems[:1]}")
        for n, line in enumerate(lines, 1):
            require(not re.match(r"^(?:上轮总分|目标等级|旧评|审稿意见|剧情摘要|剧情梗概|作者说明)\s*[:：]",
                                 line.lstrip("# -*")), f"{key} 第{n}行回查完整净稿，隔离提示与旧评")
        bodies[key] = body
    return bodies


def review_folder(folder):
    require(re.fullmatch(r"B0*[1-9][0-9]*/R0*[1-9][0-9]*", folder), "核对批次与轮次")
    return "评审/批次/" + folder + "/"


def review_result(report, root, folder, frozen, bodies):
    require(report.get("scope_revision") == identity(dict(round=folder, items=frozen)),
            "评分与送审批次、轮次或版本不符")
    ref = report["assessment"]
    require(ref["file"] == review_folder(folder) + "审稿意见.md" and "lines" not in ref,
            "核对本轮完整审稿意见")
    document(ref, root)
    return review_score(report, bodies)


def review_request(req, root, command):
    folder = req["round"]
    path = inside(root, review_folder(folder) + "送审清单.json")
    frozen = req["items"] if command == "freeze" else load_json(path)
    require(set(frozen) == set(labels(req, "select")), "送审范围不符")
    bodies = review_bodies(frozen, root)
    if command == "freeze":
        check_resubmission(root, folder, frozen)
    if command == "assemble" and req.get("compare_revision"):
        require("seat" not in req, "首读不得夹带返修说明")
        evidence = check_resubmission(root, folder, frozen)
        require(evidence, "该轮未换稿，无返修回归可对照")
        return dict(diagnostics=[], bodies=bodies, regression=evidence)
    if command == "freeze" and req.get("apply") is True:
        replace_file(path, encoded(frozen), immutable=True)
    if command == "check":
        report = req["report"]
        result = review_result(report, root, folder, frozen, bodies)
        if report.get("mode") != "独立":
            result["diagnostics"].append(issue("UNKNOWN", "mode", report.get("mode"),
                                                "真实独立首读", "降级试算，不作独立验收", "REVIEW"))
        return result
    return dict(diagnostics=[], bodies=bodies, revision={k: digest(v) for k, v in bodies.items()},
                scope_revision=identity(dict(round=folder, items=frozen)))


REGRESSION = ("来源", "人物", "故事", "分集", "关键句", "场次因果", "单集理解", "相邻连续",
              "钩子兑现", "时间状态", "未改场景", "审稿问题")


def revision_grant(req, root):
    old = req["before"]
    grant = decision(root / req["decision"], "返修", old, identity(old), ("精修", "重写"))
    require("lines" not in grant["review"], "须回读本轮完整原评")
    require(set(grant.get("protect", {})) <= old.keys(), "核对保护对象与旧版范围")
    if grant["value"] == "精修" or "ranges" in grant:
        require(grant.get("ranges") and set(grant["ranges"]) <= old.keys(), "核对授权行所属对象")
    folder = grant["review"]["file"].removeprefix("评审/批次/").removesuffix("/审稿意见.md")
    prefix = review_folder(folder)
    require(grant["review"]["file"] == prefix + "审稿意见.md" and
            load_json(inside(root, prefix + "送审清单.json")) == old, "原评与送审旧稿组合不符")
    return grant, folder


def check_revision_ranges(key, original, candidate, spans, counts):
    """Match each untouched gap, even when an earlier edit changes the line count."""
    before, after = original.split("\n"), candidate.split("\n")
    require(isinstance(spans, list) and spans, key + " 缺授权行")
    if type(spans[0]) is int:
        spans = [spans]
    end = 0
    for span in spans:
        require(isinstance(span, list) and len(span) == 2, key + " 缺授权行起止")
        first, last = span
        require(type(first) is type(last) is int and end < first <= last <= len(before),
                key + " 核对授权行起止、重叠与顺序")
        end = last
    if len(spans) == 1 and not counts:
        first, last = spans[0]
        tail = len(before) - last
        require(len(after) >= first - 1 + tail and before[:first-1] == after[:first-1]
                and (not tail or before[last:] == after[-tail:]), key + " 越过授权行")
        return
    require(isinstance(counts, dict) and set(counts) <= {str(i) for i in range(1, len(before)+1)},
            key + " 核对行数映射")
    offset = 0
    for n, line in enumerate(before, 1):
        size = counts.get(str(n), 1)
        require(type(size) is int and size >= 0, f"{key} 第{n}行映射不符")
        if not any(a <= n <= b for a, b in spans):
            require(size == 1 and after[offset:offset+1] == [line],
                    f"{key} 旧稿第{n}行不在授权内，核对候选第{offset+1}行及行数映射")
        offset += size
    require(offset == len(after), key + " 离散增删须按原行给 line_counts")


def revision_binding(root, folder):
    review_folder(folder)
    return inside(root, "评审/返修/" + folder + ".json")


def check_resubmission(root, folder, frozen):
    batch, number = folder.split("/R")
    if int(number) == 1:
        return
    prior = batch + "/R" + str(int(number) - 1).zfill(len(number))
    manifest = inside(root, review_folder(prior) + "送审清单.json")
    old = load_json(manifest)
    if old == frozen:
        return  # Fresh readers may repeat a contaminated first read without rewriting.
    binding = revision_binding(root, prior)
    require(binding.is_file(), "换稿复审缺上轮返修绑定，先核授权、复核与改动对照")
    saved = load_json(binding)
    require(saved["candidate"] == frozen and saved["before"] == old, "复审不是获准的同版组合")
    request = dict(saved["request"], before=old, items=frozen, apply=False)
    require(saved["grant"]["review"]["file"] == review_folder(prior) + "审稿意见.md" and
            load_json(root / request["decision"]) == saved["grant"], "核对上轮原评及未变更许可")
    return revision_request(request, root)["regression"]


def revision_request(req, root):
    """Verify one actual set of changed scripts. Rechecking never writes a script."""
    old, new = req["before"], req["items"]
    require(old and old.keys() == new.keys(), "返修范围不一致")
    grant, folder = revision_grant(req, root)
    prefix = review_folder(folder)
    before = review_bodies(old, root)
    review = document(grant["review"], root)[0]
    scores = load_json(inside(root, prefix + "评分.json"))
    require(scores["assessment"] == grant["review"], "原评与评分所据版本不符")
    review_result(scores, root, folder, old, before)
    after = review_bodies(new, root)
    changes, constraints = {}, {}
    for k, ref in old.items():
        if ref == new[k]:
            continue
        require(ref["version"] != new[k]["version"] and ref["sha256"] != new[k]["sha256"]
                and new[k]["file"] == "草稿/" + location(k, new[k]["version"]),
                k + " 保留旧稿，改动另开新版本，未改集复用原引用")
        if "ranges" in grant:
            check_revision_ranges(k, before[k], after[k], grant["ranges"].get(k),
                                  req.get("line_counts", {}).get(k, {}))

        def flag(field, actual, limit, reason, status="FAIL"):
            raise ValueError(f"{k} {field} {reason}，核对 {limit}")

        checks = []
        check_protection(grant.get("protect", {}).get(k, []), dialogue(before[k]), dialogue(after[k]), flag, checks)
        if checks:
            constraints[k] = checks
        changes[k] = [ref["sha256"], new[k]["sha256"]]
    require(changes, "没有产生实际变化，不消耗修改许可")
    binding = revision_binding(root, folder)
    output = dict(diagnostics=[], changes=changes, review=review, constraints=constraints,
                  professional="NOT_EVALUATED")
    if not req.get("apply") and not binding.exists() and "recheck" not in req:
        return output

    require("recheck" in req and "comparisons" in req, "提交复审缺复核或改动对照")
    audit = req["recheck"]
    require(audit["file"] == prefix + "复核.md" and "lines" not in audit, "须有本轮完整复核")
    lines = document(audit, root)[0].split("\n")
    references = audit["regression"]
    require(set(references) == set(REGRESSION), "逐项定位十二项复核，缺 " +
            "、".join(sorted(set(REGRESSION) - set(references))))
    evidence = {}
    for name, span in references.items():
        require(isinstance(span, list) and len(span) == 2, f"{name} 尚待解决或缺原文行域：{span}")
        start, end = span
        require(type(start) is type(end) is int and 1 <= start <= end <= len(lines),
                name + " 复核依据行域不符")
        evidence[name] = "\n".join(lines[start-1:end])
        require(present(evidence[name]), name + " 缺回归依据")
    output["regression"] = evidence
    require(set(req["comparisons"]) == set(changes), "逐个改动版本需附改动对照")
    for k, diff in req["comparisons"].items():
        require(diff["file"] == str(Path(new[k]["file"]).with_name("改动对照.md"))
                and "lines" not in diff, k + " 新稿旁需有完整改动对照")
        document(diff, root)
    request = {k: req[k] for k in ("decision", "line_counts", "recheck", "comparisons") if k in req}
    result = encoded(dict(grant=grant, before=old, candidate=new, request=request, score=identity(scores)))
    if binding.exists():
        require(binding.read_text(encoding="utf-8") == result, "本轮已绑定，核对原决定、评审和唯一候选")
    if req.get("apply"):
        replace_file(binding, result, immutable=True)
    output["binding"] = dict(file=str(binding.relative_to(root)), sha256=digest(result.strip("\n")))
    return output


def location(key, version):
    require(re.fullmatch(r"v[0-9]+", version), f"{key} 版本应为 v 加数字")
    if key in WORKS:
        return f"{key}/{version}/{WORKS[key]}"
    match = re.fullmatch(r"((?:EP|SEQ)[0-9]{4,})(/方案)?", key)
    require(match and int(match[1].lstrip("EPSEQ")) > 0 and
            not re.search(r"^0[0-9]{4,}$", match[1].lstrip("EPSEQ")), f"请用统一对象标识 {key}")
    kind, name = ("方案", "分集方案") if match[2] else ("正文", "剧本")
    return f"分集/{match[1]}/{kind}/{version}/{name}.md"


def check_candidate(root, key, item):
    require(not {"accepted_by", "grade", "risk"}.intersection(item), key + " 选稿人与等级须从决定和评分取得")
    dest = location(key, item["version"])
    body, _ = document(item, root)
    route = item["route"]
    if key in WORKS or key.endswith("/方案"):
        require(route == "上游", key + " 核上游对象")
    else:
        require(route in ("原件", "润色", "送审"), key + " 缺剧本受理方式")
    if route != "原件":
        require(item["file"] == "草稿/" + dest and "lines" not in item, key + " 草稿版本位置不符")
        inside(root, item["file"])
    else:
        require(not (root / item["file"]).resolve().is_relative_to(root) or
                (root / item["file"]).resolve().is_relative_to(root / "来源"),
                key + " 交付、评审与候选不可作外部原件")
    if key not in WORKS and not key.endswith("/方案"):
        numbers = [int(k) for k, _, _ in spans({}, body.split("\n"), {"name": "正文"}) if k.isdecimal()]
        require(not numbers or numbers == [int(key.lstrip("EPSEQ"))], key + " 稿内集号或覆盖范围不符")
    require(item["basis"] and isinstance(item["basis"], list), key + " 缺接受依据")
    for ref in item["basis"]:
        document(ref, root)
    grade = None
    if route == "送审":
        report = json.loads(document(item["review"], root)[0], object_pairs_hook=unique)
        manifest = json.loads(document(item["manifest"], root)[0], object_pairs_hook=unique)
        require(manifest[key] == {k: item[k] for k in ("file", "version", "sha256")},
                key + " 不在本轮同版清单")
        folder = item["manifest"]["file"].removeprefix("评审/批次/").removesuffix("/送审清单.json")
        prefix = review_folder(folder)
        require(item["manifest"]["file"] == prefix + "送审清单.json" and
                item["review"]["file"] == prefix + "评分.json" and
                "lines" not in item["review"] and "lines" not in item["manifest"],
                "须用同轮完整清单与评分")
        check_resubmission(root, folder, manifest)
        result = review_result(report, root, folder, manifest, review_bodies(manifest, root))
        grade = result["grade"]
        if report.get("mode") != "独立":
            require(report.get("mode") == "模拟预审" and "exception" in item,
                    "降级不能充作独立评审，须补审或明确批准本批模拟替代")
            proof = item["exception"]
            document(proof, root)
            decision(root / proof["file"], "降级替代", manifest, report["scope_revision"], ("允许模拟预审",))
    elif route == "润色":
        verify_polish(root, key, item, body)
    return body, grade


def verify_polish(root, key, item, body):
    source = json.loads(document(item["authorization"], root)[0], object_pairs_hook=unique)
    checked = check(dict(source, task="external", candidate={"text": body}), root)
    require(checked.get("signed") and not any(p["status"] in ("FAIL", "UNKNOWN")
            for p in checked["diagnostics"]), key + " 外稿授权、保护或回签未解决")
    unit = checked["units"][0]["unit"]
    require(unit == key or (unit.isdecimal() and int(unit) == int(key.lstrip("EPSEQ"))),
            key + " 外稿回签范围不符 " + unit)


def stale_items(items):
    graph = TopologicalSorter()
    for key, item in items.items():
        needs, uses = item.get("requires", {}), item.get("uses", {})
        require(isinstance(needs, dict) and isinstance(uses, dict) and
                all(present(k) and isinstance(v, dict) and v and
                    all(present(p) and present(state) for p, state in v.items()) for k, v in needs.items())
                and all(present(k) and present(v) for k, v in uses.items()), key + " 核对交接事实与引用")
        graph.add(key, *sorted(set(needs).union(uses)))
    stale = {}
    for key in graph.static_order():
        if key not in items:
            continue
        item = items[key]
        broken = {k for k, sha in item.get("uses", {}).items()
                  if k in stale or items.get(k, {}).get("sha256") != sha}
        for parent, expected in item.get("requires", {}).items():
            actual = items.get(parent, {}).get("provides", {})
            if parent in stale or any(actual.get(k) != v for k, v in expected.items()):
                broken.add(parent)
        broken.update(set(labels(item, "joint")) - items.keys())
        if broken:
            stale[key] = sorted(broken)
    return stale


def validate_group(old, items, keys):
    for other in old.keys() - keys:
        shared = keys.intersection(labels(old[other], "joint"))
        require(not shared, f"{sorted(shared)} 共同变更缺 {other}")
    for key in keys:
        for item in (old.get(key, {}), items.get(key, {})):
            missing = set(labels(item, "joint")) - keys
            require(not missing, f"{key} 共同变更缺 {sorted(missing)}")
        for parent, facts in old.get(key, {}).get("requires", {}).items():
            lost = set(facts) - items[key].get("requires", {}).get(parent, {}).keys()
            if lost:
                ref = items[key].get("release")
                require(ref and ref in items[key]["basis"] and ref not in old[key]["basis"],
                        f"{key} 缺 {parent} 的 {sorted(lost)}，补交接或给出解除承诺的新依据")
    for key, item in items.items():
        for source, expected in item.get("requires", {}).items():
            if key not in keys and source not in keys:
                continue
            actual = items.get(source, {}).get("provides", {})
            for prop, state in expected.items():
                require(present(state) and actual.get(prop) == state,
                        f"{key} 需要 {source} 的 {prop} 为 {state}，实际 {actual.get(prop)}，回查交接")
    require(not keys.intersection(stale_items(items)), "待选对象所用版本已变化，核直接依赖")


def rebuild(history):
    items = {}
    for row in history:
        for key, item in row["changes"].items():
            if item is None:
                items.pop(key, None)
            else:
                entry = dict(item, accepted_by=row["decision_id"])
                if item["route"] != "原件":
                    entry["file"] = "定稿/" + location(key, item["version"])
                elif key in row.get("moves", {}):
                    entry["file"] = row["moves"][key]
                if item["route"] == "送审":
                    entry["grade"] = row["grades"][key]
                    if "risk" in row and entry["grade"] in ("B", "NOT_READY"):
                        entry["risk"] = row["risk"]
                items[key] = entry
    return dict(items=items, revision=identity(history), pending=stale_items(items))


def read_history(root):
    path = inside(root, "定稿/选择依据.json")
    history = load_json(path) if path.exists() else []
    require(isinstance(history, list), "定稿选择依据不可读")
    return history


def write_index(root, index):
    lines = ["# 定稿查阅", "", "索引 " + index["revision"], ""]
    for key, item in sorted(index["items"].items()):
        state = "待复验" if key in index["pending"] else "已选"
        lines.append(f"- {key} · {item['version']} · {state} · {item['file']} {item.get('lines', '')}")
        lines.append(f"  - 内容 {item['sha256']} · 决定 {item['accepted_by']} · 原级 {item.get('grade', '未评级')}")
        if "risk" in item:
            lines.append("  - 接受风险 " + item["risk"])
        if key in index["pending"]:
            lines.append("  - 回查 " + "、".join(index["pending"][key]))
        for ref in item["basis"] + [item[k] for k in ("manifest", "review", "authorization") if k in item]:
            lines.append(f"  - 依据 {ref['file']} {ref.get('lines', '')} · {ref['sha256']}")
    replace_file(inside(root, "定稿/当前.json"), encoded(index))
    replace_file(inside(root, "定稿/查阅.md"), "\n".join(lines) + "\n")


def verify_choice(root, record):
    changes = record["changes"]
    withdrawn = all(v is None for v in changes.values())
    proof = decision(root / record["decision"], "定稿", changes, identity(changes),
                     ("撤回",) if withdrawn else ("确认", "接受风险"))
    require(identity(proof) == record["proof"] and proof["decision_id"] == record["decision_id"],
            f"{sorted(changes)} 选择已变更或撤回")
    if "risk" in record:
        require(proof.get("risk") == record["risk"] and proof["value"] == "接受风险", "回查原风险决定")
    return proof


def selection(root, history, index, keys, moves):
    """Validate only requested items and their dependency closure, never scan sibling scripts."""
    lookup = {r["decision_id"]: r for r in history}
    selected, seen, scanned, verified = {}, set(), 0, set()
    todo = list(keys)
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        item = index["items"].get(key)
        require(item and key not in index["pending"], f"{key} 无有效选择或待复验")
        record = lookup[item["accepted_by"]]
        if item["accepted_by"] not in verified:
            verify_choice(root, record)
            verified.add(item["accepted_by"])
        for ref in item["basis"]:
            document(ref, root)
        for field in ("manifest", "exception"):
            if field in item:
                document(item[field], root)
        if item.get("review"):
            report = json.loads(document(item["review"], root)[0], object_pairs_hook=unique)
            document(report["assessment"], root)
        ref = dict(item)
        if key in moves:
            require(item["route"] == "原件", "只可修复原件位置")
            ref["file"] = moves[key]
        if item["route"] == "原件":
            path = (root / ref["file"]).resolve()
            require(not path.is_relative_to(root) or path.is_relative_to(root / "来源"),
                    key + " 原件位置不可指向候选或交付")
        body, size = document(ref, root)
        if item["route"] == "润色":
            verify_polish(root, key, item, body)
        scanned += size
        if key in keys:
            selected[key] = body
        todo.extend(item.get("uses", {}))
        todo.extend(item.get("requires", {}))
    return selected, scanned


def publish(req, root, history, index):
    candidates = req["items"]
    require(isinstance(candidates, dict) and candidates, "缺选择对象")
    keys = set(candidates)
    require(all(v is None for v in candidates.values()) or all(isinstance(v, dict)
            for v in candidates.values()), "撤回与定稿分开决定")
    withdrawing = all(v is None for v in candidates.values())
    choice = decision(root / req["decision"], "定稿", keys, identity(candidates),
                      ("撤回",) if withdrawing else ("确认", "接受风险"))
    old = index["items"]
    for prior in history:
        if prior["decision_id"] == choice["decision_id"]:
            require(prior["proof"] == identity(choice), "决定标识重复且内容不符")
            if withdrawing:
                require(not keys.intersection(old), "已有新选择，不能重复撤回")
            else:
                require(all(old.get(k, {}).get("accepted_by") == choice["decision_id"] for k in keys),
                        "该决定已被替代或撤回，不再切换")
                selection(root, history, index, keys, {})
            return dict(diagnostics=[], revision=index["revision"], repeated=True)
    require(req["expected"] == index["revision"], "当前索引已变，重新比较")
    changes, copies, grades = {}, {}, {}
    for key, item in candidates.items():
        if withdrawing:
            require(key in old and choice["previous"][key] == old[key]["sha256"],
                    key + " 撤回目标不符")
            changes[key] = None
            continue
        body, grade = check_candidate(root, key, item)
        for prior in history:
            previous = prior["changes"].get(key)
            if previous and previous["version"] == item["version"]:
                require(previous["sha256"] == item["sha256"], key + " 同一版本不能改文")
        if grade in ("B", "NOT_READY"):
            require(choice["value"] == "接受风险" and choice["grades"][key] == grade
                    and present(choice["risk"]), key + " 原等级及影响须明确接受")
        if grade:
            grades[key] = grade
        if item["route"] != "原件":
            dest = inside(root, "定稿/" + location(key, item["version"]))
            copies[dest] = body
        changes[key] = item
    row = dict(decision_id=choice["decision_id"], decision=req["decision"],
               proof=identity(choice), changes=changes, grades=grades)
    if any(g in ("B", "NOT_READY") for g in grades.values()):
        row["risk"] = choice["risk"]
    updated = history + [row]
    after = rebuild(updated)
    if not withdrawing:
        validate_group(old, after["items"], keys)
        dependencies = set().union(*(set(r.get("uses", {})) | set(r.get("requires", {}))
                                     for r in changes.values()))
        selection(root, history, index, dependencies - keys, {})
    if req.get("apply") is True:
        for path, body in copies.items():
            replace_file(path, body, immutable=True)
        selection(root, updated, after, keys if not withdrawing else set(), {})
        commit_index(root, updated, after)
    return dict(diagnostics=[], revision=after["revision"], pending=after["pending"],
                applied=req.get("apply") is True)


def commit_index(root, updated, index):
    """Promote the prepared decision only when the authoritative index names it."""
    pending = inside(root, "定稿/.待切换.json")
    replace_file(pending, encoded(updated))
    write_index(root, index)
    os.replace(pending, inside(root, "定稿/选择依据.json"))


def export_revision(index, keys):
    return identity({k: {a: index["items"][k][a] for a in ("version", "sha256", "accepted_by")}
                     for k in keys})


def public_line(text):
    require(present(text) and not re.search(r"[\r\n\\]|(?:^|[\s（(：:])/(?!/)|"
                                           r"(?:评审|草稿|定稿|来源|交付|\.\.)/|://|decision_id", text),
            "公开说明须逐条核对，移除内部位置和私有信息")
    return text


def creative_notes(root, notes, items, bodies):
    sections = ("世界时代与禁区", "关系变化及称呼", "人物驱动与表演")
    require(set(notes) == set(sections), "创作依据缺节或夹带其他材料")
    lines = ["# 创作依据"]
    for title in sections:
        rows = notes[title]
        require(isinstance(rows, list) and rows, title + " 缺场次依据")
        lines.extend(["", "## " + title, ""])
        for row in rows:
            key, scene = row["unit"], public_line(row["scene"])
            require(key in bodies and SCENE.match(scene) and
                    scene in [line.lstrip("# ").strip() for line in bodies[key].splitlines()],
                    f"{key} 回查所选正文的场头 {scene}")
            ref = next((r for r in items[key]["basis"] if r["sha256"] == row["source"]), None)
            quote = public_line(row["quote"])
            require(ref and quote in document(ref, root)[0], f"{key} {scene} 回查同版{title}引文")
            lines.append(f"- {key} · {items[key]['version']} · {scene} · {public_line(row['text'])}（据「{quote}」）")
    return "\n".join(lines) + "\n"


def export_bundle(req, root, index, bodies):
    name = req["bundle"]
    require(re.fullmatch(r"F[0-9]+", name), "核对交付号")
    target = inside(root, "交付/" + name)
    require(not target.exists(), "已交付快照不可覆盖")
    require(all(re.fullmatch(r"(EP|SEQ)[0-9]{4,}", k) for k in bodies), "只导出剧本正文")
    manifest = {k: {a: index["items"][k][a] for a in ("version", "sha256")} for k in bodies}
    proof = decision(root / req["decision"], "导出", bodies, export_revision(index, bodies), ("允许",))
    require(all(index["items"][k].get("exportable") is True for k in bodies),
            "仅限本地使用或缺导出许可")
    merged = req.get("combine", False)
    require(type(merged) is bool and merged is proof.get("combine", False), "核对合稿授权")
    creative = req.get("creative_basis", False)
    require(type(creative) is bool and creative is proof.get("creative_basis", False), "核对创作依据单独授权")
    public = dict(items=manifest)
    lines = ["# 剧本目录", ""]
    files = {}
    for key in sorted(bodies, key=lambda k: (k.rstrip("0123456789"), int(k.lstrip("EPSEQ")))):
        files[key + ".md"] = bodies[key]
        lines.append(f"- [{key}]({key}.md) · {manifest[key]['version']}")
    if merged:
        files["合集.md"] = "\n\n".join(files.values())
        lines.append("- [合集](合集.md)")
    if creative:
        files["创作依据.md"] = creative_notes(root, proof["notes"], index["items"], bodies)
        lines.append("- [创作依据](创作依据.md)")
    for field, title in (("restrictions", "禁改"), ("risks", "风险")):
        public[field] = [public_line(x) for x in labels(proof, field)]
        lines.extend(f"- {title} · {x}" for x in public[field])
    files["剧本目录.md"] = "\n".join(lines) + "\n"
    public["files"] = {name: digest(text) for name, text in files.items()}
    files["内容清单.json"] = encoded(public)
    if req.get("apply") is True:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            folder = Path(tmp) / "bundle"
            folder.mkdir()
            for name, text in files.items():
                replace_file(folder / name, text)
                require((folder / name).read_bytes() == text.encode(), name + " 交付写入不完整")
            os.rename(folder, target)
    return dict(diagnostics=[], manifest=public)


def project_operation(command, req, root):
    import contextlib

    require(present(req["project"]), "请指定项目根")
    project = (root / req["project"]).resolve(strict=True)
    require(project.is_dir(), "项目根须为目录")
    root = inside(project, "剧本创作")
    require(type(req.get("apply", False)) is bool, "apply 须为布尔值")
    with contextlib.ExitStack() as stack:
        if os.name == "posix":
            import fcntl
            fd = os.open(project, os.O_RDONLY)
            stack.callback(os.close, fd)
            fcntl.flock(fd, fcntl.LOCK_EX if req.get("apply") else fcntl.LOCK_SH)
        elif req.get("apply"):
            guard = inside(project, ".screenplay-write.lock")
            handle = guard.open("x")
            stack.callback(guard.unlink)
            stack.enter_context(handle)
        if command in ("freeze", "check"):
            return review_request(req, root, command)
        if command == "revise":
            return revision_request(req, root)
        history = read_history(root)
        current = inside(root, "定稿/当前.json")
        pending = inside(root, "定稿/.待切换.json")
        if pending.exists():
            proposed = load_json(pending)
            require(current.exists() or not history, "中断且索引缺失，核实最后选择")
            if current.exists() and load_json(current) == rebuild(proposed):
                history = proposed
                if req.get("apply") and command in ("publish", "recover"):
                    os.replace(pending, inside(root, "定稿/选择依据.json"))
            elif command == "recover" and req.get("apply") and (
                    not current.exists() or load_json(current) == rebuild(history)):
                pending.unlink()
        index = rebuild(history)
        if command == "recover":
            require(history or not current.exists(), "缺选择依据，不能从索引反推接受")
            latest = {k: row for row in history for k in row["changes"]}
            for row in history:
                active = [k for k in row["changes"] if latest[k] is row]
                if not active:
                    continue
                proof = verify_choice(root, row)
                for key in active:
                    item = row["changes"][key]
                    if item and item["route"] == "送审" and key not in index["pending"]:
                        _, grade = check_candidate(root, key, item)
                        require(grade == row["grades"][key], key + " 回查同轮原级")
                        if grade in ("B", "NOT_READY"):
                            require(proof.get("grades", {}).get(key) == grade and present(proof.get("risk"))
                                    and proof["value"] == "接受风险", key + " 回查原级及风险决定")
            moves = req.get("moves", {})
            if moves:
                require(req.get("expected") == index["revision"], "先核实原件旧位置与当前版本")
                selection(root, history, index, set(moves), moves)
                for key, name in moves.items():
                    row = next(r for r in history if r["decision_id"] == index["items"][key]["accepted_by"])
                    row.setdefault("moves", {})[key] = name
                index = rebuild(history)
            selection(root, history, index, set(index["items"]) - set(index["pending"]), {})
            if req.get("apply") and history:
                if moves:
                    commit_index(root, history, index)
                else:
                    write_index(root, index)
            return dict(diagnostics=[], **index)
        if history or current.exists():
            require(current.exists() and load_json(current) == index, "当前索引不符，请按选择依据 recover")
        if command == "publish":
            return publish(req, root, history, index)
        if command == "impact":
            require(isinstance(req["items"], dict) and req["items"], "缺变更范围")
            proposed = dict(index["items"])
            for key, item in req["items"].items():
                if item is None:
                    require(key in proposed, key + " 无可撤回选择")
                    proposed.pop(key)
                else:
                    check_candidate(root, key, item)
                    proposed[key] = item
            pending_items = stale_items(proposed)
            try:
                if all(v is not None for v in req["items"].values()):
                    validate_group(index["items"], proposed, set(req["items"]))
                else:
                    require(all(v is None for v in req["items"].values()), "撤回与定稿分开决定")
                diagnostics = []
            except ValueError as exc:
                diagnostics = [issue("FAIL", "items", str(exc), "已选承诺和同组范围",
                                     "回查关联场次，保留原组合", "PUBLISH")]
            changes = {}
            for key, item in req["items"].items():
                before = index["items"].get(key, {})
                after = item or {}
                fields = ("version", "sha256", "lines", "basis", "provides", "requires", "uses", "joint")
                changes[key] = {k: dict(before=before.get(k), after=after.get(k))
                                for k in fields if before.get(k) != after.get(k)}
            for key, parents in pending_items.items():
                for parent in parents:
                    if parent not in proposed and parent not in req["items"]:
                        diagnostics.append(issue("UNKNOWN", key, parent, "缺所引对象",
                                                 "回查场次与实际使用范围", "PUBLISH"))
            return dict(diagnostics=diagnostics, changes=changes, pending=pending_items,
                        unaffected=sorted(proposed.keys() - req["items"].keys() - pending_items.keys()
                                          - index["pending"].keys()), revision=index["revision"])
        keys = labels(req, "select")
        require(keys, "须指定查阅或导出范围")
        bodies, scanned = selection(root, history, index, keys, {})
        if command == "export":
            require(not set(labels(req, "expected_units")) - set(keys), "导出范围未覆盖指定对象")
            return export_bundle(req, root, index, bodies)
        require(command == "resolve", "核实项目操作")
        units = [dict(unit=k, text=bodies[k], sha256=digest(bodies[k]),
                      version=index["items"][k]["version"]) for k in keys]
        missing = sorted(set(labels(req, "expected_units")) - set(keys))
        problems = [issue("UNKNOWN", "select", missing, "按指定全集范围逐项取稿",
                          "未核范围不能宣告完整", "PUBLISH")] if missing else []
        if req.get("rolling") is True:
            for unit in units:
                item = index["items"][unit["unit"]]
                unit["rolling"] = {k: item[k] for k in ("provides", "requires", "uses", "basis") if k in item}
        return dict(diagnostics=problems, units=units, scanned_bytes=scanned, export_revision=export_revision(index, keys),
                    returned_chars=sum(len(b) for b in bodies.values()), revision=index["revision"])



def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "JSON 字段重复 " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = {"resolve": resolve, "assemble": assemble, "check": check, "impact": impact}
    project_commands = {"freeze", "revise", "publish", "recover", "export"}
    parser.add_argument("command", choices=set(commands) | project_commands)
    parser.add_argument("request", help="UTF-8 JSON file, or - for stdin")
    args = parser.parse_args()
    req = None
    try:
        if args.request == "-":
            raw, root = sys.stdin.read(), Path.cwd()
        else:
            path = Path(args.request).resolve()
            raw, root = path.read_text(encoding="utf-8-sig"), path.parent
        req = json.loads(raw, object_pairs_hook=unique)
        require(isinstance(req, dict), "请求须为对象")
        if args.command in project_commands or (args.command in ("resolve", "impact") and
                req.get("task") == "publish") or (args.command == "check" and req.get("task") == "review"):
            result = project_operation(args.command, req, root)
        else:
            result = commands[args.command](req, root)
    except (InvalidOperation, OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        task = req.get("task") if isinstance(req, dict) and isinstance(req.get("task"), str) else None
        task = {"freeze": "review", "revise": "revision", "recover": "publish",
                "publish": "publish", "export": "publish"}.get(args.command, task)
        result = dict(diagnostics=[issue("UNKNOWN", args.command, str(exc), "有效请求与可读依据",
                                         "无法完成核对", task.upper() if task in METHODS else "SOURCE")])
    states = {x["status"] for x in result["diagnostics"]}
    result["mechanical"] = next((x for x in ("FAIL", "UNKNOWN", "WARN") if x in states), "PASS")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if "FAIL" in states else 2 if "UNKNOWN" in states else 0


if __name__ == "__main__":
    sys.exit(main())

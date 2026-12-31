"""Read-only source selection, task assembly and authorization checks."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

RESOURCES = Path(__file__).resolve().parent.parent / "references"
METHODS = {"source": "source-development.md", "external": "external-script.md",
           "dialogue": "dialogue.md"}
DIGITS = "零一二三四五六七八九"
EP = re.compile(r"^(?:第\s*([0-9零〇一二两三四五六七八九十百千]+)\s*集|EP0*(\d+))(?=$|[\s·：:._、—\-（(])", re.I)
FILE = re.compile(r"(?:ep|第)?0*(\d+)(?:集|_script)?", re.I)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def present(s):
    return isinstance(s, str) and bool(s.strip())


def issue(status, field, actual, limit, reason, gate="SOURCE"):
    method = "source" if gate == "SOURCE" else "dialogue"
    return dict(status=status, gate_id="SCREENPLAY-" + gate, field=field, actual=actual,
                limit=limit, evidence=field, reason=reason, responsible_owner="screenplay-engine",
                requirement_source="references/" + METHODS[method],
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
    if "file" in item:
        require(present(item["file"]), "file 不能为空")
        path = root / item["file"]
        require(path.is_file(), "请指定普通文件，目录先盘点并选取实际材料")
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig")
        name = str(path.resolve())
    else:
        text = item["text"]
        require(isinstance(text, str), "text 须为字符串")
        raw = text.encode()
        name = item.get("name", "消息")
        require(present(name), "材料名称无效")
    require("\0" not in text, "二进制素材需提供可核对片段")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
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
                variants = units.setdefault(key, {}).setdefault(part, {})
                record = variants.setdefault(digest(content), {"text": content, "origins": []})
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
    for key in sorted(units, key=lambda k: (0, int(k)) if k.isdecimal() else (1, k)):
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
        body = "\n".join(next(iter(parts[i].values()))["text"] for i in sorted(parts))
        results.append(dict(unit=key, origins=origins, sha256=digest(body), text=body))
    if not sources and not present(req.get("idea")):
        issues.append(issue("UNKNOWN", "sources", None, "材料或创作目标", "缺少可定位输入"))
    return dict(units=results, diagnostics=issues, scanned_bytes=scanned,
                returned_chars=sum(len(u["text"]) for u in results))


def assemble(req, root):
    task = req["task"]
    require(task in METHODS, "任务应为 source、external 或 dialogue")
    data = resolve(req, root)
    methods = {}
    if task == "source":
        methods["source"] = (RESOURCES / "source-development.md").read_text(encoding="utf-8")
    else:
        methods["external"] = (RESOURCES / "external-script.md").read_text(encoding="utf-8")
        if task == "dialogue":
            methods["dialogue"] = (RESOURCES / "dialogue.md").read_text(encoding="utf-8")
    data["methods"] = methods
    require(all(x.strip() for x in data["methods"].values()), "专业方法为空")
    data["idea"] = req.get("idea")
    return data


MODES = ("原文锁定", "轻度润色", "导演式影视化改编", "深度改编", "自定义")
SCENE = re.compile(r"^(?:场景[：:]|第.+?场|(?:EP\d+[-_])?SC\d+|\d+[-–]\d+)", re.I)
SPEECH = re.compile(r"([^：:\n]+)[：:](.*)")


def dialogue(text):
    """Conservative candidates, not a claim that every spoken line was recognized."""
    rows = []
    scene = ""
    for n, line in enumerate(text.split("\n"), 1):
        title = line.lstrip("# ").strip()
        if SCENE.match(title):
            scene = title
        elif match := SPEECH.fullmatch(line.lstrip()):
            rows.append(dict(line=n, scene=scene, speaker=match[1].strip(), words=match[2]))
    return rows


def decisions(req, source, candidate_sha):
    """An inherited decision must still identify the authorized content."""
    unit = source["unit"]
    layers = {"*": {}, unit: {}}
    require(unit != "*", "核对范围不能使用通配符")
    proofs = []
    for choice in req.get("decisions", []):
        require(isinstance(choice, dict) and present(choice.get("scope")), "决定缺适用范围")
        scope = choice["scope"]
        if scope not in layers:
            continue
        require(choice.get("source") == "user" and all(present(choice.get(k)) for k in
                ("decision_id", "key", "evidence", "decided_at")), "缺用户决定原话、来源、时间或标识")
        require(choice.get("revoked", False) is False and choice["decision_id"] not in proofs,
                "决定已撤回或标识重复，须核实原始授权")
        key = choice["key"]
        require(choice.get("value") is not None, "用户决定缺值")
        require(key in ("action", "permission", "duration", "accept"), "未知决定字段")
        require(key != "accept" or scope == unit, "回签须逐范围绑定实际正文")
        ref = choice["revision"]
        if isinstance(ref, dict):
            ref = ref.get(unit)
        expected = candidate_sha if key == "accept" else source["sha256"]
        require(ref == expected, f"{key} 与 {unit} 正文版本不符，须核对原决定")
        require(key not in layers[scope], f"{scope} 的 {key} 决定冲突，先消歧")
        layers[scope][key] = choice
        proofs.append(choice["decision_id"])
    effective = {**layers["*"], **layers[unit]}
    return {k: v["value"] for k, v in effective.items()}, proofs, effective.get("permission", {})


def duration(value):
    def seconds(x):
        return type(x) is int and x > 0
    return (value == "自然" or seconds(value) or
            (isinstance(value, list) and len(value) == 2 and all(map(seconds, value))
             and value[0] <= value[1]))


def check(req, root):
    require(len(labels(req, "select")) == 1, "每次核对一个明确范围")
    data = resolve(req, root)
    issues = data["diagnostics"]
    data.update(professional="NOT_EVALUATED", signed=False)
    if not data["units"]:
        return data
    source = data["units"][0]
    original = source["text"]
    lines, loc, _ = read(req["candidate"], root)
    candidate = "\n".join(lines).strip("\n")
    require(present(candidate), "审读稿为空")
    sha = digest(candidate)
    before, after = dialogue(original), dialogue(candidate)
    data.update(candidate_sha256=sha, candidate_origin=loc, original_lines=before,
                candidate_lines=after)

    def flag(field, actual, limit, reason, status="FAIL"):
        issues.append(issue(status, field, actual, limit, reason, "AUTHORIZATION"))

    try:
        policy, proofs, permission = decisions(req, source, sha)
    except (ValueError, KeyError, TypeError) as exc:
        flag("decisions", str(exc), "同版同范围用户决定", "核实原话与版本", "UNKNOWN")
        return data
    data.update(policy=policy, decisions=proofs)
    action = policy.get("action")
    mode = policy.get("permission")
    if "duration" in policy and not duration(policy["duration"]):
        flag("duration", policy["duration"], "自然、正整数秒或闭区间", "无效时长")
    if action == "沿用":
        if original != candidate:
            flag("candidate", sha, source["sha256"], "沿用时正文发生变化")
    elif action not in ("只补", "改写"):
        flag("action", action, "沿用、只补或改写", "缺决定、退回或暂缓，不能改稿", "UNKNOWN")
    elif action == "改写" and mode not in MODES[1:]:
        flag("permission", mode, list(MODES[1:]), "改写权限缺失或与原文锁定冲突", "UNKNOWN")
    else:
        if action == "只补":
            mode = "原文锁定"
        if mode in ("原文锁定", "轻度润色", "自定义"):
            if not before:
                flag("original_lines", [], "可定位对白", "回原文核对格式或无对白场", "UNKNOWN")
            if len(before) != len(after):
                flag("candidate_lines", len(after), len(before), "对白增删或无法逐句对应")
            allowed = set()
            if mode == "自定义":
                limits = permission.get("limits", {})
                require(present(limits.get("forbid")) and present(limits.get("allow")),
                        "自定义须同时明确允许项和禁区")
                allowed = set(limits["lines"])
                require(allowed and all(type(n) is int for n in allowed)
                        and allowed <= {r["line"] for r in before}, "授权行须能定位到原稿对白")
            for old, new in zip(before, after):
                immutable = mode == "原文锁定" or (mode == "自定义" and old["line"] not in allowed)
                keys = ["scene", "speaker"] + (["words"] if immutable else [])
                for key in keys:
                    if old[key] != new[key]:
                        flag(f"candidate:{new['line']}.{key}", new[key], old[key],
                             f"与原稿第{old['line']}行不符")
        if mode == "轻度润色":
            edits = set()
            for old, new in zip(before, after):
                pair = (old["words"], new["words"])
                if pair[0] != pair[1] and pair[::-1] in edits:
                    flag(f"candidate:{new['line']}", new, old, "原句可能互换，逐句复核顺序", "UNKNOWN")
                edits.add(pair)
        if mode == "深度改编" and not present(permission.get("boundary")):
            flag("boundary", None, "约定的故事和人物边界", "深度改编缺边界", "UNKNOWN")

    if "protect" not in req and action in ("只补", "改写"):
        flag("protect", None, "核对保护范围", "先提取候选句并随稿核对", "UNKNOWN")
    rules = req.get("protect", [])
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

        old = matches(before)
        if not old:
            flag(f"protect[{i}]", rule, "原句、场次和说话人", "保护原文未定位", "UNKNOWN")
        elif kind == "逐字":
            if (len(matches(after)) != len(old) or
                    sum(r["words"] == target for r in after) != sum(r["words"] == target for r in before)):
                flag(f"protect[{i}]", matches(after), old, "逐字保护位置或次数不符")
        else:
            require(present(rule["constraint"]), "语义及时点保护须说明不可改变的事实或条件")
            flag(f"protect[{i}]", old, rule["constraint"], "须逐项回读新稿与前后场", "UNKNOWN")

    if policy.get("accept") != "确认":
        flag("accept", policy.get("accept"), sha, "待签或拒签，保留原有效版", "UNKNOWN")
    else:
        data["signed"] = True
    return data


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "JSON 字段重复 " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = {"resolve": resolve, "assemble": assemble, "check": check}
    parser.add_argument("command", choices=commands)
    parser.add_argument("request", help="UTF-8 JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        if args.request == "-":
            raw, root = sys.stdin.read(), Path.cwd()
        else:
            path = Path(args.request).resolve()
            raw, root = path.read_text(encoding="utf-8-sig"), path.parent
        req = json.loads(raw, object_pairs_hook=unique)
        require(isinstance(req, dict), "请求须为对象")
        result = commands[args.command](req, root)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        result = dict(diagnostics=[issue("UNKNOWN", args.command, str(exc), "有效请求与可读依据",
                                         "无法完成核对")])
    states = {x["status"] for x in result["diagnostics"]}
    result["mechanical"] = next((x for x in ("FAIL", "UNKNOWN", "WARN") if x in states), "PASS")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if "FAIL" in states else 2 if "UNKNOWN" in states else 0


if __name__ == "__main__":
    sys.exit(main())

"""Initialize and independently audit the authorized production delivery registers."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

# Import registered dependencies only after initialization can report a broken installation.
from production_runtime import RegistrationError, load_registered_modules

BRIEF = "00_立项包.md"
INDEX = "总索引.md"
SHARED = "跨集共用/资产与承接.md"
END = "<!-- /delivery -->"
SECTIONS = ("一、锁台账", "二、基准表", "三、多段判定与段缝规划", "四、预算报账",
            "五、交付契约核销表", "六、机检记录", "七、后续阶段门")


def cell(value):
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value.replace("<", "&lt;").replace("|", "&#124;").replace("\r", "").replace("\n", " ")


def table(head, rows):
    return "\n".join("| " + " | ".join(row) + " |" for row in (head, ["---"] * len(head), *rows))


def field(obj, key):
    from production_state import Error
    val = obj.get(key)
    if not isinstance(val, str) or not val.strip():
        raise Error("INVALID_DELIVERY_FIELD", key)
    return val


def catalog(data, state, wl, *, script=None):
    """The selector cannot grant a unit. Resolve a revision-bound roster from user evidence."""
    from production_state import Error
    from production_decisions import decision_for
    from production_records import UNIT
    revision = data["script_input"]["revision"]
    target = dict(project=data["production_project_id"], workline=wl, revision=revision)
    decisions = state.get("decisions", [])
    grant = decision_for(decisions, "delivery_units", target)
    if not grant or grant["scope"] != target or not isinstance(grant["value"], dict):
        raise Error("NEEDS_DECISION", f"{wl} delivery_units / {revision}")
    value = grant["value"]
    if value.get("scope") != state["range"]:
        raise Error("DELIVERY_SCOPE_MISMATCH", wl)
    units = {}
    if not isinstance(value.get("units"), list) or not value["units"]:
        raise Error("NEEDS_DECISION", wl + " units")
    for item in value["units"]:
        if not isinstance(item, dict):
            raise Error("INVALID_DELIVERY_UNIT", wl)
        uid = field(item, "id")
        if not re.fullmatch(UNIT, uid) or uid in units:
            raise Error("INVALID_OR_DUPLICATE_UNIT", uid)
        field(item, "range")
        for key in ("title", "seam"):
            if key in item:
                field(item, key)
        if "duration_ms" in item and (type(item["duration_ms"]) is not int or item["duration_ms"] <= 0):
            raise Error("INVALID_DURATION", uid)
        units[uid] = item
    # When scope is itself an explicit ID list, never accept a contradictory roster.
    explicit = re.split(r"[,，、\s]+", state["range"].strip())
    if all(re.fullmatch(UNIT, key) for key in explicit) and list(units) != explicit:
        raise Error("DELIVERY_SCOPE_MISMATCH", wl)
    if len({key[:2] for key in units}) != 1:
        raise Error("DELIVERY_SCOPE_MISMATCH", wl)
    if script is not None:
        from production_project import _ALL, resolve_source, script_lines
        request = data["script_input"]["scope"]
        if request not in _ALL:
            if state["script_input"].get("sha256", script["sha256"]) != script["sha256"]:
                raise Error("SCRIPT_CHANGED", "script_input.sha256")
            _, _, spans, _ = resolve_source(request, script_lines(script["content"]), units)
            units = {key: dict(item, lines=spans[key]) for key, item in units.items()}
    return units, grant


def evidence(data, state, wl):
    from production_state import Error
    from production_decisions import decision_for, project_readiness, spec_evidence
    phase = state["current_phase"]
    facts = project_readiness(data, state, phase, wl)
    if facts["status"] != "READY":
        raise Error("NEEDS_DECISION", wl + " " + ", ".join(facts["missing"] + facts["unconfirmed_spec"]))
    decisions = state.get("decisions", [])
    target = facts["scope"]
    source = dict(target, revision=data["script_input"]["revision"])
    basis = [decision_for(decisions, "scope", source), decision_for(decisions, "authorization", target)]
    spec = spec_evidence(decisions, target, facts["confirmed_spec"])
    # A later partial answer must not reactivate superseded fields of a previous answer.
    for ident in dict.fromkeys(record["decision_id"] for record in spec.values()):
        fields = {k: record["value"] for k, record in spec.items() if record["decision_id"] == ident}
        original = next(d for d in decisions if d["decision_id"] == ident)
        basis.append(dict(original, value=fields))
    model = {}
    if data["production_spec"].get("video_model") is not None:
        from production_resources import resolve_execution_model
        model = resolve_execution_model(data, decisions, state, wl)
        model_id = data["production_spec"]["video_model"].get("decision_id")
        basis.extend(d for d in decisions if d["decision_id"] == model_id)
    if "P11" in data["scope"]["enabled_phases"]:
        from production_decisions import board_scope
        boards = board_scope(data, state, wl)
        basis.extend(d for d in decisions if d["decision_id"] == boards["decision_id"])
    return basis, model.get("key"), (model.get("capabilities") or {}).get("max_duration_seconds")


def check_unit_decisions(data, state, wl, uid):
    """A unit restriction must never be hidden by a broader project answer."""
    from production_state import Error
    from production_decisions import decision_for, project_readiness, spec_evidence
    phase = state["current_phase"]
    facts = project_readiness(data, state, phase, wl)
    target = dict(facts["scope"], unit=uid, unit_id=uid)
    source = dict(target, revision=data["script_input"]["revision"])
    decisions = state["decisions"]
    for key, scope, expected in (("authorization", target, data["scope"]["authorization_note"]),
                                 ("scope", source, state["range"])):
        answer = decision_for(decisions, key, scope)
        if not answer or answer["value"] != expected:
            raise Error("NEEDS_DECISION", f"{wl}/{uid} {key}")
    spec = spec_evidence(decisions, target, facts["confirmed_spec"])
    if {k: d["value"] for k, d in spec.items()} != facts["confirmed_spec"]:
        raise Error("NEEDS_DECISION", f"{wl}/{uid} production_requirements")


def segment_plan(item, limit):
    duration = item.get("duration_ms")
    if not duration or not limit:
        reason = "未给时长" if not duration else "单段能力未核"
        result = f"{reason}，段数待核，P11 由时窗定段界，P12 只读复核"
    else:
        step = limit * 1000
        count = (duration + step - 1) // step
        result = f"{duration} ms，至少 {count} 段，按下界规划 {count - 1} 处集内段缝"
    return result + "。 " + cell(item.get("seam", "核前段出口与后段入口的姿态、位置、持物及声画承接"))


def document(title, parts):
    return "# " + title + "\n\n" + "\n\n".join(
        f"## {name}\n\n{content}" for name, content in zip(SECTIONS, parts))


def brief(data, locks, models):
    rows = [[cell(d[k]) for k in ("decision_id", "key", "value", "scope", "source", "evidence", "decided_at",
                                 "revision")] for d in locks.values()]
    info = data["script_input"]
    return document(cell(data["title"]) + " · 全片立项", [
        table(["决定", "项目", "有效值", "适用域", "来源", "证据", "时间", "版本"], rows),
        f'项目 {cell(data["production_project_id"])} · 只读剧本 {cell(info["path"])} · '
        f'{cell(info["revision"])} · {cell(info["scope"])}\n\n'
        f'规格 {cell(data["production_spec"])} · 启用 {cell(data["scope"]["enabled_phases"])}',
        "按已知时长与单段上限向上取整。跨段保持动作与声画衔接，逐集记录边界。\n\n" +
        table(["工作线", "执行路径", "单段上限"], models),
        "按实装资源和切片估算，超限切批。未执行，待核。",
        "逐段核生产板与镜行，逐场核剧情格，投喂逐格消费，终稿核预演。关闭仍交文字、段计划和依据。见[总索引](总索引.md)。建档不代表完成。",
        "仅核建档输入、决定适用域与文件结构。专业机检未执行。",
        "仅在授权范围、预算可用且当前门满足时续跑。遇缺项回补，遇待决保留断点。"])


def unit_page(wl, item, refs, limit, phases, boards=None):
    obligations = {}
    if boards:
        for phase, key, name in (("P11", "production", "生产板"), ("P12", "final_previs", "终稿预演板")):
            status = {None: "待用户决定", True: "逐段核应交与例外", False: "已明确关闭"}[boards[key]]
            if boards["status"] == "INVALID":
                status = boards["code"] + " · 回原决定核对"
            obligations[phase] = name + " · " + status + " · " + (boards["decision_id"] or boards.get("evidence") or "NEEDS_DECISION")
    rows = [[p, obligations.get(p, "待展开"), "待核"] for p in phases]
    return document(f'{wl} / {item["id"]} · {cell(item.get("title", ""))}', [
        "[全片正本](../../00_立项包.md) · 适用决定 " + "、".join(map(cell, refs)),
        cell(item["range"]) + " · [跨集共用](../跨集共用/资产与承接.md) · [总索引](../../总索引.md)",
        segment_plan(item, limit), "待核，尚未估算。",
        table(["阶段", "义务", "核销"], rows), "仅已建档，专业检查未执行。",
        "开工前先核预算与任务，未核不得宣布完成。"])


def legacy_report(path):
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    sections, seen, gaps = [], set(), []
    receipts = {}
    owner = "待判定"
    for n, line in enumerate(lines, 1):
        receipt = re.search(r"(?:回执|机检)\s*([A-Za-z0-9_-]+)\s*[：:]\s*(.+)", line)
        if receipt:
            key = (owner, receipt[1])
            if key in receipts and receipts[key] != receipt[2]:
                gaps.append(f"第 {n} 行 {owner} 回执 {receipt[1]} 冲突，保留原件")
            receipts[key] = receipt[2]
        if not re.match(r"^#{1,6}\s", line):
            continue
        episode = re.search(r"第\s*(\d+)\s*集", line)
        if "变体" in line or "跨集共用" in line:
            owner = "跨集共用"
        elif episode:
            owner = f"EP{int(episode[1]):04d}"
        elif re.search("立项|锁台账|基准|段缝|预算|契约|机检|阶段门", line):
            owner = "全片或首集，逐项待核"
        else:
            owner = "待判定"
        if line in seen:
            gaps.append(f"第 {n} 行标题重复，核实历史回执冲突")
        seen.add(line)
        sections.append({"line": n, "heading": line, "owner": owner})
    return {"sections": sections, "gaps": gaps + ["首集混排、旧回执、生效范围和实际文件均须另核"],
            "applied": False, "status": "UNVERIFIED"}


def safe(root, relative):
    from production_state import Error
    path = root
    for part in Path(relative).parts:
        path = path / part
        if part == ".." or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise Error("UNSAFE_DELIVERY_PATH", str(path))
    return path


def snapshot(path):
    return path.read_bytes().decode("utf-8") if path.exists() else None


def managed(rel, old, body, tail=""):
    from production_state import Error
    start = f"<!-- delivery {rel} -->"
    if old is not None:
        if (not old.startswith(start + "\n") or old.count("<!-- delivery ") != 1
                or old.count(END) != 1 or "\n" + END + "\n" not in old):
            raise Error("INVALID_DELIVERY_REGISTER", rel)
        before, tail = old.split(END)
        if [s for s in before.splitlines() if s.startswith("## ")] != [
                s for s in body.splitlines() if s.startswith("## ")]:
            raise Error("INVALID_DELIVERY_SECTIONS", rel)
        if rel == BRIEF:
            if "| 决定 | 项目 | 有效值 |" not in before:
                raise Error("INVALID_LOCK_TABLE", rel)
            decisions = [row.split("|")[1].strip() for row in before.split("## 二、")[0].splitlines()
                         if row.startswith("| ") and not row.startswith(("| 决定 |", "| --- |"))]
            if len(decisions) != len(set(decisions)):
                raise Error("DUPLICATE_LOCK_ROW", rel)
        if rel not in (INDEX, BRIEF) and before != start + "\n" + body + "\n":
            raise Error("DELIVERY_BASELINE_CHANGED", rel)
    else:
        tail = "\n\n" + tail + "\n"
    return start + "\n" + body + "\n" + END + tail


VARIANTS = ["标识", "原资产与图号", "变体或状态", "生效单元", "段镜", "来源定位"]


def variant_links(content, units):
    from production_state import Error
    impacted = {uid: [] for uid in units}
    ids = set()
    register = content.split(END)[1].split("## 跨集入口、出口及复验依据")[0]
    if not register.strip().startswith(table(VARIANTS, [])) or "## 跨集入口、出口及复验依据" not in content:
        raise Error("INVALID_VARIANT_TABLE", SHARED)
    for row in register.strip().splitlines()[2:]:
        if not row.strip():
            continue
        if not row.startswith("|"):
            raise Error("INVALID_VARIANT", row)
        cols = [v.strip() for v in row.strip("|").split("|")]
        if (len(cols) != len(VARIANTS) or not all(cols) or cols[0] in ids
                or cols[3] not in units):
            raise Error("INVALID_VARIANT", row)
        impacted[cols[3]].append(cols[0])
        ids.add(cols[0])
    return impacted


def index_status(text, gate, pending, destination, action):
    if "离线包摘要 · " in text:
        destination = destination.replace("（未导出）", "交付索引.md")
    latest = text.rsplit("\n### ", 1)[-1]
    status = re.search(r"^总审索引 · (P0-B|P1[0-4]|单集|全片) · ([012]) · ([0-9]+)$", latest, re.M)
    if status and latest.startswith("独立总审 · "):
        gate = status[1] + " 机械检查 " + status[2]
        pending = status[3]
        action = "核专业与签收" if status[2] == "0" else "回补后复验"
    return gate, pending, destination, action


def plan(path, wl, uid, *, single=False, audit=False):
    from production_state import Error, checked_state, config, read, read_script, _snapshot
    from production_records import workline
    data = read(path)
    root, state_file = config(path, data)
    state = checked_state(data, read(state_file), None if audit else root)
    script = read_script(root, data)
    for key in ("revision", "scope"):
        field(data["script_input"], key)
    workline(wl)
    field(data, "production_project_id")
    fixed = data["scope"].get("workline") or state.get("workline")
    if fixed and fixed != wl:
        raise Error("STATE_SCOPE_MISMATCH", wl)
    lines = {wl}
    for d in state.get("decisions", []):
        scope = d["scope"]
        if (d["key"] == "delivery_units" and scope.get("revision") == script["revision"]
                and scope.get("project") == data["production_project_id"] and not fixed):
            lines.add(workline(scope.get("workline")))
    if len(set(line.casefold() for line in lines)) != len(lines):
        raise Error("WORKLINE_COLLISION", str(sorted(lines)))
    directory = safe(root, "交付")
    if Path(script["path"]).is_relative_to(directory):
        raise Error("PATH_COLLISION", script["path"])
    locks, models, rows, files, original = {}, [], [], {}, {}
    boards = {}

    def load(rel):
        original[rel] = snapshot(safe(directory, rel))
        return original[rel]

    for line in sorted(lines):
        if single and line != wl:
            continue
        basis, model, limit = evidence(data, state, line)
        units, grant = catalog(data, state, line, script=script)
        if line == wl and uid not in units:
            raise Error("UNIT_NOT_AUTHORIZED", uid)
        if line == wl:
            check_unit_decisions(data, state, wl, uid)
        refs = [d["decision_id"] for d in basis]
        # Bind the roster by stable workline, so adding a second authorized unit
        # does not rewrite the first unit's evidence or its original receipt.
        refs.append(f"集目见全片 {line} 工作线")
        for d in basis:
            ident = d["decision_id"]
            if ident in locks and locks[ident] != d:
                raise Error("CONFLICTING_DELIVERY_EVIDENCE", ident)
            locks[ident] = d
        locks[grant["decision_id"]] = dict(grant, value=f"{line} 集目见总索引")
        models.append([line, cell(model or "未指定"), f"{limit} 秒" if limit else "待核"])
        shared = f"{line}/{SHARED}"
        previous = load(shared)
        common = managed(shared, previous, f"# {line} · 资产与承接\n\n[总索引](../../总索引.md)",
                         table(VARIANTS, []) + "\n\n## 跨集入口、出口及复验依据")
        if line == wl:
            files[shared] = common
        impacted = variant_links(common, units)
        keys = list(units)
        for i, (key, item) in enumerate(units.items()):
            rel = f"{line}/分集登记/{key}.md"
            if single and key != uid:
                continue
            old = load(rel)
            opened = old is not None or (line, key) == (wl, uid)
            if opened and "P11" in data["scope"]["enabled_phases"]:
                from production_decisions import board_scope
                choice = board_scope(data, state, line, key)
                boards[f"{line}/{key}"] = choice
                if choice["decision_id"]:
                    locks[choice["decision_id"]] = next(d for d in state["decisions"] if d["decision_id"] == choice["decision_id"])
            if opened:
                body = unit_page(line, item, list(dict.fromkeys(refs)), limit, data["scope"]["enabled_phases"],
                                 boards.get(f"{line}/{key}"))
                content = managed(rel, old, body, "## 专业依据、例外与回补\n\n## 机检回执与复验")
                if (line, key) == (wl, uid):
                    files[rel] = content
            gate = "已建档" if opened else "未建档"
            action = "核预算与任务" if opened else "建档"
            if opened:
                runs = re.findall(r"^### (N2D-[A-Z0-9-]+) · (?:预算|复验) · ([A-Z_]+) · ", content, re.M)
                if runs:
                    task_id, status = runs[-1]
                    gate = task_id + " " + status
                    action = "回补后复验" if status in ("FAIL", "UNVERIFIED") else "核其余义务"
            pending = "待展开"
            destination = f"{line}/对外交付/{key}/（未导出）"
            if opened:
                gate, pending, destination, action = index_status(content, gate, pending, destination, action)
            rows.append([line, f"[{key}]({rel})" if opened else key, cell(item.get("title", "待定")),
                         cell(item["range"]), keys[i-1] if i else "—", keys[i+1] if i+1 < len(keys) else "—",
                         f"[承接]({shared})" if previous is not None or line == wl else "未建档",
                         cell("、".join(impacted[key]) or "—"), gate,
                         pending, destination,
                         "复验变体" if impacted[key] else action])
    files[BRIEF] = managed(BRIEF, load(BRIEF), brief(data, locks, models), "建项依据与机检回执")
    head = ["工作线", "集档", "标题", "范围", "前集", "后集", "跨集", "变体待核", "当前门", "未核数", "交付位置", "下一步"]
    index = "# 总索引\n\n[全片锁与基准](00_立项包.md)\n\n" + table(head, rows)
    old_index = load(INDEX)
    if old_index:
        identifiers = set()
        index_body = old_index.split(END)[0]
        if table(head, []) not in index_body:
            raise Error("INVALID_INDEX_HEADER", INDEX)
        for row in index_body.splitlines():
            if row.startswith("|") and row not in table(head, []).splitlines():
                cols = row.split("|")
                if len(cols) != len(head) + 2:
                    raise Error("INVALID_INDEX_ROW", row)
                ident = (cols[1].strip(), cols[2].strip().split("]")[0].lstrip("["))
                if ident in identifiers:
                    raise Error("INVALID_INDEX_ROW", row)
                identifiers.add(ident)
        if not single and identifiers - {(r[0], r[1].split("]")[0].lstrip("[")) for r in rows}:
            raise Error("DELIVERY_SCOPE_CHANGED", INDEX)
    files[INDEX] = managed(INDEX, old_index, index)
    export = f"{wl}/对外交付/{uid}"
    target = safe(directory, export)
    if target.exists() and not target.is_dir():
        raise Error("PATH_COLLISION", export)
    return {"inputs": _snapshot([data, state, script["sha256"], original]),
            "boards": boards, "directory": str(directory), "export": export, "documents": files,
            "changes": [k for k in files if files[k] != original[k]],
            "script_revision": script["revision"], "applied": False}, original


def initialize(path, wl, uid, apply=False, preview_id=None):
    try:
        load_registered_modules()
    except RegistrationError as exc:
        from production_gate_contract import enrich_envelope
        code = "INIT_RUNTIME_UNAVAILABLE"
        diagnostic = dict(code=code, field="runtime." + exc.name,
                          actual=dict(error=exc.cause, detail=str(exc), loaded=exc.loaded),
                          limit=exc.expected, reason=str(exc),
                          evidence=dict(operation="init", step="registration", workline=wl,
                                        unit=uid, module=exc.name, source=exc.expected))
        enrich_envelope({"diagnostics": [diagnostic]})
        exc.diagnostic = diagnostic
        raise
    from production_state import Error, atomic, lock, _preview
    path = Path(path).absolute()
    result, before = plan(path, wl, uid)
    _preview(result, preview_id, apply)
    if not apply:
        return result
    with lock(path):
        current, inputs = plan(path, wl, uid)
        _preview(current, result["preview_id"], True)
        if before != inputs:
            raise Error("PREVIEW_CHANGED", "delivery inputs")
        directory = Path(result["directory"])
        safe(directory.parent, "交付/" + result["export"]).mkdir(parents=True, exist_ok=True)
        created = datetime.now(timezone.utc).isoformat()
        for rel in result["changes"]:
            dest = safe(directory.parent, "交付/" + rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if snapshot(dest) != before[rel]:
                raise Error("PREVIEW_CHANGED", rel)
            content = result["documents"][rel]
            if before[rel] is None and (rel == BRIEF or "/分集登记/" in rel):
                scope = "全片立项" if rel == BRIEF else f"--workline {wl} --unit {uid}"
                content += (f"\n- {created} · audit_contract.py --init {scope} "
                            f"--apply · 规则 1 · 本文件建档输入检查 0 · 仅本文件，后续阶段待核。\n")
            atomic(dest, content, replace=before[rel] is not None, markdown=True)
            if snapshot(dest) != content:
                raise Error("DELIVERY_WRITE_FAILED", rel)
            result["documents"][rel] = content
        result["applied"] = True
    return result


class Parser(argparse.ArgumentParser):
    def error(self, message):
        from production_state import Error
        raise Error("INVALID_ARGUMENTS", message)


def finding(report, phase, code, detail, status="FAIL", owner=None):
    from production_gate_contract import enrich_envelope
    owners = {"P10": "visual-asset-prompt-design", "P11": "storyboard-development",
              "P12": "shot-prompt-design", "P13": "audio-editing-design",
              "P14": "ai-production-prompt-development"}
    responsible = owner or owners.get(phase, "storyboard-director")
    issue = dict(phase=phase, code=code, detail=detail, status=status, owner=responsible,
                 responsible_owner=responsible, location=report["ledger"], reason=code,
                 evidence=dict(unit=report["unit"], workline=report["workline"], phase=phase))
    enrich_envelope([issue], owner_hint=responsible)
    report["issues"].append(issue)


def image_finding(report, detail, diagnostic):
    """One upstream failure even when a dependent figure and the package also detect it."""
    evidence = diagnostic["evidence"]
    if any(i["code"] == "IMAGE_BODY_INVALID" and i["evidence"] == evidence for i in report["issues"]):
        return
    finding(report, "P10", "IMAGE_BODY_INVALID", detail)
    issue = report["issues"][-1]
    for key in ("field", "actual", "limit", "evidence", "reason"):
        issue[key] = diagnostic[key]


def replay_requests(text, tasks, current=None, *, opening_receipts=None, receipts=None):
    """Read only recheck inputs, never an estimate or a prior verdict."""
    from production_state import Error, HORIZONTAL_ID, _snapshot
    from production_contract import BOARD_TASKS
    requests = {}

    def remember(tid, job):
        if not isinstance(job, dict) or not isinstance(job.get("context", {}), dict):
            raise Error("INVALID_TASK_CONTEXT", tid)
        context = job.get("context", {})
        key = tid, _snapshot(context)
        if tid in BOARD_TASKS and job.get("objects"):
            # Preserve unrelated instances, including two people with identical
            # conditions. A later explicit correction replaces only its objects.
            objects = job["objects"]
            if not isinstance(objects, list) or not all(isinstance(o, dict) and
                    isinstance(o.get("id"), str) and isinstance(o.get("kind"), str) for o in objects):
                raise Error("INVALID_OBJECTS", tid)
            named = {(o["id"], o["kind"]) for o in objects}
            for old_key, prior in list(requests.items()):
                if old_key[0] != tid or not prior.get("objects"):
                    continue
                kept = [o for o in prior["objects"] if (o["id"], o["kind"]) not in named]
                if kept:
                    requests[old_key] = dict(prior, objects=kept)
                else:
                    del requests[old_key]
            key = tid, _snapshot([context, sorted(named)])
        if HORIZONTAL_ID.fullmatch(tid):
            objects = job.get("objects", [])
            if not isinstance(objects, list) or not all(isinstance(o, dict) for o in objects):
                raise Error("INVALID_OBJECTS", tid)
            instances = [obj.get("instance_id") for obj in objects]
            if any(instances):
                # A corrected request replaces an incomplete attempt for this context.
                # Other named instances under the same conditions remain independently due.
                prior = requests.get(key)
                if prior and not any(o.get("kind") == "professional_review" for o in prior.get("objects", [])):
                    requests.pop(key)
                key = tid, _snapshot(instances)
        requests.pop(key, None)
        requests[key] = job

    for block in text.split("\n### ")[1:]:
        tid, _, kind = block.splitlines()[0].partition(" · ")
        if tid not in tasks or not kind.startswith("复验 · "):
            continue
        line = next((s for s in block.splitlines() if s.startswith("复算输入 · ")), None)
        if line:
            job = json.loads(line.split(" · ", 1)[1])
            if tid in BOARD_TASKS and isinstance(job, dict):
                # Older registers have a version/path table but no pair hashes.
                # Read only the prior locator and revision, never the verdict.
                import html
                old = {}
                for row in block.splitlines():
                    if row.startswith("| ") and row.endswith(" |"):
                        cols = [html.unescape(v.strip()) for v in row.split("|")[1:-1]]
                        if len(cols) == 4 and cols[2].startswith("P10-") and "/characters/" in cols[2]:
                            old[cols[0]] = dict(revision=cols[1], path=cols[2].rsplit(":", 1)[0])
                for obj in job.get("objects", []):
                    if isinstance(obj, dict) and obj.get("id") in old and "binding" not in obj:
                        obj["legacy_source"] = old[obj["id"]]
            remember(tid, job)
            if receipts is not None:
                marks = [s.removeprefix("送读回执 · ") for s in block.splitlines() if s.startswith("送读回执 · ")]
                try:
                    receipts[tid, _snapshot(job)] = [json.loads(m) for m in marks]
                except ValueError:
                    receipts[tid, _snapshot(job)] = []
            if opening_receipts is not None and tasks[tid][0] == "P0-B":
                stamps = [s.removeprefix("开工依据 · ") for s in block.splitlines() if s.startswith("开工依据 · ")]
                opening_receipts[tid, _snapshot(job.get("context", {}))] = stamps
    if current and current[0] in tasks:
        remember(*current)
    return requests


def storyboard_returns(root, data, state, rows, board, *, current_job=None):
    """Read only this unit's actual design/revision requests. Reviews stay independent."""
    from production_contract import definitions, select
    from production_state import Error, HORIZONTAL_ID, HORIZONTAL_KIND, _managed
    wl = board["scope"]["workline"]
    loc = board["source_locator"]
    actual = set()

    def pending(tid, reason, instance=None, link=None):
        link = link if isinstance(link, dict) else {}
        scene = board["payload"]["scene_id"]
        shot, field = link.get("shot_id"), link.get("field", "professional_refs")
        evidence = dict(path=loc["path"], scene=scene, shot=shot, task=tid, instance_id=instance,
                        revision=board["version"]["revision"], record_id=board["id"])
        message = f"{scene} {shot or board['id']} {field} → {tid} {instance or ''} {reason}"
        raise Error("STORYBOARD_RETURN_PENDING", message, diagnostic=dict(
            field=field, evidence=evidence, reason=reason, responsible_owner="storyboard-development",
            required_method=f"回到 {tid} 核实实例与同版回传，再复验原镜"))

    live = _managed(state).get(HORIZONTAL_KIND)
    if live and live[1]["workline"] == wl and any(
            ref["artifact_id"] == loc["artifact_id"] for ref in live[1]["source_refs"]):
        pending(live[1]["task_id"], "横向任务未完成", live[1]["instance_id"])
    if not any(d["key"] == "delivery_units" and d["scope"].get("workline") == wl
               for d in state.get("decisions", [])):
        return actual
    units, _ = catalog(data, state, wl)
    tasks = definitions(["P11"])
    for uid in units:
        if getattr(state, "unit", None) and state.unit != uid:
            continue
        scoped, _ = select(rows, uid, wl, len(units) == 1)
        if board not in scoped:
            continue
        text = snapshot(safe(root, f"交付/{wl}/分集登记/{uid}.md")) or ""
        current = current_job[1:] if current_job and current_job[0] == uid else None
        for (tid, _), job in replay_requests(text, tasks, current).items():
            if not HORIZONTAL_ID.fullmatch(tid) or tid.endswith("-T03"):
                continue
            objects = job.get("objects", [])
            if not objects:
                pending(tid, "缺实际对象")
            if tid.endswith("-T01") and not any(o.get("kind") == "storyboard" and
                    any(r["kind"] == "storyboard" and r["id"] == o.get("id") for r in scoped) for o in objects):
                pending(tid, "场稿未定位")
            for obj in objects:
                if obj.get("kind") != "storyboard" or obj.get("id") != board["id"]:
                    continue
                from production_state import _horizontal_definition
                definition = _horizontal_definition(tid, job.get("context", {}))
                links = obj.get("returns")
                instance = obj.get("instance_id")
                if (not isinstance(instance, str) or not instance.strip()
                        or obj.get("revision") != board["version"]["revision"]
                        or obj.get("definition_version") != definition["definition_version"]
                        or not isinstance(job.get("review"), str) or not job["review"].strip()
                        or not isinstance(links, list) or not links):
                    pending(tid, "核实例、任务和场稿版本、复核说明与回传", instance,
                            links[0] if isinstance(links, list) and links else None)
                for link in links:
                    if not isinstance(link, dict) or not all(isinstance(link.get(k), str) and link[k].strip()
                                                             for k in ("shot_id", "field", "excerpt")):
                        pending(tid, "回传缺镜号、栏位或摘句", instance, link)
                    actual.add((tid, instance, link["shot_id"], link["field"], link["excerpt"]))
    return actual


def replay(report, text, rows, scenes, ctx, all_rows):
    """Replay actual requests. A tick, estimate or old command cannot supply a result."""
    from production_state import Error, _snapshot
    from slice_context import consume_readings
    from production_contract import measure, verify_budget, definitions, previous_objects, RELEASE, routing, outputs_for
    data, state, root, source, units = ctx
    wl, uid = report["workline"], report["unit"]
    from production_contract import figure_scope, reconcile, FIGURE_TASKS, BOARD_TASKS, request_targets
    tasks = definitions(report["due"])
    figures = figure_scope(all_rows, units, state, wl) if "P10" in report["due"] else {}
    opening_receipts = {}
    receipts = {}
    requests = replay_requests(text, tasks, opening_receipts=opening_receipts, receipts=receipts)
    actual = {(r["id"], r["kind"]) for r in rows}
    for tid, (phase, kinds) in tasks.items():
        if phase not in report["due"]:
            continue
        expected = (reconcile(text, tid, uid, figures, state) if tid in FIGURE_TASKS
                    else previous_objects(text, tid))
        for ident, (kind, basis) in expected.items():
            if phase != "P0-B" and (ident, kind) not in actual:
                finding(report, phase, "PLANNED_OBJECT_MISSING", [tid, ident, basis])
        jobs = [job for (task_id, _), job in requests.items() if task_id == tid]
        targets = list(outputs_for(tid, kinds, rows, {}))
        if not jobs:
            from production_state import HORIZONTAL_ID
            required = (phase == "P0-B" or expected or tid == f"N2D-{phase}-{RELEASE.get(phase)}" or
                        (targets and not HORIZONTAL_ID.fullmatch(tid)) or
                        any(r["kind"] == "professional_review" for r in targets))
            if required:
                finding(report, phase, "TASK_REPLAY_REQUIRED", tid, "UNVERIFIED")
            continue
        if tid == "N2D-P14-T03":
            from production_package import review_targets
            covered = {job.get("context", {}).get("review_target", "all") for job in jobs}
            missing = review_targets(rows) - covered
            if "all" not in covered and missing:
                finding(report, phase, "TASK_REPLAY_REQUIRED", [tid, sorted(missing)], "UNVERIFIED")
        for job in jobs:
            try:
                for obj in job.get("objects", []):
                    if (tid in BOARD_TASKS and obj["id"] in figures and uid not in figures[obj["id"]]["units"]
                            and obj["id"] not in expected):
                        # reconcile verified an append-only scope correction.
                        continue
                    if phase == "P0-B":
                        if not isinstance(obj, dict) or obj.get("id") != tid or obj.get("kind") != "brief":
                            raise Error("INVALID_OBJECT", tid)
                        continue
                    if (obj["id"], obj["kind"]) not in actual:
                        finding(report, phase, "MISSING_OBJECT", [tid, obj])
                context = job.get("context", {})
                methods, warnings, capacity, upstream, budget = measure(
                    root, data, state, source, units, uid, wl, tid, phase, rows, job, text)
                consume_readings(budget)
                matches = (request_targets(tid, kinds, rows, job) if tid in BOARD_TASKS
                           else outputs_for(tid, kinds, rows, context))
                locators = [r["source_locator"] for r in matches]
                if phase == "P0-B":
                    from production_contract import opening_receipt
                    locators = [{"path": "交付/" + BRIEF, "unit": uid}]
                    stamp = opening_receipt(tid, source, wl, units[uid], methods, job, text, data, state)
                    if opening_receipts.get((tid, _snapshot(context))) != [stamp]:
                        finding(report, phase, "OPENING_REPLAY_REQUIRED", tid, "UNVERIFIED")
                report["tasks"].append(dict(task=tid, methods=methods, budget=budget, targets=locators,
                                             warnings=warnings, review=job.get("review")))
                diag = verify_budget(tid, uid, job, receipts, budget)
                if diag:
                    report["issues"].append(dict(diag, phase=phase, owner="storyboard-director",
                                                 location=report["ledger"], detail=[tid, budget["oversize"]]))
                if capacity and capacity != "satisfied":
                    finding(report, phase, "MODEL_CAPACITY", tid, "UNVERIFIED")
                if phase == "P11" and "speakers" not in job:
                    finding(report, phase, "SPEAKERS_UNVERIFIED", tid, "UNVERIFIED")
                if phase != "P0-B" and tid != "N2D-P13-T01":
                    errors, _ = routing(rows, phase, scenes, context, job.get("speakers", []), compiled_pairs=True)
                    for err in errors:
                        finding(report, phase, err.split(":")[0], [tid, err])
            except (ValueError, OSError) as exc:
                code = getattr(exc, "code", "METHOD_UNREADABLE")
                if code in ("INPUT_SLICE_INVALID", "INPUT_BATCH_INVALID"):
                    from production_contract import budget_diagnostic
                    diag = budget_diagnostic(code, tid, uid, detail=str(exc))
                    report["issues"].append(dict(diag, phase=phase, owner="storyboard-director",
                                                 location=report["ledger"], detail=[tid, str(exc)]))
                else:
                    finding(report, phase, code, [tid, str(exc)], "UNVERIFIED")


def variants(report, common, rows):
    from production_compile import image_figures
    figures = image_figures(rows, report["workline"])
    active = {n: ident for (artifact, ident), n in figures.items() if any(
        r["id"] == ident and r["source_locator"]["artifact_id"] == artifact for r in rows)}
    for line in common.split(END)[1].split("## 跨集入口、出口及复验依据")[0].strip().splitlines()[2:]:
        if not line.strip():
            continue
        name, original, change, uid, shot, source = (x.strip() for x in line.strip("|").split("|"))
        if uid != report["unit"]:
            continue
        report["variants"].append(line)
        old, new = [re.search(r"图([1-9]\d*)", x) for x in (original, source)]
        if not all(m and int(m[1]) in active for m in (old, new)):
            finding(report, "P10", "VARIANT_FIGURE_MISSING", line)
        elif "P12" in report["due"]:
            target = active[int(new[1])]
            by_id = {r["id"]: r["payload"] for r in rows}
            base = by_id[active[int(old[1])]]["asset_ref"]["record_id"]
            variant = by_id[target]["asset_ref"]["record_id"]
            if base != variant and by_id.get(variant, {}).get("parent_asset_ref", {}).get("record_id") != base:
                finding(report, "P10", "VARIANT_PARENT_MISMATCH", line)
            plans = [r["payload"] for r in rows if r["kind"] == "reference_plan"]
            segments = [r for r in rows if r["kind"] == "generation_segment" and
                        (r["id"] == shot or any(s["shot_ref"] == shot for s in r["payload"]["ordered_spans"]))]
            if not any(p["segment_ref"]["record_id"] == seg["id"] and any(
                    x.get("ref", {}).get("record_id") == target and x.get("figure_number") == int(new[1])
                    for x in p["reference_plan"]) for p in plans for seg in segments):
                finding(report, "P12", "VARIANT_WIRING_MISMATCH", line)


def edges(report, segments, edits, review, cross=False):
    from production_package import audit_edges
    errors = audit_edges(segments, review, edits, segments[0]["scope"])
    for error in errors:
        finding(report, "P14", error["code"], error, owner="ai-production-prompt-development")
    if errors:
        return []
    by_id = {r["id"]: r for r in segments}
    ordered = [by_id[node["record_id"]] for node in review["ordered_nodes"]]
    for pair in review["pairs"]:
        left, right = [by_id[pair[k]["record_id"]] for k in ("from_ref", "to_ref")]
        report["edges"].append(dict(cross=cross, pair=pair, left=left["source_locator"],
                                    right=right["source_locator"], exit=left["payload"]["exit_state_ref"],
                                    entry=right["payload"]["entry_state_ref"]))
        if pair["judgment"] != "passed":
            finding(report, "P14", "BOUNDARY_REVIEW_PENDING", pair["id"], "UNVERIFIED")
    return ordered


def seam(report, previous, current, text, edits, root):
    if not previous or not current:
        finding(report, "P14", "BOUNDARY_UNVERIFIED", "边界未核，缺邻接实物或集内顺序", "UNVERIFIED")
        return
    left, right = previous[-1], current[0]
    nodes = [dict(scope=r["scope"], artifact_id=r["source_locator"]["artifact_id"],
                  record_id=r["id"], **r["version"]) for r in (left, right)]
    from production_project import strict_object, reject_constant
    pairs = [json.loads(line.split(" · ", 1)[1], object_pairs_hook=strict_object, parse_constant=reject_constant) for line in text.splitlines()
             if line.startswith("跨集复核 · ")]
    if not edges(report, [left, right], edits, dict(ordered_nodes=nodes, pairs=pairs), True):
        return
    from production_records import locator_text
    for side, row in (("exit", left), ("entry", right)):
        loc = row["source_locator"]
        block, _ = locator_text(safe(root, loc["path"]).read_text(encoding="utf-8"), loc["locator"])
        if pairs[0][side] not in block:
            finding(report, "P14", "BOUNDARY_TEXT_MISMATCH", dict(side=side, source=loc))
        report["edges"][-1][side + "_plan"] = row["payload"]["reference_plan_ref"]


def check_line(path, data, root, state, source, wl, units, selected, due, docs, single):
    from production_records import AuditView
    from production_project import records
    from production_validation import validate_configured
    from production_contract import select, check_record
    from production_state import Error, audit_registration

    def unit_report(uid):
        return dict(workline=wl, unit=uid, ledger=f"{wl}/分集登记/{uid}.md", due=due,
                    tasks=[], issues=[], objects=[], variants=[], edges=[], user=[], media="NOT_ASSESSED")

    def unread(report, exc, failed=None):
        code = getattr(exc, "code", "UNREADABLE")
        stage = failed["phase_anchor"][4:] if failed else due[-1]
        if code in ("BLOCKING_DRAFT_ONLY", "STORYBOARD_BODY_INVALID"):
            stage = "P11"
        detail = dict(detail=str(exc), scope=due, evidence=failed, diagnostic=getattr(exc, "diagnostic", None))
        if code == "AUDIT_RETURN_INVALID":
            stage = "P10"
        report["read_scope"] = "UNVERIFIED"
        finding(report, stage, code, detail, "UNVERIFIED" if isinstance(exc, OSError) else "FAIL",
                None if failed or code in ("BLOCKING_DRAFT_ONLY", "STORYBOARD_BODY_INVALID")
                else "storyboard-director")
        if code == "AUDIT_RETURN_INVALID":
            report["issues"][-1].update(exc.diagnostic, actual_status="reported", limit_status="reported")

    reports, local, checks = [], {}, []
    view = None
    try:
        audit_registration(state)
        view = AuditView(state, wl, due, selected[0] if single else None, len(units) > 1)
        rows = []
        if due != ["P0-B"]:
            _, _, rows, _ = records(path, wl, include_reviews=True, state_override=view)
            cache = {}
            for phase in due:
                result = validate_configured(path, "production", phase, wl, state_override=view,
                                             audit_unit=view.unit, _audit_cache=cache)
                checks.extend((phase, c) for c in result["checks"])
    except (ValueError, OSError) as exc:
        # Retry only when a narrower read can isolate the failure.
        if (view is not None and not single and len(selected) > 1
                and getattr(exc, "code", None) != "AUDIT_SCOPE_CHANGED"):
            for key in selected:
                subset, _, _ = check_line(path, data, root, state, source, wl, units, [key], due, docs, True)
                reports.extend(subset)
            if not any(i["code"] == getattr(exc, "code", "UNREADABLE")
                       and isinstance(i["detail"], dict) and i["detail"].get("detail") == str(exc)
                       for r in reports for i in r["issues"]):
                unread(reports[0], exc)
                reports[0]["issues"].insert(0, reports[0]["issues"].pop())
            return reports, view, local
        failed = next((a for a in view["artifacts"] if str(exc) in
                       (a["artifact_id"], a["path"], a["record_path"])), None) if view is not None else None
        for uid in selected:
            report = unit_report(uid)
            unread(report, exc, failed)
            reports.append(report)
        return reports, view, local
    previous = []
    edits = [r for r in rows if r["kind"] == "edit_link"]
    for i, uid in enumerate(selected):
        rel = f"{wl}/分集登记/{uid}.md"
        text = docs.get(rel)
        report = unit_report(uid)
        if view.return_evidence:
            report["return_evidence"] = [p for p in view.return_evidence["points"] if p["unit"] == uid]
        if view.draft and view.draft not in view["artifacts"]:
            report["draft_content"] = "NOT_ASSESSED"
        reports.append(report)
        try:
            scoped, scenes = select(rows, uid, wl, len(units) == 1)
        except (ValueError, OSError) as exc:
            unread(report, exc)
            # Earlier source checks used the actual index, independent of selection.
            for phase, check in checks:
                diag = check.get("diagnostic") or {}
                if (check["id"] == "PRODUCTION-SOURCE-COVERAGE" and check["status"] != "PASS"
                        and diag.get("unit") == uid and diag.get("earliest_phase") == phase):
                    finding(report, phase, check["id"], check, check["status"], diag.get("responsible_owner"))
            previous = None
            continue
        if not text:
            finding(report, "P0-B", "MISSING_UNIT_REGISTER", rel)
        if state["current_phase"] in due and state.get("open_questions"):
            finding(report, state["current_phase"], "OPEN_QUESTIONS", state["open_questions"], "UNVERIFIED")
        local[uid] = scoped
        ids = {r["id"] for r in scoped}
        if not single and any(r["kind"] == "inventory" and
                              set(r["payload"]["unit_ids"]) != set(units) for r in scoped):
            finding(report, "P10", "INVENTORY_SCOPE_MISMATCH", list(units))
        for phase, c in checks:
            diag = c.get("diagnostic") or {}
            if c.get("record_id") and c["record_id"] not in ids:
                continue
            if isinstance(diag, dict) and diag.get("unit", uid) != uid:
                continue
            if isinstance(diag, dict) and diag.get("code") == "IMAGE_BODY_INVALID":
                image_finding(report, diag.get("message", diag.get("detail")), diag)
                continue
            if c["id"] == "P11-STORYBOARD-BODY" and c["status"] != "PASS":
                finding(report, "P11", diag.get("code", c["id"]), diag, c["status"], "storyboard-development")
                continue
            if c["id"] == "ARTIFACT_PROVENANCE_HEADER":
                # A document failure belongs only to its actual consuming units.
                artifacts = {r["source_locator"]["artifact_id"] for r in scoped}
                for record in c.get("evidence", []):
                    if record["artifact_id"] in artifacts:
                        report.setdefault("provenance", []).append(record)
                for failure in diag.get("evidence", []):
                    if failure["artifact_id"] in artifacts or not failure["targets"]:
                        finding(report, phase, c["id"], failure, failure["status"], "storyboard-director")
                continue
            if c["id"] == "P14_DELIVERY_PACKAGE" and c.get("navigation", {}).get("unit") == uid:
                report["navigation"] = c["navigation"]
            if c["id"] == "P14-REVIEW-EVIDENCE" and c.get("unit_ids") == [uid]:
                report["reviewed_criteria"] = c["criteria"]
            if c["id"] == "P14_SIGNOFF":
                report["user"].append(c)
            if c["status"] != "PASS":
                owner = diag.get("responsible_owner") if isinstance(diag, dict) else None
                status = c["status"]
                if isinstance(diag, dict) and diag.get("code") in ("NEEDS_DECISION", "USER_DECISION_RECORD_REQUIRED"):
                    status = "UNVERIFIED"
                finding(report, phase, c["id"], c, status, owner)
        for r in scoped:
            loc = r["source_locator"]
            stage = loc["path"][:3]
            obj = dict(loc, **r["version"], record_sha256=r["record_sha256"])
            report["objects"].append(obj)
            try:
                if r["kind"] == "storyboard" and r["payload"].get("blocking_draft"):
                    # A draft can supply entry facts but cannot be compiled for delivery.
                    from production_storyboard import storyboard_body
                    from production_records import digest
                    body = safe(root, loc["path"]).read_bytes()
                    if digest(body) != r["version"]["sha256"]:
                        raise Error("ARTIFACT_DIGEST_MISMATCH", loc["path"])
                    storyboard_body(body.decode("utf-8"), r)
                    obj.update(script="production_storyboard.storyboard_body",
                               result=dict(delivery="UNVERIFIED", blocking_draft=r["payload"]["blocking_draft"]))
                    continue
                obj["script"], obj["result"] = check_record(path, root, wl, view, r, source)
                if obj["result"].get("findings"):
                    finding(report, stage, "REVIEW_FINDINGS", obj, "UNVERIFIED")
            except (ValueError, OSError) as exc:
                if getattr(exc, "code", None) == "IMAGE_BODY_INVALID":
                    image_finding(report, str(exc), exc.diagnostic)
                    continue
                finding(report, stage, getattr(exc, "code", "UNREADABLE"),
                        dict(object=loc, detail=str(exc), diagnostic=getattr(exc, "diagnostic", None)))
        if text:
            try:
                replay(report, text, scoped, scenes, (data, view, root, source, units), rows)
            except Error as exc:
                finding(report, due[0], exc.code, str(exc))
        if "P10" in due and docs.get(f"{wl}/{SHARED}"):
            variants(report, docs[f"{wl}/{SHARED}"], scoped)
        if "P14" not in due:
            continue
        manifests = [r for r in scoped if r["kind"] == "delivery_manifest"]
        segments = [r for r in scoped if r["kind"] == "generation_segment"]
        current = []
        if len(manifests) != 1 or manifests[0]["payload"]["unit_ids"] != [uid]:
            finding(report, "P14", "P14_DELIVERY_UNIT_MISMATCH", uid)
        if not segments and "P12" in due:
            finding(report, "P12", "MISSING_SEGMENTS", uid)
        elif len(segments) > 1 and len(manifests) == 1:
            current = edges(report, segments, edits, manifests[0]["payload"].get("continuity_review"))
        elif len(segments) == 1:
            current = segments
        if single and len(units) > 1:
            finding(report, "P14", "BOUNDARY_UNVERIFIED", "边界未核，仅核本集", "UNVERIFIED")
        elif i and previous is not None:
            seam(report, previous, current, text or "", edits, root)
        previous = current
    return reports, view, local


def export_plan(path, root, data, state, view, report, rows, selected):
    from production_state import Error, _snapshot
    from production_decisions import decision_for
    from production_compile import offline_files
    from production_validation import delivery_review_checks
    wl, uid = report["workline"], report["unit"]
    scope = dict(project=data["production_project_id"], revision=data["script_input"]["revision"],
                 phase="P14", workline=wl, unit=uid)
    permit = decision_for(state["decisions"], "delivery_export", scope)
    wanted = {"records": selected, "versions": {r["id"]: r["record_sha256"] for r in rows if r["id"] in selected}}
    if not permit or permit["scope"] != scope or permit["value"] != wanted:
        raise Error("NEEDS_DECISION", "delivery_export " + cell(wanted))
    checks = delivery_review_checks(data, view, wl, rows, root=root)
    failed = [c for c in checks if c["status"] != "PASS"]
    if any(c["id"] != "P14_SIGNOFF" for c in failed):
        raise Error("EXPORT_BLOCKED", cell(failed))
    if not checks or failed:
        raise Error("NEEDS_DECISION", "delivery_acceptance / " + uid)
    manifest = next(r for r in rows if r["kind"] == "delivery_manifest")
    included = {ref["record_id"] for ref in manifest["payload"]["artifact_refs"]}
    if not set(selected) <= included:
        raise Error("EXPORT_NOT_IN_MANIFEST", str(selected))
    blocking = [i for i in report["issues"] if i["code"] != "BOUNDARY_UNVERIFIED"]
    if blocking:
        raise Error("EXPORT_BLOCKED", str([i["code"] for i in blocking]))
    files = offline_files(path, wl, view, rows, selected)
    target = safe(root, f"交付/{wl}/对外交付/{uid}")
    old = {}
    if target.exists():
        for item in target.iterdir():
            if (item.is_symlink() or not item.is_file() or
                    not re.fullmatch(r"(?:[0-9]{4}\.txt|交付索引\.md)", item.name)):
                raise Error("UNMANAGED_EXPORT", item.name)
            old[item.name] = snapshot(item)
    ledger = snapshot(safe(root, "交付/" + report["ledger"]))
    receipts = [s for s in ledger.splitlines() if s.startswith("离线包摘要 · ")]
    if old and receipts[-1:] != ["离线包摘要 · " + _snapshot(old)]:
        raise Error("UNMANAGED_EXPORT", str(target))
    report["export"] = dict(destination=str(target), records=selected, files=list(files),
                            digest=_snapshot(files), previous=_snapshot(old), grant=permit["decision_id"])
    return target, files


def inspect_project(path, wl, uid, phase, selected):
    from production_state import Error, checked_state, config, read, read_script, _snapshot
    from production_recovery import audit_return
    data = read(path)
    root, state_file = config(path, data)
    state = checked_state(data, read(state_file))
    source = read_script(root, data)
    if state["script_input"].get("sha256", source["sha256"]) != source["sha256"]:
        raise Error("SCRIPT_CHANGED", source["path"])
    enabled = sorted(data["scope"]["enabled_phases"])
    if phase and phase not in enabled + ["P0-B"]:
        raise Error("PHASE_OUTSIDE_PART", phase)
    due = ["P0-B"] if phase == "P0-B" else [p for p in enabled if not phase or p <= phase]
    fixed = data["scope"].get("workline") or state.get("workline")
    lines = {d["scope"].get("workline") for d in state["decisions"] if d["key"] == "delivery_units"
             and d["scope"].get("revision") == source["revision"]
             and d["scope"].get("project") == data["production_project_id"]}
    if fixed:
        lines &= {fixed}
    if not lines or None in lines or (wl and wl not in lines):
        raise Error("NEEDS_DECISION", "delivery_units / workline")
    rosters = {}
    for line in sorted([wl] if wl else lines):
        units, _ = catalog(data, state, line, script=source)
        keys = [uid] if uid else list(units)
        for key in keys:
            if key not in units:
                raise Error("UNIT_NOT_AUTHORIZED", key)
            check_unit_decisions(data, state, line, key)
            for stage in due:
                if stage != "P0-B":
                    check_unit_decisions(data, dict(state, current_phase=stage), line, key)
        rosters[line] = units, keys
    first = next(iter(rosters))
    base, docs = plan(path, first, rosters[first][1][0], single=bool(uid), audit=True)
    reports, bundle = [], None
    for line, (units, keys) in rosters.items():
        results, view, local = check_line(path, data, root, state, source, line, units, keys, due, docs, bool(uid))
        reports.extend(results)
    if _snapshot(read(state_file)) != _snapshot(state):
        raise Error("AUDIT_SCOPE_CHANGED", "复核期间状态已改变")
    expected = base["documents"]
    for rel in (BRIEF, INDEX):
        actual = docs[rel] or ""
        mismatch = actual != expected[rel]
        if uid:
            mismatch = any(s not in actual.splitlines() for s in expected[rel].split(END)[0].splitlines())
        if mismatch:
            finding(reports[0], "P0-B", "REFRESH_INIT", rel)
    for report in reports:
        if not docs.get(report["workline"] + "/" + SHARED):
            finding(report, "P0-B", "MISSING_SHARED_REGISTER", SHARED)
        issues = report["issues"]
        report["recovery"] = audit_return(state, issues, due, report["unit"], report["tasks"])
        report["professional"] = "EVIDENCE_ONLY" if report["tasks"] and all(
            t["review"] for t in report["tasks"]) else "UNVERIFIED"
        report["exit"] = 1 if any(i["status"] == "FAIL" for i in issues) else 2 if issues else 0
    if selected and uid in local:
        bundle = export_plan(path, root, data, state, view, reports[0], local[uid], selected)
    code = min((r["exit"] for r in reports if r["exit"]), default=0)
    result = dict(scope="unit" if uid else "all", phase=phase, reports=reports, exit=code,
                  command="audit_contract.py", version=2, inputs=base["inputs"], applied=False,
                  status={0:"MECHANICAL_PASS", 1:"FAIL", 2:"UNVERIFIED"}[code])
    return result, docs, bundle, root


def audit(path, wl=None, uid=None, phase=None, selected=None, apply=False, preview_id=None):
    from production_state import Error, atomic, lock, _preview, _snapshot
    load_registered_modules()
    from production_compile import publish_offline
    path = Path(path).absolute()
    if bool(uid) != bool(wl) or (selected and (not uid or phase)):
        raise Error("INVALID_ARGUMENTS", "export requires final --unit and --workline")

    def preview():
        result, docs, bundle, root = inspect_project(path, wl, uid, phase, selected)
        _preview(result, preview_id, apply)
        return result, docs, bundle, root
    if not apply:
        return preview()[0]
    with lock(path):
        result, docs, bundle, root = preview()
        if any(r.get("read_scope") == "UNVERIFIED" for r in result["reports"]):
            return result
        if bundle:
            publish_offline(*bundle, preview)
        stamp = datetime.now(timezone.utc).isoformat()
        index = docs[INDEX]
        for report in result["reports"]:
            rel = report["ledger"]
            if not docs.get(rel):
                continue
            target = safe(root, "交付/" + rel)
            if snapshot(target) != docs[rel]:
                raise Error("PREVIEW_CHANGED", rel)
            summary = dict(report, tasks=[dict(task=t["task"], methods=_snapshot(t["methods"]),
                                               budget=t["budget"]) for t in report["tasks"]])
            marker = "复核摘要 · " + _snapshot(summary)
            latest = docs[rel].rsplit("\n### ", 1)[-1]
            if marker in latest.splitlines():
                continue
            command = f'--workline {wl} --unit {uid}' if uid else '--all'
            if phase:
                command += " --phase " + phase
            if selected:
                command += "".join(" --export " + key for key in selected)
            note = f'\n### 独立总审 · {stamp} · audit_contract.py {command} · 规则 1 · 退出 {report["exit"]}\n'
            label = phase or ("单集" if uid else "全片")
            note += f'总审索引 · {label} · {report["exit"]} · {len(report["issues"])}\n'
            note += marker + "\n核查 · " + cell(summary) + "\n"
            if bundle:
                note += "离线包摘要 · " + report["export"]["digest"] + "\n"
            updated = docs[rel] + note
            atomic(target, updated, replace=True, markdown=True)
            if index:
                body, tail = index.split(END)
                for row in body.splitlines():
                    if row.startswith(f'| {report["workline"]} | [{report["unit"]}]({rel}) |'):
                        cols = row.split(" | ")
                        cols[8:11] = index_status(updated, "", "", cols[10], "")[:3]
                        if cols[7] == "—":
                            cols[11] = index_status(updated, "", "", "", "")[3] + " |"
                        body = body.replace(row, " | ".join(cols))
                index = body + END + tail
        if index and index != docs[INDEX]:
            target = safe(root, "交付/" + INDEX)
            if snapshot(target) != docs[INDEX]:
                raise Error("PREVIEW_CHANGED", INDEX)
            atomic(target, index, replace=True, markdown=True)
        result["applied"] = True
        return result


def self_test():
    from production_state import Error
    from slice_context import pack
    load_registered_modules()
    from production_package import validate_continuity_review
    from production_compile import verify_offline
    import tempfile
    budget = pack([dict(id="EP0001", size=6)], 2, dict(limit=9, output=1, reserve=1))
    if not budget["oversize"] or not validate_continuity_review({}, [], {}):
        raise Error("SELF_TEST_FAILED", "budget or missing edge")
    from production_recovery import audit_return
    checkpoint = audit_return({"current_task": "N2D-P12-T03", "open_questions": ["待决定"]},
                              [], ["P12"], "EP0002", [])
    if checkpoint["then"] != "HOLD":
        raise Error("SELF_TEST_FAILED", "decision stop")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        files = {"交付索引.md": "[执行件](0001.txt)", "0001.txt": "递灯"}
        for name, content in files.items():
            (folder / name).write_bytes(content.encode())
        verify_offline(folder, files)
        (folder / "0001.txt").unlink()
        try:
            verify_offline(folder, files)
        except Error:
            return {"status": "SELF_TEST_PASS", "checks": ["budget", "missing_edge", "decision_stop", "offline", "broken_link"]}
        raise Error("SELF_TEST_FAILED", "broken link")


def audit_main(argv):
    parser = Parser(allow_abbrev=False)
    for key in ("config", "workline", "unit", "phase", "preview-id"):
        parser.add_argument("--" + key)
    parser.add_argument("--export", action="append")
    for key in ("all", "apply", "self-test"):
        parser.add_argument("--" + key, action="store_true")
    try:
        args = parser.parse_args(argv)
        if args.self_test:
            if len(argv) != 1:
                parser.error("--self-test runs alone")
            result = self_test()
        else:
            if not args.config or args.all == bool(args.unit) or bool(args.workline) != bool(args.unit):
                parser.error("--config and either --all or --workline --unit required")
            result = audit(args.config, args.workline, args.unit, args.phase, args.export, args.apply, args.preview_id)
        print(json.dumps(result, ensure_ascii=False))
        return result.get("exit", 0)
    except (ValueError, OSError, KeyError, IndexError, TypeError, AttributeError, ImportError, RuntimeError) as exc:
        code = getattr(exc, "code", "INVALID_INPUT")
        blocked = {"status": "BLOCKED", "code": code, "message": str(exc)}
        if code == "P10-FIGURE-UNIT":
            from production_gate_contract import error_diagnostic
            blocked["diagnostics"] = [error_diagnostic("audit", exc, {})]
        if code == "NEEDS_DECISION" and "--all" in argv:
            blocked["boundary"] = "边界未核，先核授权与决定"
        print(json.dumps(blocked, ensure_ascii=False))
        return 2 if code in ("INVALID_ARGUMENTS", "INVALID_INPUT", "NEEDS_DECISION", "PREVIEW_REQUIRED",
                             "INVALID_JSON", "STATE_UNREADABLE", "SCRIPT_UNREADABLE", "SCRIPT_NOT_FOUND",
                             "SCHEMA_INVALID", "DUPLICATE_JSON_KEY", "INVALID_JSON_CONSTANT") else 1


def main(argv=None):
    import sys
    argv = sys.argv[1:] if argv is None else argv
    if "--init" not in argv and "--estimate" not in argv and "--task" not in argv:
        return audit_main(argv)
    if "--phase" in argv or "--estimate" in argv:
        from production_contract import main as task_main
        return task_main(argv)
    parser = Parser(allow_abbrev=False)
    parser.add_argument("--init", action="store_true", required=True)
    for key in ("config", "workline", "unit", "legacy", "preview-id"):
        parser.add_argument("--" + key)
    parser.add_argument("--apply", action="store_true")
    try:
        args = parser.parse_args(argv)
        if args.legacy:
            if args.apply or args.preview_id or args.config or args.unit or args.workline:
                parser.error("legacy preview is read-only and separate")
            print(json.dumps(legacy_report(args.legacy), ensure_ascii=False))
            return 2
        if not all((args.config, args.workline, args.unit)):
            parser.error("--config --workline --unit required")
        result = initialize(args.config, args.workline, args.unit, args.apply, args.preview_id)
        print(json.dumps({"status": "INITIALIZED" if args.apply else "PREVIEW", "result": result}, ensure_ascii=False))
        return 0
    except RegistrationError as exc:
        print(json.dumps({"status": "BLOCKED", "code": exc.diagnostic["code"],
                          "message": str(exc), "diagnostics": [exc.diagnostic]}, ensure_ascii=False))
        return 1
    except (ValueError, OSError) as exc:
        code = getattr(exc, "code", "INVALID_INPUT")
        print(json.dumps({"status": "BLOCKED", "code": code, "message": str(exc)}, ensure_ascii=False))
        return 2 if code in ("NEEDS_DECISION", "INVALID_ARGUMENTS", "INVALID_INPUT", "PREVIEW_REQUIRED") else 1


if __name__ == "__main__":
    raise SystemExit(main())

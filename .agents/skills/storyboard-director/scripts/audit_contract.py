"""Initialize the shared production brief and per-unit delivery registers."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from production_state import (Error, atomic, checked_state, config, lock, read, read_script,
                              _preview, _snapshot)
from production_decisions import decision_for, project_readiness, spec_evidence
from production_records import UNIT, workline
from production_resources import resolve_execution_model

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
    val = obj.get(key)
    if not isinstance(val, str) or not val.strip():
        raise Error("INVALID_DELIVERY_FIELD", key)
    return val


def catalog(data, state, wl):
    """The selector cannot grant a unit. Resolve a revision-bound roster from user evidence."""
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
    return units, grant


def evidence(data, state, wl):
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
        model = resolve_execution_model(data, decisions, state, wl)
        model_id = data["production_spec"]["video_model"].get("decision_id")
        basis.extend(d for d in decisions if d["decision_id"] == model_id)
    return basis, model.get("key"), (model.get("capabilities") or {}).get("max_duration_seconds")


def check_unit_decisions(data, state, wl, uid):
    """A unit restriction must never be hidden by a broader project answer."""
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
        result = f"{reason}，段数待核，P11 核时窗、P12 核段界"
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
        "按启用阶段逐集展开任务与实际文件。见[总索引](总索引.md)。建档不代表完成。",
        "仅核建档输入、决定适用域与文件结构。专业机检未执行。",
        "仅在授权范围、预算可用且当前门满足时续跑。遇缺项回补，遇待决保留断点。"])


def unit_page(wl, item, refs, limit, phases):
    rows = [[p, "待展开", "待核"] for p in phases]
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
    path = root
    for part in Path(relative).parts:
        path = path / part
        if part == ".." or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise Error("UNSAFE_DELIVERY_PATH", str(path))
    return path


def snapshot(path):
    return path.read_bytes().decode("utf-8") if path.exists() else None


def managed(rel, old, body, tail=""):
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


def plan(path, wl, uid):
    data = read(path)
    root, state_file = config(path, data)
    state = checked_state(data, read(state_file), root)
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

    def load(rel):
        original[rel] = snapshot(safe(directory, rel))
        return original[rel]

    for line in sorted(lines):
        basis, model, limit = evidence(data, state, line)
        units, grant = catalog(data, state, line)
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
            old = load(rel)
            opened = old is not None or (line, key) == (wl, uid)
            if opened:
                body = unit_page(line, item, list(dict.fromkeys(refs)), limit, data["scope"]["enabled_phases"])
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
            rows.append([line, f"[{key}]({rel})" if opened else key, cell(item.get("title", "待定")),
                         cell(item["range"]), keys[i-1] if i else "—", keys[i+1] if i+1 < len(keys) else "—",
                         f"[承接]({shared})" if previous is not None or line == wl else "未建档",
                         cell("、".join(impacted[key]) or "—"), gate,
                         "待展开", f"{line}/对外交付/{key}/（未导出）",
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
        if identifiers - {(r[0], r[1].split("]")[0].lstrip("[")) for r in rows}:
            raise Error("DELIVERY_SCOPE_CHANGED", INDEX)
    files[INDEX] = managed(INDEX, old_index, index)
    export = f"{wl}/对外交付/{uid}"
    target = safe(directory, export)
    if target.exists() and not target.is_dir():
        raise Error("PATH_COLLISION", export)
    return {"inputs": _snapshot([data, state, script["sha256"], original]),
            "directory": str(directory), "export": export, "documents": files,
            "changes": [k for k in files if files[k] != original[k]],
            "script_revision": script["revision"], "applied": False}, original


def initialize(path, wl, uid, apply=False, preview_id=None):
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
        raise Error("INVALID_ARGUMENTS", message)


def main(argv=None):
    import sys
    argv = sys.argv[1:] if argv is None else argv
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
    except (ValueError, OSError) as exc:
        code = getattr(exc, "code", "INVALID_INPUT")
        print(json.dumps({"status": "BLOCKED", "code": code, "message": str(exc)}, ensure_ascii=False))
        return 2 if code in ("NEEDS_DECISION", "INVALID_ARGUMENTS", "INVALID_INPUT", "PREVIEW_REQUIRED") else 1


if __name__ == "__main__":
    raise SystemExit(main())

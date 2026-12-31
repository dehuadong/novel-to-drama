"""Deterministic checks for formal artifact provenance headers.

This checks only document-level provenance facts: required labels outside
fenced prompt blocks, non-placeholder values, and references to known tasks and
method anchors. It does not judge professional truth or completeness.
"""
import re
from production_state import unit_basis

_FIELD = re.compile(r"^\s*(?:>\s*)?(?:[-*]\s*)?(?:\*\*)?(权威源|输入来源|资产引用|类型信息)(?:\*\*)?\s*[:：]\s*(.*?)\s*$")
_FENCE = re.compile(r"^\s*(?:\x60{3,}|~{3,})")
_PLACEHOLDERS = {"", "待补", "待补充", "待确认", "待定", "todo", "tbd", "n/a", "-", "—"}


def _preamble(text):
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if _FENCE.match(line):
            return lines[:index]
    return lines


_TYPE_REQUIREMENTS = {
    "inventory": (("范围", "批次", "场次"), ("剧本",), ("版本",), ("复用", "取用")),
    "style": (("选型", "转译"), ("已选", "卡"), ("版本",), ("媒介",), ("确认",), ("例外",)),
    "asset_prompt": (("模板", "方法"), ("剧本",), ("设计",), ("继承", "母版", "变体"), ("参考",), ("状态",)),
    "white_block": (("触发", "WB"), ("入口", "来源"), ("继承", "不继承")),
    "storyboard": (("DIR", "CAM", "BLOCK", "ACT", "EDIT", "FIGHT", "VFX", "视觉特效", "导演", "摄影", "调度", "表演", "剪辑", "动作"), ("剧本",), ("版本",)),
    "panels": (("类型",), ("用途",), ("验证", "核验"), ("不能验证", "不验证", "盲区"), ("投喂",)),
    "review": (("被审",), ("版本",), ("判据", "方法"), ("证据",), ("结论",), ("责任", "复验")),
    "video": (("生成段",), ("场", "镜", "相位"), ("版本",), ("模型",), ("画幅",), ("模式",)),
    "wiring": (("UNIT",), ("inventory", "上游"), ("版本",), ("范围",)),
    "previs": (("生成段",), ("镜",), ("版本",), ("用途",), ("验证",), ("盲区",), ("不进入",)),
    "voice": (("N2D-P13-T01", "T01"), ("N2D-P13-M01", "M01"), ("说话身份",), ("覆盖",), ("剧本",), ("风格",), ("音频",)),
    "unit_audio": (("UNIT", "段"), ("版本",), ("生成声",), ("后期",), ("切点",), ("音乐",), ("听审",)),
    "delivery": (("范围",), ("冻结",), ("被审",), ("机械",), ("专业",), ("媒体",), ("未决",)),
}


def artifact_type_category(artifact_kind, path_hint=""):
    kind = str(artifact_kind or "")
    path_hint = str(path_hint or "")
    if kind in ("video", "wiring", "previs"):
        return kind
    if kind == "asset_inventory":
        return "inventory"
    if kind == "style_baseline":
        return "style"
    if kind == "asset_supplement":
        return "white_block" if "white-blocks" in path_hint else "asset_prompt"
    if kind == "storyboard":
        return "storyboard"
    if kind == "storyboard_panels":
        return "panels"
    if kind == "professional_review":
        return "review"
    if kind == "generation_segments":
        return "video"
    if kind == "reference_plan":
        return "wiring"
    if kind == "previs_prompt":
        return "previs"
    if kind == "audio_editing_plan":
        return "voice" if "voice-profiles" in path_hint else "unit_audio"
    if kind in ("delivery_manifest", "delivery_review"):
        return "delivery"
    return None

_CLAIM = re.compile(
    r"(?P<skill>[a-z][a-z0-9-]*)\s*/\s*(?P<task>N2D-P\d{2}(?:-[A-Z]+)?-T\d{2})"
    r"\s*(?:→|->)\s*(?P<path>[a-z][a-z0-9-]*/references/[\w.-]+\.md|visual-effects-design/SKILL\.md)"
    r"\s*(?:#|§|的)\s*(?P<anchor>N2D-[A-Z0-9]+(?:-[A-Z0-9]+)*)")
_LOCAL = re.compile(r"^\s*(?:>\s*)?(?:[-*]\s*)?(?:\*\*)?(?:本节|本对象)权威源(?:\*\*)?\s*[:：]\s*(.*)$")


def _claims(text):
    """Retain the consuming heading and physical line. Ignore fenced examples."""
    fence = heading = None
    ordinal = 0
    for n, line in enumerate(text.splitlines(), 1):
        token = re.match(r"^\s*(```+|~~~+)", line)
        if token:
            if fence is None:
                fence = token[1]
            elif token[1][0] == fence[0] and len(token[1]) >= len(fence):
                fence = None
            continue
        if fence:
            continue
        if re.match(r"^#{1,6}\s+", line):
            heading = line.lstrip("# ").strip()
        field = _FIELD.match(line)
        local = _LOCAL.match(line)
        if local:
            value = local[1]
        elif field and field[1] == "权威源":
            value = field[2]
        else:
            continue
        for raw in re.split(r"[；;、，,]", value):
            ordinal += 1
            yield dict(number=ordinal, line=n, heading=heading, local=bool(local), actual=raw.strip())


def _producer(tid, category, kind, path, rows):
    """Reuse the task output contract, narrowing shared record kinds by document role."""
    from production_contract import OUTPUTS
    from production_state import HORIZONTAL_ID
    if not category:
        return not HORIZONTAL_ID.fullmatch(tid)
    if category == "review":
        if not rows:
            return bool(HORIZONTAL_ID.fullmatch(tid) and tid.endswith(("T02", "T03")))
        return any(r["kind"] == "professional_review" and r["payload"]["task_id"] == tid for r in rows)
    if HORIZONTAL_ID.fullmatch(tid):
        return False
    phase = tid.split("-")[1]
    outputs = OUTPUTS[phase][int(tid[-2:])-1].split()
    target = {"inventory":"inventory", "style":"style", "asset_prompt":"image_target",
              "white_block":"image_target", "storyboard":"storyboard", "panels":"panel",
              "video":"generation_segment", "wiring":"reference_plan", "previs":"previs_prompt",
              "voice":"voice_profile", "delivery":kind}
    if category == "unit_audio":
        return phase == "P13" and "voice_profile" not in outputs
    if category in ("inventory", "style") and tid.endswith("T05"):
        return False
    if category in ("asset_prompt", "white_block") and tid.endswith(("T03", "T04")) and path:
        if tid.endswith("T03") != ("/characters/" in path):
            return False
    return target.get(category) in outputs


def _authority(text, kind, path, *, contexts, installation, project, state, workline, rows, evidence):
    from production_resources import ROOT, index, authority_method, dependency_order
    from production_records import RETIRED_ACTION_TASKS
    from production_state import HORIZONTAL_ID
    root = ROOT if installation is None else installation
    if installation is not None:
        from pathlib import Path
        if not any((Path(root)/part).is_dir() for part in ("skills",".agents/skills")):
            raise ValueError("installation unavailable")
    tasks = index(root, "task-definitions.json", "tasks")
    registry = index(root, "resource-registry.json", "resources")
    category = artifact_type_category(kind, path)
    claims = list(_claims(text))
    primary = set()
    for claim in claims:
        match = _CLAIM.fullmatch(claim["actual"].replace("`", ""))
        if match:
            claim.update(match.groupdict())
            tid = claim["task"]
            claim["producer"] = tid in tasks and _producer(tid, category, kind, path, rows)
            if claim["producer"] and not claim["local"]:
                primary.add(tid)
    dependencies = set(dependency_order(sorted(primary), tasks, "TASK_DEPENDENCY_MISSING", "TASK_DEPENDENCY_CYCLE"))
    issues = []
    for claim in claims:
        tid = claim.get("task")
        try:
            if not tid:
                raise ValueError("expected skill / full task → skill/references/file.md#anchor")
            if tid in RETIRED_ACTION_TASKS and tid not in tasks:
                raise ValueError(f"{tid} 历史来源未核，需匹配的原版本安装集")
            if claim["path"] == "visual-effects-design/SKILL.md":
                # Legacy installations locate the method by its visible ID alone.
                vfx = registry.get("n2d-p11-tpl-vfx", {})
                if (claim["anchor"] != "N2D-P11-TPL-VFX" or vfx.get("anchor") != claim["anchor"]
                        or vfx.get("path") != claim["path"]
                        or ("heading" in vfx and vfx["heading"] != "把变化写进镜头")):
                    raise ValueError("expected the registered VFX method")
            method = authority_method(tasks, registry, claim["skill"], tid, claim["path"], claim["anchor"],
                                      root=root, contexts=contexts.get(tid, ()), project=project,
                                      state=state, workline=workline)
            if claim["local"] and not claim["heading"]:
                raise ValueError("missing consuming heading")
            if not claim["producer"]:
                if HORIZONTAL_ID.fullmatch(tid):
                    if category not in ("storyboard", "review") or not contexts.get(tid):
                        raise ValueError("horizontal call not bound to this artifact")
                elif not (tid in dependencies and all(tasks[p]["phase"] != tasks[tid]["phase"] for p in primary)):
                    raise ValueError("task does not produce or support this artifact")
            if not primary:
                raise ValueError("missing main producer")
            claim.update(method, role="primary" if tid in primary else "collaboration")
        except (ValueError, OSError, LookupError, TypeError) as exc:
            reason = getattr(exc, "code", "INVALID_AUTHORITY")
            claim.update(error=reason, reason=str(exc))
            issues.append(f'权威源 #{claim["number"]} L{claim["line"]} {claim["actual"]}: {reason} {exc}')
        claim.pop("producer", None)
        evidence.append(claim)
    if not primary:
        issues.append("权威源 missing responsible task for " + str(kind or "document"))
    return issues


def artifact_provenance_issues(text, artifact_kind=None, path_hint="", *, contexts=None,
                               installation=None, project=None, state=None, workline=None, rows=(), evidence=None):
    """Return deterministic reasons the formal header is missing or unresolved."""
    preamble = _preamble(text)
    fields = {}
    for line in preamble:
        match = _FIELD.match(line)
        if not match:
            continue
        label, value = match.group(1), match.group(2).strip()
        if label in fields:
            return ["duplicate header field: " + label]
        fields[label] = value
    issues = []
    for label in ("权威源", "输入来源"):
        if label not in fields:
            issues.append("required header field missing outside prompt blocks: " + label)
        elif fields[label].strip().lower() in _PLACEHOLDERS:
            issues.append("header field is empty or a placeholder: " + label)
    if "权威源" in fields and fields["权威源"].lower() not in _PLACEHOLDERS:
        try:
            issues.extend(_authority(text, artifact_kind, path_hint, contexts=contexts or {},
                                     installation=installation, project=project, state=state, workline=workline,
                                     rows=rows, evidence=evidence if evidence is not None else []))
        except (ValueError, OSError, LookupError, TypeError) as exc:
            issues.append("authority registries unavailable: " + str(exc))
    if "资产引用" in fields and fields["资产引用"].strip().lower() in _PLACEHOLDERS:
        issues.append("资产引用 is present but empty or a placeholder")
    category = artifact_type_category(artifact_kind, path_hint) if artifact_kind is not None else None
    if category:
        value = fields.get("类型信息", "")
        if not value or value.lower() in _PLACEHOLDERS:
            issues.append("type-specific header field missing or empty: 类型信息 (" + category + ")")
        else:
            lower = value.lower()
            for group in _TYPE_REQUIREMENTS[category]:
                if not any(token.lower() in lower for token in group):
                    issues.append("类型信息 lacks " + category + " detail: " + "/".join(group))
    if re.search(r"@(?:图片|视频|音频)\d+", text) and "资产引用" not in fields:
        issues.append("actual media alias is used but 资产引用 is absent from the header")
    return issues


def artifact_contexts(root, data, state, wl, rows, path, *, unit=None, current=None):
    """Use the same object selection as task execution. Never pool sibling units."""
    from audit_contract import catalog, replay_requests, safe, snapshot
    from production_contract import definitions, outputs_for, registered_units, select
    from production_state import HORIZONTAL_ID, HORIZONTAL_KIND, _managed, _context_identity, _refs
    contexts = {}
    targets = [r for r in rows if r["scope"]["workline"] == wl and r["source_locator"]["path"] == path]
    if not targets:
        return contexts
    ids = {r["id"] for r in targets}
    artifact = targets[0]["source_locator"]["artifact_id"]
    def add(tid, context):
        if context not in contexts.setdefault(tid, []):
            contexts[tid].append(context)
    if any(d["key"] == "delivery_units" and d["scope"].get("workline") == wl and
           d["scope"].get("revision") == data["script_input"]["revision"] for d in state["decisions"]):
        units, _ = catalog(data, state, wl)
        tasks = definitions(data["scope"]["enabled_phases"])
        for uid in registered_units(rows, units, wl, unit):
            scoped, _ = select(rows, uid, wl, len(units) == 1)
            if not ids.intersection(r["id"] for r in scoped):
                continue
            text = snapshot(safe(root, f"交付/{wl}/分集登记/{uid}.md")) or ""
            for (tid, _), job in replay_requests(text, tasks, facts=unit_basis(state, wl, uid, text)).items():
                context = job.get("context", {})
                explicit = {o["id"] for o in job.get("objects", [])}
                if (explicit or HORIZONTAL_ID.fullmatch(tid)) and not ids.intersection(explicit):
                    continue
                if any(r["id"] in ids for r in outputs_for(tid, tasks[tid][1], scoped, context)):
                    if HORIZONTAL_ID.fullmatch(tid):
                        from production_resources import task
                        task(tid, context=context)
                    add(tid, context)
    if path.startswith("P11-"):
        live = _managed(state).get(HORIZONTAL_KIND)
        if live and live[1]["workline"] == wl and any(
                ref["artifact_id"] == artifact for ref in live[1]["source_refs"]):
            item = live[1]
            _context_identity(data, root, state, item)
            _refs(root, state, item["source_refs"])
            add(item["task_id"], item["context"])
        for row in rows:
            if row["kind"] != "professional_review" or row["scope"]["workline"] != wl:
                continue
            p = row["payload"]
            if (row["id"] in ids or any(ref["artifact_id"] == artifact for ref in p["source_refs"])):
                if (p["script_revision"] == data["script_input"]["revision"] and
                        p["script_sha256"] == state["script_input"].get("sha256")):
                    _refs(root, state, p["source_refs"])
                    add(p["task_id"], {})
    if current:
        tid = current["task"]
        if not HORIZONTAL_ID.fullmatch(tid) or ids.intersection(o["id"] for o in current["request"].get("objects", [])):
            contexts[tid] = [current["context"]]
    return contexts


def artifact_header_checks(root, state, workline, phase, *, data=None, rows=(), unit=None, current=None, only_scene=None):
    """Report each failing claim, including the bound document and the repair location."""
    from production_state import inside
    artifacts = [item for item in state.get("artifacts", [])
                 if item.get("workline") == workline and item.get("phase_anchor") == "N2D-" + phase
                 and str(item.get("path", "")).endswith(".md")]
    if current:
        targets = {obj["actual"]["artifact_id"] for obj in current["objects"] if obj.get("actual")}
        artifacts = [a for a in artifacts if a["artifact_id"] in targets]
    if not artifacts:
        return []
    if only_scene and phase == "P11":
        artifacts = [a for a in artifacts if only_scene in a["path"].split("/") or
                     a["path"].endswith("/" + only_scene + ".md")]
    failures, evidence = [], []
    for artifact in artifacts:
        relative = artifact["path"]
        path = inside(root, relative)
        claims = []
        local = [r for r in rows if r["scope"]["workline"] == workline and r["source_locator"]["path"] == relative]
        try:
            text = path.read_text(encoding="utf-8")
            contexts = artifact_contexts(root, data, state, workline, rows, relative, unit=unit,
                                         current=current) if data else {}
            problems = artifact_provenance_issues(text, artifact["kind"], relative, contexts=contexts,
                project=data, state=state, workline=workline, rows=local, evidence=claims)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            problems = [str(exc)]
        record = dict(artifact_id=artifact["artifact_id"], path=relative, revision=artifact["revision"],
                      sha256=artifact["sha256"], claims=claims,
                      targets=[r["source_locator"] for r in local])
        evidence.append(record)
        if problems:
            pending = (claims and sum("error" in c for c in claims) == len(problems) and
                       all(c.get("error") in (None, "CONTEXT_REQUIRED", "NEEDS_DECISION") for c in claims))
            failures.append(dict(record, problems=problems, status="UNVERIFIED" if pending else "FAIL"))
    gate = "ARTIFACT_PROVENANCE_HEADER"
    if not failures:
        return [dict(id=gate, status="PASS", artifacts=len(artifacts), evidence=evidence)]
    status = "FAIL" if any(f["status"] == "FAIL" for f in failures) else "UNVERIFIED"
    detail = "; ".join(f["path"] + ": " + "; ".join(f["problems"]) for f in failures)
    diagnostic = dict(code="ARTIFACT_PROVENANCE_HEADER_INVALID", detail=detail, status=status,
                      field="权威源", actual=[f["problems"] for f in failures], workline=workline,
                      limit="按产物责任和实读条件逐条匹配安装章节", evidence=failures,
                      reason="回原任务核对条件与方法装配，修正对应条目及使用处后重验")
    from production_gate_contract import enrich_envelope
    enrich_envelope([diagnostic])
    return [dict(id=gate, status=status, diagnostic=diagnostic, evidence=evidence,
                 artifacts=[item["artifact_id"] for item in failures])]

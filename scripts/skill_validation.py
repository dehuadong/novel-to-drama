#!/usr/bin/env python3
"""Skill-package development validation; no creative runtime dependency."""
from __future__ import annotations
import argparse, json, re, sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"

def anchor_definition_count(text, anchor):
    escaped = re.escape(anchor)
    heading = re.compile(rf"(?m)^#{{1,6}}\s+{escaped}(?=$|[｜|:：\s])")
    comment = re.compile(rf"(?m)^<!--\s*{escaped}\s*-->\s*$")
    return len(heading.findall(text)) + len(comment.findall(text))
@dataclass
class Check:
    check_id: str
    phase_anchor: str | None
    severity: str
    status: str
    subject: str
    message: str
    evidence: str | None = None
    remediation_anchor: str | None = None

class Report:
    def __init__(self, project_id="unknown", phase="all"):
        self.project_id, self.phase = project_id, phase
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.checks: list[Check] = []
    def add(self, cid, status, message, phase=None, subject="project", evidence=None, anchor=None, severity="error"):
        self.checks.append(Check(cid, f"N2D-{phase}" if phase else None, severity, status, str(subject), message, evidence, anchor))
    @property
    def errors(self): return sum(c.status == "failed" and c.severity == "error" for c in self.checks)
    @property
    def warnings(self): return sum(c.status == "failed" and c.severity == "warning" for c in self.checks)
    @property
    def status(self): return "failed" if self.errors else "passed_with_warnings" if self.warnings else "passed"
    def data(self):
        return {"report_version": VERSION, "contract_version": VERSION, "project_id": self.project_id, "phase": self.phase,
                "started_at": self.started_at, "finished_at": datetime.now(timezone.utc).isoformat(),
                "summary": {"status": self.status, "total": len(self.checks), "passed": sum(c.status == "passed" for c in self.checks),
                            "failed": sum(c.status == "failed" for c in self.checks), "skipped": sum(c.status == "skipped" for c in self.checks),
                            "errors": self.errors, "warnings": self.warnings}, "checks": [asdict(c) for c in self.checks]}
    def markdown(self):
        d, s = self.data(), self.data()["summary"]
        lines = [f"# N2D 核验报告：{self.project_id}", "", f"- 阶段：{self.phase}", f"- 状态：**{self.status}**",
                 f"- 检查 {s['total']}；通过 {s['passed']}；失败 {s['failed']}；错误 {s['errors']}；警告 {s['warnings']}", "",
                 "| Check ID | 级别 | 状态 | 对象 | 结果 | 整改锚点 |", "|---|---|---|---|---|---|"]
        for c in self.checks:
            lines.append(f"| `{c.check_id}` | {c.severity} | {c.status} | `{c.subject}` | {c.message.replace('|', '/')} | `{c.remediation_anchor or ''}` |")
            if c.evidence: lines.append(f"\n证据：`{c.evidence}`\n")
        lines += ["", "> 自动核验不代表原文解释、故事因果或改编质量已通过内容审查。", ""]
        return "\n".join(lines)

def save_report(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stem = f"{report.project_id}-{report.phase}-{getattr(report, 'checkpoint', 'skills')}-{getattr(report, 'mode', 'skills')}"
    jp, mp = directory / f"{stem}.json", directory / f"{stem}.md"
    jp.write_text(json.dumps(report.data(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mp.write_text(report.markdown(), encoding="utf-8")
    return jp, mp

def validate_skills(root, skills_dir=None):
    r = Report("skill-repository", "skills")
    base = Path(skills_dir).expanduser().resolve() if skills_dir else root / ".agents" / "skills"
    if not base.is_dir():
        r.add("SKILLS.ROOT", "failed", "找不到指定技能集合目录", subject=str(base)); return r
    r.add("SKILLS.ROOT", "passed", "技能集合目录存在", subject=str(base))
    files = sorted(base.glob("*/SKILL.md"))
    if not files: r.add("SKILLS.FILES", "failed", "没有找到 SKILL.md")
    registry = base / "storyboard-director/references/resource-registry.json"
    entries = []
    if registry.is_file():
        try:
            entries = json.loads(registry.read_text(encoding="utf-8"))["resources"]
            if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
                raise ValueError("invalid resources")
        except (OSError, KeyError, TypeError, ValueError) as exc:
            r.add("SKILLS.SPECIALIST_ENTRY", "failed", f"无法解析专业入口登记：{exc}")
            return r

    def entry_counts(path, text, anchor):
        local_count = anchor_definition_count(text, anchor)
        global_count = sum(
            anchor_definition_count(candidate.read_text(encoding="utf-8"), anchor)
            for candidate in base.rglob("*.md")
        )
        for entry in entries:
            if entry.get("anchor") == anchor and "heading" in entry:
                if __package__:
                    from .validate_skill_references import natural_heading_count
                else:
                    from validate_skill_references import natural_heading_count
                global_count += 1
                if (entry.get("path") == path.relative_to(base).as_posix()
                        and isinstance(entry["heading"], str) and entry["heading"].strip()):
                    local_count += natural_heading_count(text, entry["heading"])
        return local_count, global_count

    for f in files:
        rel = f.relative_to(root).as_posix() if f.is_relative_to(root) else f.as_posix()
        text = f.read_text(encoding="utf-8")
        fm = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.S)
        name_match = re.search(r"(?m)^name:\s*(\S+)\s*$", fm.group(1)) if fm else None
        ok = bool(name_match and re.search(r"(?m)^description:\s*.+$", fm.group(1)))
        r.add("SKILLS.FRONTMATTER", "passed" if ok else "failed", "Frontmatter 有效" if ok else "Frontmatter 缺少 name/description", subject=rel)
        name_ok = bool(name_match and name_match.group(1) == f.parent.name)
        r.add("SKILLS.NAME.MATCH", "passed" if name_ok else "failed", "技能 name 与目录名一致" if name_ok else "技能 name 与目录名不一致", subject=rel)
        if f.parent.name == "screenplay-engine":
            # Whole-file methods need readable local targets, not machine headings.
            links = set(re.findall(r"\]\((references/[^/()]+\.md)\)", text))
            available = {p.relative_to(f.parent).as_posix()
                         for p in (f.parent / "references").glob("*.md")
                         if p.is_file() and p.read_text(encoding="utf-8").strip()}
            valid = bool(links) and links == available
            r.add("SKILLS.PHASE_ENTRY", "passed" if valid else "failed",
                  "编剧方法可从入口读取" if valid else f"入口缺方法或目标为空 {sorted(links ^ available)}", subject=rel)
        expected_entries = {
            "visual-asset-prompt-design": ("N2D-ENTRY-P10",),
            "storyboard-development": ("N2D-ENTRY-P11",),
            "shot-prompt-design": ("N2D-ENTRY-P12",),
            "audio-editing-design": ("N2D-ENTRY-P13",),
            "ai-production-prompt-development": ("N2D-ENTRY-P14",),
        }
        if f.parent.name in expected_entries:
            missing_entries = [a for a in expected_entries[f.parent.name] if a not in text]
            if f.parent.name == "storyboard-development":
                missing_entries = [a for a in expected_entries[f.parent.name]
                                   if entry_counts(f, text, a) != (1, 1)]
            r.add("SKILLS.PHASE_ENTRY", "passed" if not missing_entries else "failed",
                  "专项阶段入口锚点齐全" if not missing_entries else f"缺少入口锚点：{', '.join(missing_entries)}", subject=rel)
        # Horizontal P11 specialist entries are independent skill entrypoints,
        # not additional vertical phases. Keep this contract separate from
        # expected_entries so production routing remains unchanged.
        expected_specialist_entries = {
            "acting-performance-design": "N2D-ENTRY-P11-ACT",
            "cinematography-design": "N2D-ENTRY-P11-CAM",
            "scene-blocking-design": "N2D-ENTRY-P11-BLOCK",
            "editing-and-transition-design": "N2D-ENTRY-P11-EDIT",
            "fight-scene-director": "N2D-ENTRY-P11-FIGHT",
            "visual-effects-design": "N2D-ENTRY-P11-VFX",
            "realistic-combat-design": "N2D-ENTRY-P11-REAL",
            "martial-combat-design": "N2D-ENTRY-P11-MARTIAL",
            "fantasy-combat-design": "N2D-ENTRY-P11-FANTASY",
            "director-narrative-design": "N2D-ENTRY-P11-DIR",
        }
        specialist_entry = expected_specialist_entries.get(f.parent.name)
        if specialist_entry:
            local_count, global_count = entry_counts(f, text, specialist_entry)
            ok = local_count == 1 and global_count == 1
            if local_count == 0:
                message = f"缺少横向专业入口锚点：{specialist_entry}"
            elif local_count > 1:
                message = f"横向专业入口锚点在本技能文件重复：{specialist_entry}（{local_count}处）"
            else:
                message = f"横向专业入口锚点未保持全技能树唯一：{specialist_entry}（{global_count}处）"
            r.add("SKILLS.SPECIALIST_ENTRY", "passed" if ok else "failed",
                  "横向专业入口锚点存在且唯一" if ok else message, subject=rel)
        for target in re.findall(r"\[[^\]]*\]\(([^)]+\.md)(?:#[^)]*)?\)", text):
            if target.startswith(("http://", "https://")): continue
            p = (f.parent / target.split("#", 1)[0]).resolve()
            ok = p.is_file() and any(p == allowed or allowed in p.parents for allowed in (root, base))
            r.add("SKILLS.REFERENCE", "passed" if ok else "failed", f"引用 {'存在' if ok else '缺失/越界'}：{target}", subject=rel, evidence=target)
        anchors = re.findall(r"(?m)^#{1,6}\s+(N2D-P\d+-T\d{2})(?=$|[｜|:：\s])", text); dup = sorted({a for a in anchors if anchors.count(a) > 1})
        r.add("SKILLS.TASK_ANCHOR.UNIQUE", "failed" if dup else "passed", f"重复任务锚点：{', '.join(dup)}" if dup else "任务锚点无重复", subject=rel)
    return r

def capability_table(registry):
    """Render a development comparison view. Never infer an undocumented minimum."""
    units = {"max_duration_seconds": "秒", "max_text_characters": "字符",
             "max_total_references": "份", "max_reference_counts": "份"}
    rows = ["|模型键|适用模型|能力|下界|上界|单位|能力证据|",
            "|---|---|---|---|---|---|---|"]
    seen = set()
    for model in registry["model_capabilities"]:
        key = model["model_key"]
        if key in seen:
            raise ValueError(f"duplicate model: {key}")
        seen.add(key)
        for field, unit in units.items():
            evidence = model.get("capability_evidence", {}).get(field)
            proof = json.dumps(evidence, ensure_ascii=False, sort_keys=True).replace("|", "&#124;")
            counts = field == "max_reference_counts"
            values = model.get(field) if counts else model
            for kind in ("image", "audio", "video") if counts else (field,):
                label = f"{field}.{kind}" if counts else field
                value = values.get(kind) if values is not None else None
                if field not in model or (values is not None and kind not in values):
                    bound = "未给"
                elif value is None:
                    bound = "未知"
                elif type(value) is int and value >= 0:
                    bound = f"≤ {value}"
                else:
                    raise ValueError(f"{key}.{label}: invalid limit {value!r}")
                rows.append(f"|{key}|{model['model']}|{label}|未给|{bound}|{unit}|{proof}|")
    return "\n".join(rows) + "\n"


def check_capability_table(registry, markdown):
    from itertools import zip_longest

    expected = capability_table(registry).splitlines()
    for line, (want, got) in enumerate(zip_longest(expected, markdown.splitlines()), 1):
        if want != got:
            yield f"CAPABILITY_DRIFT:{line}: expected {want!r}, got {got!r}"


def skills_cli(argv=None):
    ap = argparse.ArgumentParser(description="N2D 技能开发侧核验")
    ap.add_argument("--repo", default="."); ap.add_argument("--skills-dir"); ap.add_argument("--report-dir")
    ap.add_argument("--capability-table", type=Path, help="按当前注册源比对开发验收用人读表")
    a = ap.parse_args(argv); root = Path(a.repo).expanduser().resolve(); r = validate_skills(root, a.skills_dir)
    if a.capability_table:
        base = Path(a.skills_dir).expanduser() if a.skills_dir else root / ".agents/skills"
        registry = base / "storyboard-director/references/resource-registry.json"
        try:
            data = json.loads(registry.read_text(encoding="utf-8"))
            errors = list(check_capability_table(data, a.capability_table.read_text(encoding="utf-8")))
        except (OSError, KeyError, ValueError, TypeError) as exc:
            errors = [str(exc)]
        r.add("SKILLS.CAPABILITIES", "failed" if errors else "passed",
              "\n".join(errors) or "能力表与注册源一致", subject=str(a.capability_table))
    out = Path(a.report_dir).expanduser().resolve() if a.report_dir else root / ".n2d-skill-reports"
    try: jp, mp = save_report(r, out)
    except OSError as e: print(e, file=sys.stderr); return 2
    print(f"Skill validation: {r.status} | checks={len(r.checks)} errors={r.errors}\nJSON: {jp}\nMarkdown: {mp}")
    return 2 if not root.is_dir() else (1 if r.errors else 0)



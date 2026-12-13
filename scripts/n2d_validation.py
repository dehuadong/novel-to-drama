#!/usr/bin/env python3
"""Dependency-free N2D project and skill validation."""
from __future__ import annotations
import argparse, json, re, sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
PHASES = [f"P{i}" for i in range(15)]
TASKS = {p: [f"N2D-{p}-T{i:02d}" for i in (range(0, 8) if p == "P5" else range(1, {"P0": 5, "P1": 7, "P2": 4, "P3": 4, "P4": 5, "P6": 4, "P7": 4, "P8": 3, "P9": 3, "P10": 5, "P11": 5, "P12": 4, "P13": 4, "P14": 4}[p] + 1))] for p in PHASES}
UPSTREAM = {"P0": [], "P1": ["P0"], "P2": ["P1"], "P3": ["P1", "P2"], "P4": ["P3"], "P5": ["P1", "P2", "P4"], "P6": ["P1", "P2", "P4", "P5"], "P7": ["P6"], "P8": ["P7"], "P9": ["P8"], **{f"P{i}": [f"P{i-1}"] for i in range(10, 15)}}
PROMPT_OUTPUTS = {"P10": "visual_asset_prompt_library", "P11": "storyboard", "P12": "shot_prompt_library", "P13": "audio_editing_plan", "P14": "production_prompt_package"}
PHASE_STATES = {"pending", "in_progress", "blocked", "ready_for_review", "accepted", "needs_revalidation"}
AUTO_STATES = {"not_run", "passed", "failed", "passed_with_warnings", "waived"}
REVIEW_STATES = {"not_started", "in_review", "changes_requested", "accepted"}
ARTIFACT_STATES = {"draft", "in_progress", "ready_for_review", "accepted", "needs_revalidation", "blocked", "superseded", "completed"}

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

class Validator:
    def __init__(self, root: Path, phase=None, mode="all", checkpoint="delivery"):
        self.root, self.phase, self.mode, self.checkpoint = root.resolve(), phase, mode, checkpoint
        self.report = Report(phase=phase or "all")
        self.report.checkpoint, self.report.mode = checkpoint, mode
        self.manifest, self.artifacts, self.sources, self.tasks, self.workflow = {}, {}, {}, {}, ""
        self.source_ids = {}
    def check(self, *a, **kw): self.report.add(*a, **kw)
    def path(self, value, label, phase=None):
        if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
            self.check("PATH.INVALID", "failed", f"{label} 必须是项目内相对路径", phase, label, value, f"N2D-{phase}" if phase else None); return None
        p = (self.root / value).resolve()
        try: p.relative_to(self.root)
        except ValueError:
            self.check("PATH.OUTSIDE_ROOT", "failed", f"{label} 路径越出项目根目录", phase, value, value); return None
        if not p.exists():
            self.check("PATH.NOT_FOUND", "failed", f"{label} 文件不存在", phase, value, value); return None
        return p
    def read_json(self, rel, label):
        p = self.path(rel, label)
        if not p: return {}
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(obj, dict): raise ValueError("JSON 顶层必须是对象")
            self.check(f"JSON.{label.upper()}", "passed", f"{label} 可解析", subject=rel); return obj
        except (OSError, ValueError, UnicodeError) as e:
            self.check(f"JSON.{label.upper()}", "failed", f"{label} 无法读取：{e}", subject=rel, evidence=rel); return {}
    def load(self):
        if not self.root.is_dir(): self.check("PROJECT.ROOT", "failed", "项目目录不存在", subject=self.root); return
        self.check("PROJECT.ROOT", "passed", "项目目录存在", subject=self.root)
        self.manifest = self.read_json("00-project/project-manifest.json", "project_manifest")
        if not self.manifest: return
        self.report.project_id = str(self.manifest.get("project_id", "unknown"))
        required = ["schema_version", "project_id", "work_title", "work_version", "project_root", "workflow_state", "artifact_manifest", "source_manifest", "task_log", "phases", "created_at", "updated_at"]
        for k in required:
            ok = self.manifest.get(k) not in (None, "")
            self.check(f"MANIFEST.REQUIRED.{k.upper()}", "passed" if ok else "failed", f"{k} {'存在' if ok else '缺失'}", subject="project-manifest.json")
        self.check("MANIFEST.VERSION", "passed" if self.manifest.get("schema_version") == VERSION else "failed", f"schema_version 必须为 {VERSION}", subject="project-manifest.json")
        self.check("MANIFEST.ROOT", "passed" if self.manifest.get("project_root") in (".", "./") else "failed", "project_root 必须为 .", subject="project-manifest.json")
        wf = self.path(self.manifest.get("workflow_state"), "workflow_state")
        if wf: self.workflow = wf.read_text(encoding="utf-8", errors="replace")
        self.artifacts = self.read_json(self.manifest.get("artifact_manifest", ""), "artifact_manifest")
        self.sources = self.read_json(self.manifest.get("source_manifest", ""), "source_manifest")
        self.tasks = self.read_json(self.manifest.get("task_log", ""), "task_log")
    def validate_phase_inputs(self):
        entries = self.artifacts.get("artifacts", []) if isinstance(self.artifacts, dict) else []
        if not isinstance(entries, list): entries = []
        requirements = {
            "P1": [("P0", "project_brief")],
            "P2": [("P1", "edited_text_bundle")],
            "P3": [("P1", "edited_text_bundle"), ("P2", "research_note")],
            "P4": [("P3", "story_index")],
            "P5": [("P1", "edited_text_bundle"), ("P4", "independent_story_dossier")],
            "P6": [("P5", "adaptation_development_dossier")],
            "P7": [("P6", "screenplay_development_handoff")],
            "P8": [("P7", "story_outline"), ("P7", "character_development")],
            "P9": [("P8", "episode_outline"), ("P8", "scene_outline")],
        }
        for phase, required in requirements.items():
            if self.phase != phase or self.checkpoint != "entry": continue
            for upstream, artifact_type in required:
                # A project may develop only one medium.
                if phase == "P9" and artifact_type == "scene_outline": continue
                matches = [a for a in entries if isinstance(a, dict) and a.get("phase_anchor") == f"N2D-{upstream}" and (a.get("artifact_type") == artifact_type or (phase == "P9" and a.get("artifact_type") == "scene_outline")) and a.get("status") == "accepted"]
                if artifact_type == "edited_text_bundle":
                    matches = [a for a in matches if a.get("frozen") is True and bool(a.get("frozen_at")) and bool(a.get("freeze_sha256")) and bool(a.get("edition_id")) and bool(a.get("version"))]
                existing = [a for a in matches if self.path(a.get("path"), f"phase-input:{a.get('artifact_id', artifact_type)}", phase)]
                self.check(f"{phase}.INPUT.{upstream}.{artifact_type}", "passed" if existing else "failed",
                           f"找到已验收且文件存在的输入产物 {artifact_type}" if existing else f"缺少已验收、冻结且文件存在的 {upstream} 输入产物：{artifact_type}",
                           phase, f"{upstream}/{artifact_type}", anchor=f"N2D-{upstream}")

        if self.phase in PROMPT_OUTPUTS and self.checkpoint == "entry":
            p = self.phase
            required = [("P9", {"screenplay", "complete_screenplay"})]
            required += [(f"P{i}", {PROMPT_OUTPUTS[f"P{i}"]}) for i in range(10, int(p[1:]))]
            for upstream, types in required:
                matches = [a for a in entries if isinstance(a, dict) and a.get("phase_anchor") == f"N2D-{upstream}" and a.get("artifact_type") in types and a.get("status") == "accepted"]
                ok = bool(matches)
                for a in matches:
                    path = self.path(a.get("path"), "prompt-input", p)
                    ok = bool(path and path.is_file() and path.stat().st_size and a.get("version")) and ok
                self.check(f"{p}.INPUT.{upstream}", "passed" if ok else "failed", "已验收输入存在" if ok else "缺少已验收的非空版本化输入", p, upstream)
            if p == "P10":
                record = self.manifest.get("phases", {}).get(p, {})
                ids = record.get("input_artifacts", [])
                expected = {a.get("artifact_id") for a in entries if isinstance(a, dict) and a.get("phase_anchor") == "N2D-P9" and a.get("artifact_type") in {"screenplay", "complete_screenplay"} and a.get("status") == "accepted"}
                ok = bool(expected) and isinstance(ids, list) and set(ids) == expected and bool(record.get("authorization"))
                self.check("P10.AUTHORIZED_INPUTS", "passed" if ok else "failed", "正式剧本与授权已确认" if ok else "缺少授权或正式剧本输入范围不一致", p)

    def validate_prompt_delivery(self):
        entries = self.artifacts.get("artifacts", [])
        if not isinstance(entries, list): return
        for p in PROMPT_OUTPUTS:
            if self.phase and self.phase != p: continue
            state = self.manifest.get("phases", {}).get(p, {}).get("status")
            if not self.phase and state not in {"ready_for_review", "accepted"}: continue
            matches = [a for a in entries if isinstance(a, dict) and a.get("phase_anchor") == f"N2D-{p}" and a.get("artifact_type") == PROMPT_OUTPUTS[p] and a.get("status") in ({"accepted"} if state == "accepted" else {"ready_for_review", "accepted"})]
            self.check(f"{p}.OUTPUT.REQUIRED", "passed" if matches else "failed", "核心交付已登记" if matches else "缺少核心交付", p)
            for a in matches:
                path = self.path(a.get("path"), "prompt-output", p)
                ok = bool(path and path.is_file() and path.stat().st_size)
                self.check(f"{p}.OUTPUT.NONEMPTY", "passed" if ok else "failed", "交付非空" if ok else "交付缺失或为空", p, a.get("artifact_id"))
                upstream = f"N2D-P{int(p[1:])-1}"
                deps = a.get("depends_on", [])
                ids = {d.get("artifact_id") for d in deps if isinstance(d, dict) and d.get("version") and not d.get("historical")}
                ok = any(b.get("artifact_id") in ids and b.get("phase_anchor") == upstream and b.get("status") == "accepted" for b in entries if isinstance(b, dict))
                self.check(f"{p}.OUTPUT.DEPENDENCY", "passed" if ok else "failed", "上游版本依赖已登记" if ok else "缺少已验收上游版本依赖", p, a.get("artifact_id"))

    def validate_original_text_bundle(self):
        """P1 delivery gate: require a real, indexed, non-empty TXT corpus."""
        entries = self.artifacts.get("artifacts", []) if isinstance(self.artifacts, dict) else []
        if not isinstance(entries, list): entries = []
        bundles = [a for a in entries if isinstance(a, dict) and a.get("phase_anchor") == "N2D-P1" and a.get("artifact_type") in {"original_text_bundle", "primary_working_text_bundle"} and a.get("status") in {"ready_for_review", "accepted"}]
        if len(bundles) != 1:
            self.check("P1.ORIGINAL_TEXT_BUNDLE.UNIQUE", "failed", f"P1 必须登记且仅登记一个有效 original_text_bundle，实际 {len(bundles)} 个", "P1", "original_text_bundle", anchor="N2D-P1-T04")
            return
        bundle = bundles[0]
        index_path = self.path(bundle.get("path"), "original_text_bundle", "P1")
        if not index_path: return
        if index_path.name.lower() != "readme.md":
            self.check("P1.ORIGINAL_TEXT_BUNDLE.INDEX", "failed", "original_text_bundle 的 path 必须指向文本包 README.md 索引", "P1", bundle.get("path"), bundle.get("path"), "N2D-P1-T05")
            return
        text_root = index_path.parent
        txt_files = sorted(p for p in text_root.rglob("*.txt") if p.is_file())
        nonempty = [p for p in txt_files if p.stat().st_size > 0]
        self.check("P1.ORIGINAL_TEXT_FILES.NONEMPTY", "passed" if txt_files and len(nonempty) == len(txt_files) else "failed", f"找到 {len(txt_files)} 个 TXT，非空 {len(nonempty)} 个" if txt_files and len(nonempty) == len(txt_files) else "文本包必须至少有一个非空 TXT，且不得包含空文件", "P1", text_root.relative_to(self.root).as_posix(), anchor="N2D-P1-T04")
        index_text = index_path.read_text(encoding="utf-8", errors="replace")
        unindexed = [p.relative_to(text_root).as_posix() for p in txt_files if p.relative_to(text_root).as_posix() not in index_text]
        self.check("P1.ORIGINAL_TEXT_FILES.INDEXED", "passed" if not unindexed else "failed", "所有 TXT（含派生文本）均列入 README 索引" if not unindexed else f"README 未列出 TXT：{', '.join(unindexed)}", "P1", bundle.get("path"), bundle.get("path"), "N2D-P1-T05")
        # Bundle-level inventory: explicit chapter glob distinguishes source text from derivatives.
        chapter_glob = bundle.get("chapter_glob")
        if chapter_glob:
            chapter_files = [p for p in text_root.glob(chapter_glob)
                             if p.is_file() and p.resolve().is_relative_to(text_root.resolve())]
            chapter_paths = {p.relative_to(self.root).as_posix() for p in chapter_files}
        else:
            # Compatibility with existing projects that still register individual chapters.
            prefix = text_root.relative_to(self.root).as_posix() + "/"
            chapter_paths = {a["path"] for a in entries if isinstance(a, dict)
                             and a.get("artifact_type") in {"original_text_chapter", "working_text_chapter"}
                             and a.get("status") != "superseded" and isinstance(a.get("path"), str)
                             and a["path"].startswith(prefix)}
            chapter_files = [p for p in txt_files if p.relative_to(self.root).as_posix() in chapter_paths]
        actual = {p.relative_to(self.root).as_posix() for p in txt_files}
        present = bool(chapter_paths) and chapter_paths <= actual
        self.check("P1.ORIGINAL_TEXT_CHAPTERS.PRESENT", "passed" if present else "failed",
                   f"来源正文 {len(chapter_files)} 份", "P1", bundle.get("path"), anchor="N2D-P1-T04")
        coverage = bundle.get("coverage_status")
        expected, transcribed, missing_units = bundle.get("expected_units"), bundle.get("working_text_units", bundle.get("transcribed_units")), bundle.get("missing_units")
        coverage_ok = coverage in {"complete", "partial"} and isinstance(expected, int) and isinstance(transcribed, int) and expected > 0 and transcribed == len(chapter_paths) and expected >= transcribed and isinstance(missing_units, list)
        if coverage_ok and coverage == "complete": coverage_ok = expected == transcribed and len(missing_units) == 0
        elif coverage_ok and coverage == "partial":
            approval = bundle.get("coverage_approval")
            coverage_ok = expected > transcribed and len(missing_units) > 0 and isinstance(approval, dict) and bool(approval.get("approved_by")) and bool(approval.get("approved_at")) and bool(approval.get("scope"))
        self.check("P1.ORIGINAL_TEXT_COVERAGE", "passed" if coverage_ok else "failed", "正文覆盖状态及预期/实际单元数记录完整" if coverage_ok else "正文包必须记录 coverage_status、expected_units、transcribed_units、missing_units；complete 必须数量相等且无缺项，partial 必须列出缺项", "P1", "original_text_bundle", anchor="N2D-P1-T05")

    def validate_edited_text_bundle(self, require_ready=True):
        """P1 final-edition gate: validate chapter set, index, and assembled full text."""
        entries = self.artifacts.get("artifacts", []) if isinstance(self.artifacts, dict) else []
        if not isinstance(entries, list): entries = []
        bundles = [a for a in entries if isinstance(a, dict) and a.get("phase_anchor") == "N2D-P1" and a.get("artifact_type") == "edited_text_bundle" and a.get("status") != "superseded"]
        if len(bundles) != 1:
            self.check("P1.EDITED_TEXT_BUNDLE.UNIQUE", "failed", f"P1 必须登记且仅登记一个 edited_text_bundle，实际 {len(bundles)} 个", "P1", "edited_text_bundle", anchor="N2D-P1-T06")
            return
        bundle = bundles[0]
        readme = self.path(bundle.get("path"), "edited_text_bundle", "P1")
        if not readme: return
        if readme.name.lower() != "readme.md":
            self.check("P1.EDITED_TEXT_BUNDLE.INDEX", "failed", "edited_text_bundle 的 path 必须指向 README.md", "P1", bundle.get("path"), anchor="N2D-P1-T07")
            return
        root = readme.parent
        chapters_dir = root / bundle.get("chapters_dir", "chapters")
        full_rel = bundle.get("full_text_path") or (root.relative_to(self.root).as_posix() + "/全本.txt")
        full_path = self.path(full_rel, "edited_full_text", "P1")
        actual_chapters = sorted(p for p in chapters_dir.glob("*.txt") if p.is_file()) if chapters_dir.is_dir() else []
        chapter_order = bundle.get("chapter_order")
        if isinstance(chapter_order, list) and all(isinstance(x, str) for x in chapter_order):
            chapters = [chapters_dir / name for name in chapter_order]
            order_ok = len(chapters) == len(actual_chapters) and all(p.is_file() for p in chapters) and {p.resolve() for p in chapters} == {p.resolve() for p in actual_chapters}
        else:
            chapters = actual_chapters
            order_ok = True
        expected = bundle.get("expected_units")
        count_ok = isinstance(expected, int) and expected > 0 and len(chapters) == expected and all(p.is_file() and p.stat().st_size > 0 for p in chapters)
        self.check("P1.EDITED_TEXT_CHAPTERS.ORDER", "passed" if order_ok else "failed", "章节顺序清单与实际章节文件一致" if order_ok else "chapter_order与实际章节文件不一致", "P1", chapters_dir.relative_to(self.root).as_posix() if chapters_dir.exists() else str(chapters_dir), anchor="N2D-P1-T07")
        self.check("P1.EDITED_TEXT_CHAPTERS.COVERAGE", "passed" if count_ok else "failed", f"编辑定本章节 {len(chapters)}/{expected} 回且均非空" if count_ok else f"编辑定本章节覆盖不完整或存在空文件：{len(chapters)}/{expected}", "P1", chapters_dir.relative_to(self.root).as_posix() if chapters_dir.exists() else str(chapters_dir), anchor="N2D-P1-T06")
        readme_text = readme.read_text(encoding="utf-8", errors="replace")
        missing_index = [p.relative_to(root).as_posix() for p in chapters if p.relative_to(root).as_posix() not in readme_text]
        full_indexed = bool(full_path and (full_path.relative_to(root).as_posix() in readme_text or full_path.name in readme_text))
        self.check("P1.EDITED_TEXT.INDEXED", "passed" if not missing_index and full_indexed else "failed", "README列出全部分回TXT及合订本" if not missing_index and full_indexed else f"README索引缺失章节：{missing_index}；合订本已列出：{full_indexed}", "P1", bundle.get("path"), anchor="N2D-P1-T07")
        if full_path and chapters:
            assembled = "\n\n".join(p.read_text(encoding="utf-8", errors="replace").rstrip("\n") for p in chapters)
            actual = full_path.read_text(encoding="utf-8", errors="replace").rstrip("\n")
            self.check("P1.EDITED_TEXT.FULL_MATCH", "passed" if assembled == actual else "failed", "全本.txt与按回次拼接的分回TXT逐字一致" if assembled == actual else "全本.txt与分回TXT拼接结果不一致", "P1", full_rel, anchor="N2D-P1-T07")
        metadata_ok = bool(bundle.get("edition_id")) and bool(bundle.get("version")) and bool(bundle.get("base_source_refs"))
        self.check("P1.EDITED_TEXT.METADATA", "passed" if metadata_ok else "failed", "edition_id、版本号和底稿来源登记齐全" if metadata_ok else "edited_text_bundle 缺少 edition_id、version 或 base_source_refs", "P1", "artifact-manifest.json", anchor="N2D-P1-T06")
        if require_ready:
            ready = bundle.get("status") in {"ready_for_review", "accepted"}
            self.check("P1.EDITED_TEXT.READY", "passed" if ready else "failed", "编辑定本已达到内容验收候选状态" if ready else f"编辑定本尚未达到验收候选状态：{bundle.get('status')!r}", "P1", bundle.get("artifact_id", "edited_text_bundle"), anchor="N2D-P1-T07")
            if ready:
                required_docs = ("版本说明.md", "校勘凡例.md", "校勘总表.md", "未决疑点清单.md", "逐回校读状态表.md", "定稿记录.md")
                missing_docs = [name for name in required_docs if not (root / name).is_file()]
                self.check("P1.EDITED_TEXT.APPARATUS_FILES", "passed" if not missing_docs else "failed",
                           "正式定本说明、凡例、校勘记录、未决项、逐回状态和定稿记录齐备" if not missing_docs else f"正式定本缺少必要文档：{', '.join(missing_docs)}",
                           "P1", root.relative_to(self.root).as_posix(), anchor="N2D-P1-T06")
            if bundle.get("status") == "accepted":
                frozen_ok = bundle.get("frozen") is True and bool(bundle.get("frozen_at")) and bool(bundle.get("freeze_sha256"))
                self.check("P1.EDITED_TEXT.FROZEN", "passed" if frozen_ok else "failed",
                           "正式编辑定本已记录冻结标记、日期和SHA-256摘要" if frozen_ok else "accepted编辑定本必须同时记录 frozen=true、frozen_at 和 freeze_sha256",
                           "P1", bundle.get("artifact_id", "edited_text_bundle"), anchor="N2D-P1-T07")
    def validate_phases(self):
        phases = self.manifest.get("phases", {})
        if not isinstance(phases, dict): self.check("PHASES.OBJECT", "failed", "phases 必须是对象"); return
        selected = [self.phase] if self.phase else PHASES
        for p in selected:
            r = phases.get(p)
            if not isinstance(r, dict): self.check(f"{p}.RECORD", "failed", f"缺少 {p} 阶段记录", p, "phases", anchor=f"N2D-{p}"); continue
            state, auto, review = r.get("status"), r.get("auto_validation_status"), r.get("content_review_status")
            row = re.search(rf"(?m)^\|\s*N2D-{p}\s*\|\s*([a-z_]+)\s*\|", self.workflow)
            self.check(f"{p}.WORKFLOW_SYNC", "passed" if not row or row.group(1) == state else "failed", "workflow-state 与 manifest 状态一致" if row and row.group(1) == state else "workflow-state 缺少阶段行或状态不一致", p, "workflow-state.md", f"N2D-{p}")
            self.check(f"{p}.STATE", "passed" if state in PHASE_STATES else "failed", f"阶段状态：{state!r}", p, f"phases.{p}", anchor=f"N2D-{p}")
            self.check(f"{p}.AUTO", "passed" if auto in AUTO_STATES else "failed", f"自动核验状态：{auto!r}", p, f"phases.{p}", anchor=f"N2D-{p}")
            self.check(f"{p}.REVIEW", "passed" if review in REVIEW_STATES else "failed", f"内容审查状态：{review!r}", p, f"phases.{p}", anchor=f"N2D-{p}")
            if state == "accepted":
                valid = review == "accepted" and bool(r.get("review_conclusion")) and bool(r.get("reviewer")) and bool(r.get("accepted_at")) and auto in {"passed", "passed_with_warnings", "waived", "not_run"}
                self.check(f"{p}.ACCEPTED.EVIDENCE", "passed" if valid else "failed", "验收记录完整" if valid else "accepted 要求自动核验有效、内容审查 accepted、review_conclusion、reviewer 和 accepted_at", p, f"phases.{p}", anchor=f"N2D-{p}")
                if p == "P1":
                    bundles = [a for a in self.artifacts.get("artifacts", []) if isinstance(a, dict) and a.get("phase_anchor") == "N2D-P1" and a.get("artifact_type") == "edited_text_bundle" and a.get("status") != "superseded"]
                    frozen = len(bundles) == 1 and bundles[0].get("status") == "accepted" and bundles[0].get("frozen") is True and bool(bundles[0].get("frozen_at")) and bool(bundles[0].get("freeze_sha256"))
                    self.check("P1.ACCEPTED.FROZEN_EDITION", "passed" if frozen else "failed",
                               "唯一正式工作定本已accepted/frozen" if frozen else "P1 accepted必须有且仅有一个accepted且frozen=true的正式工作定本",
                               "P1", "edited_text_bundle", anchor="N2D-P1-T07")
            if state == "blocked":
                fields = ("blocked_reason", "required_input", "responsible_anchor", "resumable_work")
                missing = [k for k in fields if not r.get(k)]
                self.check(f"{p}.BLOCKED.EVIDENCE", "passed" if not missing else "failed", "阻塞记录完整" if not missing else f"blocked 缺少：{', '.join(missing)}", p, f"phases.{p}", anchor=f"N2D-{p}")
            if auto == "waived":
                fields = ("waiver_reason", "waiver_approved_by", "waived_at")
                missing = [k for k in fields if not r.get(k)]
                self.check(f"{p}.WAIVER.EVIDENCE", "passed" if not missing else "failed", "核验豁免记录完整" if not missing else f"waived 缺少：{', '.join(missing)}", p, f"phases.{p}", anchor=f"N2D-{p}")
            if state == "ready_for_review" and auto not in {"passed", "passed_with_warnings", "waived"}:
                self.check(f"{p}.READY.GATE", "failed", "ready_for_review 要求自动核验通过或经授权豁免", p, f"phases.{p}")
            if self.phase == p and self.checkpoint == "entry":
                ok = state in {"pending", "in_progress"}
                self.check(f"{p}.ENTRY.STATUS", "passed" if ok else "failed", "阶段允许进入" if ok else f"当前状态 {state!r} 不允许进入", p, f"phases.{p}", anchor=f"N2D-{p}")
            if state != "pending" or (self.phase == p and self.checkpoint == "entry"):
                for up in UPSTREAM[p]:
                    ok = isinstance(phases.get(up), dict) and phases[up].get("status") == "accepted"
                    self.check(f"{p}.GATE.{up}", "passed" if ok else "failed", f"上游 {up} {'已验收' if ok else '尚未验收'}", p, f"phases.{p}", anchor=f"N2D-{up}")
    def validate_tasks(self):
        rows = self.tasks.get("tasks", [])
        if not isinstance(rows, list): self.check("TASKS.ARRAY", "failed", "tasks 必须是数组"); return
        index = {}
        for r in rows:
            if isinstance(r, dict) and isinstance(r.get("task_anchor"), str): index.setdefault(r["task_anchor"], []).append(r)
        for p in ([self.phase] if self.phase else PHASES):
            for a in TASKS[p]:
                found = index.get(a, [])
                if len(found) != 1: self.check(f"{p}.TASK.UNIQUE.{a}", "failed", f"任务记录应恰好一条，实际 {len(found)} 条", p, a, anchor=a); continue
                r = found[0]; status = r.get("status")
                phase_state = self.manifest.get("phases", {}).get(p, {}).get("status")
                allowed = {"completed"} if phase_state in {"accepted", "ready_for_review"} or (p in PROMPT_OUTPUTS and self.phase == p and self.checkpoint == "delivery") else {"completed", "in_progress", "not_started", "pending"}
                ok = status in allowed or (status == "not_applicable" and bool(r.get("reason")))
                self.check(f"{p}.TASK.STATUS.{a}", "passed" if ok else "failed", f"任务状态：{status!r}" if ok else "任务状态与阶段不一致；not_applicable 必须说明原因", p, a, str(r.get("evidence", "")) or None, a)
                if status in {"completed", "in_progress"} and status == "completed" and not r.get("evidence"):
                    self.check(f"{p}.TASK.EVIDENCE.{a}", "failed", "completed 任务必须登记 evidence", p, a, anchor=a)
    def validate_artifacts(self):
        sources = self.sources.get("sources", [])
        if not isinstance(sources, list): self.check("SOURCES.ARRAY", "failed", "sources 必须是数组"); sources = []
        for s in sources:
            if not isinstance(s, dict): self.check("SOURCE.OBJECT", "failed", "来源记录必须是对象"); continue
            sid = s.get("source_id")
            if not sid: self.check("SOURCE.ID", "failed", "来源缺少 source_id"); continue
            if sid in self.source_ids: self.check("SOURCE.ID.UNIQUE", "failed", f"来源 ID 重复：{sid}")
            self.source_ids[sid] = s
        for sid, s in self.source_ids.items():
            missing = [k for k in ("name", "version", "source_type", "checked_at") if not s.get(k)]
            if not s.get("locator") and not s.get("locator_limitation"): missing.append("locator 或 locator_limitation")
            self.check("SOURCE.REQUIRED", "passed" if not missing else "failed", f"来源 {sid} 字段完整" if not missing else f"来源 {sid} 缺少：{', '.join(missing)}", subject=sid)
        entries = self.artifacts.get("artifacts", [])
        if not isinstance(entries, list): self.check("ARTIFACTS.ARRAY", "failed", "artifacts 必须是数组"); entries = []
        index = {}
        for a in entries:
            if not isinstance(a, dict): self.check("ARTIFACT.OBJECT", "failed", "产物条目必须是对象"); continue
            aid = a.get("artifact_id")
            if not aid: self.check("ARTIFACT.ID", "failed", "产物缺少 artifact_id"); continue
            if aid in index: self.check("ARTIFACT.ID.UNIQUE", "failed", f"产物 ID 重复：{aid}")
            index[aid] = a
        selected = [self.phase] if self.phase else PHASES
        for aid, a in index.items():
            p = str(a.get("phase_anchor", "")).replace("N2D-", "")
            if p not in selected: continue
            missing = [k for k in ("artifact_type", "phase_anchor", "path", "version", "status", "source_refs", "depends_on", "updated_at") if k not in a]
            self.check(f"{p}.ARTIFACT.REQUIRED", "passed" if not missing else "failed", f"{aid} 登记字段完整" if not missing else f"{aid} 缺少：{', '.join(missing)}", p, aid, anchor=f"N2D-{p}")
            if a.get("status") not in ARTIFACT_STATES: self.check(f"{p}.ARTIFACT.STATUS", "failed", f"产物状态无效：{a.get('status')!r}", p, aid)
            path = self.path(a.get("path"), f"artifact:{aid}", p)
            if path and path.suffix.lower() in {".md", ".txt"}:
                text = path.read_text(encoding="utf-8", errors="replace")
                if a.get("artifact_type") in {"original_text_chapter", "working_text_chapter", "text_derivative", "edited_text_chapter", "edited_text_full_text"}:
                    ok = bool(text.strip())
                    label = "原著派生文本 TXT" if a.get("artifact_type") == "text_derivative" else "原著来源转录 TXT"
                    self.check(f"{p}.ORIGINAL_TEXT.NONEMPTY", "passed" if ok else "failed",
                               f"{label} 非空" if ok else f"{label} 为空",
                               p, aid, a.get("path"), "N2D-P1-T05")
                else:
                    m = re.search(r"<!--\s*N2D-PHASE:\s*(N2D-P\d+)\s*\|\s*artifact:\s*([^|]+)\|\s*status:\s*([^ ]+)\s*-->", text)
                    ok = bool(m and m.group(1) == a.get("phase_anchor") and m.group(2).strip() == a.get("path") )
                    self.check(f"{p}.ARTIFACT.MARKER", "passed" if ok else "failed", "产物阶段标记与登记路径一致" if ok else "缺少阶段标记或标记路径不一致", p, aid, a.get("path"), f"N2D-{p}")
                if p == "P4" and a.get("artifact_type") in {"story_dossier", "independent_story_dossier"}:
                    required_sections = {
                        "背景/人物": r"(故事背景|背景与人物|背景|人物及关系)",
                        "完整故事梗概": r"(完整故事梗概|故事梗概)",
                        "事件展开": r"(关键情节|逐次核对|事件顺序|时间线|结构分析)",
                        "关联故事": r"(关联故事|边界接口)",
                    }
                    missing_sections = [label for label, pattern in required_sections.items()
                                        if not re.search(rf"(?m)^#+\s*.*(?:{pattern})", text)]
                    self.check("P4.STORY_DOSSIER.SECTIONS", "passed" if not missing_sections else "failed",
                               "故事档案包含背景人物、完整因果梗概、事件展开及关联边界栏目" if not missing_sections else f"故事档案缺少栏目：{', '.join(missing_sections)}",
                               p, aid, a.get("path"), "N2D-P4")
            refs = a.get("source_refs", []) or []
            if not isinstance(refs, list): self.check(f"{p}.SOURCE_REFS.ARRAY", "failed", "source_refs 必须是数组", p, aid); refs = []
            for sid in refs:
                self.check(f"{p}.SOURCE_REF", "passed" if sid in self.source_ids else "failed", f"来源 {sid} {'已登记' if sid in self.source_ids else '未登记'}", p, aid, anchor=f"N2D-{p}")
            deps = a.get("depends_on", []) or []
            if not isinstance(deps, list): self.check(f"{p}.DEPENDS_ON.ARRAY", "failed", "depends_on 必须是数组", p, aid); deps = []
            for dep in deps:
                did = dep.get("artifact_id") if isinstance(dep, dict) else dep
                if did not in index: self.check(f"{p}.DEPENDENCY", "failed", f"依赖产物不存在：{did}", p, aid)
                else:
                    self.path(index[did].get("path"), f"dependency:{did}", p)
                    if isinstance(dep, dict) and dep.get("version") and index[did].get("version") != dep["version"] and not dep.get("historical"): self.check(f"{p}.DEPENDENCY.VERSION", "failed", f"依赖 {did} 版本不匹配", p, aid)
                    if p == "P5" and str(index[did].get("phase_anchor", "")).endswith("P4") and index[did].get("status") != "accepted": self.check("P5.P4.ACCEPTED_GATE", "failed", f"P5 依赖未验收的 P4 产物：{did}", p, aid, anchor="N2D-P4")
        for r in self.tasks.get("tasks", []) if isinstance(self.tasks.get("tasks", []), list) else []:
            if not isinstance(r, dict): continue
            refs = r.get("evidence", []) or []
            if isinstance(refs, str): refs = [refs]
            for ref in refs:
                p = r.get("task_anchor", "").split("-")[1] if r.get("task_anchor", "").startswith("N2D-") else None
                if isinstance(ref, str) and ref.startswith("artifact:"):
                    self.check("TASK.EVIDENCE.ARTIFACT", "passed" if ref[9:] in index else "failed", f"任务证据产物 {ref[9:]} {'存在' if ref[9:] in index else '未登记'}", p, r.get("task_anchor", "task"))
                elif isinstance(ref, str):
                    if self.path(ref, "task-evidence", p): self.check("TASK.EVIDENCE.PATH", "passed", "任务证据文件存在", p, r.get("task_anchor", "task"), ref)
                else: self.check("TASK.EVIDENCE.TYPE", "failed", "任务 evidence 必须是字符串", p, r.get("task_anchor", "task"))
    def run(self):
        self.load()
        if self.manifest:
            self.validate_phases()
            if self.checkpoint == "entry": self.validate_phase_inputs()
            if self.checkpoint == "candidate" and self.phase == "P1": self.validate_edited_text_bundle(require_ready=False)
            if self.checkpoint == "delivery":
                self.validate_tasks()
                self.validate_prompt_delivery()
                if self.phase == "P1" or (self.phase is None and self.manifest.get("phases", {}).get("P1", {}).get("status") == "accepted"):
                    self.validate_original_text_bundle()
                    self.validate_edited_text_bundle()
            if self.mode in {"all", "artifacts"}: self.validate_artifacts()
        return self.report

def save_report(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stem = f"{report.project_id}-{report.phase}-{getattr(report, 'checkpoint', 'skills')}-{getattr(report, 'mode', 'skills')}"
    jp, mp = directory / f"{stem}.json", directory / f"{stem}.md"
    jp.write_text(json.dumps(report.data(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mp.write_text(report.markdown(), encoding="utf-8")
    return jp, mp

def cli(mode, argv=None):
    ap = argparse.ArgumentParser(description="N2D 项目阶段核验")
    ap.add_argument("--project", required=True); ap.add_argument("--phase", choices=PHASES)
    ap.add_argument("--checkpoint", choices=["entry", "candidate", "delivery"], default="delivery")
    ap.add_argument("--report-dir")
    args = ap.parse_args(argv); root = Path(args.project).expanduser().resolve()
    v = Validator(root, args.phase, mode, args.checkpoint); report = v.run()
    out = Path(args.report_dir).expanduser().resolve() if args.report_dir else root / ".n2d" / "reports"
    try: jp, mp = save_report(report, out)
    except OSError as e: print(f"报告写入失败：{e}", file=sys.stderr); return 2
    s = report.data()["summary"]
    print(f"N2D validation: {s['status']} | checks={s['total']} errors={s['errors']} warnings={s['warnings']}\nJSON: {jp}\nMarkdown: {mp}")
    if report.errors or report.warnings:
        for check in report.checks:
            if check.status == "failed":
                print(f"[{check.severity}] {check.check_id} | {check.subject} | {check.message}")
    return 2 if not root.is_dir() or not v.manifest else (1 if report.errors else 0)

def validate_skills(root):
    r = Report("skill-repository", "skills"); base = root / ".agents" / "skills"
    if not base.is_dir(): r.add("SKILLS.ROOT", "failed", "找不到 .agents/skills", subject=str(base)); return r
    r.add("SKILLS.ROOT", "passed", "技能目录存在", subject=".agents/skills")
    files = sorted(base.glob("*/SKILL.md"))
    if not files: r.add("SKILLS.FILES", "failed", "没有找到 SKILL.md")
    for f in files:
        rel, text = f.relative_to(root).as_posix(), f.read_text(encoding="utf-8")
        fm = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.S)
        name_match = re.search(r"(?m)^name:\s*(\S+)\s*$", fm.group(1)) if fm else None
        ok = bool(name_match and re.search(r"(?m)^description:\s*.+$", fm.group(1)))
        r.add("SKILLS.FRONTMATTER", "passed" if ok else "failed", "Frontmatter 有效" if ok else "Frontmatter 缺少 name/description", subject=rel)
        name_ok = bool(name_match and name_match.group(1) == f.parent.name)
        r.add("SKILLS.NAME.MATCH", "passed" if name_ok else "failed", "技能 name 与目录名一致" if name_ok else "技能 name 与目录名不一致", subject=rel)
        expected_entries = {
            "ancient-text-to-drama": ("N2D-ENTRY-P0", "N2D-ENTRY-P6"),
            "original-work-research": ("N2D-ENTRY-P1", "N2D-ENTRY-P2"),
            "story-mining": ("N2D-ENTRY-P3", "N2D-ENTRY-P4"),
            "drama-adaptation-development": ("N2D-ENTRY-P5",),
            "ai-screenplay-development": ("N2D-ENTRY-P7", "N2D-ENTRY-P8", "N2D-ENTRY-P9"),
            "visual-asset-prompt-design": ("N2D-ENTRY-P10",),
            "storyboard-development": ("N2D-ENTRY-P11",),
            "shot-prompt-design": ("N2D-ENTRY-P12",),
            "audio-editing-design": ("N2D-ENTRY-P13",),
            "ai-production-prompt-development": ("N2D-ENTRY-P14",),
        }
        if f.parent.name in expected_entries:
            missing_entries = [a for a in expected_entries[f.parent.name] if a not in text]
            r.add("SKILLS.PHASE_ENTRY", "passed" if not missing_entries else "failed",
                  "专项阶段入口锚点齐全" if not missing_entries else f"缺少入口锚点：{', '.join(missing_entries)}", subject=rel)
        # Horizontal P11 specialist entries are independent skill entrypoints,
        # not additional vertical phases. Keep this contract separate from
        # expected_entries so P0-P14 routing remains unchanged.
        expected_specialist_entries = {
            "acting-performance-design": "N2D-ENTRY-P11-ACT",
            "cinematography-design": "N2D-ENTRY-P11-CAM",
            "scene-blocking-design": "N2D-ENTRY-P11-BLOCK",
            "editing-and-transition-design": "N2D-ENTRY-P11-EDIT",
            "realistic-combat-design": "N2D-ENTRY-P11-REAL",
            "martial-combat-design": "N2D-ENTRY-P11-MARTIAL",
            "fantasy-combat-design": "N2D-ENTRY-P11-FANTASY",
        }
        specialist_entry = expected_specialist_entries.get(f.parent.name)
        if specialist_entry:
            marker = f"<!-- {specialist_entry} -->"
            local_count = text.count(marker)
            global_count = sum(
                candidate.read_text(encoding="utf-8").count(marker)
                for candidate in base.rglob("*.md")
            )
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
            ok = p.is_file() and (p == root or root in p.parents)
            r.add("SKILLS.REFERENCE", "passed" if ok else "failed", f"引用 {'存在' if ok else '缺失/越界'}：{target}", subject=rel, evidence=target)
        anchors = re.findall(r"(?m)^###\s+(N2D-P\d+-T\d{2})(?:：|\s)", text); dup = sorted({a for a in anchors if anchors.count(a) > 1})
        r.add("SKILLS.TASK_ANCHOR.UNIQUE", "failed" if dup else "passed", f"重复任务锚点：{', '.join(dup)}" if dup else "任务锚点无重复", subject=rel)
    return r

def skills_cli(argv=None):
    ap = argparse.ArgumentParser(description="N2D 技能开发侧核验")
    ap.add_argument("--repo", default="."); ap.add_argument("--report-dir")
    a = ap.parse_args(argv); root = Path(a.repo).expanduser().resolve(); r = validate_skills(root)
    out = Path(a.report_dir).expanduser().resolve() if a.report_dir else root / ".n2d-skill-reports"
    try: jp, mp = save_report(r, out)
    except OSError as e: print(e, file=sys.stderr); return 2
    print(f"Skill validation: {r.status} | checks={len(r.checks)} errors={r.errors}\nJSON: {jp}\nMarkdown: {mp}")
    return 2 if not root.is_dir() else (1 if r.errors else 0)


# Current configured project validation and workline-scoped artifact checks.
def paired_registration_checks(root, project, state, phase, workline, manifest_path, ids):
    """Compare explicitly selected deliveries only. Never infer a second registry."""
    from n2d_core import ConfigError, inside, read_json
    manifest = read_json(inside(root, manifest_path))
    if manifest.get("project_id") != project:
        raise ConfigError("MANIFEST_SCOPE_MISMATCH", manifest_path)
    catalog = read_json(inside(root, manifest.get("artifact_manifest")))
    if catalog.get("project_id", project) != project:
        raise ConfigError("MANIFEST_SCOPE_MISMATCH", manifest_path)
    entries = catalog.get("artifacts")
    if not isinstance(entries, list) or not all(isinstance(a, dict) for a in entries):
        raise ConfigError("INVALID_ARTIFACT_MANIFEST", manifest_path)
    checks = []
    for key in dict.fromkeys(ids):
        published = [a for a in entries if a.get("artifact_id") == key]
        indexed = [a for a in state.get("artifacts", []) if a.get("artifact_id") == key
                   and a.get("workline") == workline]
        issues = []
        if len(published) != 1:
            issues.append("MANIFEST_MISSING" if not published else "MANIFEST_DUPLICATE")
        if len(indexed) != 1:
            issues.append("STATE_MISSING" if not indexed else "STATE_DUPLICATE")
        if not issues:
            delivery, source = published[0], indexed[0]
            if delivery.get("workline", workline) != workline or delivery.get("phase_anchor") != "N2D-" + phase:
                issues.append("SCOPE_MISMATCH")
            if not source.get("kind"):
                issues.append("MISSING_KIND")
            if not delivery.get("version") or not source.get("revision"):
                issues.append("MISSING_VERSION")
            # Delivery version and file revision are independent identities.
            for field in ("phase_anchor", "artifact_type", "version", "status"):
                if not delivery.get(field) or (field in source and source[field] != delivery[field]):
                    issues.append("MISMATCH_" + field.upper())
            path = inside(root, source.get("path"))
            if path != inside(root, delivery.get("path")):
                issues.append("PATH_MISMATCH")
            if not path.is_file() or not path.stat().st_size:
                issues.append("SOURCE_MISSING")
        checks.append({"id": "PAIRED_REGISTRATION", "artifact_id": key,
                       "status": "FAIL" if issues else "PASS", "issues": issues})
    return checks


def validate_configured(config_path, part, phase, workline=None, *, project_manifest=None, paired_artifacts=None):
    from n2d_core import ConfigError, inside, load_config, read_json, script_path, select_part
    data, root = load_config(config_path)
    selected = select_part(data, part)
    allowed = range(1, 10) if part == "screenplay" else range(10, 15)
    if phase not in {f"P{i}" for i in allowed}:
        raise ConfigError("PHASE_OUTSIDE_PART", phase)
    state = read_json(inside(root, selected["state_path"]))
    if state.get("project_id") != data["project_id"] or state.get("part") != part:
        raise ConfigError("STATE_SCOPE_MISMATCH", part)
    checks = [{"id": "STATE_SCOPE", "status": "PASS"}]
    if part == "production":
        script = script_path(root, data)
        checks.append({"id": "SCRIPT_INPUT", "status": "PASS" if script.stat().st_size else "FAIL",
                       "path": str(script)})
        # Authorization and scope are user decisions, not inferred from file existence.
        for key in ("scope", "production_requirements", "authorization"):
            checks.append({"id": key.upper(), "status": "PASS" if data["inputs"].get(key) else "UNVERIFIED"})
    if project_manifest is not None or paired_artifacts is not None:
        if (part != "production" or not workline or not workline.strip() or workline == "shared"
                or not project_manifest or not paired_artifacts or any(not key.strip() for key in paired_artifacts)):
            raise ConfigError("INVALID_REGISTRATION_SCOPE", "production workline, project manifest and artifact IDs required")
        checks.extend(paired_registration_checks(root, data["project_id"], state, phase, workline,
                                                 project_manifest, paired_artifacts))
    if part == "production" and phase != "P10":
        if not workline:
            checks.append({"id": "UPSTREAM_WORKLINE", "status": "UNVERIFIED"})
        else:
            records = state.get("artifacts", [])
            view = scoped_artifacts(records, workline, {})
            for number in range(10, int(phase[1:])):
                upstream = f"P{number}"
                candidates = [a for a in view["artifacts"]
                              if a.get("phase_anchor") == "N2D-" + upstream
                              and a.get("artifact_type") == PROMPT_OUTPUTS[upstream]
                              and a.get("status") == "accepted" and a.get("version")]
                valid = any(inside(root, a.get("path")).is_file() and
                            inside(root, a.get("path")).stat().st_size for a in candidates)
                checks.append({"id": "INPUT_" + upstream,
                               "status": "PASS" if valid else "UNVERIFIED" if view["unresolved"] else "FAIL"})
            checks.extend(dependency_checks(records, workline, {}))
    elif part == "screenplay":
        checks.append({"id": "SCREENPLAY_PROFESSIONAL_CHECKS", "status": "UNVERIFIED"})
    return {"project_id": data["project_id"], "part": part, "phase": phase, "checks": checks}


def check_prompt_references(prompt, references):
    """Text-stage structural checks only; never require media existence."""
    from n2d_core import ConfigError
    if not isinstance(prompt, str) or not prompt.strip() or not isinstance(references, list):
        raise ConfigError("INVALID_PROMPT_RECORD", "expected prompt and reference list")
    checks = []
    def check(key, ok):
        checks.append({"id": key, "status": "PASS" if ok else "FAIL"})
    ids = set()
    for ref in references:
        if not isinstance(ref, dict):
            check("REFERENCE_RECORD", False)
            continue
        asset, role, status = ref.get("asset"), ref.get("role"), ref.get("status")
        valid = all(isinstance(x, str) and x.strip() for x in (asset, role))
        valid = valid and status in ("planned", "available", "bound")
        check("REFERENCE_RECORD", valid)
        if not valid:
            continue
        ids.add(asset)
        if status == "planned":
            check("PLANNED_NOT_BOUND", not ref.get("slot") and not ref.get("file"))
        elif status == "bound":
            check("BOUND_METADATA", bool(ref.get("slot") and ref.get("file")))
    tokens = re.findall(r"\[REF:([^\[\]]+)\]", prompt)
    check("REFERENCE_MAPPING", all(token in ids for token in tokens))
    remainder = re.sub(r"\[REF:[^\[\]]+\]", "", prompt)
    check("TEMPLATE_VARIABLES", not re.search(r"〔|〕|\[REF:|\{\{.*?\}\}", remainder))
    return checks
def scoped_artifacts(records, workline, ownership):
    """Use explicit ownership only; shared records require explicit designation."""
    from n2d_core import ConfigError
    if not isinstance(workline, str) or not workline or workline == "shared":
        raise ConfigError("INVALID_WORKLINE", str(workline))
    by_id = {}
    for record in records:
        key = record.get("artifact_id")
        if not key or key in by_id:
            raise ConfigError("ARTIFACT_ID_INVALID", str(key))
        by_id[key] = record
    if set(ownership) - set(by_id):
        raise ConfigError("UNKNOWN_OWNERSHIP_ID", str(sorted(set(ownership) - set(by_id))))
    from n2d_project import shared_with
    selected, unresolved, excluded = [], [], []
    for key, record in by_id.items():
        owner = ownership.get(key, record.get("workline"))
        grants = shared_with(record)
        if owner in (workline, "shared") or (owner and workline in grants):
            selected.append(record)
        elif not owner:
            unresolved.append(key)
        else:
            excluded.append(key)
    return {"artifacts": selected, "unresolved": unresolved, "excluded": excluded}


def dependency_checks(records, workline, ownership):
    from n2d_project import shared_with
    view = scoped_artifacts(records, workline, ownership)
    allowed = {a["artifact_id"]: a for a in view["artifacts"]}
    checks = []
    for record in allowed.values():
        owner = ownership.get(record["artifact_id"], record.get("workline"))
        if owner not in (workline, "shared"):
            continue  # Imported records do not impose their own stage gates on this line.
        for dep in record.get("depends_on", []) or []:
            if isinstance(dep, str):
                dep = {"artifact_id": dep}
            if not isinstance(dep, dict) or not isinstance(dep.get("artifact_id"), str):
                checks.append({"id": "ARTIFACT_DEPENDENCY", "status": "FAIL",
                               "artifact_id": record["artifact_id"], "dependency": None})
                continue
            if dep.get("historical"):
                continue
            key = dep["artifact_id"]
            target = allowed.get(key)
            target_owner = ownership.get(key, target.get("workline") if target else None)
            cross = target_owner not in (owner, "shared")
            status = ("UNVERIFIED" if key in view["unresolved"] else
                      "FAIL" if cross and (dep.get("shared") is not True or not target
                                           or owner not in shared_with(target)) else
                      "FAIL" if not target or target.get("status") != "accepted" else
                      "UNVERIFIED" if not dep.get("version") else
                      "PASS" if target.get("version") == dep["version"] else "FAIL")
            checks.append({"id": "ARTIFACT_DEPENDENCY", "status": status,
                           "artifact_id": record["artifact_id"], "dependency": key})
    return checks


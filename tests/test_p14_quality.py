"""Read-only P14 task, installed resource, registered evidence and cut regressions."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_task_contract as tasks
import test_n2d_p12_integration as integration
from test_production_audit import edge
from test_p12_deliverable_contract import _mutate_pair
from production_project import records
from production_validation import delivery_review_checks
from production_resources import task
from production_package import validate_package, quality_view
from production_compile import compile_registered


class Quality(unittest.TestCase):
    def fixture(self, cls=tasks.TaskContract):
        case = cls()
        self.addCleanup(case.doCleanups)
        case.setUp()
        return case

    def test_evidence_recovery(self):
        case = self.fixture()
        cfg, wl, uid = case.args
        state = json.loads(case.path.read_text())
        art = next(a for a in state["artifacts"] if a["artifact_id"] == "p14-review")
        original = (case.root/art["path"]).read_text().replace("状态：needs_review", "状态：text_reviewed")
        def check(text, edges=()):
            def resolve(obj):
                obj["records"][0]["data"]["items"][-1]["status"] = "text_reviewed"
            _mutate_pair(case.root, art, resolve, text)
            case.path.write_text(json.dumps(state))
            data, _, rows, _ = records(cfg, wl, include_reviews=True)
            if edges:
                manifest = next(r for r in rows if r["kind"] == "delivery_manifest")
                manifest["payload"]["continuity_review"] = dict(
                    pairs=[dict(id=k, judgment="passed") for k in edges])
            checks = delivery_review_checks(data, state, wl, rows, root=case.root)
            return quality_view("N2D-P14-T05", rows, checks, {})
        clean = check(original)
        self.assertEqual(clean["candidate"], "EVIDENCE_CHECKED", clean)
        self.assertIn("USER_DECISION_RECORD_REQUIRED", [c["diagnostic"]["code"] for c in clean["signoff"]])
        for old, bad, field in [
            ("状态：verified", "状态：needs_review", "status"), ("位置：", "位置：old/", "位置"),
            ("摘录：", "摘录：错图", "摘录"), ("处置：无问题", "处置：待处理", "处置"),
            ("专业：通过", "专业：失败", "专业"), ("专业：通过｜", "专业：待审｜", "专业"),
            ("对象：", "对象：old", "对象"), ("复验：", "未查：", "复验"),
            ("范围：仅文本", "范围：媒体", "范围"), ("### DLV-01", "### DLV-02", "criterion_id")]:
            with self.subTest(field=field):
                view = check(original.replace(old, bad, 1))
                self.assertEqual(view["candidate"], "BLOCKED")
                self.assertIn(field, [c["diagnostic"]["field"] for c in view["evidence"]])
        paraphrase = original.replace("inventory/style 双文件登记", "清单和风格文件均已登记")
        self.assertNotEqual(paraphrase, original)
        self.assertEqual(check(paraphrase)["candidate"], "EVIDENCE_CHECKED")
        # A table is an alternative layout, with exactly the same evidence.
        start = original.index("### DLV-01")
        stop = original.index("### DLV-02")
        cells = [s for s in original[start:stop].splitlines()[1:] if s.strip()]
        table = original[:start]+"| DLV-01 | "+" | ".join(cells)+" |\n"+original[stop:]
        self.assertEqual(check(table)["candidate"], "EVIDENCE_CHECKED")
        self.assertEqual(check(table.replace("## 问题与责任源", "## 说明"))["candidate"], "BLOCKED")
        self.assertEqual(check(original+"\n```text\n未执行任何审查。\n```")["candidate"], "EVIDENCE_CHECKED")
        self.assertEqual(check(paraphrase)["evidence"], clean["evidence"])
        self.assertEqual(check(original+"\n未执行任何审查。\n")["candidate"], "BLOCKED")
        self.assertEqual(check(original), clean)
        pair_text = original+"\n相邻段：B1 放杯\n相邻段：B2 抬眼\n"
        edges = ("B1", "B2")
        self.assertEqual(check(pair_text, edges)["evidence"], clean["evidence"])
        wrong = pair_text.replace("B1 ", "B10 ")+"\n```text\n相邻段：B1 放杯\n```\n"
        self.assertEqual(check(wrong, edges)["evidence"][0]["diagnostic"]["location"], "B1")
        self.assertEqual(check(pair_text, edges)["evidence"], clean["evidence"])
        self.assertEqual(check(original.replace("处置：无问题", "处置：保留警告｜现场底噪留待听审", 1))
                         ["candidate"], "EVIDENCE_CHECKED")

    def test_actual_tasks(self):
        case = self.fixture()
        for n, key in enumerate(["coverage", "plans", "sources", "boundaries", "evidence"], 1):
            tid = f"N2D-P14-T0{n}"
            context = {"review_target":"image"} if n == 3 else {}
            result = case.run_task(tid, dict(case.job, context=context))
            self.assertIn("quality", result, result["failures"])
            view = result["quality"]
            self.assertIn(key, view)
            self.assertTrue(view[key])
            if n == 1:
                self.assertTrue(view[key][0]["direct"])
            if n == 3:
                self.assertTrue(all(x["source"]["path"].startswith("P10") for x in view[key]))
            if n == 5:
                self.assertEqual(view["candidate"], "BLOCKED")
            self.assertFalse(result["applied"])

    def test_installed_methods(self):
        tid = "N2D-P14-T03"
        for target, prefix in [("image","n2d-p10"),("video","n2d-p12"),("audio","n2d-p13")]:
            ids = [r["id"] for r in task(tid, context=dict(review_target=target,
                                                         model_adapter="seedance25"))["resources"]]
            self.assertEqual({i[:7] for i in ids if i.startswith(("n2d-p10","n2d-p12","n2d-p13"))}, {prefix})
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skills = shutil.copytree(Path(__file__).resolve().parents[1]/".agents/skills", root/"independent",
                                     ignore=shutil.ignore_patterns("__pycache__"))
            ctx = root/"context.json"
            ctx.write_text(json.dumps(dict(model_adapter="seedance25")))
            def run(n):
                return subprocess.run([sys.executable, str(skills/"storyboard-director/scripts/production.py"),
                    "task", f"N2D-P14-T0{n}", "--context", str(ctx)], cwd=root, capture_output=True,
                    text=True, env=dict(os.environ, PYTHONPATH="", N2D_REPOSITORY_ROOT=temp))
            for n in range(1,6):
                p = run(n)
                self.assertEqual(p.returncode, 0, p.stdout[:400]+p.stderr)
                installed = json.loads(p.stdout)["result"]["resources"]
                direct = task(f"N2D-P14-T0{n}", context={"model_adapter": "seedance25"})["resources"]
                self.assertEqual([(r["id"], r["content"]) for r in installed],
                                 [(r["id"], r["content"]) for r in direct])
                texts = {r["id"]: r["content"] for r in installed}
                self.assertIn(f"n2d-p14-m0{n}", texts)
                self.assertEqual("n2d-p14-tpl-delivery" in texts, n in (1, 3, 5))
                self.assertEqual("n2d-p14-tpl-review" in texts, n in (2, 4, 5))
            path = skills/"shot-prompt-design/references/reference-asset-mapping.md"
            backup = path.read_bytes()
            path.unlink()
            bad = run(3)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(tid, bad.stdout)
            self.assertIn(path.name, bad.stdout)
            path.write_bytes(backup)
            self.assertEqual(run(3).returncode, 0)

    def test_h1_registered_units_preserve_local_numbers_through_audit(self):
        from test_production_audit import AuditTests, WL, UNITS, audit
        from production_project import ReadScope, _register_row
        from production_state import ConfigError
        write = integration._write_pair

        def repeated(root, phase, kind, artifact, filename, records, md_text, *args, **kwargs):
            # Keep previews globally unique. Only execution numbers restart.
            if UNITS[1] in filename:
                def local(s):
                    return s.replace("PREVIS-SEG", "PREVIS-B-SEG").replace(
                        "SEG000003", "SEG000001").replace("SEG000004", "SEG000002")
                records = json.loads(local(json.dumps(records)))
                md_text = local(md_text)
            return write(root, phase, kind, artifact, filename, records, md_text, *args, **kwargs)

        with patch.object(integration, "_write_pair", repeated):
            case = self.fixture(AuditTests)
        case.complete()
        pending = audit.audit(case.path)
        audit.audit(case.path, apply=True, preview_id=pending["preview_id"])
        before = case.first.read_bytes()
        case.join(case.cross)
        preview = audit.audit(case.path)
        first, second = audit.audit(case.path, apply=True, preview_id=preview["preview_id"])["reports"]
        self.assertEqual(first["issues"] + second["issues"], [])
        self.assertEqual([len(first["edges"]), len(second["edges"])], [1, 2])
        cross = second["edges"][-1]
        self.assertTrue(cross["cross"])
        self.assertEqual(first["backlinks"], [dict(unit=UNITS[1], id=cross["pair"]["id"])])
        self.assertEqual(case.first.read_bytes(), before)
        for side, unit in zip(("left", "right"), UNITS):
            self.assertTrue(cross[side]["path"].endswith(unit+"-video.md"))
        scoped = ReadScope(case.path, WL, ",".join(UNITS), phase="P14")
        videos = [r for r in scoped.rows if r["kind"] == "generation_segment"]
        self.assertEqual(len(videos), 4)
        same = sorted([r for r in videos if r["id"] == "SEG000001"], key=lambda r: r["source_locator"]["path"])
        nodes = [order[0] for order in case.orders]
        report = dict(edges=[], issues=[])
        self.assertEqual(audit.edges(report, same, [], dict(ordered_nodes=nodes, pairs=[edge(*nodes)]), True), same)
        self.assertEqual(report["edges"][0]["exit"], same[0]["payload"]["exit_state_ref"])
        self.assertEqual(report["edges"][0]["entry"], same[1]["payload"]["entry_state_ref"])
        for row in same:
            compiled, _ = compile_registered("video", case.path, WL, row["source_locator"]["artifact_id"], row["id"])
            self.assertEqual([s["path"] for s in compiled["sources"] if s["path"].endswith("-video.md")],
                             [row["source_locator"]["path"]])
        for bad in (dict(same[0]), dict(same[1], kind="previs_prompt"),
                    dict(same[1], payload=dict(same[1]["payload"], execution_draft=True)),
                    dict(same[1], payload=dict(same[1]["payload"], director_segment_ref=dict(unit=UNITS[0])))):
            for left, right in ((same[0], bad), (bad, same[0])):
                index = {}
                _register_row(index, left)
                with self.assertRaises(ConfigError) as caught:
                    _register_row(index, right)
                self.assertEqual(caught.exception.code, "DUPLICATE_RECORD")
        case.join(case.cross)
        failed = audit.audit(case.path)["reports"]
        self.assertIn("BOUNDARY_PAIR_DUPLICATE", str(failed[1]["issues"]))
        self.assertNotIn("backlinks", failed[0])

    def test_plan_before_self_consistent_edges(self):
        case = self.fixture(integration.P10P11P12IntegrationTests)
        data, invoke, _ = case._delivery_fixture(double=True)
        nodes = [r for r in data["artifact_refs"] if r["record_id"].startswith("SEG")]
        def run(order):
            data["continuity_review"] = dict(ordered_nodes=order, pairs=[edge(*order)])
            return invoke()
        self.assertEqual(run(nodes).returncode, 0)
        with patch("production_package.validate_package", wraps=validate_package) as validate:
            compile_registered("package", case.config, "line-a", "delivery", "MANIFEST")
        direct = validate.call_args.args[0]
        rev = nodes[::-1]
        direct["continuity_review"] = dict(ordered_nodes=rev, pairs=[edge(*rev)])
        self.assertIn("BOUNDARY_PLAN_MISMATCH", [d["code"] for d in validate_package(direct)["diagnostics"]])
        self.assertIn("BOUNDARY_PLAN_MISMATCH", run(rev).stdout)
        self.assertEqual(run(nodes).returncode, 0)

    def test_cup_cut_professional_findings_and_return(self):
        # The reviewer supplies the finding. No program infers artistry from keywords.
        from production_package import review_evidence
        facts = [
            "两段，门内甲将杯递给窗边乙。",
            "图6白偶甲门内，黄偶乙窗边。图1仅定甲身份。",
            "反打左右换位，门窗轴线不变，窗光落在乙肩。",
            "甲看乙，乙看杯。第二段中触杯、双方承重、甲松右手。",
            "甲伸右手，硬切。乙空手起，接住后甲松手。",
            "图6只定入口，融合图占一槽。复看末首两格与中途交接。",
            "两人不说话，乙接稳后抬眼。",
            "乙接触时杯环轻响，底声跨切延续，出入窗同一室内声源。",
            "仅核文本，未听审。"]
        def inspect(values, rejected=None):
            items, blocks, sections = [], {}, []
            for n, fact in enumerate(values, 1):
                key, obj = f"DLV-{n:02d}", f"CUP{n}@r1"
                path = f"cup-{n}.md#交杯@0"
                blocks[obj] = (path, fact)
                reason, verdict, action = fact, "通过", "无问题"
                if rejected and rejected[0] == n:
                    _, owner, reason = rejected
                    verdict, action = "失败", f"待处理\n退回：{owner}｜交杯段首及邻镜"
                items.append(dict(criterion_id=key, status="text_reviewed", evidence=obj+"｜"+reason))
                sections.append(f"""### {key}
状态：text_reviewed
对象：{obj}
位置：{path}
摘录：{fact}
机械：通过｜同版块定位
专业：{verdict}｜{reason}
处置：{action}
复验：复看交杯两段、反打与接杯声，再核九项。""")
            return review_evidence("\n".join(sections)+"\n范围：仅文本｜未听审", items, blocks, lambda x:x)
        self.assertEqual(inspect(facts), [])
        for n, owner, bad, reason in [
            (2, "visual-asset-prompt-design", "图6白偶乙、黄偶甲。", "图6逐人对应颠倒"),
            (4, "storyboard-development", "伸手后乙已持杯。", "场稿无交接也无省略依据"),
            (5, "shot-prompt-design", "次段首帧乙已持杯。", "投喂首态早于段中交接"),
            (8, "audio-editing-design", "伸手前杯环已响。", "接杯声早于接触")]:
            values = facts.copy()
            values[n-1] = bad
            issue = next(i for i in inspect(values, (n,owner,reason)) if i["field"]=="专业")
            self.assertEqual((issue["responsible_owner"],issue["location"],issue["status"]),
                             (owner,f"DLV-{n:02d}","FAIL"))
            self.assertIn("邻镜",issue["return_to"])
            values[n-1] = facts[n-1]
            self.assertEqual(inspect(values), [])
        omitted = facts.copy()
        omitted[3:6] = ["获准跳时省略交杯，切到乙接稳之后。","次段乙已持杯，甲空手。",
                        "跳时后首格乙已接稳，入口已更新。"]
        omitted[7] = "硬切不跨接，省略接杯声。"
        self.assertEqual(inspect(omitted), [])

    def test_continuation_and_silent_single(self):
        from production_package import plan_order_checks
        segment = dict(record_id="SEG000001", kind="generation_segment", payload={"sound_refs":[]})
        plan = dict(id=segment["record_id"], order=1)
        boards = [dict(kind="storyboard", payload=dict(segment_plan=x)) for x in ([plan], [])]
        self.assertEqual(plan_order_checks(boards, [segment], None), [])
        boards[0]["payload"]["segment_plan"].clear()
        self.assertEqual(plan_order_checks(boards, [segment], None)[0]["code"], "BOUNDARY_PLAN_MISMATCH")
        boards[0]["payload"]["segment_plan"].append(plan)
        self.assertEqual(plan_order_checks(boards, [segment], None), [])

    def test_source_order_catches_coordinated_reversal_and_missing_tail(self):
        from production_package import plan_order_checks
        shots = [dict(shot_id=k,duration_budget_ms=5000) for k in ("A","B")]
        board = dict(kind="storyboard",payload=dict(ordered_shots=shots,source_intents={}))
        def ordered(keys):
            return [dict(kind="generation_segment",record_id=k,payload=dict(order=i,plan_revision="exec-current",
                         ordered_spans=[dict(shot_ref=k,source_interval=dict(start_ms=0,end_ms=5000))]))
                    for i,k in enumerate(keys,1)]
        def check(rows):
            review = dict(ordered_nodes=[dict(record_id=x["record_id"]) for x in rows])
            return plan_order_checks([board],rows,review)
        for bad in (ordered("BA"),ordered("A"),[]):
            self.assertEqual(check(bad)[0]["code"],"BOUNDARY_PLAN_MISMATCH")
        good = ordered("AB")
        tail = good[-1]["payload"]["ordered_spans"][0]["source_interval"]
        tail["end_ms"] = 4900
        self.assertTrue(check(good))
        tail["end_ms"] = 5000
        self.assertEqual(check(good),[])

"""Small isolated P10-P12 text-production sample for Issue #222 B04."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from test_production_layout_v2 import pair,rec
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "b04-sample"
WORKLINE = "line-a"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_block(rows):
    fence = chr(96) * 3
    lines = []
    for row in rows:
        lines.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", fence + "json",
                      json.dumps(row, ensure_ascii=False), fence, ""])
    return "\n".join(lines)


def write_source(root, relative, prose, rows):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(prose.rstrip() + "\n\n" + record_block(rows), encoding="utf-8")
    return path


def ref(root, artifact_id, revision, relative, record_id):
    return {"scope": {"project": PROJECT, "workline": WORKLINE},
            "artifact_id": artifact_id, "revision": revision,
            "sha256": digest(root / relative), "record_id": record_id}


class P10P12ArtifactRoutingAcceptanceTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def impact_fixture(self):
        import test_p12_deliverable_contract as delivery
        fixture = delivery.P12DeliverableContractTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        return fixture

    def figure_project(self, *, extend_cast=None):
        f = self.impact_fixture()
        from production_templates import compile_template
        from test_p12_deliverable_contract import script_ref, ref

        designs = [
            ("场景", "渡口茶棚", "场景母版", "scenes.md", "SCENE-MASTER",
             ["真人实景暖灰，暗部保留木纹", "渡口旧木构茶棚", "单开间平层，北侧门",
              "门侧两木柱，中央一张木桌，西侧长凳，东侧留通道", "粗木墙、湿青砖",
              "南墙内齐眼", "向北", "由地砖越过木桌看向门外雨帘", "左右木墙连至顶梁",
              "傍晚北门天光，桌影向南，湿地反光", "木褐与冷青"]),
            ("主角", "林晚", "四格身份母版", "characters/protagonists.md", "CHAR-4",
             ["真人写实", "自然肤质与棉纤维", "成年女子，清瘦七头身", "窄颌平眉杏眼小鼻薄唇",
              "乌发低束", "靛青棉布衫，素色中衣、黑布鞋白袜，无饰物"]),
            ("主角", "周砚", "四格身份母版", "characters/protagonists.md", "CHAR-4",
             ["真人写实", "保留皮肤与棉纤维", "成年男子，壮实七头身", "方颌浓眉深目直鼻厚唇",
              "短硬黑发", "灰褐短褂，棉布里衫、深色布鞋袜，无饰物"]),
            ("道具", "油纸账簿", "单幅道具", "props.md", "PROP-1",
             ["真人写实", "渡口记账用油纸账簿", "掌宽，长为宽两倍", "长方形，左缘穿线",
              "棕黄油纸封面磨起毛", "合拢，右下角轻微卷起", "纯白无缝背景", "轻微俯视", "无标注"]),
        ]
        lines = ["| 图号 | 资产类别 | 中文资产名称 | 模板/造型/状态名称 | 目标状态 | 出图提示词位置 |",
                 "|---|---|---|---|---|---|"]
        prompts = {}
        for n, (category, name, view, path, template, values) in enumerate(designs, 1):
            heading = f"图{n}｜{name}｜{view}"
            lines.append(f"| 图{n} | {category} | {name} | {view} | 待制作 | {path}#{heading} |")
            keys = [slot["name"] for slot in compile_template(template)["slots"]]
            self.assertEqual(len(keys), len(values))
            prompts[heading] = compile_template(template, dict(zip(keys, values)))["prompt"]

        def locate(pair):
            for row in pair["records"]:
                row["data"]["source_refs"] = [script_ref()]
                if row["kind"] == "image_target":
                    row["locator"]["block"] = 1

        for aid in ("p10-scenes", "p10-protagonists", "p10-props"):
            md = f.md_text(aid)
            for heading, body in prompts.items():
                if "## " + heading in md:
                    before, rest = md.split("## " + heading)
                    after = rest.split("```", 2)[2]
                    md = (before + "### " + heading + "\n\n待制作，建议保存基本名 " + heading.replace("｜", "-")
                          + "。独立母版，无参考图。\n\n```text\n" + body + "\n```" + after)
            f.rewrite(aid, md_text=md, mutate=locate)

        if extend_cast:
            cast = "p10-protagonists"
            f.rewrite(cast, mutate=extend_cast, md_text=f.md_text(cast) + "\n## 林晚雨披\n\n保留面貌，仅加雨披。\n")

        def inventory(pair):
            data = pair["records"][0]["data"]
            data["category_counts"]["protagonists"] = 2
            for item in data["image_figures"]:
                target = item["image_target_ref"]
                target["sha256"] = f.artifact(target["artifact_id"])["sha256"]

        f.rewrite("p10-inventory", mutate=inventory,
                  md_text=f.md_text("p10-inventory").replace("P10 inventory.", "\n".join(lines)))
        f.rewrite("p11-board", mutate=lambda p: p["records"][0]["uses"].append(ref("p10-scenes", "SCENE-1-T")),
                  md_text=f.md_text("p11-board").replace("场头：", "场头：北侧门、湿青砖、木桌西侧长凳。"))
        f.rewrite("p12-video", md_text=f.md_text("p12-video").replace("茶棚木柱", "湿青砖、茶棚木柱"))
        return f, prompts

    def signed_project(self, *, multi=False, sign=True):
        import shutil
        from test_production_acceptance_gates_728 import user_decision
        f, prompts = self.figure_project()
        config = json.loads(f.config.read_text(encoding="utf-8"))
        if multi:
            del config["scope"]["workline"]
        config["scope"]["authorization_note"] = "fixture P10"
        config["production_spec"]["video_model"] = dict(
            model_key="seedance25", source="default_execution_path",
            policy_ref="seedance25-v1", authorization_id="A")
        f.config.write_text(json.dumps(config), encoding="utf-8")
        scope = {"project": config["production_project_id"]}
        f.state["decisions"].extend([
            user_decision("A", "authorization", "fixture P10", scope),
            user_decision("S", "scope", "all", scope),
            user_decision("T", "storyboard_artifact", False, dict(scope, phase="P11", workline=WORKLINE)),
        ])
        f.save_state()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        live = Path(tmp.name) / "live"
        shutil.copytree(f.root, live)
        from test_production_acceptance_snapshot import Publisher
        f.publisher = Publisher(self, live / f.config.name)
        for phase in f.state["phases"][:3]:
            phase.update(lifecycle="accepted", review_status="accepted")
        if sign:
            self.update_project(f, live, staged=False)
        return f, live, prompts

    def update_project(self, f, live, *, staged=True, apply=True, error=None):
        def snapshot():
            return {p.relative_to(live): p.read_bytes() for p in live.rglob("*") if p.is_file()}
        candidate = live.parent / "candidate.json"
        candidate.write_text(json.dumps(f.state), encoding="utf-8")
        before = snapshot()
        proc = f.publisher.run("update-state", "--config", live / f.config.name, "--input", candidate,
                        *(["--staging-dir", f.root] if staged else []), *(["--apply"] if apply else []), authorize=not error)
        result = json.loads(proc.stdout)
        self.assertEqual(proc.returncode, int(bool(error)), str(result)[:500])
        if error:
            self.assertEqual(result["code"], error, result)
        if error or not apply:
            self.assertEqual(before, snapshot())
        else:
            saved = json.loads((live / "production-state.json").read_text(encoding="utf-8"))
            pointer = saved["acceptance_ref"]
            self.assertEqual(pointer["generation"], f.state.get("acceptance_ref", {}).get("generation", 0) + 1)
            self.assertEqual(pointer["acceptance_id"], f.publisher.entry(pointer["generation"])["transaction_id"])
            self.assertEqual(saved, dict(f.state, acceptance_ref=pointer))
            f.state["acceptance_ref"] = pointer
        return result

    def revise_cast(self, f, revision, change=""):
        cast = "p10-protagonists"
        if change == "block":
            f.rewrite(cast, mutate=lambda obj: obj["records"][1]["locator"].update(block=0))
        elif change:
            f.rewrite(cast, md_text=f.md_text(cast).replace("窄颌", change, 1))

        # Keep even indirect consumers current so no stale edge masks the freeze check.
        touched = {cast, "p10-inventory", "p13-voice", "p12-wiring", "p12-previs", "p12-video"}

        def sync(value):
            if isinstance(value, list):
                for item in value:
                    sync(item)
            elif isinstance(value, dict):
                if value.get("artifact_id") in touched and "scope" in value and "revision" in value:
                    value["revision"] = revision
                    if "sha256" in value:
                        value["sha256"] = f.artifact(value["artifact_id"])["sha256"]
                for item in value.values():
                    sync(item)

        for aid in sorted(touched):
            f.rewrite(aid, mutate=sync, revision=revision)

    def reopen(self, f, *phases):
        from test_production_acceptance_gates_728 import user_decision
        for item in f.state["phases"]:
            phase = item["phase"]
            if phase in phases:
                before = deepcopy(item)
                item.update(lifecycle="in_progress", review_status="not_started")
                scope = dict(project=f.state["production_project_id"], workline=WORKLINE, phase=phase)
                f.state["decisions"].append(user_decision(
                    "R-" + phase, "reopen_" + phase, {"phase": phase, "from": before, "to": deepcopy(item)}, scope))

    def test_frozen_consumer_protects_voice_but_not_an_unrelated_workline(self):
        f, live, _ = self.signed_project(multi=True)
        # The voice producer is pending, but the signed segment consumes its records.
        baseline = deepcopy(f.state)
        f.rewrite("p13-voice", revision="r2")
        refusal = self.update_project(f, live, error="ACCEPTED_STATE_CHANGED")
        evidence = refusal["diagnostics"][0]["evidence"]
        self.assertEqual(evidence["protected_phases"], ["P12"])
        self.assertIn("p12-video", [item["artifact_id"] for item in evidence["affected"]])

        # A multi-line config with a line-specific acceptance claim.
        f.state = baseline
        scene = f.artifact("p10-scenes")
        original = (live / scene["path"]).read_bytes()
        asset = rec("OTHER", "asset", dict(asset_id="OTHER", category="scenes",
                    template_id="SCENE-MASTER", reference_roles=[], source_refs=[]))
        other = pair(f.root, "P10", scene["kind"], scene["artifact_id"], "scenes.md",
                     [asset], wl="line-b")
        f.state["artifacts"].append(other)
        result = self.update_project(f, live)
        self.assertEqual(result["result"]["change_plan"]["affected"],
                         [{"workline": "line-b", "artifact_id": scene["artifact_id"]}])
        self.assertEqual((live / scene["path"]).read_bytes(), original)
        self.assertEqual((live / other["path"]).read_bytes(), (f.root / other["path"]).read_bytes())

    def test_frozen_revision_matrix(self):
        for change in ("", "〔脸型〕", "block", "窄颌，按@图99的场景母版绘制", "窄颌，按@图片99的场景母版绘制"):
            with self.subTest(change=change):
                f, live, _ = self.signed_project()
                if change:
                    self.revise_cast(f, "r1", change)
                    self.update_project(f, live, error="ARTIFACT_REVISION_REQUIRED")
                self.revise_cast(f, "r2")
                for apply in (False, True):
                    with self.subTest(apply=apply):
                        result = self.update_project(f, live, apply=apply, error="ACCEPTED_STATE_CHANGED")
                        evidence = result["diagnostics"][0]["evidence"]
                        self.assertEqual(evidence["protected_phases"], ["P10", "P12"])
                        self.assertEqual(len(evidence["changed"]), 6)
                        for token in (WORKLINE, "p10-protagonists", "r1", "r2", "P12"):
                            self.assertIn(token, result["message"])
                self.update_project(f, live, staged=False, error="STAGED_PUBLICATION_REQUIRED")

    def test_reopen_before_publication_and_recover_exact_deliverables(self):
        f, live, prompts = self.signed_project()
        from production_compile import compile_registered
        config = live / f.config.name

        def render(kind, artifact, record):
            return compile_registered(kind, config, WORKLINE, artifact, record)[0]["prompt"]

        video = render("video", "p12-video", "SEG000001")
        original = f.md_text("p10-protagonists")
        board = live / f.artifact("p11-board")["path"]
        board_bytes = board.read_bytes()
        registered = deepcopy(f.state["artifacts"])
        self.reopen(f, "P10")
        self.revise_cast(f, "r2", "〔脸型〕")
        self.update_project(f, live, error="ACCEPTED_STATE_CHANGED")
        # Reopen separately, using the live registration, not the candidate.
        revised = f.state["artifacts"]
        f.state["artifacts"] = registered
        self.update_project(f, live, staged=False)
        f.state["artifacts"] = revised
        self.update_project(f, live, error="ACCEPTED_STATE_CHANGED")  # P12 still frozen
        self.reopen(f, "P12")
        self.update_project(f, live, error="ACCEPTED_STATE_CHANGED")
        f.state["artifacts"] = registered
        self.update_project(f, live, staged=False)
        f.state["artifacts"] = revised
        self.update_project(f, live, apply=False)
        self.update_project(f, live)
        pending = deepcopy(f.state["phases"])
        for phase in f.state["phases"][:3]:
            phase.update(lifecycle="accepted", review_status="accepted")
        self.update_project(f, live, staged=False, error="ACCEPTANCE_GATE_FAILED")
        f.state["phases"] = pending
        f.rewrite("p10-protagonists", md_text=original)
        self.revise_cast(f, "r3")
        self.update_project(f, live)
        for phase in f.state["phases"][:3]:
            phase.update(lifecycle="accepted", review_status="accepted")
        self.update_project(f, live, staged=False)
        self.assertEqual(board.read_bytes(), board_bytes)
        for expected, (aid, rid) in zip(prompts.values(), [
                ("p10-scenes", "SCENE-1-T"), ("p10-protagonists", "CHAR-1-T"),
                ("p10-protagonists", "CHAR-2-T"), ("p10-props", "PROP-1-T")], strict=True):
            self.assertEqual(render("image", aid, rid), expected)
        self.assertEqual(render("video", "p12-video", "SEG000001"), video)

    def test_four_figures_round_trip(self):
        f, prompts = self.figure_project()
        from production_compile import compile_registered
        from production_project import query
        from production_records import locator_text

        def get(kind, key=None):
            row, = query(f.config, WORKLINE, kind, key)["records"]
            return row

        from production_validation import validate_configured
        checks = validate_configured(f.config, "production", "P10", WORKLINE)["checks"]
        self.assertCountEqual([(r["figure_number"], r["status"]) for r in checks if r["id"] == "P10_IMAGE_PROMPT"],
                              [(n, "PASS") for n in range(1, 5)])
        inv = get("inventory")["payload"]
        figures = inv["image_figures"]
        self.assertEqual(inv["category_counts"]["protagonists"], 2)
        plan = get("reference_plan")["payload"]
        self.assertEqual(plan["reference_bindings"], [])
        rows = [line.strip("|").split(" | ") for line in f.md_text("p10-inventory").splitlines()
                if line.startswith("| 图") and not line.startswith("| 图号")]
        self.assertEqual(len(rows), 4)
        self.assertEqual([x["figure_number"] for x in figures], [1, 2, 3, 4])
        self.assertEqual(len(plan["reference_plan"]), 4)
        video = f.compile_video()["result"]["prompt"]
        for n, (cells, item, use) in enumerate(zip(rows, figures, plan["reference_plan"]), 1):
            number, category, name, view, status, position = map(str.strip, cells)
            path, heading = position.split("#")
            self.assertEqual((number, heading, status), (f"图{n}", f"图{n}｜{name}｜{view}", "待制作"))
            target = item["image_target_ref"]
            row = get("image_target", target["record_id"])
            loc = row["source_locator"]
            self.assertEqual(target, dict(scope=row["scope"], artifact_id=loc["artifact_id"],
                                          record_id=row["id"], **row["version"]))
            self.assertEqual(loc["path"], f"P10-assets/{WORKLINE}/{path}")
            self.assertEqual(loc["locator"], {"heading": heading, "block": 1})
            self.assertEqual(row["record_sha256"], digest(f.root / loc["record_path"]))
            self.assertEqual(target["sha256"], digest(f.root / loc["path"]))
            entity = get("asset", row["payload"]["asset_id"])
            self.assertEqual(entity["source_locator"]["locator"], {"heading": name, "block": 0})
            self.assertEqual(entity["payload"]["category"], {"场景": "scenes", "主角": "protagonists",
                                                            "道具": "props"}[category])
            md = f.md_text(loc["artifact_id"])
            self.assertIn("### " + heading + "\n\n" + status, md)
            body, _ = locator_text(md, loc["locator"])
            self.assertEqual(body, prompts[heading])
            result, _ = compile_registered("image", f.config, WORKLINE, loc["artifact_id"], row["id"])
            self.assertEqual(result["prompt"], body)
            self.assertEqual((item["state"], use["figure_number"], use["status"]), ("active", n, "planned"))
            self.assertEqual(use["ref"], {k: v for k, v in target.items() if k != "sha256"})
            line, = [s for s in f.md_text("p12-wiring").splitlines() if s.startswith(f"| 图{n} |")]
            fields = [s.strip() for s in line.strip("|").split("|")]
            self.assertIn(name, fields[1])
            self.assertEqual(fields[6:], [status, "未挂载"])
            for key, field in (("controls", fields[4]), ("excludes", fields[5])):
                for term in use["roles"][0][key]:
                    self.assertIn(term, field)
            self.assertEqual(fields[3], f"{Path(path).name} 图{n}")
            self.assertTrue(any(name in part and f"@图片{n}" in part
                                for line in video.splitlines() for part in line.split("；")))
        self.assertIn("湿青砖", f.md_text("p11-board"))
        self.assertIn("湿青砖", video)
        self.assertIn("账册上方不触碰", f.md_text("p12-previs"))

    def test_four_figures_fault_recovery(self):
        f, prompts = self.figure_project()
        from production_compile import compile_registered
        from production_state import ConfigError
        aid = "p10-protagonists"
        md = f.md_text(aid)
        video = f.compile_video()["result"]["prompt"]
        heading = "图2｜林晚｜四格身份母版"

        def image():
            return compile_registered("image", f.config, WORKLINE, aid, "CHAR-1-T")[0]["prompt"]

        for block, title, text, code in [
            (0, heading, md, "PROMPT_BLOCK_REQUIRED"),
            (1, "图3｜周砚｜四格身份母版", md, "IMAGE_FIGURE_MISMATCH"),
            (1, heading, md.replace("窄颌", "〔脸型〕"), "UNRESOLVED_TEMPLATE_SLOT"),
        ]:
            with self.subTest(code=code):
                f.rewrite(aid, md_text=text, mutate=lambda p: p["records"][1]["locator"].update(
                    block=block, heading=title))
                with self.assertRaises(ConfigError) as err:
                    image()
                self.assertEqual(err.exception.code, code)
                f.rewrite(aid, md_text=md, mutate=lambda p: p["records"][1]["locator"].update(
                    block=1, heading=heading))
                self.assertEqual(image(), prompts[heading])
                self.assertEqual(f.compile_video()["result"]["prompt"], video)

        with self.assertRaises(ConfigError) as wrong_line:
            compile_registered("image", f.config, "line-b", aid, "CHAR-1-T")
        self.assertEqual(wrong_line.exception.code, "PROJECT_SCOPE_MISMATCH")

        def figure_state(state):
            f.rewrite("p10-inventory", mutate=lambda p: p["records"][0]["data"]["image_figures"][1].update(
                state=state))

        figure_state("retired")
        self.assertEqual(f.compile_video(1)["diagnostics"][0]["code"], "IMAGE_FIGURE_MISMATCH")
        figure_state("active")
        self.assertEqual(f.compile_video()["result"]["prompt"], video)
        source = f.md_text("p12-video")
        for anchor, code in [("@图99", "P12_LEGACY_ANCHOR_SYNTAX"),
                             ("@图片99", "P12_WIRING_FIGURE_NOT_IN_PLAN"),
                             ("〔空值〕", "UNRESOLVED_TEMPLATE_SLOT")]:
            with self.subTest(anchor=anchor):
                f.rewrite("p12-video", md_text=source.replace("湿青砖", anchor))
                self.assertEqual(f.compile_video(1)["diagnostics"][0]["code"], code)
                f.rewrite("p12-video", md_text=source)
                self.assertEqual(f.compile_video()["result"]["prompt"], video)

    def test_figure_alias_candidates_do_not_change_the_register(self):
        from test_p12_deliverable_contract import make_record, ref
        from production_project import query

        def extend(pair):
            for row in pair["records"]:
                if row["kind"] == "asset":
                    row["data"]["aliases"].append("客人")
            variant = dict(pair["records"][1]["data"])
            variant["parent_asset_ref"] = variant.pop("asset_ref")
            pair["records"].append(make_record("LIN-RAIN", "variant", "林晚雨披", 0, variant))

        aid = "p10-protagonists"
        f, _ = self.figure_project(extend_cast=extend)
        before = {p: digest(p) for p in f.root.rglob("*") if p.is_file()}
        for alias, ids, code in [("客人", ["CHAR-1", "CHAR-2"], "AMBIGUOUS_MATCH"),
                                 ("掌柜", [], "NO_INDEXED_MATCH")]:
            result = query(f.config, WORKLINE, "alias", alias)
            self.assertCountEqual([r["id"] for r in result["records"]], ids)
            self.assertIn(code, [d["code"] for d in result["diagnostics"]])
        lin, = query(f.config, WORKLINE, "alias", "林晚")["records"]
        rain, = query(f.config, WORKLINE, "variant", lin["id"])["records"]
        self.assertEqual(rain["payload"]["parent_asset_ref"], ref(aid, "CHAR-1"))
        self.assertEqual(rain["id"], "LIN-RAIN")
        self.assertEqual({p: digest(p) for p in f.root.rglob("*") if p.is_file()}, before)

    def check_impact(self, fixture, change):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "change.json"
            path.write_text(json.dumps(change), encoding="utf-8")
            proc = self.cli("project", "affected", "--config", fixture.config,
                            "--workline", WORKLINE, "--input", path)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "PARTIAL")
        diagnostics = payload["diagnostics"]
        self.assertIn("DEPENDENCY_COVERAGE_UNVERIFIED", [d["code"] for d in diagnostics])
        return {row["id"] for row in payload["result"]["records"]}, diagnostics

    def test_scene_baseline_from_delivery_method_recovers_original_segment(self):
        from test_p10_resources import impact_versions
        f = self.impact_fixture()
        from production_compile import compile_registered
        from production_project import query
        from production_records import locator_text
        from production_state import ConfigError

        scene = "p10-scenes"
        target = "SCENE-1-T"

        def snapshot():
            return {p: digest(p) for p in f.root.rglob("*") if p.is_file()}

        def read_scene():
            row, = query(f.config, WORKLINE, "image_target", target)["records"]
            loc = row["source_locator"]
            self.assertEqual((loc["artifact_id"], loc["locator"]["block"]), (scene, 1))
            source = f.root / loc["path"]
            self.assertEqual(digest(source), row["version"]["sha256"])
            prompt, _ = locator_text(source.read_text(encoding="utf-8"), loc["locator"])
            return prompt, dict(scope=row["scope"], artifact_id=scene, record_id=target, **row["version"])

        def image():
            return compile_registered("image", f.config, WORKLINE, scene, target)[0]["prompt"]

        def locate(obj):
            obj["records"][1]["locator"]["block"] = 1

        f.rewrite(scene, mutate=locate, md_text=f.md_text(scene).replace("木柱、木桌", "湿青砖、木柱、木桌"))
        prompt, previous = read_scene()
        self.assertIn("湿青砖", prompt)
        f.rewrite("p11-board", mutate=lambda obj: obj["records"][0]["uses"].append(previous),
                  md_text=f.md_text("p11-board").replace("场头：", "场头：湿青砖。"))
        f.rewrite("p12-video", md_text=f.md_text("p12-video").replace("茶棚木柱", "湿青砖。茶棚木柱"))
        before = snapshot()
        self.assertEqual(image(), prompt)
        original = f.compile_video()["result"]["prompt"]
        self.assertIn("湿青砖", original)
        self.assertEqual(read_scene(), (prompt, previous))
        self.assertEqual(snapshot(), before)

        # Change the source only. Keep every consumer at its last reviewed version.
        f.rewrite(scene, md_text=f.md_text(scene).replace("湿青砖", "石板"), revision="r2")
        current_prompt, current = read_scene()
        self.assertEqual(current_prompt, prompt.replace("湿青砖", "石板"))
        changed = snapshot()
        self.assertEqual({p for p in before if before[p] != changed[p]},
                         {f.root / f.artifact(scene)[k] for k in ("path", "record_path")}
                         | {f.root / "production-state.json"})
        self.assertIn("UNVERIFIED_PROJECT_REFERENCES", str(f.compile_video(1)))
        versions = {"变更前": previous, "当前获准": current}
        selected = versions[impact_versions()["普通资产"]]
        records, diagnostics = self.check_impact(f, selected)
        self.assertEqual(records, {target, "BOARD", "SEG-PLAN", "SEG000001", "SEG000001-PREVIS"})
        empty, latest = self.check_impact(f, current)
        self.assertFalse(empty)
        other = dict(selected, scope=dict(selected["scope"], workline="line-b"))
        unrelated, checks = self.check_impact(f, other)
        self.assertFalse(unrelated)
        self.assertIn("NO_INDEXED_MATCH", [d["code"] for d in checks])
        for items in (diagnostics, latest):
            self.assertIn("SELECTOR_SCOPE_DECLARED", [d["code"] for d in items])
            self.assertIn("INV", {d["id"] for d in items if d["code"] == "STALE_REFERENCE"})
        self.assertEqual(snapshot(), changed)
        self.assertIn("湿青砖", f.md_text("p12-video"))
        self.assertIn("场头：湿青砖", f.md_text("p11-board"))

        # Recheck only the actual scene references, including the self-file entity link.
        def rebind(obj):
            if isinstance(obj, list):
                for item in obj:
                    rebind(item)
            elif isinstance(obj, dict):
                if obj.get("artifact_id") == scene and obj.get("scope") == previous["scope"]:
                    self.assertEqual(obj["revision"], previous["revision"])
                    obj.update(revision=current["revision"], sha256=current["sha256"])
                for value in obj.values():
                    rebind(value)

        for aid in (scene, "p10-inventory", "p11-board", "p12-wiring"):
            f.rewrite(aid, mutate=lambda obj: rebind(obj["records"]),
                      md_text=f.md_text(aid).replace("湿青砖", "石板"))
        f.rewrite("p12-video", md_text=f.md_text("p12-video").replace("湿青砖", "石板"))
        self.assertEqual(image(), current_prompt)
        self.assertEqual(f.compile_video()["result"]["prompt"], original.replace("湿青砖", "石板"))
        self.assertIn("场头：石板", f.md_text("p11-board"))
        self.assertIn("| 图1 | 渡口茶棚母版", f.md_text("p12-wiring"))
        self.assertIn("账簿上方不触碰", f.md_text("p12-previs"))
        for aid in ("p10-props", "p12-previs"):
            for key in ("path", "record_path"):
                path = f.root / f.artifact(aid)[key]
                self.assertEqual(digest(path), before[path])

        f.rewrite(scene, mutate=lambda obj: obj["records"][1]["locator"].update(block=2))
        with self.assertRaises(ConfigError) as invalid:
            image()
        self.assertEqual(invalid.exception.code, "INVALID_LOCATOR")
        f.rewrite(scene, mutate=locate)

        # An index entry alone cannot replace the registered source.
        source = f.root / f.artifact(scene)["path"]
        content = source.read_bytes()
        source.unlink()
        with self.assertRaises(ConfigError) as missing:
            image()
        self.assertEqual(missing.exception.code, "SOURCE_MISSING")
        self.assertIn("SOURCE_MISSING", str(f.compile_video(1)))
        source.write_bytes(content)
        self.assertEqual(image(), current_prompt)
        self.assertEqual(f.compile_video()["result"]["prompt"], original.replace("湿青砖", "石板"))

    def test_script_impact_keeps_consumed_version_but_queries_current_input(self):
        import test_p12_deliverable_contract as delivery
        from test_p10_resources import impact_versions
        from production_project import context

        f = self.impact_fixture()
        consumed = delivery.script_ref()
        f.rewrite("p10-scenes", mutate=lambda obj: obj["records"][0]["uses"].append(consumed))
        record = f.root / f.artifact("p10-scenes")["record_path"]
        saved = digest(record)
        config = json.loads(f.config.read_bytes())
        config["script_input"]["revision"] = "script-r2"
        f.config.write_text(json.dumps(config), encoding="utf-8")
        f.state["script_input"]["revision"] = "script-r2"
        f.save_state()
        (f.root / "script.md").write_text(delivery.SCRIPT + "雨势变大。", encoding="utf-8")
        script = context(f.config, WORKLINE)["script"]
        current = dict(consumed, revision=script["revision"], sha256=script["sha256"])
        versions = {"变更前": consumed, "当前获准": current}
        records, checks = self.check_impact(f, versions[impact_versions()["剧本"]])
        self.assertIn("SCENE-1", records)
        self.assertNotIn("SCRIPT_SOURCE_VERSION_MISMATCH", [d["code"] for d in checks])
        _, wrong = self.check_impact(f, consumed)
        self.assertIn("SCRIPT_SOURCE_VERSION_MISMATCH", [d["code"] for d in wrong])
        self.assertEqual(digest(record), saved)

    def test_registered_p11_long_shot_window_and_phase_recovery(self):
        import test_p12_deliverable_contract as delivery

        fixture = delivery.P12DeliverableContractTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()

        def compile_window(budget, phases, expected):
            def edit(obj):
                first = obj["records"][0]["data"]["ordered_shots"][0]
                first.update(duration_budget_ms=budget, phase_ids=phases)

            fixture.rewrite("p11-board", mutate=edit)
            board = fixture.root / fixture.artifact("p11-board")["record_path"]
            before = board.read_bytes()
            result = fixture.compile_video(expected)
            self.assertEqual(board.read_bytes(), before)
            return result

        # The first source window is [0, 5000) of one long shot, not its entire budget.
        original = compile_window(60000, ["PH1", "PH2"], 0)
        self.assertEqual(original["result"]["p12_contract"]["shots"], 2)
        short = compile_window(4999, ["PH1", "PH2"], 1)
        self.assertEqual(short["diagnostics"][0]["code"], "P11_SHOT_INTERVAL_MISMATCH")
        missing = compile_window(60000, ["PH1"], 1)
        self.assertIn("P11_PHASE_NOT_FOUND", missing["diagnostics"][0]["message"])
        restored = compile_window(60000, ["PH1", "PH2"], 0)
        self.assertEqual(restored["result"]["prompt"], original["result"]["prompt"])

    def test_archive_lookup_missing_asset_and_original_task_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "production"
            root.mkdir()
            script = base / "user-script.md"
            config = root / "production-project.json"
            state_path = root / "production-state.json"
            script.write_text(
                "第一场：驿站客堂。驿卒递上一封封缄信。女主角接过信件，拆开看完，抬头说：“我知道了。”"
                "店主仍在柜台后；两名巡夜差役进入大堂，旅客短暂停手后继续收拾行李。",
                encoding="utf-8")
            config.write_text(json.dumps({
                "schema_version": 2, "production_project_id": PROJECT, "title": "B04 isolated sample",
                "production_root": ".", "state_file": "production-state.json",
                "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records",
                "scope": {"enabled_phases": ["P10", "P11", "P12"], "workline": WORKLINE},
                "script_input": {"path": str(script), "revision": "script-r1", "external_read_only": True,
                                 "scope": "episode-001"},
                "production_spec": {"format": "prompt"},
            }, ensure_ascii=False), encoding="utf-8")

            # P10: five role levels are separate category files; all prompts are text-only.
            specs = [
                ("P10-assets/line-a/characters/protagonists.md", "p10-protagonists", "CHAR-PROTAG-01",
                 "核心主角｜甲", "成年女子，面部略长，眉形平直，黑发低束，穿靛青交领长衫。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/line-a/characters/recurring-supporting.md", "p10-recurring", "CHAR-RECUR-01",
                 "常驻配角｜店主乙", "成年男子，肩背厚实，方圆脸，短须修整，发髻低束，穿褐色交领布袍。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/line-a/characters/episodic-characters.md", "p10-episodic", "CHAR-EPISODIC-01",
                 "阶段角色｜驿卒丙", "成年男子，身形清瘦，面部略窄，黑发简洁短髻，穿灰褐短打、绑腿与旧布鞋。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/line-a/characters/ensembles.md", "p10-ensembles", "GROUP-PATROL-01",
                 "群像｜巡夜差役", "两名成年巡夜差役，统一深青短袍、皮革腰带与布靴；面貌、身形自然不同。三格群像参考表现服装制式、代表成员及整体密度，不复制同一张脸。"),
                ("P10-assets/line-a/characters/extras.md", "p10-extras", "EXTRA-POOL-01",
                 "群演｜客堂旅客", "客堂背景旅客使用群演池：成年男女混合，灰褐、土黄与暗蓝便服，体态面貌自然多样；只承担背景密度，不建立个人身份母版。"),
                ("P10-assets/line-a/scenes.md", "p10-scenes", "SCENE-INN-01",
                 "场景｜驿站客堂", "架空古代驿站客堂，木梁、夯土地面、灰泥墙。入口在南侧，柜台固定于北墙，三张长桌沿东西排列，中央留通道。木格窗提供白日漫射光，靠窗长桌较亮，柜台区域自然偏暗。无人场景。"),
                ("P10-assets/line-a/props.md", "p10-props", "PROP-OTHER-01",
                 "道具｜柜台木算盘", "一只木制算盘，木框完整，算珠排列整齐，边角有使用磨痕；单体居中，浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/line-a/style.md", "p10-style", "STYLE-INN-01",
                 "风格｜测试项目明确选定真人写实", "真人写实成像；架空古代衣料、木石与纸张材质自然可信；灰褐、靛青、暗木色为主；人物板均匀中性照明，场景光源来自真实窗户；不使用无来源轮廓光或现代物件。"),
            ]
            artifacts, rows = [], {}
            for relative, artifact_id, ident, heading, prompt in specs:
                filename=relative.split("line-a/",1)[1]
                cat=Path(filename).stem
                if cat=="style":
                    row=rec(ident,"style",{"style_ref":{},"slot_decisions":[]})
                    kind="style_baseline"
                else:
                    row=rec(ident,"asset",{"asset_id":ident,"category":cat,"template_id":"SCENE-MASTER" if cat=="scenes" else "PROP-1" if cat=="props" else "CHAR-4",
                        "aliases":[heading.split("｜",1)[-1]],"scene_refs":["SC000001"],"reference_roles":[],"source_refs":[]})
                    kind="asset_supplement"
                rows[ident]=row
                artifacts.append(pair(root,"P10",kind,artifact_id,filename,[row],prompt_text={ident:prompt}))
            props_path="P10-assets/line-a/props.md"
            props_v1_sha=digest(root/props_path)
            letter=rec("PROP-LETTER-01","asset",{"asset_id":"PROP-LETTER-01","category":"props","template_id":"PROP-1",
                "aliases":["封缄信","信件"],"scene_refs":["SC000001"],"reference_roles":[],"source_refs":[]})
            staging=base/"staging";staging.mkdir()
            props_v2=pair(staging,"P10","asset_supplement","p10-props","props.md",[rows["PROP-OTHER-01"],letter],
                revision="r2",prompt_text={"PROP-OTHER-01":specs[6][4],"PROP-LETTER-01":"米白厚纸信，暗红火漆。"})
            props_v2_sha=props_v2["sha256"]

            p10_refs = [
                ref(root, "p10-protagonists", "r1", specs[0][0], "CHAR-PROTAG-01"),
                ref(root, "p10-recurring", "r1", specs[1][0], "CHAR-RECUR-01"),
                ref(root, "p10-episodic", "r1", specs[2][0], "CHAR-EPISODIC-01"),
                ref(root, "p10-ensembles", "r1", specs[3][0], "GROUP-PATROL-01"),
                ref(root, "p10-extras", "r1", specs[4][0], "EXTRA-POOL-01"),
                ref(root, "p10-scenes", "r1", specs[5][0], "SCENE-INN-01"),
                ref(root, "p10-style", "r1", specs[7][0], "STYLE-INN-01"),
                {"scope": {"project": PROJECT, "workline": WORKLINE},
                 "artifact_id": "p10-props", "revision": "r2",
                 "sha256": props_v2_sha, "record_id": "PROP-LETTER-01"},
            ]
            board_row = {
                "id": "SB-001", "kind": "storyboard", "schema_version": 1,
                "scope": {"project": PROJECT, "workline": WORKLINE}, "uses": p10_refs,
                "scenes": [{"id": "SC000001", "asset_ref": "SCENE-INN-01"}],
                "beats": [{"id": "BEAT-01", "scene_ref": "SC000001",
                           "narrative_function": "驿卒递信，主角接信并回应"}],
                "shots": [
                    {"id": "SC000001-SH0001", "scene_ref": "SC000001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "入口朝柜台", "distance": "全景"},
                     "action": "驿卒沿中央通道走向主角。"},
                    {"id": "SC000001-SH0002", "scene_ref": "SC000001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "西侧朝东", "distance": "中景"},
                     "action": "驿卒递信，主角右手接稳后驿卒松手。"},
                    {"id": "SC000001-SH0003", "scene_ref": "SC000001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "主角斜前方", "distance": "近景"},
                     "action": "主角拆信阅读，抬头说“我知道了。”"},
                ],
                "state_events": [{"id": "STATE-01", "entity": "PROP-LETTER-01",
                                  "from": "驿卒持有", "event": "主角右手接稳后驿卒松手",
                                  "to": "主角持有"}],
                "panels": [],
            }
            board_prose = (
                "# 第01集｜P11文字分镜\n\n"
                "## 空间基准\n入口在南侧，柜台在北墙，中央通道连接入口与柜台；主角在中央长桌东侧，店主在柜台后。\n\n"
                "## 逐镜分镜\nSC000001-SH0001：全景建立入口、中央通道、主角、店主及背景旅客。固定机位。\n"
                "SC000001-SH0002：中景，机位在空间西侧朝东。驿卒递出信件，主角右手接稳后驿卒松手。\n"
                "SC000001-SH0003：近景，主角拆信阅读，抬眼平静说：“我知道了。”两名差役进入后景，旅客短暂停手后继续整理行李。\n\n"
                "## 状态出口\n主角持有封缄信；驿卒双手空出；店主仍在柜台后；差役进入客堂，旅客仍在场。")
            board_data={"scene_id":"SC000001","ordered_shots":[{"shot_id":shot["id"],"duration_budget_ms":[2000,3000,3000][i],
                "phase_ids":[],"locator":{"heading":"SB-001","block":1},"professional_refs":[],"sound_refs":[],
                "camera":{"shot_size":shot["camera"]["distance"],"equivalent_focal_mm":50,"angle":"平视","movement":"固定",
                          "purpose":shot["action"],"world_direction":shot["camera"]["world_direction"]}} for i,shot in enumerate(board_row["shots"])],
                "entry_state":{},"state_events":[],"exit_state":{},"style_ref":p10_refs[6],
                "white_block_check":{"required":False,"trigger_codes":[],"evidence_locator":"SB-001"}}
            board_record=rec("SB-001","storyboard",board_data);board_record["uses"]=p10_refs
            board_artifact=pair(root,"P11","storyboard","p11-board","SC000001.md",[board_record],
                prompt_text={"SB-001":board_prose})
            artifacts.append(board_artifact)
            board_path=root/board_artifact["path"]
            board_ref=ref(root,"p11-board","r1",board_artifact["path"],"SB-001")
            def canonical(artifact,revision,ident):
                return {"scope":{"project":PROJECT,"workline":WORKLINE},"artifact_id":artifact,"revision":revision,"record_id":ident}
            plan_ref=canonical("wiring","r1","WIRING")
            artifacts.append(pair(root,"P12","reference_plan","wiring","EP0001-wiring.md",[rec("WIRING","reference_plan",{
                "segment_ref":canonical("p12-segments","r1","SEG000001"),"reference_plan":[],"reference_bindings":[]})]))
            spans=[];start=0
            for i,shot in enumerate(board_data["ordered_shots"]):
                duration=shot["duration_budget_ms"]
                spans.append({"span_id":"S"+str(i+1),"shot_ref":shot["shot_id"],"source_domain":"shot:"+shot["shot_id"],
                    "source_interval":{"domain":"shot:"+shot["shot_id"],"start_ms":0,"end_ms":duration},
                    "local_interval":{"domain":"segment","start_ms":start,"end_ms":start+duration},"phase_refs":[]})
                start+=duration
            segment_row=rec("SEG000001","generation_segment",{"model_key":"seedance25","planned_generation_duration_ms":8000,
                "entry_state_ref":board_ref,"exit_state_ref":board_ref,"reference_plan_ref":plan_ref,"ordered_spans":spans,
                "sound_refs":[],"style_ref":p10_refs[6],"voice_refs":[],"shot_map":[],
                "white_block_checks":[{"scene_id":"SC000001","entry_span_id":"S1","trigger_codes":[],"required":False,"entry_white_ref":None}]})
            segment_row["uses"]=p10_refs+[board_ref]
            video_prose = (
                "# 第01集｜P12视频提示词\n\n"
                "## 管理头（不投喂）\n原任务ID：N2D-P12-T03；生成段ID：SEG000001；来源：SB-001/SC000001-SH0001—SC000001-SH0003。\n"
                "待解决：封缄信资产缺失；回退任务：N2D-P10-T04/PROP-LETTER-01；恢复位置：本文件SEG000001。\n\n"
                "## 七段式正文（独立复制投喂）\n"
                "【画幅风格】9:16竖幅，真人写实，灰褐与靛青色彩，人物、木材和纸张保持自然材质。\n\n"
                "【场景资产】沿用SCENE-INN-01固定布局；计划引用PROP-LETTER-01控制同一封信的纸张与火漆外观，尚未实际挂载。\n\n"
                "【核心人物】CHAR-PROTAG-01为主角，CHAR-RECUR-01为柜台后的店主，CHAR-EPISODIC-01为驿卒；GROUP-PATROL-01为两名差役，EXTRA-POOL-01仅作背景旅客。\n\n"
                "【站位声明】00:00主角在中央长桌东侧，店主在北墙柜台后，驿卒位于南侧入口；差役尚在入口外，旅客位于后景长桌旁。\n\n"
                "【时间轴分镜】00:00–00:02：全景固定机位，驿卒沿中央通道走向主角。00:02–00:05：切至中景，驿卒将同一封信递向主角右手，主角接稳后驿卒松手，纸张轻响同步。00:05–00:08：切至主角斜前方近景，主角拆信阅读，抬眼平静说“我知道了。”两名差役进入后景，不遮挡主角。\n\n"
                "【音效】客堂轻微人声底噪、脚步声与纸张摩擦声；无配乐。\n\n"
                "【强制禁止项】不得复制或改变封缄信实例，不得让信件在交接后回到驿卒手中；不改变入口、柜台和中央通道关系；不增加对白或人物。")
            video_artifact=pair(root,"P12","generation_segments","p12-segments","EP0001-video.md",[segment_row],
                prompt_text={"SEG000001":video_prose})
            artifacts.append(video_artifact)
            video_path=root/video_artifact["path"]

            state_path.write_text(json.dumps({
                "schema_version": 2, "production_project_id": PROJECT,
                "script_input": {"path": str(script), "revision": "script-r1", "read_only": True},
                "phases": [{"phase": phase, "lifecycle": "pending", "review_status": "not_started"}
                           for phase in ("P10", "P11", "P12")],
                "current_phase": "P12", "current_task": "N2D-P12-T03",
                "workline": WORKLINE, "range": "episode-001", "status": "in_progress",
                "open_questions": [], "artifacts": artifacts,
            }, ensure_ascii=False), encoding="utf-8")

            script_before = script.read_bytes()
            config_before = config.read_bytes()
            # The five category paths and configured P10/P11/P12 roots are actually present.
            for relative, *_ in specs:
                self.assertTrue((root / relative).is_file(), relative)
            self.assertTrue(board_path.is_file())
            self.assertTrue(video_path.is_file())

            def query(kind, ident):
                return self.cli("project", "query", "--config", config, "--workline", WORKLINE,
                                "--kind", kind, "--id", ident)

            char = query("asset", "CHAR-PROTAG-01")
            self.assertIn(char.returncode, (0, 2), char.stdout + char.stderr)
            self.assertEqual(json.loads(char.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P10-assets/line-a/characters/protagonists.md")
            board = query("storyboard", "SB-001")
            self.assertIn(board.returncode, (0, 2), board.stdout + board.stderr)
            self.assertEqual(json.loads(board.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P11-storyboards/line-a/SC000001.md")
            video_body = video_path.read_text(encoding="utf-8").split("<!-- N2D-RECORD:", 1)[0]
            for section in ("【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
                            "【时间轴分镜】", "【音效】", "【强制禁止项】"):
                self.assertIn(section, video_body)
            self.assertNotIn("N2D-RECORD", video_body)
            segment = query("generation_segment", "SEG000001")
            self.assertIn(segment.returncode, (0, 2), segment.stdout + segment.stderr)
            self.assertEqual(json.loads(segment.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P12-video-prompts/line-a/EP0001-video.md")

            missing = query("asset", "PROP-LETTER-01")
            self.assertEqual(missing.returncode, 2, missing.stdout + missing.stderr)
            self.assertIn("NO_INDEXED_MATCH",
                          [d["code"] for d in json.loads(missing.stdout)["result"]["diagnostics"]])

            # P10-T04 is the correct repair task and loads the prop-specific method/template.
            sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
            from production_resources import task
            p10 = task("N2D-P10-T04", context={
                "scene_master": False, "scene_five": False, "prop_single": True,
                "prop_four": False, "empty_white": False, "standing_white": False, "scene_design": False,
                "prop_design": True, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "complex_space": False, "derivative_variants": False,
            })
            p10_ids = {r["id"] for r in p10["resources"]}
            self.assertIn("n2d-p10-m05", p10_ids)
            self.assertIn("n2d-p10-tpl-prop-1", p10_ids)

            # Add the new prop to its fixed category file; update the registered revision only.
            board_before_p10_repair = board_path.read_bytes()
            video_before_p10_repair = video_path.read_bytes()
            import shutil
            state = json.loads(state_path.read_text(encoding="utf-8"))
            for item in state["artifacts"]:
                if item["artifact_id"]=="p10-props":
                    item.update(props_v2)
                    for key in ("path","record_path"):
                        shutil.copyfile(staging/props_v2[key],root/props_v2[key])
            state_path.write_text(json.dumps(state,ensure_ascii=False),encoding="utf-8")
            found = query("asset", "PROP-LETTER-01")
            self.assertEqual(found.returncode, 0, found.stdout + found.stderr)
            self.assertEqual(json.loads(found.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P10-assets/line-a/props.md")
            self.assertEqual(board_path.read_bytes(), board_before_p10_repair)
            self.assertEqual(video_path.read_bytes(), video_before_p10_repair)
            self.assertIn("回退任务：N2D-P10-T04/PROP-LETTER-01", video_path.read_text(encoding="utf-8"))

            # Existing project affected reports the P11 and P12 consumers of the repaired asset.
            from test_p10_resources import impact_versions
            baseline = {"变更前": ("r1", props_v1_sha), "当前获准": ("r2", props_v2_sha)}
            revision, source_sha = baseline[impact_versions()["普通资产"]]
            change = root / "change-p10.json"
            change.write_text(json.dumps({
                "scope": {"project": PROJECT, "workline": WORKLINE},
                "artifact_id": "p10-props", "revision": revision,
                "sha256": source_sha, "record_id": "PROP-LETTER-01",
            }), encoding="utf-8")
            affected = self.cli("project", "affected", "--config", config,
                                "--workline", WORKLINE, "--input", change)
            self.assertEqual(affected.returncode, 2, affected.stdout + affected.stderr)
            affected_ids = {r["id"] for r in json.loads(affected.stdout)["result"]["records"]}
            self.assertTrue({"PROP-LETTER-01", "SB-001", "SEG000001"} <= affected_ids)

            # A camera-projection problem now performs a real P12 -> P11 -> P12
            # state transition through the project recovery entry points.
            board_v1 = board_path.read_bytes()
            p10_snapshot = {relative: (root / relative).read_bytes() for relative, *_ in specs}
            handoff_request = {
                "original_task": "N2D-P12-T03",
                "segment_id": "SEG000001",
                "source_task": "N2D-P11-T03",
                "upstream_authorized": False,
                "source_record": "SC000001-SH0002",
                "completed_boundary": "SC000001-SH0001",
                "question": "SC000001-SH0002 camera projection conflicts with the established room axis.",
                "return_condition": "P11 camera correction is complete, its registered revision changed, "
                                    "and project affected confirms SEG000001 for review.",
                "p11_task_context": {
                    "real_action": False, "martial_action": False,
                    "fantasy_action": False, "style_fit": False,
                },
                "specialist_task": "N2D-P11-CAM-T02",
                "specialist_task_context": {
                    "camera_geometry": True, "cross_professional_review": True,
                },
                "p12_task_context": {"model_adapter": "seedance25"},
            }
            handoff_input = base / "p11-handoff.json"
            handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
            unauthorized = self.cli("project", "handoff", "--config", config,
                                    "--workline", WORKLINE, "--input", handoff_input)
            self.assertEqual(unauthorized.returncode, 1, unauthorized.stdout + unauthorized.stderr)
            self.assertIn("UPSTREAM_AUTHORIZATION_REQUIRED", unauthorized.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P12-T03")
            self.assertEqual(state["open_questions"], [])
            handoff_request["upstream_authorized"] = True
            original_context = handoff_request["specialist_task_context"]
            before = state_path.read_bytes()
            for context, code in (
                ({"camera_geometry": True, "cross_professional_review": "true"}, "INVALID_CONTEXT"),
                ({"camera_geometry": True, "cross_professional_review": 1}, "INVALID_CONTEXT"),
            ):
                handoff_request["specialist_task_context"] = context
                handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
                rejected = self.cli("project", "handoff", "--config", config,
                                    "--workline", WORKLINE, "--input", handoff_input)
                self.assertEqual(rejected.returncode, 2 if code == "NEEDS_DECISION" else 1,
                                 rejected.stdout + rejected.stderr)
                self.assertIn(code, rejected.stdout)
                self.assertEqual(state_path.read_bytes(), before)
            handoff_request["specialist_task_context"] = original_context
            handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
            handed = self.cli("project", "handoff", "--config", config,
                              "--workline", WORKLINE, "--input", handoff_input)
            self.assertEqual(handed.returncode, 0, handed.stdout + handed.stderr)
            handoff_result = json.loads(handed.stdout)["result"]
            recovery = handoff_result["recovery"]
            self.assertEqual(handoff_result["active_task"],
                             {"phase": "P11", "task": "N2D-P11-T03"})
            assembled = handoff_result["assembled_resources"]
            self.assertIn("n2d-p11-t03", assembled["N2D-P11-T03"])
            self.assertIn("n2d-p11-cam-t02", assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p11-cam-m02", assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p11-professional-review-contract",
                          assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p12-m05", assembled["N2D-P12-T03"])
            self.assertEqual(recovery["completed_boundary"], "SC000001-SH0001")
            self.assertEqual(recovery["source_record"], "SC000001-SH0002")
            self.assertEqual(recovery["path"], "P12-video-prompts/line-a/EP0001-video.md")
            self.assertEqual(recovery["segment_id"], "SEG000001")
            self.assertEqual(recovery["source_revision"], "r1")
            self.assertEqual(root / recovery["path"], video_path)

            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_phase"], "P11")
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertEqual(state["status"], "in_progress")
            self.assertEqual(len(_recovery_entries := [
                json.loads(value) for value in state["open_questions"]
                if isinstance(value, str) and value.startswith("{")
                and json.loads(value).get("kind") == "p11_task_recovery"
            ]), 1)
            self.assertEqual(_recovery_entries[0], recovery)
            persisted_recovery = state["open_questions"][0]
            # Ordinary full-state writes cannot erase the exact P12 recovery.
            protected_snapshot = state_path.read_bytes()
            overwrite = base / "unsafe-state.json"
            for change in ({"open_questions": []}, {"current_task": "N2D-P11-CAM-T02"}):
                overwrite.write_text(json.dumps(dict(state, **change)), encoding="utf-8")
                denied = self.cli("update-state", "--config", config, "--input", overwrite, "--apply")
                self.assertEqual(denied.returncode, 1, denied.stdout + denied.stderr)
                self.assertIn("MANAGED_TASK_TRANSITION_REQUIRED", denied.stdout)
                self.assertEqual(state_path.read_bytes(), protected_snapshot)
            reused = self.cli("update-state", "--config", config, "--input", handoff_input,
                              "--horizontal-action", "start", "--apply")
            self.assertEqual(reused.returncode, 1, reused.stdout + reused.stderr)
            self.assertIn("RECOVERY_ALREADY_PENDING", reused.stdout)
            self.assertEqual(state_path.read_bytes(), protected_snapshot)

            # A premature resume must fail without changing the active P11 task or recovery context.
            premature = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                 "--id", recovery["recovery_id"], "--upstream-complete",
                                 "--impact-reviewed")
            self.assertEqual(premature.returncode, 1, premature.stdout + premature.stderr)
            self.assertIn("UPSTREAM_NOT_REVISED", premature.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertIn(persisted_recovery, state["open_questions"])

            # Simulate the authorized P11 camera correction in the isolated fixture only.
            board_v2_prose = board_prose.replace(
                "机位在空间西侧朝东。", "机位在主角斜前方，保持入口至柜台主轴。")
            board_v2=deepcopy(board_record)
            board_v2["data"]["ordered_shots"][1]["camera"]["world_direction"]="主角斜前方"
            updated_board=pair(staging,"P11","storyboard","p11-board","SC000001.md",[board_v2],
                revision="r2",prompt_text={"SB-001":board_v2_prose})
            state=json.loads(state_path.read_text())
            for item in state["artifacts"]:
                if item["artifact_id"]=="p11-board":
                    item.update(updated_board)
            publish_input=base/"publish-board.json"
            publish_input.write_text(json.dumps(state))
            publication=self.cli("update-state","--config",config,"--input",publish_input,"--staging-dir",staging,"--apply")
            self.assertEqual(publication.returncode,0,publication.stdout+publication.stderr)
            for relative, contents in p10_snapshot.items():
                self.assertEqual((root / relative).read_bytes(), contents)

            change_p11 = root / "change-p11.json"
            change_p11.write_text(json.dumps({
                "scope": {"project": PROJECT, "workline": WORKLINE},
                "artifact_id": "p11-board", "revision": "r1",
                "sha256": hashlib.sha256(board_v1).hexdigest(), "record_id": "SB-001",
            }), encoding="utf-8")
            affected_p11 = self.cli("project", "affected", "--config", config,
                                    "--workline", WORKLINE, "--input", change_p11)
            self.assertEqual(affected_p11.returncode, 2, affected_p11.stdout + affected_p11.stderr)
            affected_payload = json.loads(affected_p11.stdout)
            self.assertEqual(affected_payload["status"], "PARTIAL")
            affected_codes = {item["code"] for item in affected_payload["diagnostics"]}
            self.assertLessEqual(affected_codes, {
                "STALE_REFERENCE", "DEPENDENCY_COVERAGE_UNVERIFIED", "SELECTOR_SCOPE_DECLARED"})
            p11_affected = {row["id"] for row in affected_payload["result"]["records"]}
            self.assertTrue({"SB-001", "SEG000001"} <= p11_affected)

            # A completed source revision is not enough without explicit P11 completion.
            uncompleted = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                   "--id", recovery["recovery_id"], "--impact-reviewed")
            self.assertEqual(uncompleted.returncode, 1, uncompleted.stdout + uncompleted.stderr)
            self.assertIn("UPSTREAM_COMPLETION_REQUIRED", uncompleted.stdout)

            # Completion attestation alone is insufficient without impact-review acknowledgement.
            unreviewed = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete")
            self.assertEqual(unreviewed.returncode, 1, unreviewed.stdout + unreviewed.stderr)
            self.assertIn("IMPACT_REVIEW_REQUIRED", unreviewed.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertIn(persisted_recovery, state["open_questions"])

            # A wrong active P11 task must not consume the recovery record.
            state["current_task"] = "N2D-P11-T02"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            wrong_task = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete",
                                  "--impact-reviewed")
            self.assertEqual(wrong_task.returncode, 1, wrong_task.stdout + wrong_task.stderr)
            self.assertIn("ACTIVE_TASK_MISMATCH", wrong_task.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T02")
            state["current_task"] = "N2D-P11-T03"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

            # Incomplete recovery data is rejected and left intact for inspection.
            broken = dict(recovery)
            broken.pop("completed_boundary")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["open_questions"] = [json.dumps(broken, ensure_ascii=False, sort_keys=True)]
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            incomplete = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete",
                                  "--impact-reviewed")
            self.assertEqual(incomplete.returncode, 1, incomplete.stdout + incomplete.stderr)
            self.assertIn("RECOVERY_CONTEXT_INCOMPLETE", incomplete.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertEqual(len(state["open_questions"]), 1)

            # Restore the exact handoff-generated record, then resume through the real route.
            state["open_questions"] = [persisted_recovery]
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            resumed = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                               "--id", recovery["recovery_id"], "--upstream-complete",
                               "--impact-reviewed")
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            resume_result = json.loads(resumed.stdout)["result"]
            self.assertEqual(resume_result["active_task"],
                             {"phase": "P12", "task": "N2D-P12-T03"})
            self.assertEqual(resume_result["resume_locator"], {
                "path": recovery["path"], "segment_id": "SEG000001",
                "completed_boundary": "SC000001-SH0001"})
            self.assertTrue({"SB-001", "SEG000001"} <= set(resume_result["affected_records"]))
            self.assertIn("n2d-p12-m05", resume_result["assembled_resources"]["N2D-P12-T03"])
            self.assertEqual(resume_result["remaining_open_questions"], 0)

            # Continuing the resumed P12 task updates only the original segment's P11 Ref.
            board_v2_bytes = board_path.read_bytes()
            updated_text=video_prose.replace("原任务ID：N2D-P12-T03；生成段ID：SEG000001；",
                "原任务ID：N2D-P12-T03；生成段ID：SEG000001；恢复源：N2D-P11-T03/SC000001-SH0002；").replace("西侧朝东","主角斜前方")
            updated_segment=deepcopy(segment_row)
            new_ref=ref(root,"p11-board","r2",board_artifact["path"],"SB-001")
            updated_segment["uses"]=[item for item in segment_row["uses"] if item["artifact_id"]!="p11-board"]+[new_ref]
            updated_segment["data"].update(entry_state_ref=new_ref,exit_state_ref=new_ref)
            updated_video=pair(staging,"P12","generation_segments","p12-segments","EP0001-video.md",[updated_segment],
                revision="r2",prompt_text={"SEG000001":updated_text})
            state=json.loads(state_path.read_text())
            for item in state["artifacts"]:
                if item["artifact_id"]=="p12-segments":
                    item.update(updated_video)
            publish_input.write_text(json.dumps(state))
            publication=self.cli("update-state","--config",config,"--input",publish_input,"--staging-dir",staging,"--apply")
            self.assertEqual(publication.returncode,0,publication.stdout+publication.stderr)
            self.assertEqual(board_path.read_bytes(), board_v2_bytes)
            resumed_query = query("generation_segment", "SEG000001")
            self.assertEqual(resumed_query.returncode, 0, resumed_query.stdout + resumed_query.stderr)
            resumed_record = json.loads(resumed_query.stdout)["result"]["records"][0]
            self.assertIn("N2D-P12-T03", video_path.read_text(encoding="utf-8"))
            self.assertIn("恢复源：N2D-P11-T03/SC000001-SH0002", video_path.read_text(encoding="utf-8"))
            self.assertEqual(resumed_record["payload"]["uses"][-1]["revision"], "r2")
            self.assertEqual(resumed_record["payload"]["uses"][-1]["sha256"],
                             hashlib.sha256(board_v2_bytes).hexdigest())
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_phase"], "P12")
            self.assertEqual(state["current_task"], "N2D-P12-T03")
            self.assertEqual(state["status"], "in_progress")
            self.assertEqual(state["open_questions"], [])


            self.assertEqual(script.read_bytes(), script_before)
            self.assertEqual(config.read_bytes(), config_before)
            self.assertFalse((root / "05-screenplay-development").exists())
            self.assertFalse((root / "00-project").exists())
            self.assertNotIn("parts", json.loads(config.read_text(encoding="utf-8")))

            # P13 resource reading is checked; no P13 artifact/archive system is added.
            p13_t03 = task("N2D-P13-T03", context={
                "music_search": False, "original_music_prompt": False})
            p13_t04 = task("N2D-P13-T04", context={"segment_audio": True, "music_cue": False})
            self.assertIn("n2d-p13-m03", {r["id"] for r in p13_t03["resources"]})
            self.assertIn("n2d-p13-m04", {r["id"] for r in p13_t04["resources"]})
            self.assertIn("n2d-p12-m07", {r["id"] for r in p13_t04["resources"]})

            # Full professional resource preflight for the sample task chain P10-P13.
            p10_t05_context = {
                "character_board": "char-4", "group_board": True, "scene_master": True,
                "scene_five": False, "prop_single": True, "prop_four": False,
                "empty_white": False, "standing_white": False, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "scene_design": True, "prop_design": True,
                "complex_space": False, "appearance_variant": False, "derivative_variants": False,
            }
            p12_t04_context = {
                "model_adapter": "seedance25", "model_capacity": True, "segment_boundaries": True,
                "reference_mapping": True,
                "seven_section_body": True, "cross_segment_continuity": True,
                "audio_dialogue_sync": True,
            }
            calls = [
                ("N2D-P10-T01", {"continuity_review": False}, {"n2d-p10-m01"}),
                ("N2D-P10-T02", {}, {"n2d-p10-m09", "n2d-p10-m03", "style-translation"}),
                ("N2D-P10-T03", {"character_board": "char-4", "group_board": True,
                                 "appearance_variant": False},
                 {"n2d-p10-m02", "n2d-p10-m03", "n2d-p10-m06", "n2d-p10-m07",
                  "n2d-p10-m09", "n2d-p10-tpl-char-4", "n2d-p10-tpl-group-3",
                  "style-fit", "style-translation"}),
                ("N2D-P10-T04", {
                    "scene_master": True, "scene_five": False, "prop_single": True,
                    "prop_four": False, "empty_white": False, "standing_white": False, "scene_design": True,
                    "prop_design": True, "static_vfx": False, "continuity_review": False,
                    "state_variant": False, "complex_space": False, "derivative_variants": False,
                }, {"n2d-p10-m03", "n2d-p10-m04", "n2d-p10-m05", "n2d-p10-m07",
                    "n2d-p10-m09", "n2d-p10-tpl-scene-master", "n2d-p10-tpl-prop-1",
                    "style-fit", "style-translation"}),
                ("N2D-P10-T05", p10_t05_context,
                 {"n2d-p10-m02", "n2d-p10-m03", "n2d-p10-m04", "n2d-p10-m05",
                  "n2d-p10-m06", "n2d-p10-m07", "n2d-p10-m09", "n2d-p10-tpl-char-4",
                  "n2d-p10-tpl-group-3", "n2d-p10-tpl-scene-master", "n2d-p10-tpl-prop-1",
                  "style-translation"}),
                ("N2D-P11-T01", {}, {"n2d-p11-m01", "n2d-p10-m01", "n2d-p10-m09"}),
                ("N2D-P11-T02", {"complex_space": False},
                 {"n2d-p11-block-t01", "n2d-p11-act-t01", "n2d-p11-m07", "n2d-p10-m04", "n2d-p10-m06"}),
                ("N2D-P11-T03", {"real_action": False, "martial_action": False, "fantasy_action": False, "style_fit": False},
                 {"n2d-p11-cam-t01", "style-translation"}),
                ("N2D-P11-T04", {"storyboard_artifact": False},
                 {"n2d-p11-m07", "style-translation"}),
                ("N2D-P11-T05", {}, {"n2d-p11-m09", "style-translation"}),
                ("N2D-P12-T01", {"model_adapter": "seedance25"}, {"n2d-p12-m01", "n2d-p12-m02"}),
                ("N2D-P12-T02", {"model_adapter": "seedance25"},
                 {"n2d-p12-m01", "n2d-p12-m03", "style-translation"}),
                ("N2D-P12-T03", {"model_adapter": "seedance25"},
                 {"n2d-p12-m01", "n2d-p12-m05", "n2d-p12-m06", "n2d-p12-m07", "style-translation"}),
                ("N2D-P12-T04", p12_t04_context,
                 {"n2d-p12-m01", "n2d-p12-m02", "n2d-p12-m03", "n2d-p12-m05",
                  "n2d-p12-m06", "n2d-p12-m07", "n2d-p12-m08", "style-translation"}),
                ("N2D-P12-T05", {"model_adapter": "seedance25"},
                 {"n2d-p12-m01", "n2d-p12-m05", "n2d-p12-m08", "style-translation"}),
                ("N2D-P13-T01", {}, {"n2d-p13-m01"}),
                ("N2D-P13-T02", {}, {"n2d-p13-m02"}),
                ("N2D-P13-T03", {"music_search": False,
                                 "original_music_prompt": False}, {"n2d-p13-m03"}),
                ("N2D-P13-T04", {"segment_audio": True, "music_cue": False},
                 {"n2d-p13-m04", "n2d-p12-m07"}),
            ]
            for task_id, context, expected in calls:
                with self.subTest(task=task_id):
                    loaded = {r["id"]: r["content"] for r in task(task_id, context=context)["resources"]}
                    self.assertTrue(expected <= loaded.keys(), task_id)
                    for resource_id in expected:
                        self.assertGreater(len(loaded[resource_id].strip()), 50, resource_id)


if __name__ == "__main__":
    unittest.main()

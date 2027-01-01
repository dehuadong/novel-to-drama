import shutil
if __package__:
    from .test_screenplay_publication import Project, PACKAGE, B
else:
    from test_screenplay_publication import Project, PACKAGE, B


class Independent(Project):
    def test_eight_entry_points_without_siblings(self):
        package = self.project / "独立安装" / "screenplay-engine"
        shutil.copytree(PACKAGE, package)
        self.cli = package / "scripts/screenplay.py"
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        for task in ("source", "external", "character", "story", "plan", "write", "review", "publish"):
            self.assertIn("N2D-ENTRY-SCREENPLAY-" + task.upper(), entry)
            result = self.call("assemble", task=task, idea="守门人从不收钱", episode="standalone")
            self.assertIn(task, result["methods"])
        self.assertEqual(set(self.call("assemble", task="revision", idea="修复交钥匙")["methods"]),
                         {"revision", "write", "dialogue", "shootability"})
        for task, file in (("review", "roundtable"), ("revision", "revision"), ("publish", "delivery")):
            path = package / "references" / (file + ".md")
            clean = self.call("assemble", task=task, idea="独立委托")
            self.assertEqual(clean["methods"][task], path.read_text(encoding="utf-8"))
            path.unlink()
            self.call("assemble", 2, task=task, idea="独立委托")
            self.call("assemble", task="source", idea="可继续")
            shutil.copyfile(PACKAGE / "references" / path.name, path)
            self.assertEqual(self.call("assemble", task=task, idea="独立委托"), clean)
        self.publish({B: self.source("第二集\n守门人放行。")})
        picked = self.call("resolve", select=[B])["units"][0]
        (self.root / "定稿/当前.json").unlink()
        self.call("recover", apply=True)
        after = self.call("resolve", select=[B])["units"][0]
        self.assertEqual(after, picked)
        data = self.call("assemble", task="write", episode=3, idea="回收承诺",
                         previous=dict(sources=[dict(text=after["text"])], sha256=after["sha256"]))
        self.assertEqual(data["previous"]["text"], picked["text"])

    def install(self):
        package = self.project / "仅编剧"
        shutil.copytree(PACKAGE, package)
        self.cli = package / "scripts/screenplay.py"
        return package / "references"

    def test_pipeline_and_direct_analysis_missing_then_restored(self):
        refs = self.install()
        path = refs / "six-stage-pipeline.md"
        text = path.read_text(encoding="utf-8")
        request = dict(task="source", idea="整剧逐步写，深海站仅余一份氧气", pipeline=True)
        clean = self.call("assemble", **request)
        self.assertEqual(clean["pipeline"], text)
        path.unlink()
        missing = self.call("assemble", 2, **request)
        self.assertIn(path.name, str(missing["diagnostics"]))
        self.assertEqual(missing["diagnostics"][0]["requirement_source"], "references/" + path.name)
        self.assertEqual(missing["methods"], clean["methods"])
        self.assertNotIn("pipeline", missing)
        local = self.call("assemble", task="source", idea="只研究倒叙机制")
        self.assertNotIn("pipeline", local)
        self.assertEqual(local["methods"], clean["methods"])
        for stage in "①②③④⑤⑥":
            with self.subTest(stage=stage):
                path.write_text(text.replace("## 阶段" + stage, "## 缺段"), encoding="utf-8")
                self.assertIn("阶段" + stage, str(self.call("assemble", 2, **request)["diagnostics"]))
                path.write_text(text, encoding="utf-8")
                self.assertEqual(self.call("assemble", **request), clean)

    def test_resume_same_question_from_actual_artifacts(self):
        self.install()
        for task, name, scope, prompt in [
            ("character", "来源/材料说明.md", "来源", "A 已选。先确认氧气余量，是否采用此来源？"),
            ("plan", "草稿/全剧/分集规划/v001/分集总表.md", "全剧", "自定义，待答总集数"),
            ("review", "评审/批次/B1/R1/审稿意见.md", "B1/R1", "接受这版还是一次返修？")
        ]:
            with self.subTest(task=task):
                raw = "上段\n" + prompt + "\n无关段"
                ref = self.put(name, raw)
                ref.update(file="剧本创作/" + name, revision="v001", unit=scope, lines=[2, 2])
                req = dict(task=task, resume=ref, idea="先改动机" if task == "character" else "2")
                out = self.call("assemble", **req)
                self.assertEqual(out["resume"]["text"], prompt)
                self.assertEqual(out["resume"]["unit"], scope)
                self.assertEqual(out["resume"]["origin"]["revision"], "v001")
                self.assertNotIn("全程路由与规则库索引", out["pipeline"])
                self.assertEqual((self.root / name).read_text(encoding="utf-8"), raw)
                self.assertEqual(self.call("assemble", **req), out)
                self.put(name, raw.replace(prompt, "议题已解决"))
                changed = self.call("assemble", 2, **req)
                self.assertNotIn("resume", changed)
                diagnostic, = changed["diagnostics"]
                self.assertIn("原件内容已变", diagnostic["actual"])
                self.assertEqual(diagnostic["limit"], [scope, "v001", ref["sha256"]])
                self.assertEqual(diagnostic["gate_id"], "SCREENPLAY-PIPELINE")
                self.put(name, raw)
                self.assertEqual(self.call("assemble", **req), out)
                for field in ("revision", "unit", "sha256"):
                    self.call("assemble", 2, task=task, resume={k: v for k, v in ref.items() if k != field})
                if task == "review":
                    self.call("assemble", 2, round="B1/R1", **req)

    def test_writer_gets_actual_source_rules_notes_and_adjacent_body(self):
        refs = self.install()
        text = "第一集\n末班车驶过。他仍攥着车票。"
        from hashlib import sha256
        prior = dict(sources=[dict(text=text)], sha256=sha256(text.encode()).hexdigest())
        req = dict(task="write", episode=2, previous=prior, adaptation=True, idea="他追车")
        clean = self.call("assemble", **req)
        self.assertEqual(clean["previous"]["text"], text)
        self.assertEqual(clean["methods"]["source"], (refs / "source-development.md").read_text(encoding="utf-8"))
        pipeline = (refs / "six-stage-pipeline.md").read_text(encoding="utf-8")
        self.assertIn(pipeline[pipeline.index("## 阶段⑤"):pipeline.index("## 全程路由")], clean["pipeline"])
        self.assertTrue(clean["pipeline"].endswith(pipeline[pipeline.index("## 十、"):]))
        prior["sources"][0]["text"] = "第一集\n他已上车。"
        self.assertNotIn("previous", self.call("assemble", 2, **req))
        prior["sources"][0]["text"] = text
        self.assertEqual(self.call("assemble", **req), clean)

    def test_menu_then_custom_count_from_verified_question(self):
        refs = self.install()
        name = "草稿/全剧/分集规划/v1/分集总表.md"
        menu = self.call("assemble", task="plan", idea="逐步规划")["planning"]["question"]

        def resume(question, reply):
            ref = self.put(name, question)
            ref.update(file="剧本创作/" + name, unit="全剧", revision="v1")
            return self.call("assemble", task="plan", reply=reply, resume=ref)["planning"]

        ask = resume(menu, "2")
        self.assertEqual(ask["question"], "请告诉我想制作的总集数，例如：60集")
        for reply in ("60", "2", "1"):
            answer = resume(ask["question"], reply)
            self.assertEqual(answer["user_requested_episode_count"], int(reply))
            self.assertEqual(answer["status"], "NEED_CAPACITY")
        self.assertEqual(list(self.root.rglob("*.md")), [self.root / name])
        path = refs / "episode-planning.md"
        original = path.read_text(encoding="utf-8")
        path.unlink()
        self.call("assemble", 2, task="plan", idea="逐步规划")
        path.write_text(original, encoding="utf-8")
        self.assertEqual(resume(menu, "2"), ask)

    def test_writer_reopens_only_selected_suggestion_and_batch_method(self):
        refs = self.install()
        name = "草稿/分集/EP0001/正文/v001/审读依据.md"
        raw = "1.删开头\n2.把伸手移到拒绝之前\n3.改结局"
        ref = self.put(name, raw)
        ref.update(file="剧本创作/" + name, unit="第一集建议", revision="v001", lines=[2, 2])
        req = dict(task="write", episode=1, resume=ref, reply="采纳第2条")
        clean = self.call("assemble", **req)
        self.assertEqual(clean["resume"]["text"], raw.splitlines()[1])
        self.assertNotIn("planning", clean)
        self.assertNotIn("decisions", clean)
        self.assertEqual(set(clean["methods"]), {"write", "shootability", "dialogue"})
        path = refs / "six-stage-pipeline.md"
        original = path.read_text(encoding="utf-8")
        for title in ("## 阶段⑤", "## 十、"):
            path.write_text(original.replace(title, "## 缺段"), encoding="utf-8")
            self.assertNotIn("pipeline", self.call("assemble", 2, **req))
            path.write_text(original, encoding="utf-8")
            self.assertEqual(self.call("assemble", **req), clean)
        self.put(name, raw.replace("伸手", "死亡"))
        self.assertNotIn("resume", self.call("assemble", 2, **req))
        self.put(name, raw)
        self.assertEqual(self.call("assemble", **req), clean)

    def test_cold_reader_gets_only_assigned_brief_and_whole_script(self):
        refs = self.install()
        text = "第二集\nSC01 内\n她推回印泥。\n门闩落下。\n她转身撕了契书。"
        item = dict(self.put("草稿/分集/EP0002/正文/v001/剧本.md", text), version="v001")
        args = dict(task="review", round="B0001/R001", select=[B])
        self.call("freeze", items={B: item}, apply=True, **args)
        request = dict(args, pipeline=True, idea="作者解释", report={"total": 98})
        roles = ("故事主编", "商业主编", "核心观众", "新观众", "连看观众")
        for role in roles:
            out = self.call("assemble", seat=role, **request)
            self.assertEqual(out["bodies"], {B: text})
            self.assertEqual([r for r in roles if r in out["brief"]], [role])
            self.assertEqual(set(out), {"bodies", "seat", "brief", "instructions", "diagnostics", "mechanical"})
            self.assertNotIn("作者解释", str(out))
            self.assertNotIn("98", str(out))
        self.call("assemble", 2, seat="主笔", **request)
        path = refs / "roundtable.md"
        full = path.read_text(encoding="utf-8")
        path.write_text(full.replace("### EDITOR-01", "### 缺席"), encoding="utf-8")
        self.call("assemble", 2, seat=role, **request)
        path.write_text(full, encoding="utf-8")
        self.assertEqual(self.call("assemble", seat=role, **request), out)
        writing = refs / "script-writing.md"
        original = writing.read_text(encoding="utf-8")
        host = self.call("assemble", **args)
        self.assertIn("UNPAID_COST", host["recheck"])
        self.assertIn("full_series_readthrough", host["recheck"])
        writing.write_text(original.replace("### METADATA_STRIPPED_READ", "### 缺失"), encoding="utf-8")
        self.call("assemble", 2, **args)
        self.assertEqual(self.call("assemble", seat=role, **request), out)
        writing.write_text(original, encoding="utf-8")
        self.assertEqual(self.call("assemble", **args), host)

    def test_revision_reads_batch_and_protection_before_old_review(self):
        if __package__:
            from .test_screenplay_revision import cycle, OLD, LOCK, A, NEW, draft, evidence
            from .test_screenplay_publication import digest
        else:
            from test_screenplay_revision import cycle, OLD, LOCK, A, NEW, draft, evidence
            from test_screenplay_publication import digest
        refs = self.install()
        grant = cycle(self)
        card = "第二集\n乙取回账簿。"
        batch = dict(total=2, drafts=[dict(sources=[dict(text=OLD, unit="1")], sha256=digest(OLD))],
                     next_card=dict(sources=[dict(text=card)], sha256=digest(card)))
        args = dict(task="revision", episode=1, batch=batch, sources=[dict(text="摸到封底才知真伪。")], **grant)
        clean = self.call("assemble", **args)
        self.assertEqual(clean["readthrough"][0]["text"], OLD)
        self.assertEqual(clean["before"], {A: OLD})
        self.assertEqual(clean["next_card"]["text"], card)
        self.assertEqual(clean["protect"], {A: [LOCK]})
        self.assertNotIn("review_last", clean)
        self.assertEqual(set(clean["methods"]), {"revision", "write", "dialogue", "shootability"})
        self.assertEqual(clean["methods"]["revision"], (refs / "revision.md").read_text(encoding="utf-8"))
        review = self.root / "评审/批次/B0001/R001/审稿意见.md"
        original = review.read_bytes()
        review.unlink()
        self.assertEqual(self.call("assemble", **args), clean)
        self.call("assemble", 2, review_last=True, **args)
        review.write_bytes(original)
        self.assertEqual(self.call("assemble", review_last=True, **args)["review_last"], original.decode())
        batch["drafts"][0] = dict(sources=[dict(text=NEW, unit="1")], sha256=digest(NEW))
        self.call("assemble", 2, **args)
        items = {A: draft(self, A, NEW, "v002")}
        self.call("revise", apply=True, items=items, **grant, **evidence(self, items))
        self.call("freeze", task="review", select=[A], round="B0001/R002", items=items, apply=True)
        cold = self.call("assemble", task="review", seat="新观众", select=[A], round="B0001/R002")
        self.assertEqual(cold["bodies"], {A: NEW})
        self.assertNotIn("review_last", cold)

    def test_read_old_detached_script_then_resume_only_selected_text(self):
        self.install()
        old = "第二集\nSC01 夜\n甲递给乙钥匙。"
        item = self.source(old, "v002", exportable=True, provides={"钥匙": "乙"})
        self.publish({B: item})
        rev = self.call("resolve", select=[B])["export_revision"]
        self.call("export", bundle="F0001", select=[B], apply=True,
                  decision=self.proof("单集", [B], "允许", "导出", rev))
        external = self.project / "指定旧版"
        shutil.copytree(self.root / "交付/F0001", external)
        new = old.replace("递给乙", "收回")
        self.publish({B: self.source(new, "v003", provides={"钥匙": "甲"})}, "换稿")
        (self.root / "定稿/当前.json").unlink()
        self.call("recover", apply=True)
        unit = self.call("resolve", select=[B], rolling=True)["units"][0]
        self.assertEqual(unit["rolling"]["provides"], {"钥匙": "甲"})
        req = dict(task="write", episode=3, idea="开门",
                   previous=dict(sources=[dict(text=new)], sha256=unit["sha256"]))
        self.call("assemble", 2, **dict(req, previous=unit["rolling"]))
        self.assertEqual(self.call("assemble", **req)["previous"]["text"], new)
        shutil.rmtree(self.root)
        shutil.rmtree(self.cli.parents[1])
        import json
        manifest = json.loads((external / "内容清单.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["items"][B]["version"], "v002")
        self.assertEqual((external / (B + ".md")).read_text(encoding="utf-8"), old)

import re
import runpy
import json
import shutil
import subprocess
import sys


if __package__:
    from .test_screenplay_publication import Project, PACKAGE, A, B, C, digest
else:
    from test_screenplay_publication import Project, PACKAGE, A, B, C, digest


class Independent(Project):
    def test_eight_entry_points_without_siblings(self):
        package = self.project / "独立安装" / "screenplay-engine"
        shutil.copytree(PACKAGE, package)
        self.cli = package / "scripts/screenplay.py"
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        for task in ("source", "external", "character", "story", "plan", "write", "review", "publish"):
            result = self.call("assemble", task=task, idea="守门人从不收钱", episode="standalone")
            self.assertIn(task, result["methods"])
            if task in ("publish", "external"):
                self.assertNotIn("gates", result)
            if task == "write":
                whole = (package / "references/screenplay-gate-engine.md").read_text(encoding="utf-8")
                self.assertEqual(result["gates"], whole)
                self.assertEqual(self.call("assemble", task="revision", idea="改台词")["gates"], whole)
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
            ("plan", "来源/材料说明.md", "全剧", "自定义，待答总集数"),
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
        self.assertIn(pipeline[pipeline.index("## 阶段⑤"):pipeline.index("## 全链禁止越界")], clean["pipeline"])
        self.assertTrue(clean["pipeline"].endswith(pipeline[pipeline.index("## 反捧杀原则与创作笔记"):]))
        prior["sources"][0]["text"] = "第一集\n他已上车。"
        self.assertNotIn("previous", self.call("assemble", 2, **req))
        prior["sources"][0]["text"] = text
        self.assertEqual(self.call("assemble", **req), clean)

    def test_menu_then_custom_count_from_verified_question(self):
        refs = self.install()
        name = "来源/材料说明.md"
        menu = self.call("assemble", task="plan", idea="逐步规划")["planning"]["question"]

        def resume(question, reply, choice=None):
            ref = self.put(name, question)
            ref.update(file="剧本创作/" + name, unit="全剧", revision="v1")
            return self.call("assemble", task="plan", reply=reply, episode_count_mode=choice, resume=ref)["planning"]

        ask = resume(menu, "2")
        self.assertEqual(ask["question"], "请告诉我想制作的总集数，例如：60集")
        for reply in ("60", "2", "1"):
            answer = resume(ask["question"], reply)
            self.assertEqual(answer, resume("全剧想拍多少集？", reply, ask["episode_count_mode"]))
            self.assertEqual(answer["user_requested_episode_count"], int(reply))
            self.assertEqual(answer["status"], "NEED_CAPACITY")
        for other in ("确认这版圣经吗？", "选择 1 接受本批或 2 精修", "想采用哪几条建议？"):
            self.assertEqual(resume(other, "2"), dict(status="AWAITING_CONFIRMATION", question=other))
        self.assertFalse((self.root / "草稿").exists())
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
        for title in ("## 阶段⑤", "## 反捧杀原则与创作笔记"):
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
            self.assertNotIn("gates", out)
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
        writing.write_text(original.replace("### 2.9 METADATA_STRIPPED_READ", "### 缺失"), encoding="utf-8")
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

        manifest = json.loads((external / "内容清单.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["items"][B]["version"], "v002")
        self.assertEqual((external / (B + ".md")).read_text(encoding="utf-8"), old)

    def test_installed_tasks_open_the_declared_methods_without_site_packages(self):
        refs = self.install()
        entry = (refs.parent / "SKILL.md").read_text(encoding="utf-8")
        tasks = {
            "source": ("只借倒叙结构，不采风，也不写正文", "source-development"),
            "external": ("只查成稿中的表演缺口，暂不改写", "external-script"),
            "character": ("续作里两个同名记者怎样区分", "character-development"),
            "story": ("把停播前的最后一通来电发展成单元剧", "story-bible"),
            "plan": ("已有大纲，按电影序列拆场", "episode-planning"),
            "write": ("写一场无对白的现代戏", "script-writing"),
            "review": ("先审这一批，等我决定是否改", "roundtable"),
            "publish": ("查我已选的稿，不合并也不导出", "delivery"),
        }
        for task, (idea, stem) in tasks.items():
            with self.subTest(task=task):
                request = dict(task=task, idea=idea, episode="standalone")
                names = {task: stem}
                if task == "write":
                    names.update(dialogue="dialogue", shootability="shootability")
                for method in names.values():
                    self.assertIn(f"(references/{method}.md)", entry)
                expected = {key: (refs / (name + ".md")).read_text(encoding="utf-8")
                            for key, name in names.items()}
                proc = subprocess.run([sys.executable, "-I", "-S", str(self.cli), "assemble", "-"],
                                      input=json.dumps(request), cwd=self.project, capture_output=True,
                                      encoding="utf-8", check=True, timeout=30)
                clean = json.loads(proc.stdout)
                self.assertEqual(clean["methods"], expected)
                self.assertEqual(clean["idea"], idea)
                for method in names.values():
                    path = refs / (method + ".md")
                    original = path.read_bytes()
                    path.unlink()
                    try:
                        fault = self.call("assemble", 2, **request)
                        self.assertIn(path.name, str(fault["diagnostics"]))
                    finally:
                        path.write_bytes(original)
                    self.assertEqual(self.call("assemble", **request), clean)
        self.assertFalse(self.root.exists())

    def test_two_volumes_from_selected_relationship_to_scene_and_actual_page(self):
        self.install()
        if __package__:
            from .test_screenplay_story import fact
        else:
            from test_screenplay_story import fact
        sources = []
        facts = {}
        for key, body in [("上卷", "母亲把半契交给阿音，嘱她收齐再开仓。"),
                          ("下卷", "阿音对上齿口，收契。仓门一开，她失去赎契的机会。")]:
            ref = self.put("来源/" + key + ".md", body)
            src = dict(file=str(self.root / ref["file"]), sha256=ref["sha256"])
            sources.append(dict(src, unit=key))
            facts[key] = dict(kind="source", loc=key + "第一段", revision="1", **src)
        originals = self.call("assemble", task="source", sources=sources)["units"]
        self.assertEqual([u["unit"] for u in originals], ["上卷", "下卷"])
        profile = self.put("草稿/全剧/角色/v001/人物设定.md", "阿音守仓，母亲要她保住赎契的机会。")
        facts["阿音"] = dict(kind="character", loc="母女关系", revision="1", uses={"上卷": "1"},
                           file=str(self.root / profile["file"]), sha256=profile["sha256"])
        self.call("check", task="character", facts=facts)
        facts["受托"] = fact("event", "上卷", "接半契", "阿音", actors=["阿音"], time=1,
                          informs=["阿音"], outgoing={"契": "阿音持左半"})
        facts["开仓"] = fact("event", "下卷", "合契开仓", "受托", "阿音", "下卷", time=2,
                          actors=["阿音"], knows={"阿音": ["受托"]}, after=["受托"],
                          incoming={"契": "阿音持左半"}, carry={"契": "受托"})
        facts["容量"] = fact("capacity", "试排", "受托与失去赎契机会各有断点", "受托", "开仓",
                          episode_range_min=1, recommended_episode_count=2, episode_range_max=2,
                          exact_count_locked=False)
        self.call("check", task="story", facts=facts)
        planning = dict(task="plan", facts=facts)
        auto = self.call("assemble", mode="FULL_SCRIPT_PIPELINE", **planning)["planning"]
        self.assertEqual(auto["exact_episode_count"], 2)
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            ask = self.call("assemble", mode=mode, reply="2", **planning)["planning"]
            self.assertEqual(ask["question"], "请告诉我想制作的总集数，例如：60集")
            self.assertNotIn("exact_episode_count", ask)
        facts["前场"] = fact("scene", "门内", "母亲交半契。", "受托", primary=["受托"])
        facts["后场"] = fact("scene", "门外", "阿音合齿收契。", "开仓", primary=["开仓"])
        prior = "第一集\nSC01 仓门\n母亲把左半契交到阿音手里。"
        previous = dict(sources=[dict(text=prior)], sha256=digest(prior))
        page = "第二集\nSC01 仓门\n阿音攥紧半契。\n两半齿口扣合。\n阿音：收契。\n阿音松手。半契跌入火盆。\n仓门升起。"
        evidence = {k: [dict(line=i, quote=q)] for k, i, q in
                    [("D1", 3, "攥紧半契"), ("D2", 4, "齿口扣合"), ("D3", 6, "松手"),
                     ("D4", 5, "收契。"), ("D5", 7, "仓门升起")]}
        req = dict(task="write", episode=2, mode="改编", previous=previous, facts=facts, sources=sources)
        clean = self.call("assemble", **req)
        self.assertEqual(clean["primary"], {"受托": ["前场"], "开仓": ["后场"]})
        self.assertEqual(clean["context"]["下卷"]["text"], originals[1]["text"])
        self.assertEqual(clean["context"]["阿音"]["excerpt"], profile["sha256"])
        self.assertEqual(clean["previous"]["text"], prior)
        check = dict(req, evidence=evidence, key_lines=[
            dict(unit="下卷", line=1, scene="SC01 仓门", speaker="阿音", quote="收契。")])
        good = self.call("check", candidate=dict(text=page), **check)
        self.assertEqual(good["candidate_sha256"], digest(page))
        for before, after, field in [("松手", "握紧", "evidence.D3:6"), ("阿音：", "母亲：", "key_lines[0]")]:
            bad = self.call("check", 1, candidate=dict(text=page.replace(before, after)), **check)
            self.assertIn(field, [d["field"] for d in bad["diagnostics"]])
            self.assertEqual(self.call("check", candidate=dict(text=page), **check), good)
        for row, field, wrong, diagnostic in [
                ("受托", "informs", [], "开仓.knows.阿音"),
                ("开仓", "incoming", {"契": "母亲持左半"}, "开仓.incoming.契")]:
            saved = facts[row][field]
            facts[row][field] = wrong
            bad = self.call("assemble", 1, **req)
            self.assertIn(diagnostic, [d["field"] for d in bad["diagnostics"]])
            facts[row][field] = saved
            self.assertEqual(self.call("assemble", **req), clean)
        for key in ("上卷", "下卷", "阿音"):
            path = self.project / facts[key]["file"]
            raw = path.read_bytes()
            path.unlink()
            missing = self.call("assemble", 2, **req)["diagnostics"][0]
            self.assertEqual(missing["status"], "UNKNOWN")
            self.assertIn(key + " " + facts[key]["loc"], missing["actual"])
            path.write_bytes(raw)
            self.assertEqual(self.call("assemble", **req), clean)
        self.assertFalse((self.root / "定稿").exists())

    def test_radio_witness_is_not_a_broadcast_license(self):
        self.install()
        if __package__:
            from .test_screenplay_story import fact
            from .test_screenplay_external import decision
        else:
            from test_screenplay_story import fact
            from test_screenplay_external import decision
        text = "第三集\nSC01 电台\n主持：只接听，不外放。\n制作人：还剩一分钟。\n主持按下静音键。"
        path = self.put("来源/拼接稿.md", "梗概：电台即将停播。\n" + text + "\n口述：只听见片尾。")
        source = dict(file=str(self.root / path["file"]), lines=[2, 6], unit="3")
        req = dict(task="external", sources=[source], select=["3"])
        assessment = self.call("assemble", **req)
        self.assertEqual(assessment["units"][0]["text"], text)
        self.assertEqual(assessment["scanned_bytes"], (self.root / path["file"]).stat().st_size)
        self.assertNotIn("candidate", assessment)
        facts = {"留言": fact("source", "匿名录音尾段", "听障来电者未留姓名，只许收听。"),
                 "主持": fact("character", "当班", "承诺保密。", "留言"),
                 "制作": fact("character", "门外", "只听到片尾。", "留言"),
                 "来电": fact("event", "第一场", "主持收到留言。", "主持", "制作",
                            informs=["主持"], time=1),
                 "应答": fact("event", "第二场", "制作人回应。", "来电", "制作",
                            actors=["制作"], knows={"制作": ["来电"]}, time=2)}
        bad = self.call("check", 1, task="story", facts=facts)
        self.assertIn("应答.knows.制作", [d["field"] for d in bad["diagnostics"]])
        facts["来电"]["informs"] = ["主持", "制作"]
        for version, wording in [("2", "本人当众授权公开匿名录音。"), ("3", "本人当众只授权收听。")]:
            facts["来电"].update(text=wording, revision=version)
            facts["应答"]["uses"]["来电"] = version
            result = self.call("assemble", task="story", facts=facts)
            self.assertEqual(result["context"]["来电"]["text"], wording)
            self.assertEqual(result["professional"], "NOT_EVALUATED")
        protected = dict(kind="逐字", scene="SC01 电台", speaker="主持", quote="只接听，不外放。")
        candidate = text.replace("还剩一分钟。", "只剩一分钟了。")
        choices = [decision("action", "改写", "3", digest(text)),
                   decision("permission", "轻度润色", "3", digest(text)),
                   decision("duration", [95, 115], "3", digest(text))]
        req.update(protect=[protected], decisions=choices, candidate=dict(text=candidate))
        for value in ("拒绝", "确认"):
            partial = decision("accept", value, "3", digest(candidate.splitlines()[3]), line=4)
            req["decisions"] = choices + [partial]
            self.assertFalse(self.call("check", 2, **req)["signed"])
        req["decisions"].append(dict(decision("accept", "确认", "3", digest(candidate)), decision_id="本版"))
        clean = self.call("check", **req)
        self.assertTrue(clean["signed"])
        self.assertEqual(clean["policy"]["duration"], [95, 115])
        shorter = [dict(d, value=90) if d["key"] == "duration" else d for d in req["decisions"]]
        timed = self.call("check", **dict(req, decisions=shorter))
        self.assertEqual(timed["policy"]["duration"], 90)
        self.assertEqual(timed["policy"]["permission"], clean["policy"]["permission"])
        for wrong in [candidate.replace("只接听", "小林，只接听"), candidate.replace("静音", "外放")]:
            stale = self.call("check", 2, **dict(req, candidate=dict(text=wrong)))
            self.assertEqual(stale["diagnostics"][0]["field"], "decisions")
            # Isolate the protected line and the action from the stale-signature check.
            trial = self.call("check", 1, **dict(req, candidate=dict(text=wrong), decisions=choices))
            self.assertTrue(any(d["status"] == "FAIL" for d in trial["diagnostics"]))
            self.assertFalse(trial["signed"])
            self.assertEqual(self.call("check", **req), clean)
        self.assertEqual(digest((self.root / path["file"]).read_text(encoding="utf-8")), path["sha256"])
        self.assertFalse((self.root / "定稿").exists())

    def test_silent_film_from_page_through_review_recovery_and_withdrawal(self):
        self.install()
        if __package__:
            from .test_screenplay_review import report
        else:
            from test_screenplay_review import report
        key = "SEQ0001"
        body = "SC01 末班地铁\n雨伞卡住车门。\n女孩松手。车门合上。\n她隔窗望着留在站台的男孩。"
        page = self.call("check", task="write", episode="standalone", mode="原创",
                         idea="无声电影，姐弟在末班车前分开", candidate=dict(text=body))
        self.assertEqual(page["candidate_lines"], [])
        draft = dict(self.put("草稿/分集/SEQ0001/正文/v001/剧本.md", body), version="v001")
        self.assertEqual(draft["sha256"], page["candidate_sha256"])
        req = dict(task="review", select=[key], round="B0001/R001")
        snap = self.call("freeze", items={key: draft}, apply=True, **req)
        folder = "评审/批次/B0001/R001/"
        assessment = self.put(folder + "审稿意见.md", "合成预审，女孩主动松手的理由仍需核。")
        scores = dict(report(82), mode="模拟预审", scope_revision=snap["scope_revision"], assessment=assessment)
        for role, row in scores["seats"].items():
            cold = self.call("assemble", seat=role, **req)
            self.assertEqual(cold["bodies"], {key: body})
            self.assertNotIn("assessment", cold)
            row.update(revision=snap["revision"], opinion=role + "复读分离动作",
                       evidence={key: dict(line=3, quote="女孩松手")})
        verdict = self.call("check", 2, report=scores, **req)
        self.assertEqual(verdict["diagnostics"][0]["field"], "mode")
        self.assertEqual(verdict["decision"], "AWAITING_USER_DECISION")
        self.assertEqual(verdict["independence"], "NOT_EVALUATED")
        self.assertFalse((self.root / "定稿").exists())
        item = dict(draft, route="送审", review=self.put(folder + "评分.json", scores),
                    manifest=self.put(folder + "送审清单.json", {key: draft}),
                    basis=[self.put("来源/前提.md", "女孩能松手，不能用对白解释。")], exportable=True)
        proposal = {key: item}
        self.call("publish", 2, items=proposal, decision=self.proof("只选稿", proposal), expected=self.rev)
        permission = self.proof("仅本轮", proposal, "允许模拟预审", "降级替代", snap["scope_revision"])
        item["exception"] = dict(file=permission, sha256=digest((self.root / permission).read_text(
            encoding="utf-8").strip("\n")))
        self.publish(proposal)
        clean = self.call("resolve", select=[key])
        self.assertEqual(clean["units"][0]["text"], body)
        self.assertFalse((self.root / "交付").exists())
        for ref in [permission, assessment["file"], item["review"]["file"], item["manifest"]["file"],
                    item["basis"][0]["file"], "来源/选用.json"]:
            path = self.root / ref
            saved = path.read_bytes()
            path.unlink()
            self.call("recover", 2, apply=True)
            self.call("resolve", 2, select=[key])
            path.write_bytes(saved)
            (self.root / "定稿/当前.json").unlink()
            self.call("recover", apply=True)
            self.assertEqual(self.call("resolve", select=[key]), clean)
        grant = self.proof("单序列", proposal, "允许", "导出", clean["export_revision"])
        self.call("export", bundle="F0001", decision=grant, select=[key], apply=True)
        self.publish({key: None}, "撤去", value="撤回", previous={key: digest(body)})
        (self.root / "定稿/当前.json").unlink()
        self.assertFalse(self.call("recover", apply=True)["items"])
        self.call("resolve", 2, select=[key])
        for path in [draft["file"], "交付/F0001/SEQ0001.md"]:
            self.assertEqual((self.root / path).read_text(encoding="utf-8"), body)

    def test_selected_finale_is_the_next_batch_input_not_the_refused_edit(self):
        self.install()
        first = "第一集\nSC01 站台\n女孩：别松手。\n男孩攥住伞柄。"
        middle = "第二集\nSC01 站台\n男孩：别松手。\n女孩松手，车门关上。"
        finale = "第三集\nSC01 站台\n男孩撑开伞，伞骨上挂着家门钥匙。"
        source = self.source(first)
        self.publish({A: source})
        args = dict(task="write", mode="原创", idea="续作，追查伞柄上挂着的东西")
        second = self.source(middle, provides={"伞": "男孩"})
        card = self.put("草稿/分集/EP0003/方案/v001/分集方案.md", "第三集\n撑伞发现钥匙。")

        def bound(key, ref):
            return dict(sources=[dict(file=str(self.root / ref["file"]), unit=str(int(key[2:])))],
                        sha256=ref["sha256"])

        mid_card = self.put("草稿/分集/EP0002/方案/v001/分集方案.md", "第二集\n弟弟回喊，姐姐放手。")
        opening = dict(total=3, drafts=[bound(A, source)], next_card=bound(B, mid_card))
        first_read = self.call("assemble", episode=1, batch=opening, **args)
        self.assertEqual([u["text"] for u in first_read["readthrough"]], [first])
        self.assertIn("姐姐放手", first_read["next_card"]["text"])
        prior = dict(bound(A, source), summary="两人已经上车。")
        req = dict(args, episode=2, previous=prior, batch=dict(total=3, drafts=[bound(B, second)],
                                                             next_card=bound(C, card)))
        mid = self.call("assemble", **req)
        self.assertEqual([u["text"] for u in mid["readthrough"]], [first, middle])
        self.assertIn("钥匙", mid["next_card"]["text"])
        echo = self.call("check", episode=2, previous=prior, candidate=dict(text=middle), **args)
        self.assertEqual(echo["reprises"][0]["previous"][0]["speaker"], "女孩")
        self.assertEqual(echo["reprises"][0]["current"]["speaker"], "男孩")
        self.publish({B: second}, "选站台")
        wrong = {B: self.source(middle.replace("女孩松手", "男孩松手"), "v002")}
        self.call("publish", 2, decision=self.proof("拒收", wrong, "拒绝"),
                  items=wrong, expected=self.rev, apply=True)
        (self.root / "定稿/当前.json").unlink()
        index = self.call("recover", apply=True)
        ending = dict(args, episode=3, previous=bound(B, index["items"][B]),
                      batch=dict(total=3, drafts=[bound(C, self.source(finale))]))
        read = self.call("assemble", **ending)
        self.assertNotIn("next_card", read)
        self.assertEqual([u["text"] for u in read["readthrough"]], [middle, finale])
        self.publish({B: None}, "撤销站台", value="撤回", previous={B: second["sha256"]})
        self.call("resolve", 2, select=[B])
        self.assertEqual(self.current(A), [first])

    def test_production_accepts_only_the_supplied_third_episode_in_another_install(self):
        if __package__:
            from .test_production_runtime import ProductionRuntimeTests
        else:
            from test_production_runtime import ProductionRuntimeTests
        # Independent installations share only a user-selected text, revision and range.
        self.install()
        body = "第三集\nSC01 电台\n主持关掉返听，红灯熄灭。"
        raw = self.source(body, "v003")
        self.publish({C: raw})
        unit, = self.call("resolve", select=[C])["units"]
        receiver = ProductionRuntimeTests()
        self.addCleanup(receiver.doCleanups)
        receiver.setUp()
        shutil.copyfile(self.root / raw["file"], receiver.script)
        shutil.rmtree(self.root)
        shutil.rmtree(self.cli.parents[1])
        given = receiver.data["script_input"]
        given.update(scope=C, revision=unit["version"], sha256=unit["sha256"])
        receiver.input.write_text(json.dumps(receiver.data), encoding="utf-8")
        receiver.script.write_text(body.replace("关掉", "打开"), encoding="utf-8")
        denied = receiver.run_cli("init", "--input", str(receiver.input), success=False)
        self.assertEqual(denied["code"], "SCRIPT_CHANGED")
        receiver.script.write_bytes(body.encode())
        receiver.run_cli("init", "--input", str(receiver.input), "--apply")
        restored = receiver.run_cli("recover")["result"]["configuration"]
        self.assertEqual(restored["script_input"], given)
        self.assertTrue(receiver.run_cli("state")["result"]["script_input"]["read_only"])
        self.assertEqual(receiver.script.read_bytes(), body.encode())

    def test_reopen_the_specific_cost_after_switching_modes(self):
        self.install()
        if __package__:
            from .test_screenplay_story import fact
        else:
            from test_screenplay_story import fact
        facts = {
            "原案": fact("source", "提案", "电台停播之前，播出求助或保护来电者。"),
            "主持": fact("character", "已选人物", "主持曾答应来电者不公开录音。", "原案"),
            "抉择": fact("event", "单元大纲", "临停播时改为代读匿名求助。", "主持", actors=["主持"]),
            "试排": fact("capacity", "容量", "每单元讲清一次选择与代价。", "抉择",
                       exact_count_locked=False, episode_range_min=40, recommended_episode_count=45,
                       episode_range_max=50)}
        req = dict(task="plan", facts=facts, source_scope="社区电台全剧v1", mode="STEPWISE",
                   idea="一步步来，60集")
        self.assertEqual(self.call("assemble", **req)["planning"]["status"], "AWAITING_CONFIRMATION")
        req["user_requested_episode_count"] = 60
        first = self.call("assemble", **req)["planning"]
        self.assertEqual((first["status"], first["nearest"]), ("CAPACITY_CONFLICT_AUDIT", 50))
        audit = dict(compression_or_expansion_cost="多出十集将推迟停播抉择", must_keep_protection="保留匿名承诺",
                     decision="另展十次听众选择，或回到四十五集", feasible=True)
        req.update(mode="FULL_SCRIPT_PIPELINE", capacity_conflict_audit=audit,
                   user_requested_episode_count=60, reply="继续")
        pending = self.call("assemble", **req)["planning"]
        self.assertEqual(pending["status"], "AWAITING_CONFIRMATION")
        name = "草稿/全剧/故事/v001/改编与容量.md"
        ref = self.put(name, audit["compression_or_expansion_cost"] + "\n" + audit["must_keep_protection"])
        req.update(mode="STEPWISE", resume=dict(ref, unit="本剧集数", revision="v001", file="剧本创作/" + name))
        reopened = self.call("assemble", **req)
        self.assertEqual(reopened["planning"], pending)
        self.assertIn("保留匿名承诺", reopened["resume"]["text"])
        self.assertEqual(reopened["context"]["主持"]["text"], facts["主持"]["text"])
        req["confirmation"] = dict(source="user", key="CONFIRMED_OVERRIDE", scope=req["source_scope"],
                                   value=pending["proposal"], evidence="合成回复，接受推迟十集，仍做六十集")
        accepted = self.call("assemble", **req)
        self.assertEqual(accepted["planning"]["exact_episode_count"], 60)
        facts["试排"]["revision"] = "2"
        self.assertNotIn("exact_episode_count", self.call("assemble", **req)["planning"])
        facts["试排"]["revision"] = "1"
        self.assertEqual(self.call("assemble", **req), accepted)
        self.assertFalse((self.root / "草稿/分集").exists())

    def test_original_menu_and_unset_timing_are_read_from_the_installed_methods(self):
        refs = self.install()
        entry = (refs.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotRegex(entry, "题材、市场与可拍性|与总控和套装的关系|采风|Seedance|short-drama-director|sd-recon-engine")
        request = dict(task="plan", mode="STEPWISE", idea="一张无主车票")
        result = self.call("assemble", **request)
        method = result["methods"]["plan"]
        start = method.index("请选择分集方式：")
        self.assertEqual(result["planning"]["question"], method[start:method.index("```", start)].strip())
        for field in ("duration_default_seconds", "duration_target_seconds", "hook_or_closure"):
            self.assertIn(field + ": null", method)
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            answer = self.call("assemble", **dict(request, mode=mode, reply="2"))
            self.assertEqual(answer["planning"]["question"], "请告诉我想制作的总集数，例如：60集")
            self.assertNotIn("exact_episode_count", answer["planning"])

    def test_upstream_selection_does_not_grant_script_export(self):
        item = self.put("草稿/全剧/角色/v001/人物设定.md", "阿音此前没有见过母亲。")
        item.update(version="v001", route="上游", exportable=True,
                    basis=[self.put("来源/口述.md", "她第一次见母亲是十七岁。")])
        self.publish({"角色": item})
        result = self.call("resolve", select=["角色"])
        self.assertEqual(result["units"][0]["text"], "阿音此前没有见过母亲。")
        proof = self.proof("人物", ["角色"], "允许", "导出", result["export_revision"])
        self.call("export", 2, decision=proof, select=["角色"], bundle="F0001", apply=True)
        self.assertFalse((self.root / "交付").exists())

    def test_cold_reader_requires_freeze_and_ignores_extraneous_inputs(self):
        self.install()
        self.call("assemble", 2, task="review", seat="新观众", idea="上次九十分")
        body = "第一集\nSC01 夜\n阿音推门。"
        draft = dict(self.put("草稿/分集/EP0001/正文/v001/剧本.md", body), version="v001")
        scope = dict(task="review", round="B0001/R001", select=[A])
        self.call("freeze", items={A: draft}, apply=True, **scope)
        cold = self.call("assemble", seat="新观众", **scope)
        bait = dict(sources=[dict(file="不得打开.md")], facts={"旧评": {}}, report={"total": 90})
        self.assertEqual(cold, self.call("assemble", seat="新观众", **scope, **bait))
        self.assertEqual(cold["bodies"], {A: body})

    def test_missing_seat_brief_is_located_and_restored(self):
        refs = self.install()
        path = refs / "roundtable.md"
        original = path.read_text(encoding="utf-8")
        draft = dict(self.put("草稿/分集/EP0001/正文/v001/剧本.md", "SC01 夜\n阿音推门。"), version="v001")
        scope = dict(task="review", round="B0001/R001", select=[A])
        self.call("freeze", items={A: draft}, apply=True, **scope)
        clean = self.call("assemble", seat="新观众", **scope)
        start = original.index("\n", original.index("### VIEWER-02"))
        end = original.index("### VIEWER-03", start)
        path.write_text(original[:start] + "\n\n" + original[end:], encoding="utf-8")
        bad = self.call("assemble", 2, seat="新观众", **scope)
        self.assertIn("roundtable.md", str(bad["diagnostics"]))
        self.assertIn("新观众", str(bad["diagnostics"]))
        path.write_text(original, encoding="utf-8")
        self.assertEqual(self.call("assemble", seat="新观众", **scope), clean)

    def test_entry_exposes_role_authority_prewrite_questions_and_resume(self):
        refs = self.install()
        entry = (refs.parent / "SKILL.md").read_text(encoding="utf-8")
        role = entry.split("角色定位", 1)[1].split("\n## ", 1)[0]
        self.assertIn("文字剧本", role)
        self.assertIn("只交付剧本开发成果", role)
        authority = entry.split("来源与事实权威链", 1)[1].split("\n## ", 1)[0]
        for category in ("FACT", "INFERENCE", "ASSUMPTION", "USER_OVERRIDE", "OPEN_ITEM"):
            self.assertIn(category, authority)
        self.assertIn("禁止自由新增关键身份", authority)
        thinking = entry.split("导演戏核思考单", 1)[1].split("\n### ", 1)[0]
        self.assertIn("第五道工序后", thinking)
        self.assertIn("第六道", thinking)
        self.assertIn("≤150 字", thinking)
        self.assertIn("【D1~D5 落位核销】", thinking)
        state = entry.split("### 项目状态", 1)[1].split("\n### ", 1)[0]
        loaded = self.call("assemble", task="write", idea="写一场无声戏",
                           episode="standalone", pipeline=True)
        for stage in ("NOT_STARTED", "IN_PROGRESS", "AWAITING_CONFIRMATION",
                      "AWAITING_USER_DECISION", "LOCKED", "STALE", "BLOCKED"):
            self.assertIn(stage, state)
            self.assertIn(stage, loaded["pipeline"])
        self.assertIn("未答原话", state)
        self.assertIn("实际引用", state)
        self.assertIn(authority.split("`")[1], loaded["pipeline"])
        for n in range(1, 6):
            question, = [line for line in thinking.splitlines() if line.startswith(f"- **D{n}｜")]
            self.assertIn(question, loaded["methods"]["write"])

    def test_original_examples_and_exceptions_reach_the_responsible_task(self):
        self.install()
        for task, details in {
            "character": ("概念图模式", "若下游可以删掉 IP 绑定而剧情完全不变"),
            "plan": ("隔着窄窗递长剑或大托盘", "收拢捆好的黑伞", "持握部位 + 开合状态 + 物理落点"),
            "external": ("全部接受", "部分驳回", "全部驳回", "逐条驳回"),
            "dialogue": ("通道 | 写法 | 受声道配额限制 | 用法", "11 字", "31 字", "不计次数也不计字数"),
            "review": ("SCRIPT_LEVEL_POTENTIAL_NOT_PERFORMANCE_PREDICTION", "真实反馈，不捧杀", "panel_disagreements", "hard_gate_results"),
            "publish": ("严禁改剧名", "严禁改主角姓名", "严禁推翻原世界观外壳"),
        }.items():
            with self.subTest(task=task):
                data = self.call("assemble", task=task, idea="核对可用材料")
                if task == "review":
                    for removed in ("HG-SCRIPT-2026-07-23", "market_benchmark", "hongguo_script_potential", "同赛道剧本层"):
                        self.assertNotIn(removed, data["methods"][task])
                for detail in details:
                    self.assertIn(detail, data["methods"][task])

    def test_planning_and_writing_references_resolve_before_review(self):
        self.install()
        plan = self.call("assemble", task="plan", idea="逐集回收")["methods"]["plan"]
        card = plan.split("### 6.4 逐集卡", 1)[1].split("### 6.5", 1)[0]
        for contract in ("COMPREHENSION_CONTRACT", "RETENTION_CONTRACT"):
            self.assertIn(f"`{contract}`（字段见第 6.4 节逐集卡）", plan)
            self.assertIn(contract + ":", card)
        loaded = self.call("assemble", task="write", episode="standalone", idea="核对前后集动作")
        self.assertNotIn("review", loaded["methods"])
        method = loaded["methods"]["write"]
        self.assertNotRegex(method, r"roundtable\.md.{0,20}第 6\.[567] 节")
        for number, evidence in (("2.5", "BATCH_CONTEXT_GAP"), ("2.8", "EPISODE_TRANSITION_CONTRACT"),
                                 ("2.11", "cross_batch_continuity"), ("3.5", "opening_contract:")):
            self.assertIn(f"第 {number} 节", method)
            section = method.split(f"### {number} ", 1)[1].split("\n### ", 1)[0]
            self.assertIn(evidence, section)

    def test_actual_page_template_across_three_tools(self):
        writing = (PACKAGE / "references/script-writing.md").read_text(encoding="utf-8")
        page = writing.split("```markdown\n# 第0001集", 1)[1].split("\n```", 1)[0]
        page = "# 第0001集" + page
        scripts = PACKAGE / "scripts"
        api = runpy.run_path(str(scripts / "validate_episode.py"))
        rolling = runpy.run_path(str(scripts / "rolling_checkpoint.py"))
        self.assertEqual(api["scene_count"](page), 2)
        self.assertIn("旧车票", api["page_ending"](page))
        self.assertFalse(any(x.startswith("E6 ") for x in api["validate"](page)[0]))
        self.assertEqual(api["net_chars"]("出场：林遥、周叔"), 0)
        self.assertEqual(api["_vo_line"]("林遥（O.S.·内心）：会是谁？"), ("os", "会是谁？"))
        self.assertEqual(api["_vo_line"]("林遥（VO）：那年秋天。"), ("vo", "那年秋天。"))
        summary = rolling["extract_ep_summary"](1, page)
        self.assertEqual(summary["scenes"], ["内·旧仓库·夜", "外·旧仓库后巷·连续"])
        self.assertEqual(summary["chars"], ["林遥", "周叔", "阿青"])
        self.assertIn("旧车票", summary["hook"])
        self.assertEqual(summary["tail_actions"], page.splitlines()[-2:])
        for key, body in [(A, page), ("SEQ0001", page.replace("第0001集", "SEQ0001").replace(A, "SEQ0001"))]:
            draft = dict(self.put(f"草稿/分集/{key}/正文/v001/剧本.md", body), version="v001")
            req = dict(task="review", round="B0001/R001", select=[key], items={key: draft})
            self.call("freeze", **req)
            for wrong in [body.replace(key+"-SC01", B+"-SC01"), body.replace(key, "SEQ0001" if key == A else A)]:
                self.put(draft["file"], wrong)
                draft["sha256"] = digest(wrong)
                self.call("freeze", 2, **req)

    def test_source_aliases_keep_sequences_separate(self):
        body = "第【1】集\n## EP0001-SC01｜夜\n甲。\n# SEQ0001\n## SEQ0001-SC01｜日\n乙。"
        for key, expected in [(A, "甲。"), ("EP01", "甲。"), ("SEQ0001", "乙。")]:
            unit, = self.call("resolve", task="source", sources=[dict(text=body)], select=[key])["units"]
            self.assertTrue(unit["text"].endswith(expected))
            self.assertEqual(len(unit["text"].splitlines()), 3)
        source = self.call("resolve", task="source", sources=[dict(text="第一集\n甲。", unit=A)], select=["1"])
        self.assertEqual(source["units"][0]["text"], "第一集\n甲。")

    def test_serials_are_positive_and_versions_sort_numerically(self):
        api = runpy.run_path(str(PACKAGE / "scripts/screenplay.py"))
        self.assertGreater(api["version_number"]("v1000"), api["version_number"]("v999"))
        for key, version in [("EP0000","v001"), ("SEQ0000","v001"), (A,"v000"), (A,"v0001")]:
            with self.assertRaises(ValueError):
                api["location"](key, version)
        for name in ("B0000/R001", "B0001/R000", "B001/R1"):
            with self.assertRaises(ValueError):
                api["round_path"](self.project, name)

    def test_dialogue_hints_reference_original_lines_only(self):
        words = "是否有人见到昨天在渡口等船的那两个年轻人"
        page = f"▲ 因此门响。\n林遥：{words}。\n周叔：{words}！\n▲ 他关门。"
        result = self.call("check", task="dialogue", candidate={"text":page})
        self.assertEqual(result["candidate"], page)
        hints = [(h["code"], h["lines"]) for h in result["dialogue_hints"]]
        self.assertEqual(hints, [("C28a",[2]), ("C28c",[2]), ("C28a",[3]), ("C28c",[3]), ("C28b",[2,3])])

    def test_authoring_references_and_review_examples(self):
        docs = [PACKAGE / "SKILL.md", *(PACKAGE / "references").glob("*.md")]
        for path in docs:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?<![A-Z])P[0-9]+|04[RF]|EP[0-9]{1,3}(?![0-9])|BATCH-00|SNAPSHOT-B")
            for target in re.findall(r"\]\(([^()]+)\)", text):
                file, _, anchor = target.partition("#")
                linked = (path.parent / file).read_text(encoding="utf-8")
                if anchor:
                    self.assertIn(anchor, re.findall(r"^#+ (.+)$", linked, re.M))
        table = (PACKAGE / "references/roundtable.md").read_text(encoding="utf-8")
        scores, form = [json.loads(s) for s in re.findall(r"```json\n(.*?)\n```", table, re.S)]
        api = runpy.run_path(str(PACKAGE / "scripts/screenplay.py"))
        self.assertEqual(tuple(scores["gates"]), api["GATES"])
        self.assertEqual(tuple(form["dimension_weights"].values()), api["CAPS"])
        self.assertEqual(form["version"], form["batch_id"] + "/" + form["review_round"])

    def test_resume_from_stage_files_with_newer_unselected_draft(self):
        refs = self.install()
        flow = (refs / "six-stage-pipeline.md").read_text(encoding="utf-8")
        state = json.loads(flow.split("## 项目状态与同版恢复",1)[1].split("```json\n",1)[1].split("```",1)[0])
        files = state["inputs"]
        self.put(files["分集总表"], "第4集拒船，第5集还债。")
        self.put(files["详卡"], "拒绝上船，退回船钱。")
        self.put(files["详卡"].replace("v001","v002"), "改为跳上船。")
        old = "第三集\n他把船钱塞到她手里。"
        self.put(files["前集"], old)
        state["draft"] = "草稿/分集/EP0004/正文/v002/剧本.md"
        self.put(state["draft"], "第四集\n她摊开手。")
        ref = self.put("项目状态.json", state)
        ref.update(file="剧本创作/项目状态.json",unit="EP0004",revision="停笔")
        prior = dict(sources=[dict(text=old)],sha256=digest(old))
        req = dict(task="write",episode=4,previous=prior,resume=ref)
        clean = self.call("assemble",**req)["resume"]
        self.assertEqual(clean["inputs"]["详卡"], "拒绝上船，退回船钱。")
        self.assertEqual(clean["inputs"]["在写稿"], "第四集\n她摊开手。")
        self.assertEqual(clean["inputs"]["前集"],old)
        self.assertFalse((self.root / "定稿").exists())
        self.call("assemble",2,**dict(req,resume=dict(ref,unit="EP0005")))
        self.call("assemble",2,**dict(req,resume=dict(ref,lines=[1,1])))
        self.put(files["前集"], old+"她上了船。")
        self.assertIn("前集版本",str(self.call("assemble",2,**req)["diagnostics"]))
        self.put(files["前集"],old)
        (self.root / files["详卡"]).unlink()
        self.assertNotIn("resume",self.call("assemble",2,**req))
        self.put(files["详卡"], "拒绝上船，退回船钱。")
        self.assertEqual(self.call("assemble",**req)["resume"],clean)

    def test_project_question_precedes_next_and_never_becomes_a_new_decision(self):
        self.install()
        menu = self.call("assemble",task="plan",mode="STEPWISE")["planning"]["question"]
        state = dict(project="雪",mode="STEPWISE",task="plan",unit="全剧",question=menu,
                     stages={"④":"AWAITING_CONFIRMATION"},next="等待集数选择")
        ref = self.put("项目状态.json",state)
        ref.update(file="剧本创作/项目状态.json",unit="全剧",revision="排集")
        req = dict(task="plan",resume=ref,reply="2")
        out = self.call("assemble",**req)
        self.assertEqual(out["resume"]["text"],menu)
        self.assertEqual(out["planning"]["question"],"请告诉我想制作的总集数，例如：60集")
        self.put("项目状态.json",dict(state,task="review",question="接受还是返修？"))
        self.assertNotIn("resume",self.call("assemble",2,**req))
        self.assertFalse((self.root / "定稿").exists())

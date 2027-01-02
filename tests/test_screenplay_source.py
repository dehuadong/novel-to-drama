"""Exercise the installed package as a caller with no other skills available."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine"


class Source(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.package = self.root / "安装路径/独立编剧"
        shutil.copytree(PACKAGE, self.package)
        self.cli = self.package / "scripts/screenplay.py"
        self.source = self.root / "授权材料"
        self.source.mkdir()

    def run_cli(self, request, code=0, command="resolve"):
        file = self.source / "input.json"
        file.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(self.cli), command, str(file)],
                                cwd=self.root, capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, code, result.stderr or result.stdout[:600])
        return json.loads(result.stdout)

    def test_premise_available_before_writing(self):
        req = dict(task="source", idea="船工救人就会失去最后一趟船")
        path = self.package / "references/screenplay-gate-engine.md"
        raw = path.read_text(encoding="utf-8")
        clean = self.run_cli(req, command="assemble")
        self.assertIn("失败的致命代价", clean["gates"])
        self.assertIn("视觉奇观钩", clean["gates"])
        self.assertNotIn("单集三幕", clean["gates"])
        path.write_text(raw.replace("致命代价", "不可挽回的损失"), encoding="utf-8")
        self.assertIn("不可挽回的损失", self.run_cli(req, command="assemble")["gates"])
        path.unlink()
        self.assertIn(path.name, str(self.run_cli(req, 2, "assemble")))
        path.write_text(raw, encoding="utf-8")
        self.assertEqual(self.run_cli(req, command="assemble"), clean)

    def save(self, name, text):
        (self.source / name).write_text(text, encoding="utf-8")

    def test_same_story_compilation_files_messages_and_fragments(self):
        a, b = "第一集 送别\n她藏起信。", "第2集\n站台\n老邓：不等了。"
        self.save("合集.md", a + "\n" + b)
        self.save("先收到.md", b)
        self.save("后收到.md", a)
        for sources in [
            [{"file": "合集.md"}],
            [{"file": "先收到.md"}, {"file": "后收到.md"}],
            [{"name": "消息二", "text": b}, {"name": "消息一", "text": a}],
            [{"file": "先收到.md", "lines": [3, 3], "part": 2, "parts": 2, "unit": "2"},
             {"file": "合集.md", "lines": [1, 2]},
             {"file": "先收到.md", "lines": [1, 2], "part": 1, "parts": 2, "unit": "2"}]
        ]:
            out = self.run_cli({"sources": sources, "expected": ["1", "2"]})
            self.assertEqual([(u["unit"], u["text"]) for u in out["units"]], [("1", a), ("2", b)])
            self.assertEqual(out["units"][1]["sha256"], hashlib.sha256(b.encode()).hexdigest())
        self.assertEqual([o["part"] for o in out["units"][1]["origins"]], [1, 2])
        self.assertEqual(set(p.name for p in self.source.iterdir()),
                         {"合集.md", "先收到.md", "后收到.md", "input.json"})

    def test_formal_name_alias_gap_and_conflicting_revision(self):
        names = ["EP001_SCRIPT.md", "EP01.md", "第1集.md", "EP03.md"]
        for name in names:
            self.save(name, "相遇" if name != names[-1] else "再会")
        req = {"sources": [{"file": n} for n in names], "expected": ["1", "2", "3"]}
        out = self.run_cli(req, 2)
        self.assertEqual([x["unit"] for x in out["units"]], ["1", "3"])
        self.assertEqual(len(out["units"][0]["origins"]), 3)
        self.assertIn("2", [i["field"] for i in out["diagnostics"]])
        self.save(names[1], "另一个结局")
        out = self.run_cli(req, 2)
        self.assertEqual([x["unit"] for x in out["units"]], ["3"])
        self.assertIn("1", [i["field"] for i in out["diagnostics"]])
        self.assertEqual(self.run_cli({"sources": [req["sources"][0]]})["units"][0]["text"], "相遇")

    def test_missing_parts_and_unreadable_media_do_not_destroy_other_units(self):
        (self.source / "采访.wav").write_bytes(b"\x00\xff")
        req = {"sources": [{"text": "", "unit": "空"}, {"file": "采访.wav"}, {"file": "缺页"},
                           {"text": "雨停了", "unit": "甲", "part": 1, "parts": 2},
                           {"text": "她说昨晚有雨", "unit": "受访者一"},
                           {"text": "他说昨晚无雨", "unit": "受访者二"}]}
        out = self.run_cli(req, 2)
        self.assertEqual([r["text"] for r in out["units"]], ["她说昨晚有雨", "他说昨晚无雨"])
        self.assertEqual(len(out["diagnostics"]), 4)
        for row in out["diagnostics"]:
            self.assertTrue({"field", "reason", "evidence", "actual", "limit", "required_method",
                             "gate_id", "responsible_owner", "requirement_source"} <= row.keys())

    def test_movie_and_attachment_no_invented_episode(self):
        self.save("剧本.txt", "目录\n第十集\n海边 外 夜\n浪打上礁石。\n附录：演员表")
        out = self.run_cli({"sources": [{"file": "剧本.txt", "lines": [3, 4], "unit": "海边"}]})
        unit, = out["units"]
        self.assertEqual(unit["text"], "海边 外 夜\n浪打上礁石。")
        self.assertEqual(unit["origins"][0]["first"], 3)
        self.assertEqual(unit["unit"], "海边")
        req = {"sources": [{"file": "剧本.txt", "sha256": unit["origins"][0]["sha256"]}]}
        self.save("剧本.txt", "已变更")
        self.assertFalse(self.run_cli(req, 2)["units"])

    def test_local_read_and_repeated_process(self):
        text = "\n".join(f"## EP{i:03}\n原句{i}。" for i in range(1, 61))
        req = {"sources": [{"text": text}], "select": ["3"]}
        out = self.run_cli(req)
        self.assertEqual(out, self.run_cli(req))
        self.assertEqual(out["scanned_bytes"], len(text.encode()))
        self.assertEqual(out["returned_chars"], len("## EP003\n原句3。"))
        self.assertNotIn("原句4。", json.dumps(out, ensure_ascii=False))

    def test_stage_methods_before_writing(self):
        for task, terms in [("story", ("ARC_MAP", "主角受挫配额", "反派反制 → 主角换策 → 代价升级")),
                            ("dialogue", ("PRIMARY_USE", "KEY_LINE_OVERUSE", "对白丰富但不注水"))]:
            result = self.run_cli(dict(task=task, idea="守桥人交出钥匙。"), command="assemble")
            for term in terms:
                self.assertIn(term, result["methods"][task])

    def test_independent_assembly_only_requested_resources(self):
        for task, resources in [("source", ["source-development"]), ("external", ["external-script"]),
                                ("dialogue", ["dialogue"])]:
            expected = [(self.package / f"references/{n}.md").read_text(encoding="utf-8") for n in resources]
            out = self.run_cli({"task": task, "sources": [{"text": "她走了。"}]}, command="assemble")
            self.assertEqual(list(out["methods"].values()), expected)
        req = dict(task="dialogue", mode="外稿", sources=[dict(text="甲：等。")])
        pair = self.run_cli(req, command="assemble")["methods"]
        self.assertEqual(list(pair), ["external", "dialogue"])
        self.assertEqual(pair["dialogue"], (self.package / "references/dialogue.md").read_text(encoding="utf-8"))
        (self.package / "references/external-script.md").unlink()
        self.assertIn("external-script", str(self.run_cli(req, 2, "assemble")["diagnostics"]))
        req["mode"] = "原创"
        self.assertEqual(self.run_cli(req, command="assemble")["methods"], {"dialogue": pair["dialogue"]})
        (self.package / "references/dialogue.md").unlink()
        for idea in ("写一个新故事", "太空邮差只能送昨天的信", "当代访谈改编", "参考所给热点的冲突"):
            req = {"idea": idea, "task": "source"}
            out = self.run_cli(req, command="assemble")
            self.assertEqual(out["idea"], idea)
        req = {"sources": [{"text": "甲：等。"}], "task": "dialogue"}
        self.assertEqual(self.run_cli(req, 2, "assemble")["mechanical"], "UNKNOWN")

    def test_blank_input_bounds_and_conflicting_parts(self):
        for sources in ([], [{"text": "一句", "lines": [0, 1]}],
                        [{"text": "一句", "unit": "甲", "part": 3, "parts": 2}],
                        [{"text": "一句", "unit": "甲"}, {"text": "二句", "unit": "甲"}]):
            self.assertFalse(self.run_cli({"sources": sources}, 2)["units"])

    def test_nested_aliases_and_anonymous_order(self):
        nested = "分集/EP0002/正文/v001/剧本.md"
        (self.source / nested).parent.mkdir(parents=True)
        names = ["EP001_SCRIPT.md", "EP01.md", "第1集.md", "EP03.md", nested]
        for name in names:
            self.save(name, "开门" if name in names[:3] else "追上" if name == nested else "告别")
        req = dict(sources=[dict(file=n) for n in reversed(names)], expected=["1", "2", "3"])
        clean = self.run_cli(req)
        self.assertEqual([u["text"] for u in clean["units"]], ["开门", "追上", "告别"])
        self.assertEqual(len(clean["units"][0]["origins"]), 3)
        self.save(nested, "")
        self.assertEqual([u["unit"] for u in self.run_cli(req, 2)["units"]], ["1", "3"])
        self.save(nested, "追上")
        self.assertEqual(self.run_cli(req), clean)
        messages = [dict(text=f"口述片段{i}") for i in range(12)]
        self.assertEqual([u["text"] for u in self.run_cli(dict(sources=messages))["units"]],
                         [m["text"] for m in messages])

    def test_fragment_evidence_overlap_and_encoding(self):
        raw = "\ufeff\r\n目击者抬手。\r\n他没签。\r\n门关了。\r\n"
        self.save("现场.md", raw)
        parts = [dict(file="现场.md", lines=lines, unit="现场", part=i, parts=2)
                 for i, lines in enumerate(([1, 3], [4, 5]), 1)]
        req = dict(sources=parts[::-1])
        clean = self.run_cli(req)
        body, = clean["units"]
        self.assertEqual([(o["first"], o["last"]) for o in body["origins"]], [(2, 3), (4, 4)])
        self.assertEqual(body["origins"][0]["sha256"], hashlib.sha256(raw.encode()).hexdigest())
        self.assertEqual(body["origins"][1]["fragment_sha256"], hashlib.sha256("门关了。".encode()).hexdigest())
        alt = self.run_cli(dict(sources=[dict(text=raw.replace("\r\n", "\n"))]))
        self.assertEqual(alt["units"][0]["sha256"], body["sha256"])
        parts[1]["lines"][0] = 3
        bad = self.run_cli(req, 2)
        self.assertFalse(bad["units"])
        self.assertIn("重叠", bad["diagnostics"][0]["reason"])
        parts[1]["lines"][0] = 4
        self.assertEqual(self.run_cli(req), clean)

    def test_source_handoff_into_character_with_media_gap(self):
        materials = {"来源/材料说明.md": "受访者称她作了担保，视频没有声轨。待核是否说过原话。",
                     "来源/材料索引.json": json.dumps({"source_id": "V1", "time": "00:12",
                                                       "visible": "抬手", "audio": None}, ensure_ascii=False),
                     "草稿/全剧/创意/v001/创意提案.md": "观众先见落槌，再倒叙追问谁愿担责。"}
        for name, text in materials.items():
            (self.source / name).parent.mkdir(parents=True, exist_ok=True)
            self.save(name, text)
        refs = [dict(file=n, unit=n, revision="v001", sha256=hashlib.sha256(t.encode()).hexdigest())
                for n, t in materials.items()]
        req = dict(task="character", sources=refs, expected=list(materials), pipeline=True)
        clean = self.run_cli(req, command="assemble")
        self.assertEqual({u["unit"]: u["text"] for u in clean["units"]}, materials)
        self.assertIsNone(json.loads(clean["units"][1]["text"])["audio"])
        for name, text in materials.items():
            with self.subTest(name=name):
                self.save(name, text + "另稿")
                bad = self.run_cli(req, 2, "assemble")
                self.assertNotIn(name, [u["unit"] for u in bad["units"]])
                self.assertEqual(len(bad["units"]), 2)
                self.save(name, text)
                self.assertEqual(self.run_cli(req, command="assemble"), clean)

    def test_external_only_loads_applicable_text_and_recovers(self):
        req = dict(task="external", sources=[dict(text="梗概：离家。\n甲：等。\n她停步。\n口述另议。",
                                                 lines=[2, 3], unit="选段")], select=["选段"])
        def assemble(code=0):
            return self.run_cli(req, code, "assemble")
        base = assemble()
        self.assertEqual(base["units"][0]["text"], "甲：等。\n她停步。")
        self.assertEqual(list(base["methods"]), ["external"])
        self.assertNotIn("candidate", base)
        for flag, key, filename, start, end in [
                ("transition", "transition", "episode-planning.md", "### ★ TRANSITION_AS_BEAT", "## 四、观众理解"),
                ("timing", "shootability", "shootability.md", "## 有要求才估时", None),
                ("dialogue", "dialogue", "dialogue.md", "# 对白权限", None)]:
            path = self.package / "references" / filename
            raw = path.read_text(encoding="utf-8")
            req[flag] = True
            full = assemble()
            self.assertEqual(full["methods"][key], raw[raw.index(start):raw.index(end) if end else None])
            self.assertEqual(set(full["methods"]), {"external", key})
            path.unlink()
            self.assertIn(filename, str(assemble(2)["diagnostics"]))
            del req[flag]
            self.assertEqual(assemble(), base)
            path.write_text(raw, encoding="utf-8")
            req[flag] = True
            self.assertEqual(assemble(), full)
            del req[flag]
        req["decisions"] = [dict(scope="另一集", key="permission"), dict(scope="*", key="duration")]
        self.assertEqual(set(assemble()["methods"]), {"external", "shootability"})
        req["decisions"][0]["scope"] = "选段"
        self.assertEqual(set(assemble()["methods"]), {"external", "dialogue", "shootability"})

    def test_external_five_questions_and_six_repairs_with_actual_excerpts(self):
        original = ["SC01 柜台", "李明盯住对面的人，压低声音。", "李明：我不签。",
                    "他下颌绷紧，停住，松开。", "他左手还缠着绷带，右手持笔。",
                    "说到“不”，他的下眼睑绷紧。", "拒签后，柜员收回合同，示意他离开。",
                    "SC02 门外", "关门声未落，李明收起右手的笔。"]
        for n in (1, 3, 4, 5, 6, 8):
            for rows in (original, original[:n] + original[n+1:], original):
                req = dict(task="external", sources=[dict(text="\n".join(rows))])
                result = self.run_cli(req, command="assemble")
                self.assertEqual(result["units"][0]["text"].splitlines(), rows)
                self.assertEqual(result["professional"], "NOT_EVALUATED")
                self.assertNotIn("candidate", result)

    def test_timing_only_respects_origin_without_enabling_rewrites(self):
        request = dict(task="shootability", sources=[dict(text="SC001 电台\n甲：不准播。")])
        for mode in ("原创", "外稿", "原创"):
            methods = self.run_cli(dict(request, mode=mode), command="assemble")["methods"]
            self.assertEqual(set(methods), {"external", "shootability"} if mode == "外稿" else {"shootability"})
            if mode == "外稿":
                boundary = self.package / "references/external-script.md"
                original = boundary.read_text(encoding="utf-8")
                self.assertEqual(methods["external"], original)
                boundary.unlink()
                error = self.run_cli(dict(request, mode=mode), 2, "assemble")
                self.assertIn(boundary.name, str(error["diagnostics"]))
                boundary.write_text(original, encoding="utf-8")
                self.assertEqual(methods, self.run_cli(dict(request, mode=mode), command="assemble")["methods"])

    def stage_one(self, sources, expected, premise=None, **notes):
        base = self.source / "剧本创作"
        def put(name, data):
            path = base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)
            path.write_bytes(text.encode())
            return dict(file=name, sha256=hashlib.sha256(text.encode()).hexdigest())
        def grant(key, items, name):
            revision = json.dumps(items, ensure_ascii=False, sort_keys=True, indent=2)
            return put("来源/决定/"+name+".json", dict(key=key, source="user", decision_id=name,
                       decided_at="合成日期", evidence="仅隔离样本", scope=sorted(items.get("scope", items)),
                       revision=hashlib.sha256(revision.encode()).hexdigest(), value="确认"))["file"]
        contract = dict(project="雪-A", scope=["角色","故事"], mode="STEPWISE")
        brief = put("来源/材料说明.md","《雪》 雪-A · 为家庭观众写横屏短剧，只取雪日问答，保留称谓和揭示顺序。")
        index = put("来源/材料索引.json", dict(project="雪-A", scope=contract["scope"], sources=sources,
                                          expected=expected, **notes))
        refs = {"来源":dict(index, version="校本二", basis=[brief])}
        if premise:
            for version, text in (("v001",premise),("v002","改成宫廷比武")):
                item = put(f"草稿/全剧/创意/{version}/创意提案.md",text)
                refs.setdefault("创意",dict(item,version=version))
        adopted = {k:dict(item=v,decision=grant("采用",{k:v},k)) for k,v in refs.items()}
        group = dict(scope=contract["scope"],mode=contract["mode"],decision=grant("委托",contract,"雪"),adopted=adopted)
        put("工作依据.json",dict(project="雪-A",groups=[group]))
        return dict(task="character",source_for="角色",project_id="雪-A")

    def test_adopted_premise_survives_restart_without_inheriting_a_namesake_or_newer_draft(self):
        premise = "孩子想让祖父记起雪夜，越追问越怕他忘了自己。"
        req = self.stage_one([],[],premise)
        out = self.run_cli(req,command="assemble")
        self.assertEqual((out["idea"],out["idea_version"],out["units"]),(premise,"v001",[]))
        for change in (dict(project_id="雪-B"),dict(idea="另稿"),dict(source_for="故事")):
            self.assertNotIn("idea_version",self.run_cli(dict(req,**change),2,"assemble"))
        for name in ("来源/决定/创意.json","来源/决定/雪.json","来源/材料说明.md","来源/材料索引.json"):
            path = self.source/"剧本创作"/name
            original = path.read_bytes()
            path.write_bytes(b'{"revoked":true}')
            self.assertNotIn("idea",self.run_cli(req,2,"assemble"))
            path.write_bytes(original)
            self.assertEqual(out,self.run_cli(req,command="assemble"))

    def test_novel_cross_block_evidence_mixed_excerpts_and_gaps(self):
        # 《世说新语·言语》咏雪条，按自然段重排，最后才明示兄女身份。
        rows = ["谢太傅寒雪日内集，与儿女讲论文义。","俄而雪骤，公欣然曰：“白雪纷纷何所似？”",
                "兄子胡儿曰：“撒盐空中差可拟。”","兄女曰：“未若柳絮因风起。”",
                "公大笑乐。","即公大兄无奕女，左将军王凝之妻也。"]
        raw = "\n".join(rows)
        self.save("咏雪.txt",raw)
        ref = dict(file="../咏雪.txt",source_id="言语",unit="咏雪",revision="校本一",
                   sha256=hashlib.sha256(raw.encode()).hexdigest(),parts=2)
        blocks = [dict(ref,part=1,lines=[1,3]),dict(ref,part=2,lines=[4,6])]
        req = self.stage_one(blocks,["咏雪"])
        for task,key in (("character","角色"),("story","故事")):
            out = self.run_cli(dict(req,task=task,source_for=key),command="assemble")
            unit, = out["units"]
            self.assertEqual(unit["text"],raw)
            self.assertEqual([(x["source_id"],x["first"],x["last"]) for x in unit["origins"]],
                             [("言语",1,3),("言语",4,6)])
            self.assertIn("保留称谓",out["brief"])
            self.assertIn("四级来源比对",out["methods"]["source"])
        three = [dict(ref,part=i,parts=3,lines=[2*i-1,2*i],use="称谓与揭示",evidence=rows[2*i-1])
                 for i in range(1,4)]
        req = self.stage_one(three,["咏雪"])
        recovered, = self.run_cli(req,command="assemble")["units"]
        self.assertEqual([r["evidence"] for r in recovered["origins"]],rows[1::2])
        for bad in (dict(lines=[5,6]),dict(revision="另版"),dict(part=3,parts=3)):
            req = self.stage_one([blocks[0],dict(blocks[1],**bad)],["咏雪"])
            self.assertFalse(self.run_cli(req,2,"assemble")["units"])
        line = "转述称兄女先答，待核"
        note = dict(unit="口述",source_id="消息甲",revision="一",text=line,
                    sha256=hashlib.sha256(line.encode()).hexdigest())
        req = self.stage_one([dict(blocks[0],parts=1),note],["咏雪","口述"],open_items=["先答者冲突，后段未授权"])
        both = self.run_cli(req,command="assemble")
        self.assertEqual(both["units"][1]["text"],line)
        self.assertIn("冲突",both["open_items"][0])
        local = self.run_cli(dict(req,select=["咏雪"]),command="assemble")
        self.assertEqual(local["coverage"],dict(expected=["咏雪","口述"],read=["咏雪"]))
        self.assertNotIn("王凝之",local["units"][0]["text"])
        self.run_cli(dict(req,select=["续篇"]),2,"assemble")
        self.save("咏雪.txt",raw.replace(rows[1],""))
        self.assertNotIn("咏雪",self.run_cli(req,2,"assemble")["coverage"]["read"])

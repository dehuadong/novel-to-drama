"""Scores test the rule, not independent-reader quality."""
if __package__:
    from .test_screenplay_publication import Project, A, api, digest
else:
    from test_screenplay_publication import Project, A, api, digest

TEXT = "SC01 门口\n甲把钥匙夹进账簿。\n乙：我不是来收账的。\n乙把账簿退回，钥匙落地。"
ROUND = "B0001/R001"


def report(score):
    return dict(mode="独立", gates={g: "通过" for g in api["GATES"]},
                priority=False, blocking=False, disputes=[],
                seats={role: dict(revision={A: digest(TEXT)},
                                  scores=[round(x * score / 100, 5) for x in api["CAPS"]],
                                  opinion=note, watch="强烈追看",
                                  evidence={A: dict(line=n, quote=TEXT.splitlines()[n-1])})
                       for role, n, note in zip(api["SEATS"], [2, 4, 3, 2, 4],
                                              ["夹钥匙的动机需回源", "落地后谁捡决定可演性",
                                               "我想知道来意", "没看懂为何藏钥匙",
                                               "终于看见账簿里的东西了"])})


class Review(Project):
    def setUp(self):
        super().setUp()
        self.item = dict(self.put("草稿/分集/EP0001/正文/v001/剧本.md", TEXT), version="v001")
        self.args = dict(task="review", select=[A], round=ROUND)
        self.scope = self.call("freeze", items={A: self.item}, apply=True, **self.args)["scope_revision"]

    def score(self, r):
        return api["review_score"](r, {A: TEXT})["grade"]

    def test_exact_boundaries_and_threshold_fallback(self):
        for value, expected in [(69.999, "NOT_READY"), (70, "B"), (79.999, "B"),
                                (80, "A"), (89.999, "A"), (90, "S")]:
            self.assertEqual(self.score(report(value)), expected)
        for gate in api["GATES"]:
            incomplete = report(100)
            incomplete["gates"][gate] = None
            with self.assertRaises(ValueError):
                self.score(incomplete)
            r = report(100)
            r["gates"][gate] = "失败"
            self.assertEqual(self.score(r), "NOT_READY")
        r = report(100)
        r["priority"] = True
        self.assertEqual(self.score(r), "A")
        r["blocking"] = True
        self.assertEqual(self.score(r), "NOT_READY")
        for role, points, result in [("核心观众", 69, "B"), ("新观众", 79, "A"),
                                     ("商业主编", 77, "B"), ("故事主编", 87, "A")]:
            r = report(100)
            r["seats"][role] = report(points)["seats"][role]
            self.assertEqual(self.score(r), result)
        r = report(100)
        r["seats"]["新观众"]["watch"] = "不愿看"
        self.assertEqual(self.score(r), "A")
        r["seats"]["连看观众"]["watch"] = "不愿看"
        self.assertEqual(self.score(r), "B")
        self.assertEqual(api["CAPS"], (12, 13, 10, 10, 10, 12, 10, 8, 8, 7))
        self.assertEqual(api["WEIGHTS"], (25, 25, 17, 17, 16))

    def test_cold_material_and_evidence(self):
        cold = self.call("assemble", **self.args, idea="不要泄漏上轮分数", report=report(100))
        self.assertEqual(cold["bodies"], {A: TEXT})
        self.assertNotIn("report", cold)
        self.assertIn("冰山对白", cold["gates"])
        seat = self.call("assemble", seat="新观众", **self.args)
        self.assertEqual(seat["bodies"], cold["bodies"])
        self.assertNotIn("gates", seat)
        self.assertNotIn("recheck", seat)
        self.assertFalse(cold.get("idea"))
        r = report(90)
        r["scope_revision"] = self.scope
        r["assessment"] = self.put("评审/批次/" + ROUND + "/审稿意见.md", "合成数据，不能当作真实评审")
        clean = self.call("check", report=r, **self.args)
        self.assertEqual(clean["independence"], "NOT_EVALUATED")
        for mode in ("同一上下文", "作者模拟", "摘要"):
            self.call("check", 2, report=dict(r, mode=mode), **self.args)
        for mutate in (lambda s: s.pop("新观众"),
                       lambda s: s.update(新观众=s["故事主编"]),
                       lambda s: s["核心观众"]["revision"].update({A: digest("摘要")}),
                       lambda s: s["故事主编"]["evidence"][A].update(line=4),
                       lambda s: s["商业主编"]["scores"].__setitem__(0, 13)):
            bad = report(90)
            bad["scope_revision"] = self.scope
            bad["assessment"] = r["assessment"]
            mutate(bad["seats"])
            self.call("check", 2, report=bad, **self.args)
        r["disputes"] = [dict(evidence="SC01 夹钥匙")]
        self.call("check", 2, report=r, **self.args)
        r["disputes"][0]["ruling"] = "保留来意悬念，补藏钥匙的触发"
        self.assertEqual(self.call("check", report=r, **self.args), clean)
        self.put(self.item["file"], "摘要")
        self.call("assemble", 2, **self.args)
        self.put(self.item["file"], TEXT)
        self.assertEqual(self.call("assemble", **self.args), cold)

    def test_late_explanation_needs_explicit_risk_even_after_choice_one(self):
        key, folder = "EP0002", "评审/批次/B0002/R001/"
        item = dict(self.put("草稿/分集/EP0002/正文/v001/剧本.md", TEXT), version="v001")
        frozen = self.call("freeze", task="review", select=[key], round="B0002/R001",
                           items={key: item}, apply=True)
        r = dict(report(75), scope_revision=frozen["scope_revision"],
                 assessment=self.put(folder + "审稿意见.md", "第二集交代略晚，可能误读藏钥匙的目的"))
        for row in r["seats"].values():
            for field in ("revision", "evidence"):
                row[field][key] = row[field].pop(A)
        items = {key: dict(item, route="送审", review=self.put(folder + "评分.json", r),
                           manifest=self.put(folder + "送审清单.json", {key: item}),
                           basis=[self.put("来源/来意.md", "藏钥匙")])}
        for value in ("确认", "再看看", "拒绝"):
            self.call("publish", 2, items=items, expected=self.rev, decision=self.proof(value, items, value))
        self.publish(items, "知道第2集交代略晚，接受这版风险", value="接受风险",
                     grades={key: "B"}, risk="藏钥匙的目的可能被误读")
        self.assertEqual(self.call("recover")["items"][key]["grade"], "B")

    def test_risk_acceptance_does_not_raise_grade(self):
        folder = "评审/批次/" + ROUND
        r = report(95)
        r["gates"]["独立理解"] = "失败"
        r["scope_revision"] = self.scope
        r["assessment"] = self.put(folder + "/审稿意见.md", "合成测试，动机不足")
        items = {A: dict(self.item, route="送审", review=self.put(folder + "/评分.json", r),
                         manifest=self.put(folder + "/送审清单.json", {A: self.item}),
                         basis=[self.put("来源/原段.md", "藏钥匙")])}
        self.call("publish", 2, items=items, expected=self.rev, decision=self.proof("普通", items))
        self.publish(items, "风险", value="接受风险", grades={A: "NOT_READY"}, risk="藏钥匙动机不清")
        self.assertEqual(self.call("recover")["items"][A]["grade"], "NOT_READY")
        self.assertEqual(self.current(A), [TEXT])
        self.put(r["assessment"]["file"], "替换评审")
        self.call("resolve", 2, select=[A])

    def test_simulation_substitution_is_scope_bound_and_separate_from_risk(self):
        folder = "评审/批次/" + ROUND
        manifest = {A: self.item}
        r = report(82)
        r.update(mode="模拟预审", scope_revision=self.scope, assessment=self.put(folder + "/审稿意见.md", "模拟全文预审"))
        item = dict(self.item, route="送审", review=self.put(folder + "/评分.json", r),
                    manifest=self.put(folder + "/送审清单.json", manifest),
                    basis=[self.put("来源/设定.md", "钥匙藏在账簿中")])
        items = {A: item}
        self.call("publish", 2, expected=self.rev, items=items,
                  decision=self.proof("只接受风险", items, "接受风险"))
        other = self.call("freeze", task="review", items=manifest, round="B0001/R002", select=[A])
        wrong = self.proof("另一轮", manifest, "允许模拟预审", "降级替代", other["scope_revision"])
        item["exception"] = dict(file=wrong, sha256=digest((self.root / wrong).read_text().strip()))
        self.call("publish", 2, expected=self.rev, items=items, decision=self.proof("跨轮", items))
        name = self.proof("仅本批", manifest, "允许模拟预审", "降级替代", self.scope)
        text = (self.root / name).read_text(encoding="utf-8")
        item["exception"] = dict(file=name, sha256=digest(text.strip()))
        self.publish(items)
        self.assertEqual(self.current(A), [TEXT])
        (self.root / name).unlink()
        self.call("resolve", 2, select=[A])

    def test_same_scale_once_and_unrounded_fallback(self):
        from decimal import Decimal
        raw = report(80)
        raw["score_unit"] = "十分制"
        for row in raw["seats"].values():
            row.update(scores=[8] * 10, weighted_total=80)
        score = lambda r: api["review_score"](r, {A: TEXT})
        self.assertEqual(Decimal(score(raw)["total"]), 80)
        self.assertEqual(Decimal(score(report(80))["total"]), 80)
        raw["seats"]["故事主编"].update(scores=[8] + [0] * 9, weighted_total=9.6)
        self.assertEqual(Decimal(score(raw)["scores"]["故事主编"]), Decimal("9.6"))
        for bad in (dict(raw, score_unit="折算分"), dict(raw, score_unit="百分制"),
                    dict(raw, grade="S"), dict(raw, total=100)):
            with self.assertRaises(ValueError):
                score(bad)
        r = report(92)
        for seat in ("核心观众", "连看观众"):
            r["seats"][seat]["watch"] = "愿看"
        self.assertEqual(self.score(r), "A")
        for role, points in zip(api["SEATS"], (90, 86, 82, 80, 78)):
            r["seats"][role] = report(points)["seats"][role]
        self.assertEqual(Decimal(score(r)["total"]), Decimal("84.02"))
        self.assertEqual(self.score(r), "A")
        r["seats"] = dict(reversed(list(r["seats"].items())))
        self.assertEqual(Decimal(score(r)["total"]), Decimal("84.02"))
        r["seats"]["故事主编"]["panel_weight_percent"] = 16
        with self.assertRaises(ValueError):
            score(r)
        for role, points, grade in [("商业主编", 87.99, "A"), ("故事主编", 77.99, "B"),
                                    ("新观众", 79.99, "A"), ("核心观众", 69.99, "B")]:
            r = report(100)
            r["seats"][role] = report(points)["seats"][role]
            self.assertEqual(self.score(r), grade)

    def test_every_round_stops_and_leaked_first_read_cannot_be_reused(self):
        for folder in (ROUND, "B0001/R002"):
            args = dict(self.args, round=folder)
            frozen = self.call("freeze", items={A: self.item}, apply=True, **args)
            scope = frozen["scope_revision"]
            ref = self.put("评审/批次/" + folder + "/审稿意见.md", "合成原评，仅测停点")
            for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
                for value, grade in ((69, "NOT_READY"), (70, "B"), (80, "A"), (90, "S")):
                    r = dict(report(value), scope_revision=scope, assessment=ref)
                    out = self.call("check", report=r, mode=mode, **args)
                    self.assertEqual((out["grade"], out["decision"], out["selected_action"]),
                                     (grade, "AWAITING_USER_DECISION", "NONE"))
                    self.assertEqual(out["allowed_user_actions"], ["PROCEED_CURRENT", "REFINE_OR_REWRITE"])
                    self.assertEqual(out["risk_acceptance_required"], value < 80)
            if folder != ROUND:
                self.assertNotEqual(scope, self.scope)
                self.call("check", 2, report=dict(r, scope_revision=self.scope), **args)
                self.call("check", 2, report=dict(r, assessment=previous), **args)
            previous = ref
            r["seats"]["新观众"]["exposure"] = "上轮总分"
            self.call("check", 2, report=r, **args)
            self.assertFalse((self.root / "定稿/当前.json").exists())

    def test_freeze_whole_batch_only(self):
        args = dict(self.args, round="B0002/R001")
        for item in (dict(self.item, lines=[1, 4]), dict(self.item, version="v002"),
                     dict(self.item, file="来源/摘要.md")):
            self.call("freeze", 2, items={A: item}, **args)
        for prefix in ("第二集", "【创作笔记】", "剧情摘要：", "上轮总分：88"):
            item = dict(self.put(self.item["file"], prefix + "\n" + TEXT), version="v001")
            self.call("freeze", 2, items={A: item}, **args)
        self.put(self.item["file"], TEXT)
        batch = {A: self.item}
        for key in ("EP0003", "EP0002"):
            file = "草稿/分集/" + key + "/正文/v001/剧本.md"
            batch[key] = dict(self.put(file, "SC01 院内\n钥匙在石阶上停住。" + key), version="v001")
            args["select"] = sorted(batch)
            if len(batch) == 2:
                self.call("freeze", 2, items=batch, **args)
        out = self.call("freeze", items=batch, apply=True, **args)
        self.assertEqual(set(out["bodies"]), set(batch))
        self.call("freeze", 2, items={A: self.item}, apply=True, **dict(self.args, round=args["round"]))
        self.assertEqual(self.call("assemble", **args)["bodies"], out["bodies"])

    def test_external_silent_sequence_is_read_only(self):
        text = "SC01 雪地\n她解下玉佩。\n将它压在回书上。\n她折回去，抽走回书。"
        item = dict(self.put("来源/无声片.md", text), version="来稿甲")
        args = dict(task="review", round="B0002/R001", select=["SEQ0001"])
        self.call("freeze", apply=True, items={"SEQ0001": item}, **args)
        self.assertEqual(self.call("assemble", seat="核心观众", **args)["bodies"], {"SEQ0001": text})
        self.assertEqual((self.root / item["file"]).read_text(encoding="utf-8"), text)


class Reassessment(Project):
    def test_new_candidate_then_new_cold_decision(self):
        if __package__:
            from .test_screenplay_revision import cycle, draft, evidence, NEW, OLD
        else:
            from test_screenplay_revision import cycle, draft, evidence, NEW, OLD
        import json
        grant = cycle(self)
        items = {A: draft(self, A, NEW, "v002")}
        args = dict(round="B0001/R002", select=[A], task="review")
        self.call("freeze", 2, items=items, apply=True, **args)
        refs = evidence(self, items)
        sent = self.call("revise", **grant, items=items, **refs, apply=True)
        original = self.root / grant["decision"]
        proof = json.loads(original.read_text(encoding="utf-8"))
        self.put(grant["decision"], dict(proof, revoked=True))
        self.call("freeze", 2, items=items, apply=True, **args)
        self.put(grant["decision"], proof)
        path = self.root / refs["recheck"]["file"]
        raw = path.read_bytes()
        path.unlink()
        self.call("freeze", 2, items=items, apply=True, **args)
        path.write_bytes(raw)
        frozen = self.call("freeze", items=items, apply=True, **args)
        self.assertEqual(frozen["bodies"], {A: NEW})
        self.assertEqual(self.call("assemble", task="review", round=ROUND, select=[A])["bodies"], {A: OLD})
        for role in api["SEATS"]:
            cold = self.call("assemble", seat=role, idea="目标等级 S", report=report(82), **args)
            self.assertEqual(cold["bodies"], {A: NEW})
            self.assertFalse(any(k in cold for k in ("review", "score", "regression", "methods", "pipeline")))
            self.assertNotIn("旧评", str(cold))
            self.assertNotIn("目标等级", str(cold))
            self.call("assemble", 2, seat=role, compare_revision=True, **args)
        prefix = "评审/批次/B0001/R002/"
        ref = self.put(prefix + "审稿意见.md", "新损失：缩句后急迫感更强，但索要对象不够明确。再看看。")
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            for points, grade in ((68, "NOT_READY"), (75, "B"), (82, "A"), (93, "S")):
                r = dict(report(points), scope_revision=frozen["scope_revision"], assessment=ref)
                for role, row in r["seats"].items():
                    row.update(revision=frozen["revision"], evidence={A: dict(line=2, quote="账簿给我。")},
                               opinion=role + "复读缩短后的请求")
                self.call("check", 2, report=dict(r, exposure="已知首轮分数"), **args)
                out = self.call("check", mode=mode, reply="再看看", report=r, **args)
                self.assertEqual((out["grade"], out["decision"], out["selected_action"]),
                                 (grade, "AWAITING_USER_DECISION", "NONE"))
        self.assertEqual(self.call("assemble", compare_revision=True, **args)["regression"],
                         sent["regression"])
        self.call("revise", 2, before=items, items=grant["before"], decision=grant["decision"], apply=True)
        self.assertFalse((self.root / "评审/批次/B0001/R003").exists())
        self.assertFalse((self.root / "定稿").exists())
        resume = dict(ref, file="剧本创作/" + ref["file"], unit=args["round"], revision="v002")
        reopened = self.call("assemble", task="review", resume=resume, reply="再看看")
        self.assertIn("新损失", reopened["resume"]["text"])
        self.assertNotIn("revision", reopened["methods"])
        self.assertNotIn("planning", reopened)
        self.assertFalse((self.root / "评审/批次/B0001/R003").exists())

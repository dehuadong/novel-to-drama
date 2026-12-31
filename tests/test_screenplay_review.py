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
        self.call("freeze", items={A: self.item}, apply=True, **self.args)

    def score(self, r):
        return api["review_score"](r, {A: TEXT})["grade"]

    def test_exact_boundaries_and_threshold_fallback(self):
        for value, expected in [(69.999, "NOT_READY"), (70, "B"), (79.999, "B"),
                                (80, "A"), (89.999, "A"), (90, "S")]:
            self.assertEqual(self.score(report(value)), expected)
        for gate in api["GATES"]:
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
        self.assertFalse(cold.get("idea"))
        r = report(90)
        r["assessment"] = self.put("评审/审稿意见.md", "合成数据，不能当作真实评审")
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

    def test_risk_acceptance_does_not_raise_grade(self):
        folder = "评审/批次/" + ROUND
        r = report(95)
        r["gates"]["独立理解"] = "失败"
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
        r.update(mode="模拟预审", assessment=self.put(folder + "/审稿意见.md", "模拟全文预审"))
        item = dict(self.item, route="送审", review=self.put(folder + "/评分.json", r),
                    manifest=self.put(folder + "/送审清单.json", manifest),
                    basis=[self.put("来源/设定.md", "钥匙藏在账簿中")])
        items = {A: item}
        self.call("publish", 2, expected=self.rev, items=items,
                  decision=self.proof("只接受风险", items, "接受风险"))
        name = self.proof("仅本批", manifest, "允许模拟预审", "降级替代")
        text = (self.root / name).read_text(encoding="utf-8")
        item["exception"] = dict(file=name, sha256=digest(text.strip()))
        self.publish(items)
        self.assertEqual(self.current(A), [TEXT])
        (self.root / name).unlink()
        self.call("resolve", 2, select=[A])

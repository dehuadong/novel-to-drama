"""Synthetic review cycles. No simulated opinion represents a real independent reader."""
if __package__:
    from .test_screenplay_publication import Project, A, B, api, digest
    from .test_screenplay_review import report
else:
    from test_screenplay_publication import Project, A, B, api, digest
    from test_screenplay_review import report


OLD = "第一场 夜\n甲：请你把账簿递过来。\n第二场 夜\n乙却先把灯吹灭。\n乙：不许拆封！\n第三场 夜\n甲摸到封底的凸印。\n甲：是旧印。"
NEW = OLD.replace("请你把账簿递过来。", "账簿给我。").replace("凸印", "刻痕")
FOLDER = "评审/批次/B0001/R001/"
LOCK = dict(kind="逐字", scene="第二场 夜", speaker="乙", quote="不许拆封！")
NOTES = [
    "来源仍是以触摸认印，封口未拆", "甲追索、乙避让，灭灯仍是反制", "先摸再认，未提前知情",
    "第三场出口仍为认印", "第二场乙的不许拆封原句仅一次", "灭灯迫使甲改摸封底",
    "不看说明也能读出索簿受阻", "首批无前集，后集不得复位点灯", "旧印问题得到触觉回答",
    "同夜，灯灭后无目读", "第二场原样，乙仍有理由灭灯", "首句由客套改急索，第三场明确触感"]


def draft(x, key, body, version="v001"):
    return dict(x.put("草稿/" + api["location"](key, version), body), version=version)


def reviewed(x, docs, folder="B0001/R001", score=82):
    prefix = "评审/批次/" + folder + "/"
    items = {k: draft(x, k, body) for k, body in docs.items()}
    snap = x.call("freeze", task="review", items=items, select=list(items), round=folder, apply=True)
    ref = x.put(prefix + "审稿意见.md", "旧评建议缩短索簿，仍须触印才认。")
    r = dict(report(score), assessment=ref, scope_revision=snap["scope_revision"])
    for role, row in r["seats"].items():
        row.update(revision=snap["revision"], opinion=role + "核对索簿与认印",
                   evidence={k: dict(line=2, quote=v.splitlines()[1]) for k, v in docs.items()})
    x.put(prefix + "评分.json", r)
    return items, ref


def cycle(x, spans=None, rewrite=False, protect=None):
    before, ref = reviewed(x, {A: OLD})
    policy = dict(review=ref, protect={A: [LOCK] if protect is None else protect})
    if not rewrite or spans is not None:
        policy["ranges"] = {A: spans if spans is not None else [[2, 2], [7, 7]]}
    name = x.proof("一次", before, "重写" if rewrite else "精修", "返修", **policy)
    return dict(before=before, decision=name)


def evidence(x, items, folder=FOLDER):
    audit = x.put(folder + "复核.md", "\n".join(NOTES))
    audit["regression"] = {key: [i, i] for i, key in enumerate(api["REGRESSION"], 1)}
    return dict(recheck=audit, comparisons={
        k: x.put(str(item["file"]).replace("剧本.md", "改动对照.md"), "第2行缩短，未动第2场，先摸后认。")
        for k, item in items.items()})


class Revision(Project):
    def test_one_grant_one_candidate_and_unchanged_context(self):
        args = cycle(self, [2, 2])
        new = OLD.replace("请你把账簿递过来。", "账簿。给我。")
        bad = draft(self, A, new.replace("吹灭", "点亮"), "v002")
        self.call("revise", 2, items={A: bad}, apply=True, **args)
        original_round = {p: p.read_bytes() for p in (self.root / FOLDER).iterdir() if p.is_file()}
        good = {A: draft(self, A, new, "v002")}
        args.update(evidence(self, good), apply=True)
        clean = self.call("revise", items=good, **args)
        self.assertEqual(self.call("revise", items=good, **args), clean)
        self.assertEqual({p: p.read_bytes() for p in original_round}, original_round)
        self.assertTrue((self.root / FOLDER / "复核.md").is_file())
        self.assertTrue((self.root / "评审/返修/B0001/R001.json").is_file())
        self.assertEqual((self.root / good[A]["file"]).read_text(encoding="utf-8"), new)
        third = {A: draft(self, A, new.replace("给我", "拿来"), "v003")}
        self.call("revise", 2, items=third, **dict(args, **evidence(self, third)))
        self.assertEqual((self.root / args["before"][A]["file"]).read_text(encoding="utf-8"), OLD)
        self.assertFalse((self.root / "定稿").exists())
        self.assertFalse((self.root / "评审/批次/B0001/R002").exists())
        self.put(FOLDER + "审稿意见.md", "擅改意见")
        self.call("revise", 2, items=good, **args)

    def test_rewrite_requires_fresh_decision_after_new_loss(self):
        rule = dict(LOCK, kind="揭示时点", constraint="须摸到封底才认印")
        args = cycle(self, rewrite=True, protect=[LOCK, rule])
        for changed in ("不许拆封。", "不许拆封！\n乙：不许拆封！"):
            bad = draft(self, A, NEW.replace("不许拆封！", changed), "v002")
            self.call("revise", 2, items={A: bad}, **args)
        early = draft(self, A, NEW.replace("账簿给我", "旧印给我"), "v002")
        out = self.call("revise", items={A: early}, **args)
        self.assertEqual(out["professional"], "NOT_EVALUATED")
        self.assertEqual(out["constraints"][A], ["须摸到封底才认印"])
        pending = evidence(self, {A: early})
        pending["recheck"]["regression"]["故事"] = "甲第2行已知旧印，先回查触摸时点"
        failed = self.call("revise", 2, items={A: early}, apply=True, **args, **pending)
        self.assertIn("甲第2行已知旧印", failed["diagnostics"][0]["actual"])
        self.assertFalse((self.root / "评审/返修").exists())
        good = {A: draft(self, A, NEW, "v002")}
        self.call("revise", items=good, apply=True, **args, **evidence(self, good))
        self.call("revise", 2, decision=args["decision"], before=good, items=args["before"], apply=True)
        self.assertFalse((self.root / "定稿").exists())

    def test_disjoint_windows_do_not_license_the_gap(self):
        args = cycle(self)
        for word in ("却", "先"):
            bad = draft(self, A, NEW.replace(word, ""), "v002")
            out = self.call("revise", 2, items={A: bad}, **args)
            self.assertIn("第4行", out["diagnostics"][0]["actual"])
        longer = NEW.replace("账簿给我。", "账簿。\n甲伸手。")
        good = {A: draft(self, A, longer, "v002")}
        self.call("revise", 2, items=good, **args)
        self.call("revise", 2, items=good, line_counts={A: {"4": 2}}, **args)
        self.call("revise", items=good, line_counts={A: {"2": 2}}, **args)
        self.assertFalse((self.root / "评审/返修").exists())

    def test_each_regression_reference_and_changed_inputs(self):
        args = cycle(self)
        items = {A: draft(self, A, NEW, "v002")}
        args.update(evidence(self, items), items=items)
        clean = self.call("revise", **args)
        self.assertEqual(list(clean["regression"].values()), NOTES)
        rows = args["recheck"]["regression"]
        for key in list(rows):
            span = rows.pop(key)
            self.assertIn(key, str(self.call("revise", 2, apply=True, **args)))
            rows[key] = span
            self.assertEqual(self.call("revise", **args), clean)
        for ref in (args["recheck"], args["comparisons"][A], args["before"][A], items[A]):
            path = self.root / ref["file"]
            raw = path.read_bytes()
            path.unlink()
            self.call("revise", 2, apply=True, **args)
            path.write_bytes(raw)
            self.assertEqual(self.call("revise", **args), clean)
        self.assertFalse((self.root / "评审/返修").exists())

    def test_batch_rewrite_binds_the_whole_combination(self):
        second = "第二集\n乙收回账簿。\n甲攥住灯芯。"
        old, ref = reviewed(self, {A: OLD, B: second})
        name = self.proof("跨集", old, "重写", "返修", review=ref)
        items = {A: draft(self, A, NEW, "v002"), B: draft(self, B, second.replace("收回", "夺回"), "v002")}
        args = dict(before=old, decision=name, items=items, apply=True, **evidence(self, items))
        self.call("revise", 2, **dict(args, items={A: items[A]}))
        self.call("revise", **args)
        subset = dict(items, **{B: old[B]})
        self.call("revise", 2, **dict(args, items=subset, **evidence(self, {A: items[A]})))
        self.assertEqual(self.call("revise", **args)["changes"][B][0], digest(second))

    def test_bad_limits_and_changed_review_never_bind(self):
        for spans in ([[2, 4], [4, 7]], [[7, 7], [2, 2]], [[0, 2]], [[True, 2]], [[2, 9]]):
            args = cycle(self, spans)
            items = {A: draft(self, A, NEW, "v002")}
            self.call("revise", 2, items=items, **args)
        args = cycle(self)
        other = self.put(FOLDER + "审稿意见.md", "另一稿的意见")
        self.call("revise", 2, items=items, **args)
        args["decision"] = self.proof("改绑", args["before"], "重写", "返修", review=other)
        self.assertIn("原评与评分", str(self.call("revise", 2, items=items, **args)))
        self.assertFalse((self.root / "评审/返修").exists())

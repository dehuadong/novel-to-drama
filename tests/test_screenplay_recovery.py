if __package__:
    from .test_screenplay_publication import Project, A, B, C, digest
else:
    from test_screenplay_publication import Project, A, B, C, digest


class Recovery(Project):
    def test_mixed_collection_formal_alias_and_missing_episode(self):
        first = self.put("来源/EP001_SCRIPT.md", "甲出门。")
        alias = self.put("来源/1.md", "甲出门。")
        mixed = self.put("来源/合稿.md", "第二集\n乙上车。\n第三集\n车坏了。")
        raw = self.call("resolve", 2, task="source", sources=[dict(file=str(self.root / r["file"])) for r in (first, alias, mixed)],
                        expected=["1", "2", "3", "4"])
        self.assertEqual(len(raw["units"]), 3)
        self.assertEqual(len(raw["units"][0]["origins"]), 2)
        items = {}
        for key, unit in zip((A, B, C), raw["units"]):
            origin = unit["origins"][0]
            items[key] = dict(route="原件", file=origin["name"], version="v001",
                              lines=[origin["first"], origin["last"]], sha256=unit["sha256"],
                              basis=[self.put("评审/评估.md", "核对原稿")])
        self.publish(items)
        self.assertEqual(self.current(C), ["第三集\n车坏了。"])
        self.assertEqual(self.current(A, B, C), [u["text"] for u in raw["units"]])
        self.call("resolve", 2, select=[C], expected_units=[A, B, C])
        self.assertFalse((self.root / "交付").exists())

    def test_60_units_only_one_selected(self):
        sources = [self.put(f"来源/EP{n:03d}_SCRIPT.md", f"人物离开第{n}站。") for n in range(1, 61)]
        full = self.call("resolve", task="source", sources=[dict(file=str(self.root / r["file"])) for r in sources], select=["3"])
        self.assertEqual(len(full["units"]), 1)
        items = {f"EP{n:04d}": dict(ref, route="原件", version="v001",
                                   basis=[self.put("评审/评估.md", "已核范围")])
                 for n, ref in enumerate(sources, 1)}
        self.publish(items)
        subset = self.call("resolve", select=[C])
        self.assertEqual(full["scanned_bytes"], sum((self.root / r["file"]).stat().st_size for r in sources))
        self.assertEqual(subset["scanned_bytes"], len("人物离开第3站。".encode()))
        self.assertEqual(subset["units"][0]["text"], "人物离开第3站。")
        self.assertEqual(len(subset["units"]), 1)
        (self.root / sources[-1]["file"]).unlink()
        self.assertEqual(self.call("resolve", select=[C]), subset)

    def test_same_name_changed_text_or_missing_basis_and_restoration(self):
        item = self.source("甲把票递给乙。")
        self.publish({B: item})
        clean = self.call("recover")
        for path in [item["file"], item["basis"][0]["file"], "来源/选用.json"]:
            target = self.root / path
            original = target.read_bytes()
            target.unlink()
            self.call("recover", 2, completed=True)
            self.call("resolve", 2, select=[B])
            target.write_bytes(original)
            self.assertEqual(self.call("recover"), clean)
        source = self.root / item["file"]
        old = source.read_bytes()
        for text in ("甲没有交票。", "甲把票  递给乙。"):
            source.write_text(text, encoding="utf-8")
            self.call("resolve", 2, select=[B])
        source.write_bytes(old)
        source.rename(self.root / "来源/新位置.md")
        self.call("recover", moves={B: "来源/新位置.md"}, expected=self.rev, apply=True)
        self.assertEqual(self.current(B), ["甲把票递给乙。"])

    def test_rejected_newer_candidates_and_past_delivery_do_not_select(self):
        self.publish({B: self.source("第二集原文")})
        self.put("草稿/分集/EP0002/正文/v999/剧本.md", "最新拒稿")
        self.put("交付/F0001/EP0002.md", "旧交付")
        (self.root / "定稿/当前.json").unlink()
        self.assertEqual(self.call("recover", apply=True)["revision"], self.rev)
        self.assertEqual(self.current(B), ["第二集原文"])
        self.publish({B: None}, "撤回", value="撤回", previous={B: digest("第二集原文")})
        (self.root / "定稿/当前.json").unlink()
        self.assertEqual(self.call("recover", apply=True)["items"], {})
        self.call("resolve", 2, select=[B])

    def test_transitive_staleness_and_unrelated_reuse(self):
        first = self.source("约在城南")
        second = self.source("去城南", uses={A: first["sha256"]})
        third = self.source("南门见面", uses={B: second["sha256"]})
        self.publish({A: first, B: second, C: third, "EP0004": self.source("独立支线")})
        new = {A: self.source("约在城北", "v002")}
        impact = self.call("impact", items=new)
        self.assertEqual(impact["pending"], {B: [A], C: [B]})
        self.assertEqual(impact["changes"][A]["version"], {"before": "v001", "after": "v002"})
        self.assertEqual(impact["unaffected"], ["EP0004"])
        self.assertEqual(self.current(C), ["南门见面"])
        self.publish(new, "换地点")
        self.call("resolve", 2, select=[C])
        self.assertEqual(self.current("EP0004"), ["独立支线"])
        index = self.root / "定稿/当前.json"
        original = index.read_bytes()
        index.write_bytes(b"{")
        self.call("recover", apply=True)
        self.assertEqual(index.read_bytes(), original)

    def test_old_decision_cannot_reactivate_or_relabel_a_version(self):
        old = {B: self.source("第二集\n甲交钥匙")}
        self.publish(old)
        for bad in ("第二集\n甲没交", "第三集\n甲到场"):
            items = {B: self.source(bad)}
            self.call("publish", 2, items=items, decision=self.proof(bad.replace("\n", ""), items),
                      expected=self.rev, apply=True)
        self.publish({B: self.source("第二集\n乙拿走钥匙", "v002")}, "更新")
        self.call("publish", 2, items=old, decision="来源/选用.json", expected=self.rev, apply=True)
        self.assertEqual(self.current(B), ["第二集\n乙拿走钥匙"])

    def test_missing_receipt_does_not_promote_candidate(self):
        self.publish({A: self.source("甲开门")})
        path = self.root / "定稿/当前.json"
        path.unlink()
        decision = self.root / "来源/选用.json"
        proof = decision.read_bytes()
        decision.unlink()
        self.call("recover", 2, apply=True, completed=True)
        self.assertFalse(path.exists())
        decision.write_bytes(proof)
        self.call("recover", apply=True)
        self.assertEqual(self.current(A), ["甲开门"])

    def test_withdrawal_requires_its_decision_and_never_revives_old_text(self):
        first = self.source("桥已断。")
        self.publish({A: first, B: self.source("绕道。", uses={A: first["sha256"]})})
        self.assertEqual(self.call("impact", items={A: None})["pending"], {B: [A]})
        self.publish({A: None}, "撤", value="撤回", previous={A: first["sha256"]})
        path = self.root / "来源/撤.json"
        proof = path.read_bytes()
        path.unlink()
        (self.root / "定稿/当前.json").unlink()
        self.call("recover", 2, apply=True)
        path.write_bytes(proof)
        self.assertEqual(self.call("recover", apply=True)["pending"], {B: [A]})
        self.call("resolve", 2, select=[A])
        self.call("resolve", 2, select=[B])

    def test_multiple_actual_parents_and_cycle(self):
        one, two = self.source("甲欠债。"), self.source("乙担保。")
        third = self.source("乙代偿。", uses={A: one["sha256"], B: two["sha256"]})
        self.call("impact", 2, items={C: third, B: two, A: dict(one, uses={C: third["sha256"]})})
        self.publish({C: third, B: two, A: one})
        updated = {A: self.source("甲清偿。", "v002"), B: self.source("乙拒保。", "v002")}
        self.assertEqual(self.call("impact", items=updated)["pending"], {C: [A, B]})
        self.publish(updated, "清偿")
        clean = self.call("recover")
        self.assertEqual(clean["pending"], {C: [A, B]})
        (self.root / "定稿/当前.json").unlink()
        self.assertEqual(self.call("recover", apply=True), clean)
        self.assertIn("回查 EP0001、EP0002", (self.root / "定稿/查阅.md").read_text(encoding="utf-8"))

    def test_unlocated_reference_is_unknown_not_independent(self):
        item = self.source("驿使折返。", uses={A: digest("驿路封闭。")})
        preview = self.call("impact", 1, items={B: item})
        self.assertEqual(preview["mechanical"], "FAIL")
        self.assertEqual(preview["pending"], {B: [A]})
        self.assertIn("UNKNOWN", [d["status"] for d in preview["diagnostics"]])
        self.assertFalse((self.root / "定稿").exists())
        self.publish({A: self.source("驿路封闭。")})
        self.assertEqual(self.call("impact", items={B: item})["pending"], {})

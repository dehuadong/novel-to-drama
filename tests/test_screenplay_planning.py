"""A flashback changes presentation order without reversing the handoff."""
from test_screenplay_story import Installed, bible, fact, story


def plan():
    return dict(story(), **{
        "首集": fact("scene", "第一集场1", "妹握账本拒签。为什么？", "认", "后集",
                   primary=["认"], time=2, show=1, carry={"账": "后集"}, incoming={"账": "妹手中"}),
        "后集": fact("scene", "第二集场1", "回忆，姐交本，妹摸到暗记。", "交",
                   primary=["交"], time=1, show=2, outgoing={"账": "妹手中"}),
        "谜": fact("promise", "总表第一行", "以交本解答拒签。", "首集", "后集", seed="首集", payoff="后集")
    })


class Planning(Installed):
    def test_plan_without_other_methods(self):
        for path in self.refs.glob("*.md"):
            if path.name != "episode-planning.md":
                path.unlink()
        for idea in ("短剧两集，逐步", "单元剧本案闭合", "电影序列，连续"):
            data = self.call("plan", command="assemble", idea=idea)
            self.assertEqual(data["idea"], idea)
            self.assertEqual(data["methods"], {"plan": (self.refs / "episode-planning.md")
                                              .read_text(encoding="utf-8")})
        self.call("story", 2, "assemble", idea="全剧")

    def test_primary_coverage_and_legal_echo(self):
        facts = plan()
        facts["首集"]["uses"]["交"] = "1"
        facts["首集"]["primary"].append("交")
        self.assertEqual(self.call("plan", 1, facts=facts)["primary"]["交"], ["首集", "后集"])
        facts["首集"].update(primary=["认"], echo=["交"])
        self.call("plan", facts=facts)
        facts["后集"]["primary"] = []
        self.call("plan", 1, facts=facts)
        self.call("plan", 2, facts=facts, partial=True)
        facts["交"]["selected"] = False
        self.call("plan", facts=facts)

    def test_cross_cut_handoff_and_rebuild(self):
        facts = plan()
        clean = self.call("plan", facts=facts)
        facts["首集"]["incoming"]["账"] = "官手中"
        bad = self.call("plan", 1, facts=facts)
        self.assertEqual(bad["diagnostics"][0]["field"], "首集.incoming.账")
        del facts["首集"]["incoming"]
        self.call("plan", 2, facts=facts)
        facts["首集"]["incoming"] = {"账": "妹手中"}
        self.assertEqual(clean, self.call("plan", facts=facts))

    def test_payoff_missing_reversed_or_same_scene(self):
        facts = plan()
        del facts["谜"]["payoff"]
        self.call("plan", 1, facts=facts)
        self.call("plan", 2, facts=facts, partial=True)
        facts["谜"]["payoff"] = "后集"
        facts["后集"]["show"] = 0
        self.call("plan", 1, facts=facts)
        facts["后集"]["show"] = 2
        self.call("plan", facts=facts)
        facts["谜"]["payoff"] = "首集"
        self.assertEqual(self.call("plan", facts=facts)["professional"], "NOT_EVALUATED")

    def test_removed_cause_keeps_downstream_and_excludes_namesake(self):
        facts = plan()
        del facts["交"]
        bad = self.call("plan", 2, "impact", facts=facts, before=plan())
        self.assertEqual(bad["changed"], ["交"])
        self.assertCountEqual(bad["affected"], ["认", "首集", "后集", "谜"])
        self.assertIn("官", bad["outside"])
        self.assertTrue(any(d["field"] == "后集.uses" for d in bad["diagnostics"]))
        facts["交"] = story()["交"]
        clean = self.call("plan", command="impact", facts=facts, before=plan())
        self.assertEqual(clean["affected"], [])
        self.assertEqual(clean["changed"], [])

    def test_changed_text_without_version_bump_and_no_runtime_log(self):
        facts = plan()
        facts["妹"]["text"] = "船工同意替姐签字。"
        result = self.call("plan", command="impact", facts=facts, before=plan())
        self.assertEqual(result["changed"], ["妹"])
        self.assertIn("谜", result["affected"])
        facts["妹"]["log"] = "已完成"
        self.assertEqual(result, self.call("plan", command="impact", facts=facts, before=plan()))
        facts["妹"]["revision"] = "2"
        self.call("plan", 1, "impact", facts=facts, before=plan())

    def test_duplicate_in_same_scene_and_disconnected_cycle(self):
        facts = plan()
        facts["首集"]["primary"].append("认")
        self.call("plan", 1, facts=facts)
        facts["首集"]["primary"].pop()
        facts["妹"]["uses"] = {"认": "1"}
        bad = self.call("plan", 2, facts=facts)
        self.assertIn("妹", [d["field"] for d in bad["diagnostics"]])
        facts["妹"]["uses"]["卷"] = "1"
        self.call("plan", facts=facts)

    def test_removed_event_even_if_consumer_deleted_too(self):
        facts = plan()
        for removed in ("首集", "认", "谜"):
            del facts[removed]
        data = self.call("plan", 2, "impact", facts=facts, before=plan())
        self.assertIn(["认"], [d["actual"] for d in data["diagnostics"]])

    def test_consume_story_before_scene_assignment(self):
        facts = bible()
        (self.refs / "story-bible.md").unlink()
        data = self.call("plan", command="assemble", facts=facts)
        self.assertEqual(list(data["methods"]), ["plan"])
        self.assertEqual(data["context"]["量"]["text"], "交本不可删，拒签后停航。")
        self.assertFalse(data["context"]["量"]["exact_count_locked"])
        self.assertEqual(data["context"]["疑"]["payoff"], "交")
        incomplete = self.call("plan", 1, facts=facts)
        self.assertIn("认.primary", [d["field"] for d in incomplete["diagnostics"]])
        facts["规"]["revision"] = "2"
        bad = self.call("plan", 1, "assemble", facts=facts)
        self.assertEqual(bad["diagnostics"][0]["gate_id"], "SCREENPLAY-STORY")
        self.assertEqual(data, self.call("plan", command="assemble", facts=bible()))

    def test_event_promise_cannot_be_paid_with_a_scene_reference(self):
        facts = dict(plan(), **bible())
        self.call("plan", facts=facts)
        facts["疑"]["payoff"] = "后集"
        facts["疑"]["uses"]["后集"] = "1"
        bad = self.call("plan", 1, facts=facts)
        self.assertEqual(bad["diagnostics"][0]["field"], "疑.payoff")
        facts["疑"] = bible()["疑"]
        self.call("plan", facts=facts)

"""A flashback changes presentation order without reversing the handoff."""
import hashlib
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
            if path.name not in ("episode-planning.md", "screenplay-gate-engine.md"):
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


def numbered():
    rows = dict(plan(), **bible())
    rows["约"] = fact("contract", "总表", "两集，先拒签再补交账。", "量", capacity_id="量",
                     episode_count_mode="USER_DEFINED", user_requested_episode_count=2, exact_episode_count=2)
    for i, key in enumerate(("首集", "后集"), 1):
        rows[key]["episode"] = i
        rows[key]["uses"]["约"] = "1"
    rows["后集"]["first_action"] = "交本"
    rows["谜"].update(hook_type="EVIDENCE", next_action="交本", next_scene="后集", payoff_episode=2)
    return rows


class EpisodeGate(Installed):
    def choose(self, text, **kw):
        return self.call("plan", command="assemble", facts=kw.pop("facts", bible()),
                         reply=text, **kw)["planning"]

    def test_missing_and_empty_scene_method(self):
        path = self.refs / "screenplay-gate-engine.md"
        raw = path.read_text(encoding="utf-8")
        clean = self.choose("1")
        start, end = raw.index("### Gate 3:"), raw.index("### Gate 4:")
        for i in (start, raw.index("\n", start) + 1):
            path.write_text(raw[:i] + raw[end:], encoding="utf-8")
            bad = self.call("plan", 2, "assemble", reply="1", facts=bible())
            self.assertIn("Gate 3", str(bad))
            self.assertNotIn("planning", bad)
            path.write_text(raw, encoding="utf-8")
            self.assertEqual(self.choose("1"), clean)

    def test_story_is_not_the_answer(self):
        for text in ("2", "60集", "电影票"):
            out = self.call("plan", command="assemble", facts=bible(), idea=text)
            self.assertEqual(out["planning"], self.choose(""))
            self.assertIn("不可逆新局面", out["gates"])
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            self.assertEqual(self.choose("", mode=mode, user_requested_episode_count=60),
                             self.choose("2，60集"))
            for n in (1, 2):
                self.assertEqual(self.choose(str(n), mode=mode, episode_count_mode="USER_DEFINED"),
                                 self.choose(str(n) + "集"))
            self.assertNotIn("exact_episode_count", self.choose("50或60集", mode=mode))

    def test_menu_and_existing_choices(self):
        menu = self.choose("开始")
        self.assertIn("1. 智能推荐集数（推荐）\n2. 用户自定义集数", menu["question"])
        for text in ("60秒", "第60集", "先写三集", "每批3集"):
            self.assertEqual(self.choose(text), menu)
        for text in ("自定义", "2", "选2", "选择2", "选第2项", "2，", "0", "-1", "50至60集", "50集或60集"):
            for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
                answer = self.choose(text, mode=mode)
                self.assertEqual(answer["question"], "请告诉我想制作的总集数，例如：60集")
                self.assertNotIn("exact_episode_count", answer)
        for text in ("电影", "单篇"):
            self.assertEqual(self.choose("", format=text), dict(status="SEQUENCE"))
        for text in ("2，60集", "我想做60集", "2,60集", "自定义六十集", "一步步来，60集", "60集"):
            self.assertEqual(self.choose(text)["user_requested_episode_count"], 60)
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            self.assertEqual(self.choose("继续", mode=mode, user_requested_episode_count=2),
                             self.choose("2集"))

    def test_new_reply_conflicts_with_prior_count(self):
        for mode in ("STEPWISE", "FULL_SCRIPT_PIPELINE"):
            conflict = self.choose("2，60集", mode=mode, user_requested_episode_count=50)
            self.assertEqual(conflict["status"], "AWAITING_CONFIRMATION")
            self.assertNotIn("exact_episode_count", conflict)
            self.assertIn("50集", conflict["question"])
            self.assertIn("60集", conflict["question"])
            question = conflict["question"]
            resume = dict(unit="全剧", revision="v1", text=question,
                          sha256=hashlib.sha256(question.encode()).hexdigest())
            # Conflicting targets stay in the question until the user supplies the effective one.
            self.assertEqual(self.choose("继续", mode=mode, episode_count_mode="USER_DEFINED",
                                         resume=resume)["status"], "AWAITING_CONFIRMATION")
            self.assertEqual(self.choose("60", mode=mode, episode_count_mode="USER_DEFINED",
                                         resume=resume), self.choose("60集"))
            self.assertEqual(self.choose("60集", mode=mode, episode_count_mode="SMART_RECOMMENDED"),
                             self.choose("60集"))

    def test_smart_default_and_boundary(self):
        auto = self.choose("", mode="FULL_SCRIPT_PIPELINE")
        self.assertEqual(auto, self.choose("1"))
        self.assertIsNone(auto["user_requested_episode_count"])
        self.assertEqual(auto["exact_episode_count"], 2)
        self.assertEqual(self.choose("智能推荐", exact_episode_count=1)["exact_episode_count"], 1)
        self.call("plan", 2, "assemble", facts=bible(), reply="1", exact_episode_count=3)
        self.assertEqual(self.choose("1", facts=story())["status"], "NEED_CAPACITY")

    def test_only_informed_override_for_current_loss(self):
        rows = bible()
        rows["量"].update(episode_range_min=40, episode_range_max=50, recommended_episode_count=45)
        request = dict(facts=rows, source_scope="渡口全剧v1", user_requested_episode_count=60)
        self.assertEqual(self.choose("继续", **request)["status"], "CAPACITY_CONFLICT_AUDIT")
        audit = dict(compression_or_expansion_cost="另展十集会推迟验记", must_keep_protection="仍保留验记",
                     decision="推荐45集，或展开已有证人反制", feasible=True)
        request["capacity_conflict_audit"] = audit
        pending = self.choose("继续", **request)
        self.assertNotIn("exact_episode_count", pending)
        request["confirmation"] = dict(source="user", scope="渡口全剧v1", key="CONFIRMED_OVERRIDE",
                                       evidence="合成消息3接受已知代价", value=pending["proposal"])
        self.assertEqual(self.choose("", **request)["status"], "CONFIRMED_OVERRIDE")
        for obj, key, new in [(audit, "compression_or_expansion_cost", "推迟交账"),
                              (request, "user_requested_episode_count", 61), (rows["量"], "revision", "2"),
                              (request, "source_scope", "别剧"), (request["confirmation"], "source", "rule")]:
            old, obj[key] = obj[key], new
            self.assertEqual(self.choose("继续", **request)["status"], "AWAITING_CONFIRMATION")
            obj[key] = old
            self.assertEqual(self.choose("", **request)["exact_episode_count"], 60)
        audit["feasible"] = False
        request["user_requested_episode_count"] = 4
        blocked = self.choose("坚持四集，不删证词", **request)
        self.assertEqual((blocked["status"], blocked["nearest"]), ("BLOCKED_REPORT", 40))

    def test_primary_payment_and_next_opening(self):
        for key, field, value in [("谜", "payoff_episode", 1), ("谜", "next_scene", "首集"),
                                  ("谜", "status", "BROKEN"), ("谜", "status", "WRONG"), ("后集", "first_action", "闲聊"),
                                  ("后集", "episode", 1), ("首集", "primary", [])]:
            with self.subTest(field=field):
                rows = numbered()
                rows[key][field] = value
                self.call("plan", 1, facts=rows)
                rows[key] = numbered()[key]
                self.call("plan", facts=rows)
        rows["收"] = fact("promise", "终场", "交账已明", "后集", seed="后集", payoff="后集",
                         hook_type="CLOSURE", payoff_episode="SELF")
        self.call("plan", facts=rows)
        rows["收"]["payoff_episode"] = 3
        self.call("plan", 1, facts=rows)

    def test_changed_count_reaches_writer_without_replacing_sources(self):
        rows = numbered()
        out = self.call("write", command="assemble", idea="试写", episode=1, facts=rows)
        self.assertEqual(out["context"]["首集"]["text"], rows["首集"]["text"])
        rows["约"].update(exact_episode_count=3, user_requested_episode_count=3)
        bad = self.call("plan", 1, "impact", before=numbered(), facts=rows)
        self.assertCountEqual(bad["affected"], ["首集", "后集", "谜"])
        self.assertIn("卷", bad["outside"])
        self.assertIn("约.capacity", [d["field"] for d in bad["diagnostics"]])
        self.call("write", 1, "assemble", idea="试写", episode=1, facts=rows)
        rows["约"] = numbered()["约"]
        self.assertEqual(self.call("write", command="assemble", idea="试写", episode=1, facts=rows), out)

    def test_mandatory_event_cannot_be_demoted_to_echo(self):
        rows = numbered()
        rows["认"].update(selected=False, must_keep=True)
        rows["首集"].update(primary=[], echo=["认"])
        bad = self.call("plan", 1, facts=rows)
        self.assertIn("认.primary", [d["field"] for d in bad["diagnostics"]])
        rows["首集"] = numbered()["首集"]
        self.call("plan", facts=rows)
        del rows["约"]
        self.call("plan", 2, facts=rows)

    def test_existing_contract_rechecked_after_reopening(self):
        rows = numbered()
        contract = rows["约"]
        contract.update(capacity_conflict_audit=dict(conflict_status="ABOVE_RANGE"))
        bad = self.call("plan", 1, facts=rows)
        self.assertEqual(bad["diagnostics"][0]["field"], "约.conflict_status")
        contract["capacity_conflict_audit"]["conflict_status"] = "WITHIN_RANGE"
        self.call("plan", facts=rows)
        contract["exact_episode_count"] = 1
        self.call("plan", 2, facts=rows)
        contract["exact_episode_count"] = 2
        self.call("plan", facts=rows)

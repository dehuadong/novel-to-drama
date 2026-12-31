from test_production_script_sources import Inputs, state
from test_production_layout_v2 import pair, rec, dump
from production_project import script_impact


class Impact(Inputs):
    def setUp(self):
        super().setUp()
        self.one = self.source("1", "第一集\nSC000001 门口\n铜钥匙有缺口。", provides={"钥匙": "甲"})
        self.two = self.source("2", "第二集\nSC000002 走廊\n甲把钥匙交给乙。", provides={"钥匙": "乙"})
        self.three = self.source("3", "第三集\nSC000003 门口\n乙开门。", requires={"钥匙": "乙"})
        self.old = self.chosen(self.inspect([self.one, self.two, self.three], "v002"))
        self.start(self.old)
        self.hold = self.source("改2", "第二集\nSC000002 走廊\n甲攥住钥匙。", provides={"钥匙": "甲"})
        self.open = self.source("改3", "第三集\nSC000003 门口\n甲开门。", requires={"钥匙": "甲"})

    def edge(self, line, **kw):
        return dict(scope=dict(project="demo"), artifact_id="script-input", record_id="SCRIPT",
                    revision="v002", sha256=self.old["sha256"], selector=dict(lines=[line, line], **kw))

    def test_refusal_partial_and_joint(self):
        broken = self.inspect([self.one, self.hold, self.three], "v003")
        request = dict(script_input=self.chosen(broken))
        report = self.cli("impact", request, code=2)["result"]
        self.assertEqual(report["diagnostics"][0]["fact"], "钥匙")
        self.assertEqual(report["changes"][0]["scene"], "SC000002")
        self.cli("select", request, code=1)
        self.assertEqual(state.read(self.config)["script_input"], self.old)
        clean = self.inspect([self.one, self.hold, self.open], "v003")
        request = dict(script_input=self.chosen(clean))
        report = self.cli("select", request)["result"]
        self.assertEqual([x["unit"] for x in report["changes"]], ["EP0002", "EP0003"])
        self.assertEqual(state.read(self.config)["script_input"], self.old)
        self.cli("select", request, "--apply", "--preview-id", report["preview_id"])
        self.assertEqual(self.cli("read", dict(select=[3]))["result"]["content"].splitlines()[-1], "甲开门。")

    def test_real_asset_pair_and_unrelated_master(self):
        def asset(key, line):
            return rec(key, "asset", dict(asset_id=key, category="props", template_id="PROP-MASTER",
                       reference_roles=[], source_refs=[self.edge(line, aspect="持物")]))
        artifact = pair(self.root, "P10", "asset_supplement", "props", "props.md",
                        [asset("MASTER", 3), asset("HELD", 6)])
        dump(self.status, dict(state.read(self.status), artifacts=[artifact]))
        clean = self.inspect([self.one, self.hold, self.open], "v003")
        result = self.cli("impact", clean)["result"]
        self.assertEqual([x["record"] for x in result["review"]], ["HELD"])

    def test_unmodified_neighbor_with_broken_handover_is_traced(self):
        use = rec("DOOR", "asset", dict(asset_id="DOOR", category="props", template_id="PROP-MASTER",
                  reference_roles=[], source_refs=[self.edge(9, aspect="钥匙")]))
        artifact = pair(self.root, "P10", "asset_supplement", "props", "props.md", [use])
        dump(self.status, dict(state.read(self.status), artifacts=[artifact]))
        request = self.inspect([self.one, self.hold, self.three], "v003")
        result = self.cli("impact", request, code=2)["result"]
        hit, = result["review"]
        self.assertEqual(hit["record"], "DOOR")
        self.assertEqual(hit["references"][0]["unit"], "EP0003")
        self.assertEqual(hit["version"]["sha256"], artifact["sha256"])

    def test_bound_shot_and_professional_responsibility(self):
        data = self.data(self.old)
        before = state.read_script(self.root, data)
        for aspect, action in (("朝向", "甲转向门口。"), ("持物", "甲藏起钥匙。"), ("说话人", "乙：别动。")):
            shot = "SC000002-SH0001"
            payload = dict(scene_id="SC000002", ordered_shots=[dict(shot_id=shot)],
                           uses=[self.edge(6, aspect=aspect, shot_id=shot)])
            board = dict(kind="storyboard", id="BOARD", scope=dict(project="demo", workline="line-a"),
                         source_locator=dict(path="P11/a/SC000002.md", artifact_id="scene"), payload=payload)
            after = dict(before, content=before["content"].replace("甲把钥匙交给乙。", action))
            report = script_impact(data, before, after, [board], {}, [])
            hit, = report["review"][0]["references"]
            self.assertEqual((hit["shot"], hit["responsibility"]), (shot, aspect))
            payload["uses"][0]["sha256"] = "0"*64
            self.assertTrue(script_impact(data, before, after, [board], {}, [])["unverified"])

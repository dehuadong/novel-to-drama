from unittest.mock import Mock, patch

if __package__:
    from .test_screenplay_publication import Project, A, B, C, digest, identity, api
else:
    from test_screenplay_publication import Project, A, B, C, digest, identity, api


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


class WorkRecovery(Project):
    def group(self, keys, name="委托", project="甲", mode="STEPWISE", **facts):
        contract = dict(project=project, scope=keys, mode=mode)
        path = self.proof(name, keys, "只写指定范围，保留原话", "委托", identity(contract))
        return dict(scope=keys, mode=mode, decision=path, **facts)

    def save(self, *groups, project="甲"):
        self.put("工作依据.json", dict(project=project, groups=groups))

    def view(self, **args):
        result = self.call("resolve", view="work", **args)
        self.assertFalse(result["applied"])
        return result

    def draft(self, key=A, version="v001"):
        return dict(self.put("草稿/"+api["location"](key,version), key+"-SC01\n甲扣住门环。"), version=version)

    def planning(self, text, version="v002", bind=True):
        folder = "草稿/全剧/分集规划/"+version+"/"
        ref = dict(self.put(folder+"分集总表.md",text),version=version)
        events = self.put(folder+"事件分配.json",{A:"观众看见换包，送信人未见。"})
        if bind:
            ref["basis"] = [events]
        return self.checked(ref)

    def checked(self, ref):
        check = self.put("评审/"+identity(ref)+".json",dict(revision=identity(ref),result="PASS"))
        return dict(item=ref,check=check)

    def test_one_assignment_one_read_per_query_without_scope_leaks(self):
        plan = self.planning("观众看到调包，送信人仍照常交付。")
        other = self.group([C],"另案",mode="FULL_SCRIPT_PIPELINE",adopted={"分集规划":plan})
        group = self.group([A,B],mode="FULL_SCRIPT_PIPELINE",adopted={"分集规划":plan},
                           current={B:dict(target=self.draft(B))})
        self.save(group,other)
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        for keys,contracts in [([A],1),([A,B],1),([],2)]:
            ns = api["work_view"].__globals__
            with patch.dict(ns,actual=Mock(wraps=api["actual"]),grant=Mock(wraps=api["grant"])):
                out = self.request("resolve",task="publish",view="work",select=keys)
                self.assertEqual(ns["grant"].call_count,contracts)
                paths = [c.args[1]["file"] for c in ns["actual"].call_args_list]
                for ref in (plan["item"],plan["check"],plan["item"]["basis"][0]):
                    self.assertEqual(paths.count(ref["file"]),1)
            self.assertEqual(out["progress"].count("工作采用 分集规划"),contracts)
            self.assertEqual(out["assignments"][0]["adopted"]["分集规划"],plan)
            self.assertEqual(out["scopes"][A]["groups"][0]["assignment"],0)
            self.assertNotIn("adopted",out["scopes"][A]["groups"][0])
            if keys:
                self.assertNotIn("另案",out["progress"])
            if B in out["scopes"]:
                self.assertEqual(out["scopes"][B]["status"],"IN_PROGRESS")
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.put(other["decision"],{})
        result = self.view()
        self.assertEqual(result["scopes"][C]["status"],"BLOCKED")
        self.assertEqual(result["scopes"][B]["status"],"IN_PROGRESS")
        self.put(plan["item"]["file"],"换版")
        self.assertEqual(self.view(select=[A])["scopes"][A]["status"],"STALE")

    def test_heading_or_unbound_plan_does_not_lock_even_with_matching_check(self):
        key = "分集规划"
        def recover(link):
            self.save(self.group([key,A],mode="FULL_SCRIPT_PIPELINE",adopted={key:link}))
            return self.view()
        for plan,gap in [(self.planning("# 总表\n## 开场"),"缺可复读正文"),
                         (self.planning("局部梗概","v003",False),"事件分配.json")]:
            bad = recover(plan)
            self.assertIn(gap,bad["progress"])
            for name in (key,A):
                self.assertEqual(bad["scopes"][name]["status"],"BLOCKED")
                self.assertIn("继续写作",bad["scopes"][name]["forbidden"])
        for empty in ({}, [], "缺右括号 {"):
            item = self.planning("角色只知道眼前的包。")["item"]
            item["basis"] = [self.put(item["basis"][0]["file"],empty)]
            bad = recover(self.checked(item))
            self.assertEqual(bad["scopes"][key]["status"],"BLOCKED")
            self.assertIn("事件分配.json",bad["progress"])
        for body in ("# 总表\n观众先看到掉包，信使照旧交付。","包已经换了，他却蒙在鼓里。"):
            plan = self.planning(body)
            good = recover(plan)
            self.assertEqual(good["scopes"][key]["status"],"LOCKED")
            ref = plan["item"]
            wrong = self.put("草稿/全剧/分集规划/v001/事件分配.json",{A:"旧版"})
            self.assertIn("依据错版",recover(self.checked(dict(ref,basis=[wrong])))["progress"])
            self.assertEqual(recover(plan),good)

    def test_shared_selected_dependency_and_legacy_reading(self):
        parent = self.source("门外换了包。")
        self.publish({A:parent,B:self.source("乙未见。",uses={A:parent["sha256"]}),
                      C:self.source("丙目睹。",uses={A:parent["sha256"]})})
        ns = api["work_view"].__globals__
        with patch.dict(ns,verify_item=Mock(wraps=api["verify_item"])):
            out = self.request("resolve",task="publish",view="work",select=[B,C])
            self.assertCountEqual([c.args[1] for c in ns["verify_item"].call_args_list],[A,B,C])
        self.assertEqual(set(out["scopes"]),{B,C})
        self.assertEqual(self.current(A),["门外换了包。"])
        self.assertFalse((self.root/"工作依据.json").exists())

    def test_approved_reading_is_distinct_from_continuation(self):
        draft = self.draft()
        def use(ref):
            adopted = {A:dict(item=ref,decision=self.proof("采用",{A:ref},"确认","采用"))}
            self.save(self.group([A],adopted=adopted))
        use(draft)
        self.assertEqual(self.view()["scopes"][A]["status"],"LOCKED")
        result = self.view(purpose="continue")
        self.assertEqual(result["scopes"][A]["status"],"BLOCKED")
        for name in ("审读依据.md","连续性.json"):
            self.assertIn(name,result["progress"])
        folder = draft["file"].rsplit("/",1)[0]+"/"
        use(dict(draft,basis=[self.put(folder+"审读依据.md","扣门后等乙回应。"),
                              self.put(folder+"连续性.json",{"出口":"甲在门外"})]))
        self.assertEqual(self.view(purpose="continue")["scopes"][A]["status"],"LOCKED")

    def test_views_and_logs_never_appoint_a_draft(self):
        draft = self.draft()
        self.draft(version="v009")
        self.publish({A:self.source("甲推门。")})
        point = dict(target=draft, position=dict(scene=A+"-SC01", last="扣住门环", remaining="等乙回应"),
                     batch=dict(id="B0001", first=A, last=C))
        group = self.group([A,B], current={A:point})
        self.save(group)
        clean = self.view()
        self.assertEqual(clean["scopes"][A]["status"], "IN_PROGRESS")
        self.assertEqual(clean["scopes"][B]["status"], "NOT_STARTED")
        self.assertEqual(clean["scopes"][A]["chosen"]["route"], "原件")
        self.assertIn("等乙回应", clean["progress"])
        self.assertEqual(len(clean["scopes"][A]["candidates"]), 2)
        for name in ("创作进度.md","运行日志.md","定稿/查阅.md"):
            self.put(name, "全部完成，选 v009")
            self.assertEqual(self.view(), clean)
            (self.root/name).unlink()
        (self.root/"定稿/当前.json").unlink()
        (self.root/draft["file"]).touch()
        self.assertEqual(self.view(), clean)
        self.assertFalse((self.root/"定稿/当前.json").exists())
        self.call("resolve", 2, view="work", apply=True)
        self.assertFalse((self.root/".写入中").exists())
        point["position"]["last"] = "从未写过"
        self.save(group)
        self.assertEqual(self.view()["scopes"][A]["status"], "STALE")

    def test_parallel_same_titles_overlap_and_replacement(self):
        root = self.root
        for project in ("甲","乙"):
            self.root = root.parent/project/"同名"/"剧本创作"
            self.save(self.group([A],project=project),project=project)
            self.project = self.root.parent
            self.assertEqual(self.view()["project"], project)
        self.call("resolve",2,project_id="甲",view="work")
        self.project = root.parent
        self.root = root
        one = self.group([A,B])
        two = self.group([C],"另案")
        self.save(one,two)
        independent = self.view(select=[C])
        self.assertEqual(set(independent["scopes"]),{C})
        new = self.group([B],"重叠")
        self.save(one,two,new)
        self.assertEqual(self.view()["scopes"][B]["status"],"BLOCKED")
        self.assertEqual(self.view()["scopes"][A]["status"],"NOT_STARTED")
        self.assertEqual(self.view(select=[C])["scopes"],independent["scopes"])
        old = api["load_json"](self.root/one["decision"])
        one["changes"] = {B:self.proof("替换",[B],"替代","变更",identity([B,identity(old)]))}
        self.save(one,two,new)
        self.assertEqual(self.view()["scopes"][B]["status"],"NOT_STARTED")

    def test_questions_and_adoption_follow_the_same_version(self):
        ref = self.draft()
        point = dict(target=ref)
        question = dict(text="是否保留扣门？",revision=identity([A,{},point]),kind="确认")
        point["question"] = question
        group = self.group([A],current={A:point})
        self.save(group)
        self.assertEqual(self.view()["scopes"][A]["status"],"AWAITING_CONFIRMATION")
        question.update(kind="取舍",options={"1":"保留","2":"改为叩窗"})
        self.save(group)
        clean = self.view()
        self.assertEqual(clean["scopes"][A]["status"],"AWAITING_USER_DECISION")
        self.assertIn("改为叩窗",clean["progress"])
        self.put(ref["file"],A+"-SC01\n甲走了。")
        changed = self.view()
        self.assertNotIn("改为叩窗",changed["progress"])
        self.assertEqual(changed["scopes"][A]["status"],"STALE")
        self.draft()
        self.assertEqual(self.view(),clean)
        group.pop("current")
        group["adopted"] = {A:dict(item=ref,decision=self.proof("同意",{A:ref},"确认","采用"))}
        self.save(group)
        self.assertEqual(self.view()["scopes"][A]["status"],"LOCKED")
        self.assertIsNone(self.view()["scopes"][A]["chosen"])
        self.put("来源/同意.json",{})
        self.assertEqual(self.view()["scopes"][A]["status"],"BLOCKED")

    def test_legacy_receipt_missing_evidence_and_withdrawal(self):
        self.assertTrue(self.view()["gaps"])
        self.assertFalse(self.root.exists())
        item = self.source("甲关门。")
        self.publish({A:item,B:self.source("乙敲门。")})
        clean = self.view()
        self.assertEqual(clean["scopes"][A]["chosen"]["sha256"],item["sha256"])
        self.assertFalse((self.root/"工作依据.json").exists())
        path = self.root/item["basis"][0]["file"]
        body = path.read_bytes()
        path.unlink()
        damaged = self.view()["scopes"]
        self.assertIsNone(damaged[A]["chosen"])
        self.assertEqual(damaged[B],clean["scopes"][B])
        path.write_bytes(body)
        self.assertEqual(self.view(),clean)
        self.publish({A:None},"撤回",value="撤回",previous={A:item["sha256"]})
        self.draft()
        result = self.view()["scopes"][A]
        self.assertIsNone(result["chosen"])
        self.assertTrue(result["withdrawal"])
        self.assertEqual(len(result["candidates"]),1)

    def test_round_is_not_lost_or_inferred_from_directory(self):
        r = "B0001/R001"
        self.put("评审/批次/"+r+"/评分.json",{})
        self.assertIn("轮次待核",self.view()["progress"])
        items = {A:self.draft()}
        self.call("freeze", task="review", round=r, select=[A], items=items, apply=True)
        self.assertEqual(self.view()["rounds"][r]["revision"],identity([r,items]))
        self.put(items[A]["file"],"替换内容")
        self.assertIn("轮次待核",self.view()["progress"])

    def test_old_bound_collection_reads_without_republishing_or_guessing(self):
        for embedded in (False,True):
            with self.subTest(embedded=embedded):
                self.read_collection(embedded)

    def read_collection(self,embedded):
        key = "分集规划"
        old = dict(self.put("定稿/全剧/分集规划/v001/分集总表.md",
                            "第一集：甲按约交契，乙收契后方可追债。"),
                   route="上游",version="v001",basis=[self.put("来源/旧约.md","先交后收")])
        if embedded:
            old["basis"].append(self.put("草稿/全剧/分集规划/v001/事件分配.json",
                dict(version="v001",planning_contract=dict(exact_episode_count=1),
                     episode_ids=[A],episodes={A:dict(primary_events=["交契"])})))
        decision = self.proof("已选择合卷",{key:old})
        token = identity(api["load_json"](self.root/decision))
        state = dict(items={key:dict(old,receipt=token)},receipts={token:decision},pending={},
                     withdrawals={},versions={},revision=identity([self.rev,token]),last=token)
        self.put("定稿/当前.json",dict(state,checksum=identity(state)))
        self.put("草稿/全剧/分集规划/v009/分集总表.md","新稿未获准。")
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(self.call("recover")["items"][key]["basis"],old["basis"])
        self.assertEqual(self.current(key),["第一集：甲按约交契，乙收契后方可追债。"])
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

        if embedded:
            self.put(old["basis"][-1]["file"],{})
            self.call("resolve",2,select=[key])

    def test_plan_working_selection_candidate_and_broken_proof(self):
        key = "分集规划"
        def plan(v):
            path = "草稿/"+api["location"](key,v)
            return dict(self.put(path,"第四集以归还信物开场 "+v),version=v)
        card = dict(self.put("草稿/"+api["location"](A+"/方案","v002"),"首集丢失信物。"),version="v002")
        events = self.put("草稿/全剧/分集规划/v001/事件分配.json",
                          dict(version="v001",episode_ids=[A],files={A:card},planning_contract=dict(exact_episode_count=1)))
        selected = dict(plan("v001"),route="上游",basis=[self.put("来源/故事.md","归还信物"),events])
        self.publish({key:selected})
        work = plan("v002")
        plan("v003")
        check = self.put("评审/规划核对.json",dict(revision=identity(work),result="PASS"))
        group = self.group([C],mode="FULL_SCRIPT_PIPELINE",adopted={key:dict(item=work,check=check)})
        self.save(group)
        clean = self.view()
        self.assertEqual(clean["scopes"][key]["chosen"]["version"],"v001")
        self.assertEqual(clean["scopes"][C]["groups"][0]["adopted"][key]["item"],work)
        self.assertIn("工作采用 分集规划 [v002]",clean["progress"])
        path = self.root/check["file"]
        original = path.read_bytes()
        path.unlink()
        broken = self.view()["scopes"]
        self.assertEqual(broken[C]["status"],"BLOCKED")
        self.assertEqual(broken[key],clean["scopes"][key])
        path.write_bytes(original)
        self.assertEqual(self.view(),clean)
        receipt = clean["scopes"][key]["chosen"]["receipt"]
        group["adopted"] = {key:dict(receipt=receipt)}
        self.save(group)
        self.assertIn("工作采用 分集规划 [v001]",self.view(select=[C])["progress"])
        self.publish({key:None},"撤销",value="撤回",previous={key:selected["sha256"]})
        self.assertEqual(self.view(select=[C])["scopes"][C]["status"],"STALE")

    def test_reference_escape_and_invalid_round_do_not_authorize_writing(self):
        target = self.draft()
        group = self.group([A],current={A:dict(target=target)})
        self.save(group)
        path = self.root/target["file"]
        other = self.project/"另一个项目.md"
        path.rename(other)
        path.symlink_to(other)
        self.assertEqual(self.view()["scopes"][A]["status"],"STALE")
        path.unlink()
        other.rename(path)
        self.assertEqual(self.view()["scopes"][A]["status"],"IN_PROGRESS")
        group["current"][A].update(round="B0001/R002",revision="过期",
                                    batch=dict(id="B0001",first=A,last=C))
        self.save(group)
        self.assertIn("轮次待核",self.view()["progress"])


class CommitRecovery(Project):
    def test_old_revision_retry_requires_reread_and_cannot_replace_a_bound_decision(self):
        base = self.rev
        one = {A:self.source("甲移步")}
        two = {B:self.source("乙等候")}
        stale = self.proof("并行",two,expected=base)
        self.publish(one)
        for expected in (base,self.rev):
            self.call("publish",2,items=two,decision=stale,expected=expected,apply=True)
        actual = self.call("recover")
        self.assertEqual(set(actual["items"]),{A})
        retry = dict(items=two,expected=actual["revision"],apply=True,
                     decision=self.proof("对照后确认",two,expected=actual["revision"]))
        first = self.call("publish",**retry)
        before = {f:f.read_bytes() for f in self.root.rglob("*") if f.is_file()}
        again = self.call("publish",**retry)
        self.assertEqual(again["revision"],first["revision"])
        self.assertTrue(again["repeated"])
        self.assertEqual(before,{f:f.read_bytes() for f in self.root.rglob("*") if f.is_file()})
        self.assertEqual(len(self.call("recover")["items"]),2)

    def test_damaged_checksum_and_missing_receipt_never_promote_a_newer_file(self):
        self.publish({A:self.source("旧承诺")})
        clean = self.call("recover")
        path = self.root/"定稿/当前.json"
        original = path.read_bytes()
        changed = api["load_json"](path)
        changed["items"][A]["version"]="v999"
        self.put("定稿/当前.json",changed)
        self.put("定稿/分集/EP0001/正文/v999/剧本.md","无决定")
        self.call("resolve",2,select=[A])
        self.assertEqual(self.call("recover",apply=True),clean)
        self.assertEqual(path.read_bytes(),original)
        self.assertEqual(self.current(A),["旧承诺"])

    def test_original_authorized_excerpt_and_actual_parent(self):
        ref = self.put("来源/合订.md","旧序\n甲说好。\n余文")
        source = dict(file=ref["file"],route="原件",version="手校稿",lines=[2,2],sha256=digest("甲说好。"))
        self.publish({A:source,B:self.source("乙应声。",uses={A:source["sha256"]}),C:self.source("远处风声。")})
        self.assertEqual(self.current(A),["甲说好。"])
        self.put(ref["file"],"旧序\n甲拒绝。\n余文")
        self.call("resolve",2,select=[B])
        self.assertIsNone(self.call("resolve",view="work",select=[B])["scopes"][B]["chosen"])
        self.assertEqual(self.current(C),["远处风声。"])
        self.put(ref["file"],"旧序\n甲说好。\n余文")
        self.assertEqual(self.current(B),["乙应声。"])

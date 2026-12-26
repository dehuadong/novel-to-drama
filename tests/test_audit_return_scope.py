"""Returned entry evidence is scoped to exact occurrences, never a delivery."""
from copy import deepcopy
import json
import unittest

import test_fused_slots as fused
from production_blocking import director_basis, fingerprint
from production_project import records
from production_records import AuditView
from production_state import Error
from production_storyboard import entry_points

WL, UNIT = fused.WL, "SC000001"


class AuditReturns(unittest.TestCase):
    def setUp(self):
        case = fused.FusedSlots()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.t = case.t
        fused.fuse(self.t)
        _, _, rows, _ = records(self.t.config, WL)
        board = next(r for r in rows if r["kind"] == "storyboard")
        methods = {"N2D-P11-BLOCK-T01": {"shot": "SC000001-SH0001"}}
        payload = board["payload"]
        payload.update(blocking_draft="first:"+"a"*32, entry_methods=methods)
        payload["white_block_check"]["scene_scheme"] = "fused"
        plan = {s["id"]:s for s in payload["segment_plan"]}
        point = next(entry_points([board], plan, UNIT))
        self.pin = director_basis(board, point)

        def mark(obj):
            row = obj["records"][0]["data"]
            for key in ("blocking_draft", "entry_methods", "white_block_check"):
                row[key] = payload[key]
        self.t.rewrite("p11-board", mutate=mark)
        art = self.t.artifact("p11-board")
        art["entry_return"] = dict(record_sha256=art["record_sha256"], methods_sha256=fingerprint(methods),
                                   independent_review={key:"桌西空隙可见" for key in methods})
        self.t.rewrite("p10-inventory", mutate=lambda obj: obj["records"][0]["data"]["white_block_checks"][0]
                       .update(director_basis=self.pin))
        self.t.rewrite("p10-scenes", mutate=lambda obj: obj["records"][-1]["uses"].append(self.pin["source"]))

    def view(self):
        return AuditView(self.t.state, WL, ["P10"], UNIT, False)

    def read(self, view=None):
        return records(self.t.config, WL, state_override=view or self.view())

    def test_return_scope(self):
        view = self.view()
        _, _, rows, diagnostics = self.read(view)
        self.assertFalse(diagnostics)
        self.assertFalse(any(row["kind"] == "storyboard" for row in rows))
        self.assertFalse(any(a["kind"] == "storyboard" for a in view["artifacts"]))
        proof, = view.return_evidence["points"]
        self.assertEqual((proof["figure_number"],proof["source_record"]), (6,self.pin["source"]))
        self.assertEqual(proof["phase_refs"], self.pin["phase_refs"])
        self.assertEqual(proof["record_sha256"],self.t.artifact("p11-board")["record_sha256"])
        self.assertEqual(self.read(view)[2],rows)
        view.return_evidence["points"].clear()
        with self.assertRaises(Error) as caught:
            self.read(view)
        self.assertEqual(caught.exception.code,"AUDIT_SCOPE_CHANGED")

    def test_not_a_general_read_grant(self):
        source = self.pin["source"]
        def unrelated(obj):
            obj["records"][0]["uses"].append(source)
            obj["records"][-1]["data"]["relations"] = [dict(role="build_dependency", to=source)]
        self.t.rewrite("p10-scenes", mutate=unrelated)
        _, _, _, errors = self.read()
        self.assertEqual(len([d for d in errors if d["code"]=="UNRESOLVED_REFERENCE"]),2)

    def test_wrong_source_and_phase(self):
        for patch in [dict(unit="EP0002"), dict(phase_refs=["later"]),
                      dict(source=dict(self.pin["source"], revision="old")),
                      dict(source=dict(self.pin["source"], scope=dict(project=fused.PROJECT,workline="other")))]:
            self.t.rewrite("p10-inventory", mutate=lambda obj: obj["records"][0]["data"]["white_block_checks"][0]
                           .update(director_basis=dict(self.pin, **patch)))
            with self.subTest(patch=patch), self.assertRaises(Error):
                self.read()

    def test_recheck_source_pair(self):
        view = self.view()
        self.read(view)
        art = self.t.artifact("p11-board")
        for key in ("path","record_path"):
            path = self.t.root/art[key]
            raw = path.read_bytes()
            path.unlink()
            self.assertRaises(Error,self.read,view)
            path.write_bytes(raw+b" ")
            self.assertRaises(Error,self.read,view)
            path.write_bytes(raw)
            self.assertFalse(self.read(view)[3])

    def test_unreturned_and_revoked(self):
        art = self.t.artifact("p11-board")
        receipt = art.pop("entry_return")
        def save():
            (self.t.root/"production-state.json").write_text(json.dumps(self.t.state))
        save()
        self.assertRaises(Error,self.read)
        art["entry_return"] = dict(receipt,methods_sha256="old")
        save()
        self.assertRaises(Error,self.read)
        art["entry_return"] = receipt
        save()
        self.assertFalse(self.read()[3])
        next(d for d in self.t.state["decisions"] if d["key"]=="authorization")["value"]="withdrawn"
        save()
        self.assertRaises(Error,self.read)

    def test_repeated_fused_figure_keeps_each_occurrence(self):
        from production_records import binding_basis
        t = self.t
        _, _, rows, _ = records(t.config,WL)
        board = next(r for r in rows if r["kind"]=="storyboard")
        first = board["payload"]["segment_plan"][0]
        second = deepcopy(first)
        second.update(id="SEG000002", order=2, entry=first["exit"], handoff="原位反打",
                      spans=[first["spans"].pop()])
        for segment in (first,second):
            for intent in segment["intents"].values():
                intent["shot_ref"] = segment["spans"][0]["shot_ref"]
        plans = [first,second]
        _, later = entry_points([board],{s["id"]:s for s in plans},UNIT)
        binding = binding_basis(board,later,second["spans"][0])
        binding.update(entry_layout_ref=fused.LINK)
        t.rewrite("p11-board",mutate=lambda obj:obj["records"][0]["data"].update(segment_plan=plans))
        art = t.artifact("p11-board")
        art["entry_return"]["record_sha256"] = art["record_sha256"]
        def bind(obj):
            obj["records"][0]["data"]["white_block_checks"][0]["entry_bindings"] = [binding]
        t.rewrite("p10-inventory",mutate=bind)
        view = self.view()
        self.assertFalse(self.read(view)[3])
        self.assertEqual([(p["segment_id"],p["figure_number"]) for p in view.return_evidence["points"]],
                         [("SEG000001",6),("SEG000002",6)])
        binding["phase_refs"] = ["wrong"]
        t.rewrite("p10-inventory",mutate=bind)
        self.assertRaises(Error,self.read)

    def test_scope_assembly(self):
        from test_p10_resources import task, resource, p10_context
        rid = "p10-audit-read-scope"
        method = resource(rid)["content"]
        self.assertIn("return_evidence",method)
        for n in (4,5):
            tid = f"N2D-P10-T0{n}"
            items = task(tid,context=p10_context(tid))["resources"]
            self.assertEqual([r["content"] for r in items if r["id"]==rid],[method])


class SeparateReturns(unittest.TestCase):
    def setUp(self):
        import test_entry_recovery as e
        f = self.f = e.EntryRecovery()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.setup_units()
        f.supplement()
        _, _, rows, _ = records(f.config, WL)
        state = self.state = json.loads(f.path.read_text())
        arts = self.arts = {a["artifact_id"]:a for a in state["artifacts"]}
        data = json.loads(f.config.read_text())
        data["scope"]["authorization_note"] = "approved"
        f.config.write_text(json.dumps(data))
        units = ["EP0001","EP0002"]
        for key, value in [("scope","all"),("authorization","approved"),("scene_scheme","separate"),
                           ("delivery_units",dict(scope="all",units=[dict(id=u,range=u) for u in units]))]:
            scope = dict(project=fused.PROJECT)
            if key=="delivery_units":
                scope.update(workline=WL,revision="script-r1")
            state["decisions"].append(fused.user_decision(key,key,value,scope))
        pins = []
        for index, aid in enumerate(("p11-board","p11-next")):
            board = next(r for r in rows if r["source_locator"]["artifact_id"]==aid)
            b = board["payload"]
            b["white_block_check"]["scene_scheme"]="separate"
            b["entry_state"]["geometry_revision"]="g1"
            b["exit_state"]["geometry_revision"]="g1"
            b["entry_methods"]={"N2D-P11-BLOCK-T01":dict(shot=b["ordered_shots"][0]["shot_id"])}
            b["blocking_draft"]="first:"+str(index)*32
            point = next(entry_points([board],{s["id"]:s for s in b["segment_plan"]},units[index]))
            pins.append(director_basis(board,point))
            def update(obj):
                obj["records"][0]["data"].update({k:b[k] for k in
                    ("entry_state","exit_state","white_block_check","entry_methods","blocking_draft")})
            e._mutate_pair(f.root,arts[aid],update)
            arts[aid]["entry_return"]=dict(record_sha256=arts[aid]["record_sha256"],
                methods_sha256=fingerprint(b["entry_methods"]),independent_review={"N2D-P11-BLOCK-T01":"桌边核位"})
        def scenes(obj):
            master = obj["records"][-1]
            master["data"]["geometry_revision"]="g1"
            five = deepcopy(master)
            five["id"]="FIVE"
            five["data"].update(template_id="SCENE-5",source_refs=[e.ref("p10-scenes","SCENE-1-T")])
            obj["records"].append(five)
        def white(obj):
            for i, item in enumerate(obj["records"][-2:]):
                item["data"]["white_block"]["geometry_revision"]="g1"
                item["data"]["unit_ids"]=[units[i]]
                if i:
                    item["data"]["source_refs"][-1] = e.ref("p10-white","SCENE-1-EMPTY")
                item["uses"].append(pins[i]["source"])
        def inventory(obj):
            inv = obj["records"][0]["data"]
            ref = e.ref("p10-scenes","FIVE")
            inv["image_figures"].append(dict(state="active",figure_number=8,image_target_ref=ref))
            for i, check in enumerate(inv["white_block_checks"]):
                check.update(scene_scheme="separate",scene_ref=ref,decision_id="scene_scheme",
                             geometry_revision="g1",selection_basis="分开核位",director_basis=pins[i],
                             entry_white_ref=e.ref("p10-white",("SCENE-1-BLOCK","EAST")[i]))
        for aid, fn in [("p10-scenes",scenes),("p10-white",white),("p10-inventory",inventory)]:
            e._mutate_pair(f.root,arts[aid],fn)
        f.path.write_text(json.dumps(state))

    def read(self, unit, due=("P10",)):
        view = AuditView(self.state,WL,due,unit,True)
        _, _, rows, issues = records(self.f.config,WL,state_override=view)
        self.assertFalse(issues)
        if "P11" not in due:
            self.assertFalse(any(r["kind"]=="storyboard" for r in rows))
        return [x["figure_number"] for x in view.return_evidence["points"]]

    def test_five_views_and_missing_neighbor(self):
        for due in (["P10"],["P10","P11"]):
            self.assertEqual(self.read("EP0001",due),[6])
            self.assertEqual(self.read("EP0002",due),[7])
        self.assertEqual(self.read(None,["P10","P11"]),[6,7])
        path = self.f.root/self.arts["p11-next"]["record_path"]
        raw = path.read_bytes()
        path.unlink()
        self.assertEqual(self.read("EP0001"),[6])
        for unit in ("EP0002",None):
            self.assertRaises(Error,self.read,unit)
        path.write_bytes(raw)
        self.assertEqual(self.read(None),[6,7])

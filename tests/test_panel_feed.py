"""Registered source -> sheet -> wiring -> actual prompt, with no platform calls."""
import hashlib
import json
import unittest

import test_p11_panel_delivery_files as grids
import test_p12_deliverable_contract as delivery
from test_p12_deliverable_contract import ref, WL, PROJECT
from test_production_acceptance_gates_728 import user_decision
from production_compile import compile_registered
from production_state import Error

SID = "SEG000001"
TITLE = SID + "｜夜渡茶棚"
DUTIES = ["林晚开口，周砚收步", "周砚悬手，林晚停手"]


def setup_feed(t):
    t.setUp()
    attach_feed(t)


def attach_feed(t):
    decision = next(i for i,d in enumerate(t.state["decisions"]) if d["key"] == "storyboard_artifact")
    t.state["decisions"][decision] = user_decision("D", "storyboard_artifact", dict(
        storyboard_artifact=True, basis="user_confirmed", selections=[dict(selection_kind="production",
        scope_refs=[dict(kind="shot", id="SC000001-SH0001")])]),
        dict(project=PROJECT, workline=WL, phase="P11"))
    config = json.loads(t.config.read_text())
    config["scope"]["authorization_note"] = "approved"
    config["production_spec"]["video_model"] = dict(model_key="seedance25", source="default_execution_path",
                                                   policy_ref="seedance25-v1", authorization_id="grant")
    t.config.write_text(json.dumps(config))
    t.state["decisions"] = [d for d in t.state["decisions"] if d["key"] not in ("video_model", "authorization")]
    t.state["decisions"].insert(0, user_decision("grant","authorization","approved",{"project":PROJECT}))
    t.rewrite("p11-board", mutate=lambda o:o["records"][0]["data"].update(
        story_deduction=dict(trigger="非触发", reason="短问答，无调度转折或点名")))
    plan = json.loads((t.root/t.artifact("p11-board")["record_path"]).read_text())["records"][0]["data"]["segment_plan"]
    art = grids.production_pair(t.root, plan, [
        "中景，西侧林晚抬眼松手，北门进来的周砚沿桌东侧走近，听她开口收步",
        "中近景，周砚垂眼避开她，右手伸向合拢的账簿又停住，前景林晚停手"])
    t.state["artifacts"].append(art)
    def locate(o):
        for cell in o["records"][1:]:
            cell["uses"] = [ref("p11-board","BOARD")]
            cell["locator"]["heading"] = TITLE
    body = (t.root/art["path"]).read_text().replace("放杯","夜渡茶棚").replace(
        "图2甲与图4茶杯","图2林晚、图3周砚与图4账簿").replace(
        "人物居左，桌面在右，侧面固定中景，杯与手无遮挡","南侧固定，林晚居左，账簿只有一本，手无遮挡")
    t.rewrite("grids", md_text=body, mutate=locate)
    links = [dict(panel_ref=ref("grids",f"GRID-{i}"), span_id=f"SP{i}",
                  local_shot_number=i, duty=d) for i,d in enumerate(DUTIES,1)]
    t.rewrite("p12-wiring", md_text=t.md_text("p12-wiring")+"\n"+"".join(
        f"逐格承接｜{TITLE}｜第{i}格｜镜头{i}｜{d}｜无图\n" for i,d in enumerate(DUTIES,1)),
        mutate=lambda o:o["records"][0]["data"].update(panel_map=links))
    t.rewrite("p12-video", md_text=t.md_text("p12-video").replace(
        "双手轻收","捏住桌沿，开口时松手").replace("克制而急切","低声急问，总算二字稍重").replace(
        "压下声音，沉稳地","压低声音，雨字略重，平静地").replace("周砚保持闭口","周砚保持闭口，最后0.4秒手悬而不落"))


class DirectorFeed(unittest.TestCase):
    def test_occurrences_pages_and_shared_cell(self):
        from copy import deepcopy
        from production_project import build_refs
        from production_video import _production_cells, CLEAN_GRID_RULES
        scope = dict(project=PROJECT,workline=WL)
        origin = ref("board","SC")
        shot = dict(shot_id="s",phase_ids=["follow","turn"],duration_budget_ms=15000,
                    phase_windows=[dict(phase_ref="follow",start_ms=0,end_ms=12000),
                                   dict(phase_ref="turn",start_ms=12000,end_ms=15000)])
        board = dict(id="SC",source_locator=dict(artifact_id="board"),scope=scope,
                     version=dict(revision="r1",sha256="a"*64),payload=dict(ordered_shots=[shot]))
        span = dict(shot_ref="s",span_id="SP1",phase_refs=shot["phase_ids"],events=[],
                    local_interval=dict(start_ms=0,end_ms=13000),source_interval=dict(start_ms=0,end_ms=13000))
        segment = dict(ordered_spans=[span],plan_revision="v1")
        body,pages,ids = grids.page_pair(SID,13,instructions="，".join(CLEAN_GRID_RULES))
        cells = [dict(panel_id=pid,page=(n-1)//12+1,cell=n,shot_ref="s",board_ref=origin,
                      key_ms=1000*n-500,phase_refs=["follow" if n<=12 else "turn"],
                      state="持信",projection="右移",duty="跟随",
                      line_sha256=hashlib.sha256(f"甲右手持信，沿廊向前走到第{n}根柱旁".encode()).hexdigest())
                 for n,pid in enumerate(ids,1)]
        mapping = [dict(span_id="SP1",local_shot_number=1,cells=cells)]
        wiring = dict(panel_map=mapping,pages=pages,plan_revision="v1")
        def read():
            prefix = "".join(f"逐格承接｜{SID}｜第{c['page']:02}页｜第{c['cell']}格｜镜头{m['local_shot_number']}｜跟随\n"
                             for m in mapping for c in m["cells"])
            return _production_cells(SID,segment,wiring,[board],[],scope,prefix+body,"9:16")
        self.assertEqual(len(read()["trace"]),13)
        for field,value in (("key_ms",13000),("phase_refs",["follow"]),("page",1),("panel_id","C1")):
            saved = cells[-1][field]
            cells[-1][field] = value
            with self.assertRaises(Error):
                read()
            cells[-1][field] = saved
        last = pages.pop()
        with self.assertRaises(Error):
            read()
        pages.append(last)
        second = dict(span,span_id="SP2",source_interval=dict(start_ms=13000,end_ms=15000),
                      local_interval=dict(start_ms=13000,end_ms=15000),events=[])
        segment["ordered_spans"].append(second)
        shared = dict(cells[-1],key_ms=13000,merge_reason="同一持信动作延续")
        mapping.append(dict(span_id="SP2",local_shot_number=2,cells=[shared]))
        self.assertEqual(len(read()["trace"]),14)
        second["events"].append(dict(local_ms=13000,id="drop"))
        with self.assertRaises(Error):
            read()
        second["events"].clear()
        shared["projection"]="反打"
        with self.assertRaises(Error):
            read()
        shared["projection"]="右移"
        self.assertEqual(len(read()["sheet"]["panels"]),13)
        changed = deepcopy(wiring)
        changed["panel_map"][0]["cells"][-1]["board_ref"]=ref("other","TARGET")
        self.assertEqual({x["record_id"] for x in build_refs(dict(kind="reference_plan",payload=changed))},
                         {"SC","TARGET"})

    def test_registered_three_boards(self):
        import production_contract as pc, audit_contract as audit, production_state as st
        from production_storyboard import director_footer, DIRECTOR_HEADING
        t = delivery.P12DeliverableContractTests()
        t.setUp()
        self.addCleanup(t.doCleanups)
        uid = 'SC000001'
        args = (t.config, WL, uid)

        def get(name):
            return st.read(t.root / t.artifact(name)['record_path'])['records'][0]
        data = st.read(t.config)
        from production_video import CLEAN_GRID_RULES
        model = dict(model_key='seedance25', source='confirmed', mode='全能参考')
        data['production_spec'].update(planning_contract='director_segments_v1', video_model=dict(model, decision_id='model'))
        data['scope']['authorization_note'] = 'approved'
        st.atomic(t.config, data, replace=True)
        ds = t.state['decisions'][:1]
        t.state['decisions'] = ds
        scope = dict(project=PROJECT, workline=WL)
        for k, v in [('scope', 'all'), ('authorization', 'approved'), ('video_model', model)]:
            ds.append(user_decision('model' if k == 'video_model' else k, k, v, dict(project=PROJECT)))
        ds.append(user_decision('units', 'delivery_units', dict(scope='all', units=[dict(id=uid, range='all')]), dict(scope, revision='script-r1')))
        ds.append(user_decision('extras', 'storyboard_extras', [], dict(scope, phase='P11', revision='script-r1')))
        from test_i03_end_to_end import augment
        original = list(t.state['artifacts'])
        augment(t.root, t.state)
        t.state['artifacts'] = original
        old = [a for a in t.state['artifacts'] if a['phase_anchor'] == 'N2D-P12']
        t.state['artifacts'] = [a for a in t.state['artifacts'] if a not in old]

        def migrate(obj):
            p = obj['records'][0]['data']
            p['source_intents'] = p.pop('segment_plan')[0]['intents']
            p.pop('model_key')
            obj["records"][0]["uses"] = [ref("p10-props", "PROP-1-T")]
            p['beats'] = ['问答']
            p['story_deduction'] = dict(trigger='非触发', reason='短问答')
        text = '\n'.join((l for l in t.md_text('p11-board').splitlines() if not l.startswith(('段意图 ', '段落镜 ')))) + '\n'
        t.rewrite('p11-board', mutate=migrate, md_text=text)
        kind = 'director_previs'
        images = ['西侧林晚仰头，北门周砚沿桌东侧收步', '周砚右手伸向合拢的账簿又停住，林晚停手']
        body, pages, ids = grids.page_pair(uid + '｜' + kind, 2, draw=lambda n, _: images[n - 1], instructions='南侧固定，林晚居左，北门天光，手指无遮挡。')
        pages[0]['revision'] = 'r1'
        refs = []
        cells = []
        for i, shot in enumerate(get('p11-board')['data']['ordered_shots'], 1):
            key = shot['shot_id']
            ph = shot['phase_ids']
            refs.append(dict(kind='shot', id=key))
            cell = grids.panel(ids[i - 1], kind, refs[-1:], shot=key, phases=ph)
            cell.update(locator=pages[0]['locator'], uses=[ref('p11-board', 'BOARD')])
            cell['data'].update(cell=i, creates_cut=False, purpose='问答先后', beat_ref='问答', occurrences=[dict(shot_ref=key, key_ms=1500, phase_refs=ph)])
            cells.append(cell)
        cover = grids.rec('COVER', 'panel_coverage', dict(selection_kind=kind, scope_refs=refs, basis='default', pages=pages))
        cover['locator'] = pages[0]['locator']
        art = grids.pair(t.root, 'P11', 'storyboard_panels', 'grids', 'panels/SC000001/director_previs.md', [cover, *cells], revision='r1')
        t.state['artifacts'].append(art)
        t.rewrite('grids', md_text=t.md_text('grids').split('## ')[0] + body + '\n'.join((r['id'] + '｜1500ms｜对白｜固定｜手与账册是否接触？' for r in refs)) + '\n')
        t.state['phases'][0].update(lifecycle='accepted', review_status='accepted')
        t.save_state()
        audit.initialize(*args, True, audit.initialize(*args)['preview_id'])
        job = dict(budget=dict(limit=500000, reserve=100, output=100), review='核过两人问答和悬手先后', speakers=['VOICE-CHAR-1', 'VOICE-CHAR-2'])

        def task(tid, est=False, save=False):
            req = (*args, 'N2D-P' + tid, None, job, est)
            res = pc.execute(*req)
            self.assertEqual(res['status'], 'ESTIMATED' if est else 'OBJECTS_CHECKED', (tid, res['pending'], res['failures']))
            if save:
                pc.execute(*req, True, res['preview_id'])
                t.state['task_basis'] = st.read(t.root / 'production-state.json')['task_basis']
            return res
        task('11-T05', save=True)
        scene = task('11-T06', True)['director_plan']['scenes'][uid]
        scene['director_segments'][0]['review'] = dict(reason='问答在预算内', inherit='原场入口', change='按镜序推进', interface='场末结束', risk='核对悬手')
        t.rewrite('p11-board', md_text=text.rstrip() + '\n\n' + DIRECTOR_HEADING + '\n' + director_footer(scene) + '\n', mutate=lambda o: o['records'][0]['data'].update(scene))
        task('11-T06', save=True)
        t.state['phases'][1].update(lifecycle='accepted', review_status='accepted')
        t.state['phases'][0].update(lifecycle='accepted', review_status='accepted')
        t.save_state()
        plan = task('12-T01', True)['generation_plan']
        t.state['artifacts'].extend(old)
        t.save_state()
        v = plan['segments'][SID]
        rev = plan['plan_revision']
        import re
        heading = plan['titles'][SID]

        def setvideo(obj):
            row = obj['records'][0]
            row['locator']['heading'] = heading
            row['data'].update(v)
        t.rewrite('p12-video', mutate=setvideo, md_text=t.md_text('p12-video').replace(get('p12-video')['locator']['heading'], heading))
        # This fixture has no approved scene or cast derivatives. Keep their
        # visible facts in prose and wire only the designated ledger.
        video = t.md_text("p12-video").replace("参考 @图片1", "保持不变")
        for n in (2, 3):
            video = video.replace(f"参考 @图片{n}，不沿用参考图中的姿势", "保持不变")
        t.rewrite("p12-video", md_text=video)
        drawings = ['侧面中景，林晚在桌西侧抬眼，周砚止步', '中近景，林晚肩在左侧，周砚手悬账簿上方']
        grid, pg, keys = grids.page_pair(SID, 2, instructions='，'.join(CLEAN_GRID_RULES), draw=lambda n, _: drawings[n - 1])
        pg[0]['revision'] = rev
        mapping = []
        wire = "".join(line for line in t.md_text("p12-wiring").splitlines(True)
                       if not line.startswith(("| 图1 ", "| 图2 ", "| 图3 ")))
        wire = wire.replace("props.md 图4 | 实体形制与材质 | 人物身份、位置动作",
                            "图4｜油纸账簿｜单幅道具 | 形制、材质 | 人物身份")
        def select(o):
            plan = o["records"][0]["data"]
            plan.update(reference_plan=plan["reference_plan"][3:], plan_revision=rev, panel_map=mapping, pages=pg)
        for i, span in enumerate(v['ordered_spans'], 1):
            cell = dict(panel_id=keys[i - 1], page=1, cell=i, key_ms=1500, shot_ref=span['shot_ref'], phase_refs=span['phase_refs'], panel_ref=ref('grids', ids[i - 1]), projection='桌左，南侧机位', state='账册合拢', duty=DUTIES[i - 1], line_sha256=hashlib.sha256(drawings[i - 1].encode()).hexdigest())
            mapping.append(dict(span_id=span['span_id'], local_shot_number=i, cells=[cell]))
            wire += f'逐格承接｜{SID}｜第01页｜第{i}格｜镜头{i}｜{DUTIES[i - 1]}\n'
        t.rewrite('p12-wiring', md_text=wire + grid, mutate=select)
        prev = t.md_text('p12-previs')
        lines = re.findall('(?m)^第[12]格：(.*)$', prev)
        body, pages, ids = grids.page_pair(SID, 2, instructions='真实傍晚摄影，格内不渲染文字、镜号、台词、管理标识或水印。', draw=lambda n, _: lines[n - 1])
        from production_video import parse_timeline_section, parse_prompt_sections, reading_digest
        from production_records import locator_text
        block = locator_text(t.md_text('p12-video'), get('p12-video')['locator'])[0]
        timeline = parse_timeline_section(parse_prompt_sections(block)['时间轴分镜'])

        def stamp(o):
            payload = o['records'][0]['data']
            payload["feed_sha256"] = hashlib.sha256(block.strip().encode()).hexdigest()
            pages[0]['revision'] = payload['feed_sha256']
            payload.update(plan_revision=rev, pages=pages)
            for i, panel in enumerate(payload['panels']):
                panel.update(panel_id=ids[i], reading_sha256=reading_digest([timeline[i]['raw']], lines[i]))
        t.rewrite('p12-previs', md_text=prev.split('### ')[0] + body + prev.split('```')[-1], mutate=stamp)
        job['context'] = dict(video_requirements=dict(prompt_characters=len(t.md_text('p12-video').split('```text')[1].split('```')[0].strip()), reference_counts=dict(image=1, video=0, audio=0), planned_generation_duration_ms=10000))
        attachment = t.artifact("p12-previs")
        t.state["artifacts"].remove(attachment)
        t.save_state()
        task("12-T02")
        freeze = task("12-T03")
        self.assertTrue(any(o.get("detail",{}).get("feed_sha256")==pages[0]["revision"]
                            for o in freeze["objects"]))
        with self.assertRaises(Error):
            compile_registered("video", t.config, WL, "p12-video", SID)
        t.state["artifacts"].append(attachment)
        t.save_state()
        for n in (4,5):
            result = task('12-T0' + str(n))
            if n == 4:
                self.assertTrue(all((result['context'][k] for k in ('model_capacity', 'reference_mapping', 'audio_dialogue_sync', 'seven_section_body', 'segment_boundaries'))))

        def compile_one():
            return compile_registered('video', t.config, WL, 'p12-video', SID)[0]['p12_contract']
        self.assertEqual(len(compile_one()['panel_feed']['trace']), 2)
        execution = compile_one()["reference_usage"]["execution"]
        self.assertEqual(execution["pending"], ["图4"])
        self.assertEqual(execution["occurrences"], mapping)
        self.assertEqual(execution["parent"], v["director_segment_ref"])
        for old, new in [("图4｜油纸账簿｜单幅道具", "图4｜另一道具"), ("形制、材质", "人物姿态"),
                         ("人物身份 | 待制作", "材质 | 待制作")]:
            self.assertIn(old, wire)
            t.rewrite("p12-wiring", md_text=wire.replace(old, new) + grid)
            with self.assertRaises(Error) as rejected:
                compile_one()
            self.assertEqual(rejected.exception.code, "P12_REFERENCE_INVALID")
            t.rewrite("p12-wiring", md_text=wire + grid)
            self.assertEqual(compile_one()["reference_usage"]["execution"], execution)

        def mount(o):
            plan = o["records"][0]["data"]
            delivery.register_image(t.root, plan, 4, "@图片1")
            media = plan["reference_plan"][0]["media_evidence"]
            media["segment_ref"] = plan["segment_ref"]
            media["review"]["sha256"] = media["sha256"]
            receipt = t.root / "stub-4.json"
            receipt.write_text(json.dumps(dict(st.read(receipt), segment_ref=plan["segment_ref"])))
        t.rewrite("p12-wiring", md_text=wire.replace("待制作 | 未挂载", "已挂载 | @图片1") + grid, mutate=mount)
        usage = compile_one()["reference_usage"]
        self.assertEqual(usage["execution"]["pending"], [])
        self.assertEqual(usage["execution"]["references"][0]["alias"], "@图片4")
        self.assertEqual(list(usage["slots"]), ["@图片1"])
        receipt = t.root / "stub-4.json"
        original = st.read(receipt)
        for change in (dict(sha256="0"*64), dict(segment_ref=ref("p12-video", SID, "old"))):
            receipt.write_text(json.dumps(dict(original, **change)))
            with self.assertRaises(Error):
                compile_one()
            receipt.write_text(json.dumps(original))
            self.assertEqual(compile_one()["reference_usage"], usage)
        def unmount(o):
            plan = o["records"][0]["data"]
            plan["reference_bindings"] = []
            item = plan["reference_plan"][0]
            item["status"] = "planned"
            for field in ("media_evidence", "actual_slot", "mount_evidence"):
                del item[field]
        t.rewrite("p12-wiring", md_text=wire + grid, mutate=unmount)
        self.assertEqual(compile_one()["reference_usage"]["execution"], execution)
        video = t.md_text("p12-video")
        new_line = timeline[1]["raw"].replace("右手","左手")
        self.assertNotEqual(new_line,timeline[1]["raw"])
        t.rewrite("p12-video",md_text=video.replace(timeline[1]["raw"],new_line))
        def stale(o):
            payload = o["records"][0]["data"]
            payload["feed_sha256"] = hashlib.sha256(block.replace(timeline[1]["raw"],new_line).encode()).hexdigest()
            payload["pages"][0]["revision"] = payload["feed_sha256"]
        t.rewrite("p12-previs",mutate=stale)
        with self.assertRaises(Error):
            compile_one()
        t.rewrite("p12-video",md_text=video)
        def restore(o):
            payload = o["records"][0]["data"]
            payload["feed_sha256"] = payload["pages"][0]["revision"] = pages[0]["revision"]
        t.rewrite("p12-previs",mutate=restore)
        self.assertEqual(compile_one()["status"],"OK")
        for name, old, new in [('p12-wiring', drawings[1], drawings[0]), ('p12-previs', '右手伸向', '左手伸向')]:
            original = t.md_text(name)
            self.assertIn(old, original)
            t.rewrite(name, md_text=original.replace(old, new))
            with self.assertRaises(Error):
                compile_one()
            t.rewrite(name, md_text=original)
            self.assertEqual(compile_one()['status'], 'OK')

        def shift(o):
            o['records'][0]['data']['panel_map'][0]['cells'][0]['key_ms'] = 5000
        t.rewrite('p12-wiring', mutate=shift)
        with self.assertRaises(Error):
            compile_one()
        t.rewrite('p12-wiring', mutate=lambda o: o['records'][0]['data'].update(panel_map=mapping))
        self.assertEqual(compile_one()['status'], 'OK')
        source = dict(ref("p12-wiring", get("p12-wiring")["id"]), page=1, plan_revision=rev, panels=keys)
        t.rewrite('p10-inventory', mutate=lambda o: o['records'][0]['data']['image_figures'].append(dict(figure_number=5, image_target_ref=source, state='active')))
        controls = ['构图', '人物关系', '动作节拍', '镜序']
        excludes = ['线稿风格', '分格线', '拼贴', '身份', '首尾帧']
        item = dict(logical_id='BOARD-IMAGE', representation='CLEAN_GRID', media_type='image', status='planned', necessity='optional', ref=source, figure_number=5, excluded_roles=excludes, roles=[dict(target='本段生产故事板', controls=controls, excludes=excludes)])

        def add(o):
            o['records'][0]['data']['reference_plan'].append(item)
        line = f"| 图5 | 本段生产故事板 | 图 | {SID}｜第01页 | {'、'.join(controls)} | {'、'.join(excludes)} | 计划 | 未挂载 |\n"
        t.rewrite('p12-wiring', md_text=(wire + grid).replace('逐格承接', line + '逐格承接', 1), mutate=add)
        t.rewrite('p12-video', md_text=t.md_text('p12-video').replace('时段光影：', '本段生产故事板 @图片5 只参考隔桌构图、先走近后停手的顺序，保持单一连续视野。\n时段光影：'))
        result = compile_registered('video', t.config, WL, 'p12-video', SID, draft_video=True)[0]
        self.assertEqual(result['p12_contract']['panel_feed']['media'], {1: 'planned'})
        self.assertEqual(result['p12_contract']['reference_usage']['mounted']['image'], 0)
        with self.assertRaises(Error):
            compile_one()

        def wrong_page(o):
            o['records'][0]['data']['reference_plan'][-1]['ref']['page'] = 2
        t.rewrite('p12-wiring', mutate=wrong_page)
        with self.assertRaises(Error):
            compile_registered('video', t.config, WL, 'p12-video', SID, draft_video=True)


class PanelFeed(unittest.TestCase):
    def setUp(self):
        self.t = delivery.P12DeliverableContractTests()
        self.addCleanup(self.t.doCleanups)
        setup_feed(self.t)

    def compile(self):
        return compile_registered("video", self.t.config, WL, "p12-video", SID)[0]

    def test_source_grid_to_execution(self):
        from production_project import records
        from production_video import plan_generation
        from production_validation import storyboard_body_checks
        t = self.t
        def data(name):
            return json.loads((t.root/t.artifact(name)["record_path"]).read_text())["records"][0]["data"]
        old = data("p11-board")["segment_plan"][0]
        def migrate(obj):
            p = obj["records"][0]["data"]
            p["source_intents"] = p.pop("segment_plan")[0]["intents"]
            p.pop("model_key")
        t.rewrite("p11-board", mutate=migrate, md_text="\n".join(line for line in t.md_text("p11-board").splitlines()
                  if not line.startswith(("段意图 ", "段落镜 ")))+"\n")
        def grid(obj):
            cover = obj["records"][0]["data"]
            cover["source_grid"] = cover.pop("segments")[0]
            cover["source_grid"].pop("segment_id")
            for row in obj["records"][1:]:
                row["locator"]["heading"] = TITLE.replace(SID,"SC000001")
                row["data"].pop("segment_id")
                item = row["data"]["occurrences"][0]
                item.pop("start_ms")
                item.pop("end_ms")
                item["key_ms"] = 1500
        body = t.md_text("grids").replace(SID, "SC000001")
        t.rewrite("grids", mutate=grid, md_text=body)
        config, _, rows, _ = records(t.config, WL)
        boards = [r for r in rows if r["kind"] == "storyboard"]
        upstream = [r for r in rows if not r["source_locator"]["path"].startswith("P12-")]
        checks = storyboard_body_checks(t.root, config, t.state, WL, upstream)
        self.assertTrue(checks and all(c["status"] == "PASS" for c in checks), checks)
        bad = [r for r in upstream if r["id"] != "GRID-2"]
        self.assertTrue(any(c["status"] == "FAIL" for c in storyboard_body_checks(t.root,config,t.state,WL,bad)))
        rev = plan_generation(boards, "seedance25", 15000)["plan_revision"]
        def video(obj):
            p = obj["records"][0]["data"]
            p.update({k:old[k] for k in ("order","strategy","cut","entry","exit","intents")})
            p["plan_revision"] = rev
        t.rewrite("p12-video", mutate=video)
        def stamp(obj):
            obj["records"][0]["data"]["plan_revision"] = rev
        t.rewrite("p12-previs", mutate=stamp)
        text = t.md_text("p12-wiring").replace("逐格承接｜"+TITLE,"逐格承接｜"+SID+"｜生产故事板")
        text += "\n```text\n"+body.split("```text\n")[1]
        t.rewrite("p12-wiring", md_text=text, mutate=stamp)
        self.assertEqual(len(self.compile()["p12_contract"]["panel_feed"]["trace"]),2)
        for name in ("p12-wiring","p12-previs"):
            t.rewrite(name, mutate=lambda o:o["records"][0]["data"].update(plan_revision="stale"))
            with self.assertRaises(Error):
                self.compile()
            t.rewrite(name, mutate=stamp)
        t.rewrite("grids",mutate=lambda o:o["records"][1]["data"]["occurrences"][0].update(key_ms=5000))
        with self.assertRaises(Error):
            self.compile()
        t.rewrite("grids",mutate=lambda o:o["records"][1]["data"]["occurrences"][0].update(key_ms=1500))
        self.compile()

    def test_panel_feed(self):
        contract = self.compile()["p12_contract"]
        feed = contract["panel_feed"]
        self.assertEqual(feed["media"], "无图")
        self.assertEqual([x["occurrence"]["phase_refs"] for x in feed["trace"]], [["PH1","PH2"],["PH3"]])
        self.assertEqual(self.t.compile_video()["result"]["p12_contract"], contract)

    def test_dispatch_and_release(self):
        from production_validation import video_release_checks
        from test_n2d_resources import task_with_context
        t = self.t
        for key in ("T02", "T03", "T04", "T05"):
            context = dict(reference_mapping=True, segment_boundaries=True, seven_section_body=True,
                           audio_dialogue_sync=True) if key == "T04" else {}
            resources = {r["id"]:r["content"] for r in task_with_context("N2D-P12-"+key,context)["resources"]}
            self.assertIn("panel_map", resources["n2d-p12-m03"])
            if key == "T02":
                self.assertNotIn("n2d-p11-m08", resources)
                self.assertIn("n2d-board-layout",resources)
                self.assertIn("n2d-p10-figure-register", resources)
            if key == "T03":
                self.assertIn("动作因果",resources["n2d-p12-m05"])
                self.assertIn("同速发声窗",resources["n2d-p12-m07"])
        original = t.md_text("p12-wiring")
        for text, want in [(original,"PASS"),(original.replace("第2格","第1格"),"FAIL"),(original,"PASS")]:
            t.rewrite("p12-wiring", md_text=text)
            checks = video_release_checks(t.config,json.loads(t.config.read_text()),WL,"P12",state=t.state)
            result = next(c for c in checks if c["id"] == "P12-PANEL-FEED")
            self.assertEqual(result["status"],want)
            proc = delivery.run_cli("video-check","--config",t.config,"--workline",WL,
                                    "--artifact","p12-video","--record",SID)
            self.assertEqual(proc.returncode==0,want=="PASS")
            if want == "FAIL":
                self.assertIn("P12_PANEL_FEED_INVALID",proc.stdout)
                self.assertEqual(result["diagnostic"]["gate_id"],"P12-PANEL-FEED")
            else:
                self.assertTrue(all(c["status"]=="PASS" for c in checks))
                self.assertEqual(result["evidence"]["intent_shots"],
                    {"视角":[1],"轴线":[1],"核心动机":[2],"声画节奏":[2],"段缝":[2]})

    def test_reverse_and_repair(self):
        t = self.t
        clean = t.md_text("p12-video")
        # Equal counts, but the wrong person reaches. A reviewer must compare the real clauses.
        t.rewrite("p12-video", md_text=clean.replace("右手伸向桌上的油纸账簿", "林晚右手伸向桌上的油纸账簿"))
        wrong = self.compile()
        self.assertEqual(wrong["p12_contract"]["panel_feed"]["semantic_status"], "NEEDS_REVIEW")
        self.assertIn("林晚右手伸向", wrong["prompt"])
        self.assertIn("周砚垂眼避开她，右手伸向", t.md_text("grids"))
        t.rewrite("p12-video", md_text=clean.replace("右手伸向", "照板生成，右手伸向"))
        with self.assertRaises(Error) as e:
            self.compile()
        self.assertEqual(e.exception.code, "P12_FEED_PROCESS_LANGUAGE")
        t.rewrite("p12-video", md_text=clean)
        repaired = self.compile()
        self.assertIn("周砚站在木桌东侧，目光避开林晚，右手伸向", repaired["prompt"])
        self.assertEqual(repaired["p12_contract"]["panel_feed"]["trace"][1]["panel_ref"], ref("grids","GRID-2"))

    def test_map_failures(self):
        from copy import deepcopy
        t = self.t
        for ident, change in [
            ("p12-wiring",lambda p:p["panel_map"].reverse()),
            ("p12-wiring",lambda p:p["panel_map"].pop()),
            ("p12-wiring",lambda p:p["panel_map"][0].update(local_shot_number=2)),
            ("p12-wiring",lambda p:p["panel_map"][0]["panel_ref"].update(revision="old")),
            ("p12-video",lambda p:p["shot_map"][0]["phase_refs"].pop()),
            ("grids",lambda p:p["segments"][0].update(segment_id="SEG000002"))]:
            saved = json.loads((t.root/t.artifact(ident)["record_path"]).read_text())
            t.rewrite(ident, mutate=lambda o:change(o["records"][0]["data"]))
            with self.assertRaises(Error):
                self.compile()
            t.rewrite(ident, mutate=lambda o:o.update(deepcopy(saved)))
            self.assertEqual(len(self.compile()["p12_contract"]["panel_feed"]["trace"]), 2)
        t.state["decisions"].pop()
        t.save_state()
        with self.assertRaises(Error) as e:
            self.compile()
        self.assertEqual(e.exception.code, "BOARD_SCOPE_PENDING")

    def test_media(self):
        t = self.t
        source = ref("grids","GRID-1")
        t.rewrite("p10-inventory", mutate=lambda o:o["records"][0]["data"]["image_figures"].append(
            dict(figure_number=5, image_target_ref=source, state="active")))
        clean = t.md_text("p12-wiring")
        t.rewrite("p12-video", md_text=t.md_text("p12-video").replace(
            "时段光影：","本段生产故事板 @图片5 只参考隔桌构图、先走近后停手的顺序，保持单一连续视野。\n时段光影："))
        controls = ["构图","人物关系","动作节拍","镜序"]
        excludes = ["线稿风格","分格线","拼贴","身份","首尾帧"]
        item = dict(logical_id="BOARD-IMAGE", representation="CLEAN_GRID", media_type="image",
                    necessity="optional", ref=source, figure_number=5, excluded_roles=excludes,
                    roles=[dict(target="本段生产故事板", controls=controls, excludes=excludes)])
        def apply(status):
            item["status"] = status
            def wire(o):
                p = o["records"][0]["data"]
                p["reference_plan"][4:] = [item]
                p["reference_bindings"] = [dict(segment_id=SID, logical_id=item["logical_id"],
                                                order=0, local_token="@图片5")] if status == "mounted" else []
            label = dict(planned="计划", provided_unverified="待核验", verified="已核验", mounted="已挂载")[status]
            line = (f"| 图5 | 本段生产故事板 | 图 | {TITLE} | {'、'.join(controls)} | {'、'.join(excludes)} | "
                    f"{label} | {item.get('actual_slot','未挂载')} |\n")
            t.rewrite("p12-wiring", mutate=wire, md_text=clean.replace("\n\n逐格", "\n"+line+"\n逐格").replace(
                "｜无图","｜图5 "+status))
            return self.compile()["p12_contract"]["panel_feed"]["media"]
        self.assertEqual(apply("planned"),"图5 planned")
        # Header stub only, deliberately no rendered image or platform upload.
        raw = b"\x89PNG\r\n\x1a\n0000IHDRfixtureIDATIEND0000"
        (t.root/"stub").write_bytes(raw)
        media = item["media_evidence"] = dict(path="stub", media_type="image", segment_id=SID,
                                              panel_ref=source, sha256=hashlib.sha256(raw).hexdigest())
        self.assertEqual(apply("provided_unverified"),"图5 provided_unverified")
        with self.assertRaises(Error):
            apply("verified")
        media["review"] = dict(format="CLEAN_GRID", reviewer="fixture", finding="两格隔桌位置及收手顺序对应")
        self.assertEqual(apply("verified"),"图5 verified")
        for field, wrong in [("segment_id","SEG000002"),("media_type","video"),("sha256","wrong")]:
            old, media[field] = media[field], wrong
            with self.assertRaises(Error):
                apply("verified")
            media[field] = old
        media["review"]["format"] = "previs_prompt"
        with self.assertRaises(Error):
            apply("verified")
        media["review"]["format"] = "CLEAN_GRID"
        item.update(actual_slot="@图片1", mount_evidence="receipt.json")
        with self.assertRaises(Error):
            apply("mounted")
        receipt = dict(receipt_id="fixture", segment_id=SID, panel_ref=source, media_type="image",
                       sha256=media["sha256"], logical_id=item["logical_id"], local_token="@图片5")
        for slot in ("@图片999", "@图片2", "@视频1"):
            item["actual_slot"] = slot
            (t.root/"receipt.json").write_text(json.dumps(dict(receipt, actual_slot="@图片1")))
            with self.assertRaises(Error):
                apply("mounted")
        item["actual_slot"] = "@图片1"
        self.assertEqual(apply("mounted"),"图5 mounted")
        from production_resources import model_capability
        def excess(o):
            routing = o["records"][0]["data"]["reference_plan"]
            for i in range(len(routing),model_capability("seedance25")["max_reference_counts"]["image"]+1):
                routing.append(dict(routing[0],logical_id=f"EXTRA-{i}"))
        t.rewrite("p12-wiring",mutate=excess)
        with self.assertRaises(Error) as e:
            self.compile()
        self.assertEqual(e.exception.code,"MODEL_REFERENCE_COUNT_EXCEEDED")
        self.assertEqual(apply("mounted"),"图5 mounted")


def three_segments(t):
    """Build three real registered P12 pairs from the accepted 8/7/11 source."""
    from copy import deepcopy
    from test_production_layout_v2 import ref as source_ref
    t.data["production_spec"]["video_model"] = dict(model_key="seedance25",source="default_execution_path",
        policy_ref="seedance25-v1",authorization_id="D-AUTH")
    t.fixture.config.write_text(json.dumps(t.data))
    arts = {a["kind"]:a for a in t.state["artifacts"] if a["phase_anchor"] == "N2D-P12"}
    def update_source(obj):
        board = obj["records"][0]["data"]
        board.pop("phases")  # the two-shot seed's legacy phase list
        board["style_ref"] = source_ref("p10-style","STYLE-FIXTURE")
        for shot in board["ordered_shots"]:
            shot["camera"]["purpose"] = "观察甲的迟疑"
    t.change(t.source, update_source)
    for art in [t.board, t.source]:
        t.change(art,text=(t.root/art["path"]).read_text().replace("图2甲与图4茶杯","图1甲与手中唯一茶杯")
                 .replace("图1 茶棚，图2 甲，图4 杯","图1 甲，茶棚与一只杯"))
    for kind, art in arts.items():
        src = (t.root/art["path"]).read_text()
        prefix, section = src.split("## SEG000001",1)
        seed = json.loads((t.root/art["record_path"]).read_text())["records"][0]
        records, body, count = [], prefix, 0
        for order, seg in enumerate(t.segments,1):
            sid = seg["id"]
            n = len(seg["spans"])
            record = deepcopy(seed)
            p = record["data"]
            record["id"] = record["id"].replace(SID,sid).replace("REFPLAN-001",f"REFPLAN-{order:03}")
            record["locator"]["heading"] = record["locator"]["heading"].replace(SID,sid)
            records.append(record)
            heading = "## "+record["locator"]["heading"]+"\n"
            if kind == "generation_segments":
                p.update(ordered_spans=[],shot_map=[],planned_generation_duration_ms=n*1000, model_key="seedance25")
                p["reference_plan_ref"]["record_id"] = f"REFPLAN-{order:03}"
                body += heading+section.split("\n",1)[1].split("00:00-")[0].replace(
                    "model=happywan","model=seedance-2.5").replace("@甲坐在桌旁，面向西窗，右手持杯",
                    "甲站在桌左，面向西窗，"+seg["entry"])
            else:
                p["segment_ref"]["record_id"] = sid
                if kind == "reference_plan":
                    p.update(panel_map=[],reference_bindings=[])
                    body += heading + section.split("\n",1)[1]+"\n"
                else:
                    p.update(panels=[])
                    layout = {8:"2×4",7:"上4下3",11:"4、4、3"}[n]
                    body += heading+f"本段要验什么：杯与手的关系。\n风险提示：镜1杯沿可能被挡。\n预演提示词：\n### {sid}｜第01页\n```text\n恰好{n}格，{layout}。\n"
            for i, span in enumerate(seg["spans"],1):
                key = span["shot_ref"]
                image = t.images[count]
                count += 1
                if kind == "generation_segments":
                    local = dict(domain="segment",start_ms=(i-1)*1000,end_ms=i*1000)
                    shared = dict(shot_ref=key,phase_refs=span["phase_refs"],local_interval=local)
                    domain = "shot:"+key
                    p["ordered_spans"].append(dict(**shared,span_id=f"SP{i}",source_domain=domain,
                        source_interval=dict(domain=domain,start_ms=0,end_ms=1000)))
                    p["shot_map"].append(dict(**shared,local_shot_number=i,professional_refs=[]))
                    stamp = f"00:{i-1:02}-00:{i:02}"
                    body += (f"{stamp} [镜头{i}] 中景 · 50mm等效 · 平视 · 固定（观察甲的迟疑）。"
                             f"画面主体：甲在桌左，侧窗光照亮杯沿。镜内相位 {stamp}：{image.replace('尚留空隙','尚隔一线')}。声音：室内持续轻微风声。\n")
                elif kind == "reference_plan":
                    p["panel_map"].append(dict(panel_ref=source_ref("grids",f"GRID-{count}"),
                        local_shot_number=i, span_id=f"SP{i}", duty="观察手和杯的相对位置"))
                    body += f"逐格承接｜{sid}｜放杯｜第{i}格｜镜头{i}｜观察手和杯的相对位置｜无图\n"
                else:
                    p["panels"].append(dict(panel_number=i,local_shot_number=i,shot_ref=key,
                                            shot_size="中景",page_number=1))
                    body += f"第{i}格：〔镜{i} 中景〕主体位置：甲在木桌旁；朝向：侧身朝桌；视线：看向杯沿；动作：{image}；机位：平视固定；光源：侧窗柔光。\n"
            if kind == "generation_segments":
                body += "【音效】"+section.split("【音效】")[1]
            elif kind == "previs_prompt":
                body += "格内不渲染文字、镜号或水印。\n```\n看图先查三点：镜1杯在桌上，悬空即错；镜1手在杯旁，穿杯即错；镜1光从侧面来，逆转即错。\n"
        t.change(art,lambda obj:obj.update(records=records),body)
    from test_p12_deliverable_contract import bind_fixture
    bind_fixture(t.root,t.state)
    t.save()


class ThreeSheets(unittest.TestCase):
    def test_twenty_six(self):
        t = grids.PlannedPanels()
        self.addCleanup(t.doCleanups)
        t.setUp()
        three_segments(t)
        index = 0
        for seg in t.segments:
            result = compile_registered("video",t.fixture.config,WL,"p12-segments",seg["id"])[0]
            trace = result["p12_contract"]["panel_feed"]["trace"]
            self.assertEqual(len(trace), len(seg["spans"]))
            for link, span in zip(trace,seg["spans"]):
                self.assertEqual(link["occurrence"], span)
                self.assertIn(t.images[index].replace("尚留空隙","尚隔一线"), result["prompt"])
                index += 1
        self.assertEqual(index,26)
        from production_validation import video_release_checks
        checks = video_release_checks(t.fixture.config,t.data,WL,"P12",state=t.state)
        self.assertTrue(all(c["status"]=="PASS" for c in checks), checks)
        # One continuous lower-and-touch cell still requires two complete timeline rows.
        def combine(o):
            cells=o["records"]
            cells[0]["data"]["segments"][0]["panels"].pop()
            combined=cells[7]["data"]
            end=cells.pop(8)["data"]
            for k in ("phase_refs","source_refs","occurrences"):
                combined[k].extend(end[k])
            combined["merge_reason"]="杯底连续下落到触桌，手与杯无遮挡"
        t.change(t.board,combine,(t.root/t.board["path"]).read_text().replace(
            "8镜8格","8镜7格").replace("尚留空隙\n第8格：","而后"))
        art=next(a for a in t.state["artifacts"] if a["kind"]=="reference_plan")
        def remap(o):
            links=o["records"][0]["data"]["panel_map"]
            links[7]["panel_ref"]=links[6]["panel_ref"]
        t.change(art,remap,(t.root/art["path"]).read_text().replace("第8格｜镜头8","第7格｜镜头8",1))
        contract=compile_registered("video",t.fixture.config,WL,"p12-segments",SID)[0]["p12_contract"]
        self.assertEqual((contract["shots"],contract["panel_feed"]["sheet"]["count"]),(8,7))
        self.assertEqual([l["local_shot_number"] for l in contract["panel_feed"]["trace"][-2:]],[7,8])

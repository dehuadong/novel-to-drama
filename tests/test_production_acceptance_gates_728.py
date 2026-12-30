import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / '.agents/skills/storyboard-director/scripts/production.py'
sys.path.insert(0, str(ROOT / '.agents/skills/storyboard-director/scripts'))
sys.path.insert(0, str(ROOT / 'tests'))
import production  # noqa: F401  registers specialist modules
from production_validation import phase_acceptance_failures, storyboard_acceptance_checks
import test_n2d_p12_integration as p12_fixture


def user_decision(decision_id, key, value, scope, decided_at='2026-12-20T00:00:00Z'):
    return {'decision_id': decision_id, 'key': key, 'value': value, 'scope': scope,
            'source': 'user', 'evidence': '用户明确确认：' + key,
            'decided_at': decided_at, 'revision': '1'}


def shot(kind='shot', id='SC000001-SH0001'):
    return {'kind': kind, 'id': id}


class DecisionDomainTests(unittest.TestCase):
    def test_all_restrictions_must_be_proven(self):
        from production_decisions import decision_for
        target = dict(project='demo', workline='line-a', phase='P10', revision='r2')
        for key in ('scope', 'production_requirements', 'authorization', 'video_model'):
            for mask in range(8):
                scope = {'project': 'demo'}
                for bit, axis in enumerate(('workline', 'phase', 'revision')):
                    if mask & (1 << bit):
                        scope[axis] = target[axis]
                record = user_decision('D', key, 'yes', scope)
                with self.subTest(key=key, scope=scope):
                    self.assertIs(decision_for([record], key, target), record)
                    for axis in scope:
                        missing = dict(target)
                        del missing[axis]
                        self.assertIsNone(decision_for([record], key, missing))
                        for other in ('other', '', None, 1, [], {}):
                            altered = dict(record, scope=dict(scope, **{axis: other}))
                            self.assertIsNone(decision_for([altered], key, target))
            for scope in ({'workline': 'line-a'}, {'phase': 'P10'}, dict(target, shot='SH1'), dict(target, unknown=True)):
                self.assertIsNone(decision_for([user_decision('D', key, True, scope)], key, target))

    def test_unrelated_newer_record_withdrawal_conflict_and_reconfirmation(self):
        from production_decisions import decision_for
        target = dict(project='demo', workline='line-a', phase='P10', revision='r2')
        local = user_decision('A', 'authorization', 'yes', target)
        other = user_decision('B', 'authorization', None, dict(target, workline='line-b'),
                              '2026-12-20T01:00:00Z')
        broad = user_decision('C', 'authorization', 'yes', {'project': 'demo'})
        revoked = dict(other, decision_id='W', scope=target)
        restored = dict(local, decision_id='R', decided_at='2026-12-20T02:00:00Z')
        for rows in ([other, local], [local, other]):
            self.assertEqual(decision_for(rows, 'authorization', target), local)
        for rows in ([revoked, local], [local, revoked, broad], [broad, revoked],
                     [local, dict(revoked, decided_at=local['decided_at'])]):
            result = decision_for(rows, 'authorization', target)
            self.assertTrue(result is None or result['value'] is None)
        self.assertEqual(decision_for([restored, revoked, broad, local], 'authorization', target), restored)

    def test_reopen_requires_original_domain_and_live_decision(self):
        from production_state import authorize_accepted_changes, Error
        before = dict(phase='P10', lifecycle='accepted', review_status='accepted', revision='r1')
        after = dict(before, lifecycle='in_progress', review_status='not_started')
        old = dict(production_project_id='demo', workline='line-a', phases=[before])
        scope = dict(project='demo', phase='P10', workline='line-a', revision='r1')
        good = user_decision('R', 'reopen_P10', {'phase': 'P10', 'from': before, 'to': after}, scope)
        bad = [dict(good, scope=dict(scope, **change)) for change in
               ({'workline': 'line-b'}, {'revision': 'r0'}, {'shot': 'only-one'})]
        for rows in [[d] for d in bad] + [[good, dict(good, value=None, decision_id='W',
                                                    decided_at='2026-12-21T00:00:00Z')]]:
            with self.assertRaises(Error) as error:
                authorize_accepted_changes(old, dict(old, phases=[after], decisions=rows))
            self.assertEqual(error.exception.code, 'ACCEPTED_STATE_CHANGED')
        new = dict(old, phases=[after], decisions=[good])
        self.assertEqual(authorize_accepted_changes(old, new), new)
        with self.assertRaises(Error):
            authorize_accepted_changes(old, dict(new, workline='line-b'))


class StoryboardDecisionScopeTests(unittest.TestCase):
    def setUp(self):
        self.data = {'production_project_id': 'demo'}
        self.scope = {'project': 'demo', 'phase': 'P11', 'workline': 'main'}
        self.state = {'phases': [{'phase': 'P11', 'lifecycle': 'pending', 'review_status': 'not_started', 'revision': 'r2'}],
                      'artifacts': [{'workline': 'main', 'kind': 'storyboard_panels', 'artifact_id': 'panels'}],
                      'decisions': []}
        self.rows = [{'kind': 'panel_coverage', 'source_locator': {'artifact_id': 'panels'},
                      'payload': {'selection_kind': 'production', 'scope_refs': [shot()],
                                  'basis': 'user_confirmed', 'decision_ref': 'D-PANEL'}}]

    def structured(self, scope=None, basis='user_confirmed'):
        return user_decision('D-PANEL', 'storyboard_artifact', {
            'storyboard_artifact': True, 'basis': basis,
            'selections': [{'selection_kind': 'production', 'scope_refs': [shot()]}]}, self.scope)

    def codes(self, checks):
        return [c.get('diagnostic', {}).get('code') for c in checks]

    def test_structured_confirmation_and_panel_coverage_pass(self):
        self.state['decisions'] = [self.structured()]
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)
        self.assertEqual(checks[0]['status'], 'PASS', checks)
        self.assertEqual(checks[0]['decision_id'], 'D-PANEL')

    def test_delegated_attachments_do_not_share_coverage(self):
        decision = self.structured(basis='user_delegated')
        self.state['decisions'] = [decision]
        self.rows[0]['payload']['basis'] = 'user_delegated'
        for kind, target in [('story_deduction', shot('beat', 'BEAT-1')),
                             ('manual_previs', shot('phase', 'PHASE-2')),
                             ('line_art', shot(id='SC000001-SH0002')),
                             ('action_previs', shot('phase', 'PHASE-3'))]:
            selection = {'selection_kind': kind, 'scope_refs': [target]}
            decision['value']['selections'].append(selection)
            self.state['artifacts'].append(dict(self.state['artifacts'][0], artifact_id=kind))
            self.rows.append({'kind': 'panel_coverage', 'source_locator': {'artifact_id': kind},
                              'payload': dict(self.rows[0]['payload'], **selection)})
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)
        self.assertEqual(checks[0]['status'], 'PASS', checks)
        # Same union, wrong type-specific assignments.
        risk, action = self.rows[2]['payload'], self.rows[4]['payload']
        risk['scope_refs'], action['scope_refs'] = action['scope_refs'], risk['scope_refs']
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)
        self.assertIn('PANEL_COVERAGE_SCOPE_MISMATCH', self.codes(checks))

    def test_bool_true_without_recorded_scope_is_not_a_passing_confirmation(self):
        self.state['decisions'] = [user_decision('D-ONLY', 'storyboard_artifact', True, self.scope)]
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)
        self.assertEqual(checks[0]['status'], 'FAIL')
        self.assertIn('STORYBOARD_SCOPE_REQUIRED', self.codes(checks))

    def test_true_confirmation_without_delivered_panel_is_not_accepted(self):
        self.state['decisions'] = [self.structured()]
        self.state['artifacts'] = []
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', [])
        self.assertIn('PANEL_COVERAGE_FILE_MISSING', self.codes(checks))

    def test_false_confirmation_cannot_hide_or_allow_panel_artifacts(self):
        self.state['decisions'] = [user_decision('D-TEXT', 'storyboard_artifact', False, self.scope)]
        self.assertEqual(storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)[0]['status'], 'FAIL')
        self.state['artifacts'] = []
        self.assertEqual(storyboard_acceptance_checks(self.data, self.state, 'main', [])[0]['status'], 'PASS')

    def test_coverage_must_bind_real_decision_basis_and_exact_range(self):
        self.state['decisions'] = [self.structured()]
        cases = [('decision_ref', 'D-FAKE', 'PANEL_COVERAGE_DECISION_MISMATCH'),
                 ('basis', 'agent_guessed', 'PANEL_COVERAGE_BASIS_MISMATCH'),
                 ('scope_refs', [shot(id='SC000001-SH0002')], 'PANEL_COVERAGE_SCOPE_MISMATCH')]
        for field, value, code in cases:
            with self.subTest(field=field):
                rows = copy.deepcopy(self.rows)
                rows[0]['payload'][field] = value
                checks = storyboard_acceptance_checks(self.data, self.state, 'main', rows)
                self.assertIn(code, self.codes(checks), checks)

    def test_task_and_acceptance_ignore_newer_unrelated_board_decisions(self):
        from production_resources import task
        from production_state import Error
        current = self.structured()
        current['scope'] = dict(self.scope, revision='r2')
        other = user_decision('D-B', 'storyboard_artifact', False, dict(self.scope, workline='other'),
                              '2026-12-21T00:00:00Z')
        self.state['decisions'] = [current, other]
        options = dict(context={'storyboard_artifact': True}, project_config=self.data,
                       decision_scope=self.scope, state=self.state, decisions=self.state['decisions'])
        self.assertTrue(task('N2D-P11-T04', **options)['resources'])
        self.assertEqual(storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)[0]['status'], 'PASS')
        current['scope']['revision'] = 'r1'
        with self.assertRaises(Error) as error:
            task('N2D-P11-T04', **options)
        self.assertEqual(error.exception.code, 'NEEDS_DECISION')
        self.assertIn('STORYBOARD_DECISION_REVISION_STALE',
                      self.codes(storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)))

    def test_scope_revision_or_withdrawal_invalidates_old_confirmation(self):
        decision = self.structured()
        decision['scope'] = dict(self.scope, revision='r1')
        self.state['decisions'] = [decision]
        self.assertIn('STORYBOARD_DECISION_REVISION_STALE',
                      self.codes(storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)))
        old = self.structured()
        withdrawal = user_decision('D-WITHDRAW', 'storyboard_artifact', None, self.scope,
                                   '2026-12-20T01:00:00Z')
        self.state['decisions'] = [old, withdrawal]
        checks = storyboard_acceptance_checks(self.data, self.state, 'main', self.rows)
        self.assertIn('STORYBOARD_DECISION_REQUIRED', self.codes(checks))


class AcceptanceTransitionTests(unittest.TestCase):
    def fixture(self):
        fixture = p12_fixture.P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        return fixture

    def run_update(self, fixture, state, *extra):
        target = fixture.root / 'candidate-state.json'
        target.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        proc = subprocess.run([sys.executable, str(CLI), 'update-state', '--config', str(fixture.config),
                               '--input', str(target), '--apply', *extra], capture_output=True, text=True)
        return proc, json.loads(proc.stdout)

    def test_state_flags_alone_cannot_accept_pending_phase(self):
        fixture = self.fixture()
        state_path = fixture.root / 'production-state.json'
        state = json.loads(state_path.read_text(encoding='utf-8'))
        state['artifacts'] = [item for item in state['artifacts'] if item['workline'] == 'line-a']
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        candidate = copy.deepcopy(state)
        candidate['phases'][0].update(lifecycle='accepted', review_status='accepted')
        proc, body = self.run_update(fixture, candidate)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(body['code'], 'ACCEPTANCE_GATE_FAILED')
        self.assertEqual(json.loads(state_path.read_text(encoding='utf-8'))['phases'][0]['lifecycle'], 'pending')

    def authorized_project(self, fixture):
        # These acceptance tests publish a silent cup action and its panel/state changes.
        (fixture.root / "script.md").write_text("SC000001 甲把手中的杯放到桌上。", encoding="utf-8")
        data = json.loads(fixture.config.read_text(encoding='utf-8'))
        data['scope']['authorization_note'] = 'test authorization'
        data['production_spec'] = {'format': 'short', 'aspect_ratio': '9:16', 'medium': 'live_action'}
        fixture.config.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        state_path = fixture.root / 'production-state.json'
        state = json.loads(state_path.read_text(encoding='utf-8'))
        state['artifacts'] = [item for item in state['artifacts'] if item['workline'] == 'line-a']
        state['decisions'] = [
            user_decision('D-SCOPE', 'scope', data['script_input']['scope'], {'project': 'demo'}),
            user_decision('D-REQ', 'production_requirements', data['production_spec'], {'project': 'demo'}),
            user_decision('D-AUTH', 'authorization', data['scope']['authorization_note'], {'project': 'demo'}),
        ]
        return data, state

    def test_text_only_state_events_reject_bad_publication_then_resume(self):
        from test_production_layout_v2 import event_board, pair

        for fault, code in [('shot', 'UNRESOLVED_EVENT_VIEW_REF'), ('phase', 'UNRESOLVED_EVENT_VIEW_REF'),
                            ('reverse', 'UNRESOLVED_STATE_EVENT'), ('conflict', 'STATE_PRECONDITION_CONFLICT')]:
            with self.subTest(fault=fault):
                fixture = self.fixture()
                data, state = self.authorized_project(fixture)
                state['phases'][0].update(lifecycle='accepted', review_status='accepted')
                state['phases'][1]['revision'] = 'r2'
                state['artifacts'] = [a for a in state['artifacts'] if a['phase_anchor'] in ('N2D-P10', 'N2D-P11')]
                state['decisions'].append(user_decision('D-TEXT', 'storyboard_artifact', False,
                    {'project': 'demo', 'workline': 'line-a', 'phase': 'P11', 'revision': 'r2'}))
                state_path = fixture.root / 'production-state.json'
                state_path.write_text(json.dumps(state), encoding='utf-8')
                source = next(a for a in state['artifacts'] if a['kind'] == 'storyboard')
                protected = [state_path, fixture.root / source['path'], fixture.root / source['record_path']]
                before = [p.read_bytes() for p in protected]
                self.assertEqual(phase_acceptance_failures(fixture.config, data, state, 'P10'), [])

                def publish(board):
                    with tempfile.TemporaryDirectory() as staging:
                        candidate = copy.deepcopy(state)
                        candidate['phases'][1].update(lifecycle='accepted', review_status='accepted')
                        updated = pair(Path(staging), 'P11', 'storyboard', source['artifact_id'], 'SC000001.md',
                                       [board], revision='story-r3')
                        candidate['artifacts'][state['artifacts'].index(source)] = updated
                        return self.run_update(fixture, candidate, '--staging-dir', staging)

                board = event_board()
                record = board['data']
                event = record['state_events'][0]
                if fault == 'reverse':
                    record['ordered_shots'][0]['state_event_refs'] = ['DEAD']
                elif fault == 'conflict':
                    event['changes']['position']['from'] = 'floor'
                else:
                    event['shot_or_phase_ref'] = shot(fault, 'DEAD')
                proc, body = publish(board)
                self.assertEqual(proc.returncode, 1, proc.stderr)
                self.assertEqual(body['code'], code, body)
                self.assertIn('BOARD-001', body['message'])
                self.assertIn('E1' if fault == 'conflict' else 'DEAD', body['message'])
                self.assertEqual([p.read_bytes() for p in protected], before)
                self.assertEqual(json.loads(state_path.read_text())['phases'][1]['lifecycle'], 'pending')

                proc, body = publish(event_board())
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                saved = json.loads(state_path.read_text(encoding='utf-8'))
                self.assertEqual(saved['phases'][1]['lifecycle'], 'accepted')
                self.assertEqual(phase_acceptance_failures(fixture.config, data, saved, 'P11'), [])
                self.assertFalse(any(a['kind'] == 'storyboard_panels' for a in saved['artifacts']))

    def test_registered_panels_share_only_the_visual_block(self):
        from production_resources import resource
        from production_records import locator_text
        from test_p11_panel_delivery_files import board_record, coverage, panel
        from test_production_layout_v2 import digest, dump, pair, ref

        fixture = self.fixture()
        _, state = self.authorized_project(fixture)
        board = board_record()
        board['data']['story_deduction'] = dict(trigger='非触发', reason='单人放杯，无关系转折')
        board['id'] = 'BOARD-001'
        source = pair(fixture.root, 'P11', 'storyboard', 'p11-storyboard',
                      'SC000001.md', [board], revision='story-r2')
        state['artifacts'] = [a for a in state['artifacts'] if a['kind'] != 'storyboard'] + [source]
        target = shot(id='SC000001-SH0002')
        state['phases'][1]['revision'] = 'r2'
        state['decisions'].append(user_decision('D', 'storyboard_artifact', {
            'storyboard_artifact': True, 'basis': 'user_confirmed',
            'selections': [{'selection_kind': 'production', 'scope_refs': [target]}]},
            {'project': 'demo', 'workline': 'line-a', 'phase': 'P11', 'revision': 'r2'}))
        spans = board['data']['segment_plan'][0]['spans']
        declaration = coverage('production', [shot(id=x['shot_ref']) for x in spans])
        declaration['data'].update(basis='user_confirmed', decision_ref='D', segments=[
            dict(segment_id='SEG000001', revision='story-r2', decision_ref='D', rows=1, columns=2,
                 panels=['PANEL-2', 'PANEL-3'])])
        declaration['locator']['block'] = 0
        template = resource('n2d-p11-tpl-panel')['content'].replace('### ', '### SEG000001 ', 1)
        locator = {'heading': template.splitlines()[0].lstrip('# '), 'block': 1}
        cells = []
        for n, span in enumerate(spans, 1):
            cell = panel(f'PANEL-{n+1}', 'production', [shot(id=span['shot_ref'])],
                         shot=span['shot_ref'], phases=span['phase_refs'])
            cell['data'].update(segment_id='SEG000001', cell=n, occurrences=[span])
            cell['locator'] = locator
            cell['uses'] = [ref('p11-storyboard', 'BOARD-001', 'story-r2')]
            cells.append(cell)
        artifact = pair(fixture.root, 'P11', 'storyboard_panels', 'panels',
                        'panels/SC000001/production.md', [declaration, *cells])
        doc, records = (fixture.root / artifact[key] for key in ('path', 'record_path'))
        doc.write_text('## COVERAGE\n覆盖声明：生产故事板，两镜全交。\n\n' + template, encoding='utf-8')
        machine = json.loads(records.read_text(encoding='utf-8'))
        machine['document']['sha256'] = artifact['sha256'] = digest(doc)
        dump(records, machine)
        artifact['record_sha256'] = digest(records)
        state['artifacts'].append(artifact)
        dump(fixture.root / 'production-state.json', state)

        expected, _ = locator_text(template, locator)
        args = ('compile', 'preview', '--config', fixture.config, '--workline', 'line-a',
                '--artifact', 'panels', '--record')
        for cell in cells:
            run = fixture.invoke_cli(*args, cell['id'])
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            body = json.loads(run.stdout)
            self.assertEqual(body['result']['prompt'], expected)
            resolved = body['input_versions']['resolved']
            for item, ident in ((artifact, cell['id']), (source, board['id'])):
                self.assertIn((item['artifact_id'], ident, item['revision'], item['sha256']),
                              [(v['artifact_id'], v['record_id'], v['revision'], v['sha256']) for v in resolved])
        for path in (doc, records):
            before = path.read_bytes()
            run = fixture.invoke_cli(*args, cells[0]['id'], '--output', path)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(json.loads(run.stdout)['diagnostics'][0]['code'], 'OUTPUT_OVERWRITES_PROJECT_SOURCE')
            self.assertEqual(path.read_bytes(), before)
        self.assertNotRegex(expected, r'管理头|覆盖声明|逐格写|同上|[{}]|source_refs|panel_id|N2D-|(?:SH|PH|PN)-[0-9]')
        frames = [line.partition('：') for line in expected.splitlines() if line.startswith('第')]
        self.assertEqual([label for label, _, _ in frames],
                         [f'第{cell["data"]["cell"]}格' for cell in cells])
        for label, _, picture in frames:
            self.assertRegex(picture, r'[\u4e00-\u9fff]', label)

    def test_panel_relations_block_publication_and_allow_corrected_retry(self):
        from test_p11_panel_delivery_files import board_record, coverage, panel
        from test_production_layout_v2 import pair, ref

        for code, invalid in (
            ('PANEL_STORYBOARD_DEPENDENCY_MISSING', {}),
            ('PANEL_IMPLICIT_CUT', {'creates_cut': True}),
            ('UNRESOLVED_PROJECTION_REF', {'projection_ref': shot(id='DEAD')}),
            ('PANEL_PHASE_SHOT_MISMATCH', {'shot_ref': 'SC000001-SH0001'}),
        ):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as staging:
                fixture = self.fixture()
                data, state = self.authorized_project(fixture)
                state['phases'][0].update(lifecycle='accepted', review_status='accepted')
                state['phases'][1]['revision'] = 'r2'
                board = board_record()
                from test_p11_panel_delivery_files import production_pair
                board['data']['story_deduction'] = dict(trigger='非触发', reason='单人放杯，无关系转折')
                board['id'] = 'BOARD-001'
                source = pair(fixture.root, 'P11', 'storyboard', 'p11-storyboard',
                              'SC000001.md', [board], revision='story-r2')
                state['artifacts'] = [a for a in state['artifacts'] if a['kind'] != 'storyboard'] + [source]
                self.assertEqual(phase_acceptance_failures(fixture.config, data, state, 'P10'), [])
                targets = [shot('phase', 'PHASE-2')]
                kind = 'action_previs'
                state['decisions'].append(user_decision('D', 'storyboard_artifact', {
                    'storyboard_artifact': True, 'basis': 'user_confirmed',
                    'selections': [{'selection_kind': kind, 'scope_refs': targets}]},
                    {'project': 'demo', 'workline': 'line-a', 'phase': 'P11', 'revision': 'r2'}))
                state['decisions'][-1]['value']['selections'].append(dict(
                    selection_kind='production', scope_refs=[shot(id=s['shot_id']) for s in board['data']['ordered_shots']]))
                state['artifacts'].append(production_pair(fixture.root, board['data']['segment_plan'],
                    ['甲右手放杯，杯底接触桌面。', '杯停在桌面，甲手指松开缩回。']))
                state_path = fixture.root / 'production-state.json'
                state_path.write_text(json.dumps(state), encoding='utf-8')
                protected = [state_path, fixture.root / source['path'], fixture.root / source['record_path']]
                before = [p.read_bytes() for p in protected]
                declaration = coverage(kind, targets)
                declaration['data'].update(basis='user_confirmed', decision_ref='D')
                item = panel('PANEL-1', kind, targets, shot='SC000001-SH0002', phases=['PHASE-2'])
                item['uses'] = [ref('p11-storyboard', 'BOARD-001', 'story-r2'),
                                ref('p10-assets', 'CHAR-001', 'asset-r1')]

                def publish(record):
                    candidate = copy.deepcopy(state)
                    candidate['phases'][1].update(lifecycle='accepted', review_status='accepted')
                    artifact = pair(Path(staging), 'P11', 'storyboard_panels', 'panels',
                                    'panels/SC000001/action_previs.md', [record, declaration],
                                    prompt_text={'PANEL-1': '杯底接触桌面，手指仍扣住杯沿。'})
                    candidate['artifacts'].append(artifact)
                    proc, body = self.run_update(fixture, candidate, '--staging-dir', staging)
                    return proc, body, artifact

                bad = copy.deepcopy(item)
                bad['data'].update(invalid)
                if code == 'PANEL_STORYBOARD_DEPENDENCY_MISSING':
                    bad['uses'] = []
                proc, body, artifact = publish(bad)
                self.assertEqual(proc.returncode, 1, proc.stderr)
                if code == 'PANEL_STORYBOARD_DEPENDENCY_MISSING':
                    self.assertEqual(body['code'], 'ACCEPTANCE_GATE_FAILED')
                    self.assertIn(code, body['message'])
                else:
                    self.assertEqual(body['code'], code)
                self.assertIn('PANEL-1', body['message'])
                self.assertEqual([p.read_bytes() for p in protected], before)
                for key in ('path', 'record_path'):
                    self.assertFalse((fixture.root / artifact[key]).exists())

                proc, body, artifact = publish(item)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                saved = json.loads(state_path.read_text(encoding='utf-8'))
                self.assertEqual(saved['phases'][1]['lifecycle'], 'accepted')
                self.assertIn(artifact, saved['artifacts'])
                self.assertEqual(phase_acceptance_failures(fixture.config, data, saved, 'P11'), [])

                if code == 'PANEL_STORYBOARD_DEPENDENCY_MISSING':
                    change = fixture.root / 'change.json'
                    change.write_text(json.dumps(dict(artifact_id=source['artifact_id'],
                        revision='story-r1', sha256=source['sha256'])), encoding='utf-8')
                    run = fixture.invoke_cli('project', 'affected', '--config', fixture.config,
                                             '--workline', 'line-a', '--input', str(change))
                    self.assertEqual(run.returncode, 2, run.stdout)
                    result = json.loads(run.stdout)['result']
                    self.assertIn('PANEL-1', [row['id'] for row in result['records']])
                    self.assertEqual([d['code'] for d in result['diagnostics']],
                                     ['DEPENDENCY_COVERAGE_UNVERIFIED'])
                    self.assertEqual([p.read_bytes() for p in protected[1:]], before[1:])

    def test_cross_line_rejection_and_repair_in_both_publish_paths(self):
        from production_records import publish_pairs
        from production_state import Error
        from production_validation import validate_configured
        for staged in (False, True):
            fixture = self.fixture()
            data, state = self.authorized_project(fixture)
            path = fixture.root / 'production-state.json'
            state['decisions'][2]['scope'].update(workline='line-b', phase='P10')
            path.write_text(json.dumps(state), encoding='utf-8')
            snapshot = path.read_bytes()
            actual = validate_configured(fixture.config, 'production', 'P10', 'line-a')
            self.assertEqual(next(c for c in actual['checks'] if c['id']=='AUTHORIZATION')['status'],
                             'UNVERIFIED')
            candidate = copy.deepcopy(state)
            candidate['phases'][0].update(lifecycle='accepted', review_status='accepted')
            with tempfile.TemporaryDirectory() as staging:
                if staged:
                    with self.assertRaises(Error) as error:
                        publish_pairs(fixture.config, candidate, staging, apply=True)
                    self.assertEqual(error.exception.code, 'ACCEPTANCE_GATE_FAILED')
                else:
                    self.assertEqual(self.run_update(fixture, candidate)[1]['code'], 'ACCEPTANCE_GATE_FAILED')
                self.assertEqual(path.read_bytes(), snapshot)
                auth = candidate['decisions'][2]
                candidate['decisions'].append(dict(auth, decision_id='D-LOCAL',
                                                    scope=dict(auth['scope'], workline='line-a')))
                if staged:
                    publish_pairs(fixture.config, candidate, staging, apply=True)
                else:
                    self.assertEqual(self.run_update(fixture, candidate)[0].returncode, 0)
                self.assertEqual(json.loads(path.read_text())['phases'][0]['lifecycle'], 'accepted')

    def test_script_revision_and_phase_revision_are_distinct(self):
        from production_validation import validate_configured
        fixture = self.fixture()
        data, state = self.authorized_project(fixture)
        state['phases'][0]['revision'] = 'phase-r2'
        for valid in (False, True):
            for d in state['decisions']:
                expected = data['script_input']['revision'] if d['key']=='scope' else 'phase-r2'
                d['scope'].update(revision=expected if valid else 'obsolete')
            checks = validate_configured(fixture.config, 'production', 'P10', 'line-a', state_override=state)
            verdicts = [c['status'] for c in checks['checks'] if c['id'] in
                        ('SCOPE', 'PRODUCTION_REQUIREMENTS', 'AUTHORIZATION')]
            self.assertEqual(verdicts, ['PASS' if valid else 'UNVERIFIED'] * 3)

    def test_update_state_accepts_only_after_recomputing_real_gates(self):
        fixture = self.fixture()
        data, state = self.authorized_project(fixture)
        state_path = fixture.root / 'production-state.json'
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        candidate = copy.deepcopy(state)
        candidate['phases'][0].update(lifecycle='accepted', review_status='accepted')
        self.assertEqual(phase_acceptance_failures(fixture.config, data, candidate, 'P10'), [])
        proc, body = self.run_update(fixture, candidate)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(body['result']['state']['phases'][0]['lifecycle'], 'accepted')
        self.assertEqual(json.loads(state_path.read_text(encoding='utf-8'))['phases'][0]['lifecycle'], 'accepted')

    def test_acceptance_fails_when_an_actual_p10_gate_is_broken(self):
        fixture = self.fixture()
        data = json.loads(fixture.config.read_text(encoding='utf-8'))
        data['scope']['authorization_note'] = 'test authorization'
        data['production_spec'] = {'format': 'short', 'aspect_ratio': '9:16', 'medium': 'live_action'}
        fixture.config.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        state = json.loads((fixture.root / 'production-state.json').read_text(encoding='utf-8'))
        state['artifacts'] = [item for item in state['artifacts'] if item['workline'] == 'line-a']
        state['decisions'] = [
            user_decision('D-SCOPE', 'scope', data['script_input']['scope'], {'project': 'demo'}),
            user_decision('D-REQ', 'production_requirements', data['production_spec'], {'project': 'demo'}),
            user_decision('D-AUTH', 'authorization', data['scope']['authorization_note'], {'project': 'demo'}),
        ]
        (fixture.root / 'production-state.json').write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        candidate = copy.deepcopy(state)
        # A real registered artifact has a corrupt digest.  The gate must fail
        # even though the phase flags claim acceptance and decisions exist.
        candidate['artifacts'][0]['sha256'] = '0' * 64
        candidate['phases'][0].update(lifecycle='accepted', review_status='accepted')
        proc, body = self.run_update(fixture, candidate)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(body['code'], 'ARTIFACT_DIGEST_MISMATCH')

    def test_staged_publish_cannot_accept_without_recomputed_gate_pass(self):
        from production_records import publish_pairs
        from production_state import Error as StateError
        fixture = self.fixture()
        state_path = fixture.root / 'production-state.json'
        state = json.loads(state_path.read_text(encoding='utf-8'))
        state['artifacts'] = [item for item in state['artifacts'] if item['workline'] == 'line-a']
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        candidate = copy.deepcopy(state)
        candidate['phases'][0].update(lifecycle='accepted', review_status='accepted')
        with tempfile.TemporaryDirectory() as staging:
            with self.assertRaises(StateError) as error:
                publish_pairs(fixture.config, candidate, staging, apply=True)
        self.assertEqual(error.exception.code, 'ACCEPTANCE_GATE_FAILED')
        self.assertEqual(json.loads(state_path.read_text(encoding='utf-8'))['phases'][0]['lifecycle'],
                         'pending')


class NoConfigDecisionTests(unittest.TestCase):
    def test_task_without_config_requires_recorded_user_decision(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = root / 'context.json'
            context.write_text(json.dumps({'storyboard_artifact': True}), encoding='utf-8')
            decision = user_decision('D-NO-CONFIG', 'storyboard_artifact', True,
                                     {'project': 'demo', 'phase': 'P11', 'workline': 'line-a'})
            decisions = root / 'decisions.json'
            decisions.write_text(json.dumps([decision]), encoding='utf-8')
            command = [sys.executable, str(CLI), 'task', 'N2D-P11-T04',
                       '--context', str(context)]
            rejected = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 2, rejected.stdout + rejected.stderr)
            self.assertEqual(json.loads(rejected.stdout)['status'], 'NEEDS_DECISION')
            accepted = subprocess.run(command + ['--decisions', str(decisions)],
                                      capture_output=True, text=True)
            self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
            decisions.write_text(json.dumps([decision, dict(decision, decision_id='D-OTHER',
                scope=dict(decision['scope'], workline='line-b'))]), encoding='utf-8')
            ambiguous = subprocess.run(command + ['--decisions', str(decisions)], capture_output=True, text=True)
            self.assertEqual(json.loads(ambiguous.stdout)['status'], 'NEEDS_DECISION')
            result = json.loads(accepted.stdout)['result']
            self.assertIn('n2d-p11-m08', {item['id'] for item in result['resources']})


class BatchReceiptTests(unittest.TestCase):
    def setUp(self):
        from test_production_audit import episode_project, UNITS, WL
        self.units, self.wl = UNITS, WL
        self.path, _ = episode_project(self)
        self.file = self.path.parent / "production-state.json"
        state = self.state()
        for p in state["phases"]:
            p.update(lifecycle="pending", review_status="not_started")
        self.file.write_text(json.dumps(state))
        self.edges = [dict(left=UNITS[0], right=UNITS[1], evidence="左端放杯，右端手已松开")]

    def state(self):
        return json.loads(self.file.read_text())

    def invoke(self, *cmd, success=True):
        proc = subprocess.run([sys.executable, str(CLI), *cmd, "--config", str(self.path)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, success, (proc.stderr or proc.stdout)[:800])
        return json.loads(proc.stdout)

    def preview(self, **req):
        from production_state import batch_command
        return batch_command(self.path, self.wl, req)["decision"]

    def apply(self, ident, **req):
        from production_state import batch_command
        decision = user_decision(ident, **self.preview(**req))
        batch_command(self.path, self.wl, dict(req, decision=decision), True)

    def grant(self, ident, phase="P10", purpose="accept", units=None):
        self.apply(ident, key="batch_scope", phase=phase, purpose=purpose,
                   task="N2D-" + phase + "-T01", unit_ids=units or self.units)

    def sign(self, ident, parent, edges=()):
        self.apply(ident, key="batch_accept", scope_id=parent, review="逐场核对原稿及入口", edges=list(edges))

    def test_restart_and_no_global_promotion(self):
        req = dict(key="batch_scope", phase="P10", purpose="accept", task="N2D-P10-T01", unit_ids=self.units[:1])
        file = self.path.parent/"request.json"
        cmd = ("project", "batch", "--workline", self.wl, "--input", str(file))
        file.write_text(json.dumps(req))
        before = self.file.read_bytes()
        expected = self.invoke(*cmd)["result"]["decision"]
        self.assertEqual(before, self.file.read_bytes())
        self.invoke(*cmd, "--apply", success=False)
        file.write_text(json.dumps(dict(req, decision=user_decision("G", **expected))))
        self.invoke(*cmd, "--apply")
        self.sign("A", "G")
        result = self.invoke("recover")["result"]
        self.assertEqual(result["batches"]["valid"][0]["unit_ids"], self.units[:1])
        self.assertEqual(result["batches"]["valid"][0]["scope"]["phase"], "P10")
        candidate = self.state()
        self.assertEqual(candidate["phases"][0]["lifecycle"], "pending")
        candidate["phases"][0].update(lifecycle="accepted", review_status="accepted")
        file.write_text(json.dumps(candidate))
        err = self.invoke("update-state", "--input", str(file), "--apply", success=False)
        self.assertEqual(err["code"], "LOCAL_RECEIPT_NOT_GLOBAL")
        candidate["decisions"].pop()
        file.write_text(json.dumps(candidate))
        self.assertEqual(self.invoke("update-state", "--input", str(file), success=False)["code"],
                         "BATCH_COMMAND_REQUIRED")

    def test_exact_scope_edges_and_reopen(self):
        from production_state import Error, authorize_accepted_changes
        from production_validation import batch_status
        with self.assertRaises(Error):
            self.sign("A", "missing")
        self.grant("P", purpose="produce")
        with self.assertRaises(Error):
            self.sign("A", "P")
        self.grant("G")
        with self.assertRaisesRegex(Error, "EP0001"):
            self.sign("A", "G")
        self.sign("A", "G", self.edges)
        old = self.state()
        changed = copy.deepcopy(old)
        changed["artifacts"][0]["revision"] = "later"
        with self.assertRaises(Error):
            authorize_accepted_changes(old, changed)
        script = self.path.parent/"script.md"
        raw = script.read_bytes()
        script.write_bytes(raw + b" ")
        self.assertTrue(batch_status(self.path, old)[1])
        script.write_bytes(raw)
        self.grant("H", phase="P11")
        self.sign("B", "H", self.edges)
        self.assertEqual(len(batch_status(self.path, self.state())[0]), 2)
        self.apply("R", key="batch_reopen", receipt_id="A")
        self.assertFalse(batch_status(self.path, self.state())[0])
        with self.assertRaises(Error):
            self.sign("C", "G", self.edges)
        with self.assertRaises(Error):
            self.apply("R2", key="batch_reopen", receipt_id="A")

    def test_compile_needs_same_version_and_joint_edge(self):
        from production_compile import compile_registered
        from production_state import Error
        self.grant("work", "P11", "produce")
        board = next(a for a in self.state()["artifacts"] if a["kind"] == "storyboard")
        def compile_board():
            return compile_registered("storyboard", self.path, self.wl, board["artifact_id"],
                                      "BOARD-001", batch_id="work")
        with self.assertRaises(Error) as caught:
            compile_board()
        self.assertEqual(caught.exception.code, "BATCH_UPSTREAM_REQUIRED")
        for i, uid in enumerate(self.units):
            self.grant("G"+str(i), units=[uid])
            self.sign("A"+str(i), "G"+str(i))
        with self.assertRaises(Error) as caught:
            compile_board()
        self.assertEqual(caught.exception.code, "BATCH_UPSTREAM_REQUIRED")
        for i in range(2):
            self.apply("R"+str(i), key="batch_reopen", receipt_id="A"+str(i))
        self.grant("both")
        self.sign("joined", "both", self.edges)
        self.assertTrue(compile_board()[0])


if __name__ == '__main__':
    unittest.main()

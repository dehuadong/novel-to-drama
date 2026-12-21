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
        data = json.loads(fixture.config.read_text(encoding='utf-8'))
        data['scope']['authorization_note'] = 'test authorization'
        data['production_spec'] = {'format': 'short'}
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
        declaration = coverage('production', [target])
        declaration['data'].update(basis='user_confirmed', decision_ref='D')
        declaration['locator']['block'] = 0
        template = resource('n2d-p11-tpl-panel')['content']
        locator = {'heading': template.splitlines()[0].lstrip('# '), 'block': 1}
        cells = []
        for n in (2, 3):
            phase = shot('phase', f'PHASE-{n}')
            cell = panel(f'PANEL-{n}', 'production', [target, phase],
                         shot=target['id'], phases=[phase['id']])
            cell['locator'] = locator
            cell['uses'] = [ref('p11-storyboard', 'BOARD-001', 'story-r2')]
            cells.append(cell)
        artifact = pair(fixture.root, 'P11', 'storyboard_panels', 'panels',
                        'panels/SC000001/production.md', [declaration, *cells])
        doc, records = (fixture.root / artifact[key] for key in ('path', 'record_path'))
        doc.write_text('## COVERAGE\n覆盖声明：生产故事板，用户确认第二镜。\n\n' + template, encoding='utf-8')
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
        self.assertRegex(expected, r'左格.+[手掌]')
        self.assertRegex(expected, r'右格.+[手掌]')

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
        data['production_spec'] = {'format': 'short'}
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
            result = json.loads(accepted.stdout)['result']
            self.assertIn('n2d-p11-m08', {item['id'] for item in result['resources']})


if __name__ == '__main__':
    unittest.main()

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

    def run_update(self, fixture, state):
        target = fixture.root / 'candidate-state.json'
        target.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
        proc = subprocess.run([sys.executable, str(CLI), 'update-state', '--config', str(fixture.config),
                               '--input', str(target), '--apply'], capture_output=True, text=True)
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

    def test_update_state_accepts_only_after_recomputing_real_gates(self):
        fixture = self.fixture()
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

"""Behavioral acceptance tests; all mutations occur in temporary copies."""
import base64
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('harness', REPO / 'tools/harness.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'repo'
        shutil.copytree(REPO, self.root, ignore=shutil.ignore_patterns(
            '.git', '__pycache__', '.harness.lock', '.harness-transaction.json'))
        self.record = h.load(REPO / 'templates/memory.json')
        self.record.update(id='test-fact', status='unverified', claims={'test.fact': 'old'})
        self.record['source']['status'] = 'unverified'

    def apply_record(self, record=None, expected=None):
        changes, result = h.plan_memory(self.root, record or self.record, expected)
        h.commit(self.root, changes)
        return result

    def input_file(self, value, name='input.json'):
        path = self.root / name
        path.write_text(h.encode(value), encoding='utf-8')
        return path

    def cli(self, *args):
        return subprocess.run([sys.executable, str(self.root / 'tools/harness.py'),
                               '--root', str(self.root), *map(str, args)],
                              capture_output=True, text=True, cwd=self.tmp.name)

    def test_repository_is_valid(self):
        self.assertEqual(h.validate_repository(self.root)['skills'], 3)

    def test_required_file_missing_fails(self):
        (self.root / 'docs/memory.md').unlink()
        with self.assertRaises(h.HarnessError): h.validate_repository(self.root)

    def test_preview_does_not_write(self):
        result = self.cli('memory', self.input_file(self.record))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / h.record_path(self.record)).exists())
        self.assertFalse(json.loads(result.stdout)['applied'])

    def test_create_and_nonconflicting_update_preserve_history(self):
        self.apply_record()
        update = dict(self.record, revision=2, content='Additional context, same claim')
        self.apply_record(update, 1)
        self.assertEqual(h.load(self.root / h.history_path(self.record)), self.record)
        self.assertEqual(h.load(self.root / h.record_path(update)), update)

    def test_stale_revision_writes_nothing(self):
        self.apply_record()
        before = h.load(self.root / h.record_path(self.record))
        with self.assertRaises(h.HarnessError):
            self.apply_record(dict(self.record, revision=2), 9)
        self.assertEqual(h.load(self.root / h.record_path(self.record)), before)

    def test_new_revision_must_be_one(self):
        with self.assertRaises(h.HarnessError): self.apply_record(dict(self.record, revision=3))

    def test_duplicate_id_across_types_rejected(self):
        self.apply_record()
        with self.assertRaises(h.HarnessError): self.apply_record(dict(self.record, type='lessons'))

    def test_changed_claim_preserves_both_versions(self):
        self.apply_record()
        proposed = dict(self.record, revision=2, claims={'test.fact':'new'})
        result = self.apply_record(proposed, 1)
        self.assertEqual(result['action'], 'conflict')
        self.assertEqual(h.load(self.root / h.record_path(self.record)), self.record)
        self.assertEqual(h.load(self.root / result['path'])['proposed'], proposed)
        self.assertIn(result['path'], h.route(self.root, 'test')['open_conflicts'])

    def make_conflict(self):
        self.apply_record()
        proposed = dict(self.record, revision=2, claims={'test.fact':'new'})
        result = self.apply_record(proposed, 1)
        return h.load(self.root / result['path']), proposed

    def test_resolve_current_keeps_memory(self):
        conflict, proposed = self.make_conflict()
        h.commit(self.root, h.resolve(self.root, conflict['id'], 'current', 'Retain stronger source'))
        self.assertEqual(h.load(self.root / h.record_path(self.record)), self.record)
        self.assertEqual(h.conflicts(self.root)[0][1]['status'], 'resolved')

    def test_resolve_proposed_archives_current(self):
        conflict, proposed = self.make_conflict()
        h.commit(self.root, h.resolve(self.root, conflict['id'], 'proposed', 'Explicit correction source'))
        self.assertEqual(h.load(self.root / h.record_path(proposed)), proposed)
        self.assertEqual(h.load(self.root / h.history_path(self.record)), self.record)
        h.validate_repository(self.root)

    def test_cross_record_conflict_supersedes_incompatible_record(self):
        self.apply_record()
        proposed = dict(self.record, id='test-replacement', claims={'test.fact':'new'})
        result = self.apply_record(proposed)
        conflict = h.load(self.root / result['path'])
        h.commit(self.root, h.resolve(self.root, conflict['id'], 'proposed', 'Replacement source'))
        self.assertEqual(h.load(self.root / h.record_path(self.record))['status'], 'superseded')
        self.assertEqual(h.load(self.root / h.history_path(self.record)), self.record)
        h.validate_repository(self.root)

    def test_stale_conflict_is_not_resolved(self):
        conflict, proposed = self.make_conflict()
        self.apply_record(dict(self.record, revision=2, content='new context'), 1)
        with self.assertRaises(h.HarnessError):
            h.resolve(self.root, conflict['id'], 'proposed', 'stale')

    def test_example_claims_are_not_user_facts(self):
        self.apply_record()
        example = dict(self.record, id='test-example', status='example', claims={'test.fact':'different'})
        example['source'] = dict(self.record['source'], status='example')
        self.assertEqual(self.apply_record(example)['action'], 'create')

    def test_schema_rejects_dates_paths_status_unknown_fields(self):
        invalid = [dict(self.record, recorded_on='2026-02-30'), dict(self.record, id='../escape'),
                   dict(self.record, status='settled'), dict(self.record, extra=True),
                   dict(self.record, revision=True), dict(self.record, source={})]
        for record in invalid:
            with self.subTest(record=record):
                with self.assertRaises(h.HarnessError): h.validate_record(self.root, record)

    def test_confirmation_requires_user_source_and_validation(self):
        with self.assertRaises(h.HarnessError):
            h.validate_record(self.root, dict(self.record, status='confirmed'))

    def test_capture_all_categories_end_to_end_and_duplicate_rejected(self):
        capture = h.load(REPO / 'templates/capture.json')
        # Avoid any already-demonstrated production example ID.
        capture['id'] = 'isolated-five-categories'
        capture['entries'][0]['record']['id'] = 'isolated-example-incident'
        changes, result = h.plan_capture(self.root, capture)
        self.assertFalse((self.root / result['reflection']).exists())
        h.commit(self.root, changes)
        persisted = h.load(self.root / result['reflection'])
        self.assertEqual([o['action'] for o in persisted['outcomes']],
                         ['create', 'reference', 'reference', 'candidate', 'nothing'])
        self.assertFalse(persisted['outcomes'][3]['scheduled'])
        h.validate_repository(self.root)
        with self.assertRaises(h.HarnessError): h.plan_capture(self.root, capture)

    def test_invalid_later_capture_entry_leaves_no_earlier_memory(self):
        capture = h.load(REPO / 'templates/capture.json')
        capture['id'] = 'invalid-capture'
        capture['entries'][0]['record']['id'] = 'not-written'
        capture['entries'][1]['artifact'] = '.agents/skills/missing/SKILL.md'
        with self.assertRaises(h.HarnessError): h.plan_capture(self.root, capture)
        self.assertFalse((self.root / 'incidents/records/not-written.json').exists())

    def test_repeated_capture_claim_keys_rejected(self):
        capture = h.load(REPO / 'templates/capture.json')
        duplicate = copy.deepcopy(capture['entries'][0])
        duplicate['record']['id'] = 'other-record'
        capture['entries'].append(duplicate)
        with self.assertRaises(h.HarnessError): h.plan_capture(self.root, capture)

    def test_capture_conflict_is_retained_and_cli_returns_two(self):
        self.apply_record()
        capture = h.load(REPO / 'templates/capture.json')
        capture['id'] = 'conflicted-capture'
        capture['entries'] = [{'category':'memory','rationale':'correction', 'expected_revision':1,
                              'record':dict(self.record, revision=2, claims={'test.fact':'new'})}]
        result = self.cli('capture', self.input_file(capture), '--apply')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertTrue((self.root / 'reflections/records/conflicted-capture.json').exists())
        self.assertEqual(h.load(self.root / h.record_path(self.record)), self.record)

    def test_writer_lock_prevents_concurrent_apply(self):
        with h.locked(self.root):
            result = self.cli('memory', self.input_file(self.record), '--apply')
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.root / h.record_path(self.record)).exists())

    def test_commit_failure_rolls_back_prior_writes(self):
        path = 'lessons/records/rollback.json'
        original_write = h.atomic_write
        calls = [0]
        def fail_second_record(target, text):
            calls[0] += 1
            if calls[0] == 3: raise OSError('simulated disk error')
            return original_write(target, text)
        with patch.object(h, 'atomic_write', side_effect=fail_second_record):
            with self.assertRaises(OSError):
                h.commit(self.root, {path:self.record, 'lessons/records/second.json':self.record})
        self.assertFalse((self.root / path).exists())
        self.assertFalse((self.root / '.harness-transaction.json').exists())

    def test_interrupted_transaction_recovery_restores_originals(self):
        path = self.root / 'recovery-original.json'
        path.write_text('original\n', encoding='utf-8')
        journal = {'recovery-original.json':base64.b64encode(path.read_bytes()).decode(),
                   'recovery-new.json':None}
        path.write_text('partial\n', encoding='utf-8')
        (self.root / 'recovery-new.json').write_text('new', encoding='utf-8')
        (self.root / '.harness-transaction.json').write_text(h.encode(journal), encoding='utf-8')
        result = self.cli('recover')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(path.read_text(encoding='utf-8'), 'original\n')
        self.assertFalse((self.root / 'recovery-new.json').exists())

    def test_repository_escape_is_rejected(self):
        with self.assertRaises(h.HarnessError): h.safe_path(self.root, '../outside.json')
        with self.assertRaises(h.HarnessError): h.safe_path(self.root, str(Path(self.tmp.name) / 'outside.json'))

    def test_duplicate_json_keys_and_nonfinite_values_rejected(self):
        path = self.root / 'invalid-json.json'
        for text in ('{"claims":{"fact":"old","fact":"new"}}', '{"value":NaN}'):
            path.write_text(text, encoding='utf-8')
            with self.assertRaises(h.HarnessError): h.load(path)

    def test_broken_skill_resource_link_rejected(self):
        path = self.root / '.agents/skills/devops-troubleshooting/references/local-exercise.md'
        path.unlink()
        with self.assertRaises(h.HarnessError): h.validate_repository(self.root)

    def test_secret_guard_rejects_without_echoing_secret(self):
        fake = 'ghp_' + 'X' * 30
        with self.assertRaises(h.HarnessError) as result: h.check_secret(fake)
        self.assertNotIn(fake, str(result.exception))

    def test_devops_exercise_has_exact_evidence(self):
        route = h.route(self.root, 'Diagnose deployment logs')
        self.assertIn('devops-troubleshooting', route['skills'][0]['skill'])
        result = h.summarize_log(self.root / 'evals/fixtures/deployment.jsonl')
        self.assertEqual(result['total'], 5)
        self.assertEqual(result['counts']['ERROR'], 2)
        self.assertEqual([e['line'] for e in result['errors']], [3, 4])
        self.assertIn('APP_MODE', result['errors'][0]['message'])

    def test_learning_exercise_scores_observed_answers_only(self):
        route = h.route(self.root, 'Learn retry concept')
        self.assertIn('technical-learning', route['skills'][0]['skill'])
        result = h.grade_quiz(self.root / 'evals/fixtures/retry-quiz.json')
        waits = [min(2 * 2**i, 5) for i in range(3)]
        self.assertEqual(sum(waits), 11)
        self.assertEqual(result['percent'], 50)
        self.assertFalse(result['feedback'][0]['correct'])

    def test_research_exercise_computes_weighted_ranking(self):
        route = h.route(self.root, 'Research architecture review')
        self.assertIn('technical-research', route['skills'][0]['skill'])
        result = h.compare_options(self.root / 'evals/fixtures/storage-matrix.json')
        self.assertEqual(result['ranking'][0]['option'], 'plain-files')
        self.assertAlmostEqual(result['ranking'][0]['weighted_score'], 32/7)
        self.assertAlmostEqual(result['ranking'][1]['weighted_score'], 20/7)

    def test_bad_deterministic_inputs_fail(self):
        with self.assertRaises(h.HarnessError): h.grade_quiz(self.input_file({'questions':[], 'answers':{}}))
        with self.assertRaises(h.HarnessError): h.compare_options(self.input_file({'weights':{'a':0},'options':{'x':{'a':5}}}))
        with self.assertRaises(h.HarnessError): h.compare_options(self.input_file({'weights':{'a':1},'options':{'x':{'a':float('nan')}}}))
        path = self.root / 'bad.jsonl'; path.write_text('{"level":"ERROR"}\n', encoding='utf-8')
        with self.assertRaises(h.HarnessError): h.summarize_log(path)

    def test_no_match_router_still_returns_context(self):
        result = h.route(self.root, 'zzzz')
        self.assertEqual(result['skills'], [])
        self.assertIn('context/profile.md', result['context'])

    def test_storage_review_retrieves_existing_adopted_decision(self):
        result = h.route(self.root, 'Review storage architecture')
        self.assertIn('decisions/records/local-files-v0-1.json', [r['path'] for r in result['memory']])

    def test_cli_works_from_unrelated_working_directory(self):
        result = self.cli('log-summary', self.root / 'evals/fixtures/deployment.jsonl')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['total'], 5)

    def test_manual_contradictory_editor_write_is_detected(self):
        self.apply_record()
        other = dict(self.record, id='manual-conflict', claims={'test.fact':'different'})
        target = self.root / h.record_path(other); target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(h.encode(other), encoding='utf-8')
        with self.assertRaises(h.HarnessError): h.validate_repository(self.root)


if __name__ == '__main__':
    unittest.main()

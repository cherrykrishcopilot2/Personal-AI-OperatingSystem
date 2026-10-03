"""V2 behavioral checks in isolated copies; fixtures never assert real project facts."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_harness import h, REPO
import intake
import project_context
from elastic_fixture import setup


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'repo'
        shutil.copytree(REPO, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__', '.harness.lock', '.harness-transaction.json', 'inbox', 'elastic-runners', 'elastic-runners-demo-*.json'))
        self.review_path, self.review = setup(self.root, h)

    def plan(self, review=True):
        return intake.plan(self.root, 'inbox/elastic-runners', h, self.review_path if review else None)

    def apply(self, review=True):
        changes, result = self.plan(review)
        with h.locked(self.root):
            h.commit(self.root, changes, lambda: h.validate_repository(self.root, allow_journal=True))
        return result

    def rewrite(self):
        self.review_path.write_text(h.encode(self.review), encoding='utf-8')

    def chat(self):
        return next(s for s in self.review['sources'] if s['candidates'])

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}

    def cli(self, *args):
        return subprocess.run([sys.executable, str(self.root / 'tools/harness.py'), '--root', str(self.root), *args], capture_output=True, text=True, cwd=self.tmp.name)

    def test_nested_mixed_discovery_and_duplicate_preview(self):
        changes, result = self.plan()
        self.assertEqual(len(result['files_discovered']), 8)
        self.assertEqual(result['supported'], 6)
        self.assertEqual(len(result['duplicates']), 1)
        self.assertEqual(len(result['new_sources']), 5)
        self.assertEqual(len(result['blocked']), 1)
        self.assertEqual(len(result['unsupported']), 1)
        self.assertEqual(len(result['outcomes']), 5)

    def test_preview_has_no_mutations(self):
        before = self.snapshot()
        result = self.cli('ingest', 'inbox/elastic-runners', '--review', str(self.review_path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(json.loads(result.stdout)['applied'])
        self.assertEqual(before, self.snapshot())

    def test_apply_preserves_exact_bytes_manifest_and_views(self):
        result = self.apply()
        manifest = h.load(self.root / intake.manifest_path('elastic-runners'))
        self.assertEqual(len(manifest['sources']), 5)
        self.assertEqual(len(manifest['records']), 6)
        self.assertEqual(len(result['project_views']), 10)
        for source in manifest['sources']:
            original = (self.root / source['input_paths'][0]).read_bytes()
            self.assertEqual((self.root / source['stored_path']).read_bytes(), original)
            self.assertEqual(hashlib.sha256(original).hexdigest(), source['sha256'])
        self.assertEqual(h.validate_repository(self.root)['open_conflicts'], 0)

    def test_repeat_import_is_idempotent(self):
        self.apply()
        changes, report = self.plan()
        self.assertEqual(changes, {})
        self.assertEqual(report['outcomes'], [])
        self.assertEqual(len(report['duplicates']), 6)

    def test_unreviewed_sources_stay_unresolved_then_reviewable(self):
        result = self.apply(False)
        self.assertEqual(result['outcomes'], [])
        self.assertTrue(result['unresolved'])
        self.apply()
        self.assertEqual(len(project_context.context(self.root, 'Continue Elastic Runners', h)['decisions']), 1)

    def test_secrets_block_without_value_leak_and_safe_sources_apply(self):
        secret = 'ghp_' + 'X' * 30
        (self.root / 'inbox/elastic-runners/unsafe.txt').write_text(secret, encoding='utf-8')
        _, result = self.plan()
        self.assertNotIn(secret, h.encode(result))
        self.assertTrue(any(f['input_path'].endswith('unsafe.txt') for f in result['blocked']))
        self.apply()
        self.assertFalse(any(secret.encode() in p.read_bytes() for p in (self.root / 'sources/projects').rglob('*') if p.is_file()))

    def test_kubeconfig_short_password_and_access_patterns(self):
        samples = ['client-key-data: ' + 'A'*32, 'password: ' + 'unsafevalue', 'AKIA' + 'X'*16, 'Authorization: Bearer ' + 'A'*30]
        for content in samples:
            with self.subTest(kind=content.split(':')[0]):
                with self.assertRaises(h.HarnessError): h.check_secret(content)

    def test_candidate_secret_rejected_before_any_write(self):
        self.chat()['candidates'][0]['record']['content'] = 'sk-' + 'X' * 30
        self.rewrite()
        before = self.snapshot()
        with self.assertRaises(h.HarnessError): self.plan()
        self.assertEqual(before, self.snapshot())

    def test_chat_roles_classified_but_assistant_suggestion_not_adopted(self):
        self.apply()
        source = next(s for s in h.load(self.root / intake.manifest_path('elastic-runners'))['sources'] if s['source_type'] == 'chats')
        self.assertEqual(set(c['label'] for c in source['classifications']), set(intake.LABELS))
        context = project_context.context(self.root, 'Continue Elastic Runners', h)
        self.assertFalse(any('namespace' in k for item in context['decisions'] for k in item['record']['claims']))

    def test_assistant_cannot_be_confirmed_fact_or_decision(self):
        for kind in ('projects', 'decisions'):
            with self.subTest(kind=kind):
                source = self.chat()
                source['provenance'] = 'user-confirmed'
                source['candidates'] = [copy.deepcopy(source['candidates'][0])]
                candidate = source['candidates'][0]
                candidate['classification'] = 1
                candidate['record'].update(type=kind, status='confirmed', last_validated={'date':'2026-10-03', 'evidence':'claimed adoption'})
                candidate['record']['source']['status'] = 'user-confirmed'
                self.rewrite()
                with self.assertRaises(h.HarnessError): self.plan()

    def test_quote_or_hypothetical_cannot_be_user_truth(self):
        source = self.chat(); candidate = source['candidates'][0]
        source['provenance'] = 'user-confirmed'
        candidate['record'].update(status='confirmed', last_validated={'date':'2026-10-03','evidence':'unsupported'})
        candidate['record']['source']['status'] = 'user-confirmed'
        for index in (7,8):
            candidate['classification'] = index; self.rewrite()
            with self.assertRaises(h.HarnessError): self.plan()

    def test_hash_and_evidence_binding(self):
        self.chat()['classifications'][0]['evidence'] = 'Words absent from the source'
        self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()
        self.chat()['sha256'] = '0'*64; self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()

    def test_original_v0_schema_rejects_malformed_candidate(self):
        self.chat()['candidates'][0]['record']['unexpected'] = True
        self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()

    def test_foreign_project_record_and_claim_rejected(self):
        self.chat()['candidates'][0]['record']['id'] = 'unrelated-project'
        self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()

    def test_tampered_manifest_source_is_detected(self):
        self.apply()
        source = h.load(self.root / intake.manifest_path('elastic-runners'))['sources'][0]
        (self.root / source['stored_path']).write_bytes(b'tampered')
        with self.assertRaises(h.HarnessError): h.validate_repository(self.root)

    def test_missing_project_view_detected(self):
        self.apply(); (self.root / 'projects/elastic-runners/source-index.md').unlink()
        with self.assertRaises(h.HarnessError): h.validate_repository(self.root)

    def test_context_selects_project_and_excludes_unrelated(self):
        self.apply()
        result = project_context.context(self.root, 'Continue my Elastic Runners Workload Identity implementation', h)
        self.assertEqual(result['detected_project'], 'elastic-runners')
        self.assertEqual(len(result['decisions']), 1)
        self.assertEqual(len(result['incidents']), 1)
        self.assertEqual(len(result['lessons']), 1)
        self.assertEqual(len(result['concepts']), 1)
        self.assertNotIn('local-files-v0-1', h.encode(result))
        self.assertIn('example only', h.encode(result))
        self.assertTrue(result['skills'])
        self.assertTrue(result['sources'])
        self.assertEqual(len(result['sources']), 6)
        self.assertEqual(len(result['architecture']), 2)
        self.assertIn('ephemeral runners', (self.root / 'projects/elastic-runners/architecture.md').read_text(encoding='utf-8'))

    def test_ambiguous_or_unknown_project_returns_gap(self):
        self.apply()
        for goal in ('Continue everything', 'Elastic Runners personal-ai-os'):
            result = project_context.context(self.root, goal, h)
            self.assertIsNone(result['detected_project'])
            self.assertTrue(result['missing_information'])
            self.assertEqual(result['project_state'], [])

    def test_exact_byte_rollback_and_post_validation_failure(self):
        path = self.root / 'old-binary.dat'; original = b'\xff\x00\r\n'; path.write_bytes(original)
        with self.assertRaises(h.HarnessError):
            h.commit(self.root, {'old-binary.dat':b'changed', 'new-text.md':'new'}, lambda: h.require(False, 'failed postcheck'))
        self.assertEqual(path.read_bytes(), original)
        self.assertFalse((self.root / 'new-text.md').exists())
        self.assertFalse((self.root / '.harness-transaction.json').exists())

    def test_binary_interrupted_recovery_is_exact(self):
        original = b'\xff\xfe\x00\r\n'
        (self.root / 'original.bin').write_bytes(b'partial')
        journal = {'original.bin':base64.b64encode(original).decode()}
        (self.root / '.harness-transaction.json').write_text(h.encode(journal), encoding='utf-8')
        result = self.cli('recover')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / 'original.bin').read_bytes(), original)

    def test_transaction_failure_leaves_no_sources_manifest_memory(self):
        changes, result = self.plan()
        original_write = h.atomic_write
        def fail_view(path, text):
            if path.name == 'source-index.md': raise OSError('simulated view write failure')
            return original_write(path, text)
        with patch.object(h, 'atomic_write', side_effect=fail_view):
            with self.assertRaises(OSError): h.commit(self.root, changes)
        self.assertFalse((self.root / intake.manifest_path('elastic-runners')).exists())
        self.assertFalse((self.root / 'decisions/records/elastic-runners-demo-identity.json').exists())
        self.assertTrue(all(not (self.root / p).exists() for p in result['new_sources']))

    def test_cli_apply_context_and_repeat(self):
        result = self.cli('ingest', 'inbox/elastic-runners', '--review', str(self.review_path), '--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        context = self.cli('context', 'Continue Elastic Runners')
        self.assertEqual(context.returncode, 0, context.stderr)
        repeat = self.cli('ingest', 'inbox/elastic-runners', '--review', str(self.review_path), '--apply')
        self.assertEqual(json.loads(repeat.stdout)['files'], [])

    def test_invalid_inbox_bounds_and_project_ids(self):
        for path in ('../outside', 'inbox/../sources', 'inbox/con', 'inbox/elastic-runners/nested'):
            with self.assertRaises(h.HarnessError): intake.discover(self.root, path, h)

    def test_correction_preserves_current_and_surfaces_project_conflict(self):
        self.apply()
        current = h.load(self.root / 'projects/records/elastic-runners.json')
        correction_text = 'User: Correction: the example handoff is now paused; preserve the prior active claim for review.'
        correction = self.root / 'inbox/elastic-runners/correction.txt'
        correction.write_text(correction_text, encoding='utf-8')
        sha = intake.digest(correction.read_bytes())
        record = dict(current, revision=2, content='Test-only correction to project status',
                      claims=dict(current['claims'], **{'elastic-runners.project_status':'paused'}),
                      source={'ref':f'sources/projects/elastic-runners/notes/{intake.source_id(sha)}', 'date':'2026-10-03', 'status':'user-confirmed'})
        self.review['sources'] = [{'sha256':sha, 'source_type':'notes', 'provenance':'user-confirmed',
                                  'classifications':[{'label':'user_correction','evidence':correction_text,'rationale':'Explicit fixture correction'}],
                                  'unresolved':[], 'candidates':[{'record':record,'expected_revision':1,'classification':0,'rationale':'Preserve correction and current claim'}]}]
        self.rewrite()
        changes, preview = self.plan()
        self.assertEqual(len(preview['conflicts']), 1)
        self.assertEqual(h.load(self.root / 'projects/records/elastic-runners.json'), current)
        result = self.cli('ingest', 'inbox/elastic-runners', '--review', str(self.review_path), '--apply')
        self.assertEqual(result.returncode, 2, result.stderr)
        package = project_context.context(self.root, 'Continue Elastic Runners', h)
        self.assertEqual(len(package['open_conflicts']), 1)
        self.assertEqual(h.load(self.root / 'projects/records/elastic-runners.json'), current)
        conflict = package['open_conflicts'][0]['conflict']
        result = self.cli('resolve', conflict['id'], '--choice', 'proposed', '--reason', 'Test-only reviewed correction', '--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(h.load(self.root / h.history_path(current)), current)
        self.assertEqual(h.validate_repository(self.root)['open_conflicts'], 0)

    def test_nonconflicting_project_revision_keeps_old_source_binding(self):
        self.apply()
        old = h.load(self.root / 'projects/records/elastic-runners-demo-state.json')
        text = 'User: The fixture state is unchanged; add the redacted evidence request.'
        file = self.root / 'inbox/elastic-runners/update.txt'; file.write_text(text, encoding='utf-8')
        sha = intake.digest(file.read_bytes())
        record = dict(old, revision=2, content=old['content'] + ' Request redacted evidence.',
                      source=dict(old['source'], ref=f'sources/projects/elastic-runners/notes/{intake.source_id(sha)}'))
        self.review['sources'] = [{'sha256':sha,'source_type':'notes','provenance':'example',
                                  'classifications':[{'label':'user_statement','evidence':text,'rationale':'Fixture-only additional context'}],
                                  'unresolved':[], 'candidates':[{'record':record,'expected_revision':1,'classification':0,'rationale':'Nonconflicting revision'}]}]
        self.rewrite(); self.apply()
        self.assertEqual(h.load(self.root / h.history_path(old)), old)
        manifest = h.load(self.root / intake.manifest_path('elastic-runners'))
        old_source = next(s for s in manifest['sources'] if s['stored_path'] == old['source']['ref'])
        self.assertIn(h.history_path(old), old_source['derived_references'])

    def test_source_review_mutation_rejected(self):
        self.apply()
        self.chat()['classifications'][0]['rationale'] = 'Changed review after persistence'
        self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()

    def test_review_requires_explicit_semantic_evidence_even_without_records(self):
        supporting = next(s for s in self.review['sources'] if not s['candidates'])
        supporting['classifications'] = []
        self.rewrite()
        with self.assertRaises(h.HarnessError): self.plan()

    def test_context_rejects_foreign_manifest_membership(self):
        self.apply()
        manifest = h.load(self.root / intake.manifest_path('elastic-runners'))
        manifest['records'].append('decisions/records/local-files-v0-1.json')
        (self.root / intake.manifest_path('elastic-runners')).write_text(h.encode(manifest), encoding='utf-8')
        with self.assertRaises(h.HarnessError): project_context.context(self.root, 'Continue Elastic Runners', h)

    def test_user_confirmed_fact_and_explicit_decision_admission(self):
        source = self.chat()
        source['provenance'] = 'user-confirmed'
        source['candidates'] = [source['candidates'][1]]
        record = source['candidates'][0]['record']
        record.update(status='confirmed', last_validated={'date':'2026-10-03','evidence':'Fixture user explicitly chooses identity'})
        record['source']['status'] = 'user-confirmed'
        self.rewrite(); self.apply()
        self.assertEqual(h.load(self.root / h.record_path(record))['status'], 'confirmed')

    def test_symbolic_inbox_rejected_when_supported(self):
        target = self.root / 'inbox/aliased'
        try:
            target.symlink_to(self.root / 'inbox/elastic-runners', target_is_directory=True)
        except OSError:
            self.skipTest('Host does not grant symlink creation')
        with self.assertRaises(h.HarnessError): intake.discover(self.root, 'inbox/aliased', h)

    def test_link_guard_rejects_mocked_symbolic_inbox(self):
        with patch.object(Path, 'is_symlink', return_value=True):
            with self.assertRaises(h.HarnessError): intake.discover(self.root, 'inbox/elastic-runners', h)


if __name__ == '__main__':
    unittest.main()

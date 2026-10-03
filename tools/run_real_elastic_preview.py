"""Run the reviewed real batch in isolation, without any ingestion apply path."""
from collections import Counter
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import harness as h

EVIDENCE = h.ROOT / 'Audit-documentation/evidence/real-elastic-preview'
BATCH = Path('inbox/elastic-runners/real-batch-2026-10-03')
CANONICAL = ('projects', 'decisions', 'concepts', 'incidents', 'lessons', 'sources',
             'context', 'schemas', 'reflections', 'memory/history', 'memory/conflicts')


def snapshot(root, canonical_only=False):
    files = [p for directory in CANONICAL for p in (root / directory).rglob('*')]
    files += [root / 'harness.json', root / 'AGENTS.md']
    if not canonical_only:
        files = root.rglob('*')
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files if p.is_file()
            and not {'.git', '__pycache__'}.intersection(p.relative_to(root).parts)}


def save(name, value):
    h.check_secret(h.encode(value))
    h.atomic_write(EVIDENCE / name, h.encode(value))


def invoke(root, arguments):
    command = [sys.executable, str(root / 'tools/harness.py'), '--root', str(root), *arguments]
    h.require('--apply' not in command, 'This preview runner cannot apply ingestion')
    environment = dict(os.environ, PYTHONIOENCODING='utf-8')
    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                            env=environment)
    h.require(result.returncode in (0, 2), result.stderr)
    return json.loads(result.stdout), result.returncode


def main():
    # This is a Codex-authored semantic review, not classification by keyword rules.
    review_path = EVIDENCE / 'review.json'
    review = h.load(review_path)
    before = snapshot(h.ROOT, canonical_only=True)
    save('canonical-before.json', before)
    isolated = Path(tempfile.mkdtemp(prefix='elastic-real-preview-')) / 'repo'
    shutil.copytree(h.ROOT, isolated,
                    ignore=shutil.ignore_patterns('.git', 'inbox', '__pycache__',
                                                  '.harness.lock', '.harness-transaction.json'))
    shutil.copytree(h.ROOT / BATCH, isolated / BATCH)
    isolated_before = snapshot(isolated)
    discovery, discovery_exit = invoke(isolated, ['ingest', 'inbox/elastic-runners'])
    save('discovery.json', discovery)
    preview, preview_exit = invoke(isolated, ['ingest', 'inbox/elastic-runners',
                                            '--review', str(review_path)])
    save('preview.json', preview)
    _, _, available = h.intake.discover(isolated, 'inbox/elastic-runners', h)
    gate_checks = []
    for label, expected_error in (
            ('assistant_as_decision', 'A recommendation is not an adopted decision'),
            ('example_as_fact', 'Hypotheticals must remain examples'),
            ('invented_excerpt', 'Classification evidence must be an exact source excerpt')):
        invalid = copy.deepcopy(review)
        if label == 'assistant_as_decision':
            invalid['sources'][0]['candidates'][0]['record']['type'] = 'decisions'
        elif label == 'example_as_fact':
            invalid['sources'][3]['candidates'][0]['classification'] = 6
        else:
            invalid['sources'][0]['classifications'][0]['evidence'] = 'INVENTED EXCERPT FOR NEGATIVE CHECK'
        try:
            h.intake.check_review(isolated, invalid, 'elastic-runners', available,
                                 h.intake.read_manifest(isolated, 'elastic-runners', h), h)
        except h.HarnessError as error:
            h.require(expected_error in str(error), 'Unexpected rejection reason')
            gate_checks.append({'check': label, 'status': 'rejected_as_expected',
                                'reason': str(error)})
        else:
            raise h.HarnessError('Invalid review was accepted')
    h.require(not discovery['applied'] and not preview['applied'], 'Unexpected apply result')
    h.require(snapshot(isolated) == isolated_before, 'Preview changed isolated files')
    after = snapshot(h.ROOT, canonical_only=True)
    h.require(before == after, 'Canonical files changed during preview')
    inventory = h.load(EVIDENCE / 'input-inventory.json')
    originals = []
    for item in inventory['files']:
        source = Path(item['original_path'])
        unchanged = hashlib.sha256(source.read_bytes()).hexdigest() == item['sha256']
        h.require(unchanged, 'Original source changed')
        originals.append({'filename': item['filename'], 'sha256': item['sha256'],
                          'unchanged': unchanged})
    validation, validation_exit = invoke(h.ROOT, ['validate'])
    save('repository-validation.json', validation)
    kinds = Counter(c['record']['type'] for s in review['sources'] for c in s['candidates'])
    hashes = {s['sha256'] for s in review['sources']}
    batch_unresolved = [u for u in preview['unresolved'] if u['source_id'][4:] in hashes]
    verification = {
        'date': '2026-10-03', 'timezone': 'Asia/Calcutta (IST)',
        'isolated_root': str(isolated), 'discovery_exit': discovery_exit,
        'preview_exit': preview_exit, 'validation_exit': validation_exit,
        'canonical_files_checked': len(before), 'canonical_before_equals_after': True,
        'isolated_files_before_equals_after': True, 'originals': originals,
        'real_source_negative_checks': gate_checks,
        'applied': False, 'published': False,
        'batch': {'original_files': len(originals), 'intake_objects': len(preview['files_discovered']),
                  'safe_text': preview['supported'], 'blocked': len(preview['blocked']),
                  'unsupported': len(preview['unsupported']), 'duplicates': len(preview['duplicates']),
                  'new_source_copies_planned': len(preview['new_sources']),
                  'candidate_counts': {kind: kinds[kind] for kind in h.KINDS},
                  'exact_key_conflicts': len(preview['conflicts']),
                  'unresolved_items': sum(len(u['items']) for u in batch_unresolved),
                  'classifications': sum(len(s['classifications']) for s in review['sources']),
                  'planned_writes': len(preview['files'])},
        'scope': 'Only the requested real batch is discovered. Existing canonical records and source manifest are retained for duplicate/conflict checks. Historical fixture classifications/unresolved items may occur in the full report; batch counts exclude them. No apply, deployment, connection or push was performed.'}
    save('verification.json', verification)
    print(h.encode(verification), end='')


if __name__ == '__main__':
    main()

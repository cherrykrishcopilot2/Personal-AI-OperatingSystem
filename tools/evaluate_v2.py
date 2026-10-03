"""Save V2 evidence without overwriting V0.1. All tests/demo mutations are isolated."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import harness as h
import intake
import project_context

sys.path.insert(0, str(h.ROOT / 'evals'))
from elastic_fixture import setup

EVIDENCE = h.ROOT / 'Audit-documentation/evidence/v2'


def save(name, value):
    text = h.encode(value)
    h.check_secret(text)
    h.atomic_write(EVIDENCE / name, text)


def run_demo(root, output_prefix='demo'):
    review_path, review = setup(root, h)
    before = {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    changes, preview = intake.plan(root, 'inbox/elastic-runners', h, review_path)
    after = {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    h.require(before == after, 'Preview mutated the repository')
    preview.update(applied=False, files=sorted(changes))
    save(output_prefix + '-preview.json', preview)
    with h.locked(root):
        h.commit(root, changes, lambda: h.validate_repository(root, allow_journal=True))
    manifest = h.load(root / intake.manifest_path('elastic-runners'))
    package = project_context.context(root, 'Continue my Elastic Runners Workload Identity implementation', h)
    save(output_prefix + '-manifest.json', manifest)
    save(output_prefix + '-context.json', package)
    repeat, repeated = intake.plan(root, 'inbox/elastic-runners', h, review_path)
    h.require(not repeat, 'Repeat import was not idempotent')
    save(output_prefix + '-result.json', {'preview_unchanged':True, 'sources':len(manifest['sources']),
         'records':len(manifest['records']), 'candidate_types':[o['record_type'] for o in preview['outcomes']],
         'duplicates':len(preview['duplicates']), 'blocked':len(preview['blocked']), 'repeat_writes':len(repeat),
         'validation':h.validate_repository(root), 'boundary':'Synthetic fixture; no live deployment/recovery or new actual project decisions'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply-demo', action='store_true', help='Explicitly persist labeled example sources/records in this repository')
    args = parser.parse_args()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    if args.apply_demo:
        review_path = EVIDENCE / 'elastic-review.json'
        setup(h.ROOT, h, review_path)
        changes, result = intake.plan(h.ROOT, 'inbox/elastic-runners', h, review_path)
        result.update(applied=False, files=sorted(changes))
        save('repository-demo-preview.json', result)
        with h.locked(h.ROOT):
            h.commit(h.ROOT, changes, lambda: h.validate_repository(h.ROOT, allow_journal=True))
        save('repository-demo-applied.json', dict(result, applied=True, validation=h.validate_repository(h.ROOT)))
        print('Applied labeled example demonstration; real project implementation remains unknown.')
        return 0
    commands = [
        ['-m', 'unittest', 'discover', '-s', 'evals', '-p', 'test_*.py', '-v'],
        ['tools/harness.py', 'validate'],
        ['tools/harness.py', 'context', 'Continue my Elastic Runners project from where we left off.'],
        ['tools/harness.py', 'route', 'Review storage architecture'],
        ['tools/harness.py', 'log-summary', 'evals/fixtures/deployment.jsonl'],
        ['tools/harness.py', 'quiz-grade', 'evals/fixtures/retry-quiz.json'],
        ['tools/harness.py', 'compare', 'evals/fixtures/storage-matrix.json']]
    checks = []
    for command in commands:
        result = subprocess.run([sys.executable, *command], cwd=h.ROOT, capture_output=True, text=True)
        checks.append({'command':['python', *command], 'exit_code':result.returncode,
                       'stdout':result.stdout, 'stderr':result.stderr})
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory) / 'repo'
        shutil.copytree(h.ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__', 'inbox', 'elastic-runners', 'elastic-runners-demo-*.json', '.harness.lock', '.harness-transaction.json'))
        run_demo(root)
    passed = all(c['exit_code'] == 0 for c in checks)
    save('evaluation.json', {'date':'2026-10-03', 'timezone':'Asia/Calcutta (IST)',
                            'python_version':sys.version.split()[0], 'checks':checks, 'passed':passed,
                            'boundary':'Deterministic fixture checks; independent semantic continuation recorded separately'})
    ignored = {'.git', '__pycache__', '.venv', 'inbox', '.harness.lock', '.harness-transaction.json'}
    tree = '\n'.join(sorted(p.relative_to(h.ROOT).as_posix() for p in h.ROOT.rglob('*') if p.is_file() and not ignored.intersection(p.relative_to(h.ROOT).parts))) + '\n'
    h.atomic_write(EVIDENCE / 'repository-tree.txt', tree)
    print(f"{'PASS' if passed else 'FAIL'}: {len(checks)} checks and isolated Elastic demonstration")
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())

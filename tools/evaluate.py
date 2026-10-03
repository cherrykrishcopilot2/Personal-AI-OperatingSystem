"""Run reproducible local acceptance checks and save a sanitized evidence bundle."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

from harness import ROOT, atomic_write, check_secret, encode, safe_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', required=True, help='Client-local evidence date, YYYY-MM-DD')
    parser.add_argument('--output', default='Audit-documentation/evidence/evaluation.json')
    args = parser.parse_args()
    date.fromisoformat(args.date)
    commands = [
        ['tools/harness.py', 'validate'],
        ['-m', 'unittest', 'discover', '-s', 'evals', '-p', 'test_*.py', '-v'],
        ['tools/harness.py', 'route', 'Diagnose deployment logs'],
        ['tools/harness.py', 'route', 'Review storage architecture'],
        ['tools/harness.py', 'log-summary', 'evals/fixtures/deployment.jsonl'],
        ['tools/harness.py', 'quiz-grade', 'evals/fixtures/retry-quiz.json'],
        ['tools/harness.py', 'compare', 'evals/fixtures/storage-matrix.json'],
        ['tools/harness.py', 'capture', 'templates/capture.json'],
    ]
    # The checked-in example has already been applied. Preview with a distinct
    # ID so the evidence exercises a prospective capture rather than replaying it.
    capture = json.loads((ROOT / 'templates/capture.json').read_text(encoding='utf-8'))
    capture['id'] = 'evaluation-preview-only'
    capture['entries'][0]['record']['id'] = 'evaluation-preview-incident'
    preview = ROOT / 'Audit-documentation/evidence/preview-capture.json'
    atomic_write(preview, encode(capture))
    commands[-1][-1] = preview.relative_to(ROOT).as_posix()
    checks = []
    for command in commands:
        result = subprocess.run([sys.executable, *command], cwd=ROOT,
                                capture_output=True, text=True)
        check = {'command': ['python', *command], 'exit_code': result.returncode,
                 'stdout': result.stdout, 'stderr': result.stderr}
        check_secret(encode(check))
        checks.append(check)
    evidence = {'date':args.date, 'timezone':'Asia/Calcutta (IST)',
                'python_version':sys.version.split()[0], 'checks':checks,
                'passed':all(c['exit_code'] == 0 for c in checks),
                'boundary':'Local file/tool checks; independent read-only agent results are recorded separately in fresh-agent-evaluation.md. No live cloud test.'}
    atomic_write(safe_path(ROOT, args.output), encode(evidence))
    skipped = {'.git', '__pycache__', '.venv', '.harness.lock', '.harness-transaction.json'}
    tree = '\n'.join(sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*')
                            if p.is_file() and not skipped.intersection(p.relative_to(ROOT).parts))) + '\n'
    atomic_write(ROOT / 'Audit-documentation/evidence/repository-tree.txt', tree)
    print(f"{'PASS' if evidence['passed'] else 'FAIL'}: {len(checks)} checks; evidence: {args.output}")
    return 0 if evidence['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())

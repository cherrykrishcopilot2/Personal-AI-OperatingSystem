"""Local Personal AI OS CLI. Python 3.10+, standard library only."""
from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intake
import project_context

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('projects', 'decisions', 'concepts', 'incidents', 'lessons')
ACTIVE = {'confirmed', 'verified', 'unverified'}
SECRET_PATTERNS = (
    r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    r'\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}',
    r'\bsk-[A-Za-z0-9_-]{20,}',
    r'(?i)(?:password|api_key|access_token|client_secret)\s*[=:]\s*["\']?[A-Za-z0-9+/=_-]{12,}',
    r'(?i)(?:password|api[-_]?key|access[-_]?token|client[-_]?secret|aws_secret_access_key)\s*[=:]\s*["\']?[^\s"\'<>]{4,}',
    r'(?i)(?:client-key-data|client-certificate-data|authorization|token)\s*:\s*["\']?(?:Bearer\s+)?[A-Za-z0-9+/=_-]{16,}',
    r'\bAKIA[A-Z0-9]{16}\b',
)


class HarnessError(ValueError):
    pass


def load(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    def nonfinite(value):
        raise HarnessError(f'Non-finite JSON value: {value}')
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),
                      object_pairs_hook=unique_keys, parse_constant=nonfinite)


def encode(value):
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + '\n'


def require(condition, message):
    if not condition:
        raise HarnessError(message)


def safe_path(root, relative):
    require(isinstance(relative, str) and relative, 'Empty path')
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()) and path != root.resolve(),
            'Path must remain inside the repository')
    return path


def check_secret(text):
    for pattern in SECRET_PATTERNS:
        require(not re.search(pattern, text), 'Potential secret detected; redact before persistence')


def validate_schema(value, schema, location='$'):
    """Validate the explicit JSON Schema subset used by this repository.

    Not a general-purpose JSON Schema implementation. Unsupported keywords fail.
    """
    supported = {'$schema', 'title', 'description', 'type', 'required', 'properties',
                 'additionalProperties', 'items', 'enum', 'pattern', 'minLength',
                 'minItems', 'minimum', 'format'}
    require(not set(schema) - supported, f'{location}: unsupported schema keywords')
    types = {'object': dict, 'array': list, 'string': str, 'integer': int,
             'number': (int, float), 'null': type(None), 'boolean': bool}
    expected = schema.get('type')
    if expected:
        choices = expected if isinstance(expected, list) else [expected]
        require(any(isinstance(value, types[t]) and
                    (t not in ('integer', 'number') or not isinstance(value, bool))
                    for t in choices), f'{location}: wrong type')
    if 'enum' in schema:
        require(value in schema['enum'], f'{location}: invalid enum value')
    if isinstance(value, dict):
        require(not set(schema.get('required', [])) - value.keys(),
                f'{location}: missing required fields')
        properties = schema.get('properties', {})
        for key, item in value.items():
            child = properties.get(key, schema.get('additionalProperties', {}))
            require(child is not False, f'{location}.{key}: unknown field')
            if isinstance(child, dict):
                validate_schema(item, child, f'{location}.{key}')
    if isinstance(value, list):
        require(len(value) >= schema.get('minItems', 0), f'{location}: too few items')
        for i, item in enumerate(value):
            validate_schema(item, schema.get('items', {}), f'{location}[{i}]')
    if isinstance(value, str):
        require(len(value.strip()) >= schema.get('minLength', 0), f'{location}: empty text')
        if 'pattern' in schema:
            require(re.fullmatch(schema['pattern'], value) is not None, f'{location}: invalid format')
        if schema.get('format') == 'date':
            try:
                require(date.fromisoformat(value).isoformat() == value, f'{location}: invalid date')
            except ValueError as exc:
                raise HarnessError(f'{location}: invalid date') from exc
    if isinstance(value, (int, float)) and 'minimum' in schema:
        require(value >= schema['minimum'], f'{location}: below minimum')


def validate_record(root, record):
    validate_schema(record, load(root / 'schemas/memory.schema.json'))
    check_secret(encode(record))
    require(all(re.fullmatch(r'[a-z0-9][a-z0-9_.-]*', key) for key in record['claims']),
            'Claim keys must be stable qualified lowercase identifiers')
    require(record['status'] not in ('confirmed', 'verified') or record['last_validated'] is not None,
            'Confirmed/verified memory requires validation evidence')
    require(record['status'] != 'confirmed' or record['source']['status'] == 'user-confirmed',
            'Confirmed memory requires user-confirmed provenance')
    require(record['status'] != 'verified' or record['source']['status'] == 'verified',
            'Verified memory requires verified provenance')


def records(root):
    result = []
    for kind in KINDS:
        for path in sorted((root / kind / 'records').glob('*.json')):
            result.append((path.relative_to(root).as_posix(), load(path)))
    return result


def conflicts(root):
    return [(p.relative_to(root).as_posix(), load(p))
            for p in sorted((root / 'memory/conflicts').glob('*.json'))]


def record_path(record):
    return f"{record['type']}/records/{record['id']}.json"


def history_path(record):
    return f"memory/history/{record['type']}/{record['id']}/r{record['revision']:04d}.json"


def plan_memory(root, incoming, expected_revision=None):
    validate_record(root, incoming)
    target = record_path(incoming)
    require(not any(r['id'] == incoming['id'] and p != target for p, r in records(root)),
            'Memory IDs must be unique across types')
    old = load(root / target) if (root / target).exists() else None
    if old:
        require(expected_revision == old['revision'], 'Revision mismatch: read current record first')
        require(incoming['revision'] == old['revision'] + 1, 'New revision must increment by one')
    else:
        require(expected_revision is None and incoming['revision'] == 1,
                'New records must start at revision 1')
    collisions = []
    if incoming['status'] in ACTIVE:
        for path, current in records(root):
            if current['status'] not in ACTIVE:
                continue
            keys = sorted(k for k in incoming['claims'] if k in current['claims']
                          and incoming['claims'][k] != current['claims'][k])
            if keys:
                collisions.append({'path': path, 'revision': current['revision'], 'keys': keys})
    if collisions:
        conflict = {'id': 'conflict-' + uuid.uuid4().hex, 'status': 'open',
                    'proposed': incoming, 'collisions': collisions,
                    'target_revision': old['revision'] if old else None,
                    'resolution': None}
        path = f"memory/conflicts/{conflict['id']}.json"
        return {path: conflict}, {'action': 'conflict', 'path': path, 'collisions': collisions}
    changes = {target: incoming}
    if old:
        require(not (root / history_path(old)).exists(), 'History already exists; inspect revisions')
        changes[history_path(old)] = old
    return changes, {'action': 'update' if old else 'create', 'path': target}


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
            stream.write(text)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def atomic_write_bytes(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def locked(root):
    lock = root / '.harness.lock'
    try:
        stream = lock.open('x', encoding='utf-8')
    except FileExistsError as exc:
        raise HarnessError('Writer lock exists; inspect running commands before removing stale lock') from exc
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        lock.unlink(missing_ok=True)


def commit(root, changes, validate=None):
    journal = root / '.harness-transaction.json'
    require(not journal.exists(), 'Interrupted transaction: run recover before writing')
    originals = {}
    for relative in changes:
        path = safe_path(root, relative)
        originals[relative] = (base64.b64encode(path.read_bytes()).decode('ascii')
                               if path.exists() else None)
    atomic_write(journal, encode(originals))
    try:
        for relative, value in changes.items():
            if isinstance(value, bytes):
                atomic_write_bytes(safe_path(root, relative), value)
            else:
                atomic_write(safe_path(root, relative), value if isinstance(value, str) else encode(value))
        if validate:
            validate()
    except BaseException:
        restore(root, originals)
        journal.unlink()
        raise
    journal.unlink()


def restore(root, originals):
    for relative, content in originals.items():
        path = safe_path(root, relative)
        if content is None:
            path.unlink(missing_ok=True)
        else:
            atomic_write_bytes(path, base64.b64decode(content, validate=True))


def resolve(root, conflict_id, choice, reason):
    require(isinstance(reason, str) and reason.strip(), 'Resolution requires a reason')
    require(re.fullmatch(r'conflict-[a-f0-9]{32}', conflict_id), 'Invalid conflict ID')
    path = f'memory/conflicts/{conflict_id}.json'
    conflict = load(root / path)
    require(conflict['status'] == 'open', 'Conflict already resolved')
    proposed = conflict['proposed']
    target = record_path(proposed)
    current_target = load(root / target) if (root / target).exists() else None
    require((current_target['revision'] if current_target else None) == conflict['target_revision'],
            'Conflict is stale; re-propose from current memory')
    changes = {}
    for collision in conflict['collisions']:
        current = load(root / collision['path'])
        require(current['revision'] == collision['revision'], 'Conflict is stale; re-propose')
        if choice == 'proposed' and collision['path'] != target:
            require(not (root / history_path(current)).exists(), 'History already exists')
            changes[history_path(current)] = current
            changes[collision['path']] = dict(current, status='superseded', revision=current['revision'] + 1)
    if choice == 'proposed':
        if current_target:
            require(not (root / history_path(current_target)).exists(), 'History already exists')
            changes[history_path(current_target)] = current_target
        changes[target] = proposed
    conflict['status'] = 'resolved'
    conflict['resolution'] = {'choice': choice, 'reason': reason}
    check_secret(reason)
    changes[path] = conflict
    return changes


def plan_capture(root, capture):
    validate_schema(capture, load(root / 'schemas/capture.schema.json'))
    check_secret(encode(capture))
    destination = f"reflections/records/{capture['id']}.json"
    require(not (root / destination).exists(), 'Capture ID already exists')
    changes, outcomes, claimed_keys, targets = {}, [], set(), set()
    for entry in capture['entries']:
        category = entry['category']
        if category == 'memory':
            require('record' in entry and 'artifact' not in entry and 'trigger' not in entry,
                    'Memory entry requires only record and optional expected_revision')
            record = entry['record']
            target = record_path(record)
            require(target not in targets, 'Duplicate memory target in capture')
            targets.add(target)
            require(not claimed_keys.intersection(record['claims']),
                    'Capture entries must not repeat claim keys; submit separately')
            claimed_keys.update(record['claims'])
            updates, outcome = plan_memory(root, record, entry.get('expected_revision'))
            changes.update(updates)
            outcomes.append(outcome)
        elif category in ('skill', 'tool'):
            require('artifact' in entry and 'record' not in entry and 'trigger' not in entry,
                    f'{category} entry requires an existing verified artifact')
            artifact = safe_path(root, entry['artifact'])
            require(artifact.is_file(), 'Artifact must exist before capture')
            prefix = '.agents/skills/' if category == 'skill' else 'tools/'
            require(artifact.relative_to(root).as_posix().startswith(prefix), 'Wrong artifact area')
            if category == 'skill':
                require(artifact.name == 'SKILL.md', 'Skill artifact must be SKILL.md')
            outcomes.append({'action': 'reference', 'path': entry['artifact'], 'category': category})
        elif category == 'automation_candidate':
            require('trigger' in entry and 'record' not in entry and 'artifact' not in entry,
                    'Automation candidate requires a trigger')
            outcomes.append({'action': 'candidate', 'trigger': entry['trigger'], 'scheduled': False})
        else:
            require(not {'record', 'artifact', 'trigger', 'expected_revision'}.intersection(entry),
                    'Nothing entry must only explain its rationale')
            outcomes.append({'action': 'nothing'})
    changes[destination] = dict(capture, outcomes=outcomes)
    return changes, {'reflection': destination, 'outcomes': outcomes}


def route(root, goal):
    config = load(root / 'harness.json')
    terms = set(re.findall(r'[a-z0-9-]+', goal.lower()))
    ranked = []
    for item in config['routes']:
        matches = sorted(terms.intersection(item['terms']))
        if matches:
            ranked.append({'skill': item['skill'], 'matches': matches, 'score': len(matches)})
    ranked.sort(key=lambda item: (-item['score'], item['skill']))
    found = []
    for path, record in records(root):
        searchable = record['title'] + ' ' + record['content'] + ' ' + encode(record['claims'])
        words = set(re.findall(r'[a-z0-9-]+', searchable.lower()))
        if terms.intersection(words):
            found.append({'path': path, 'status': record['status'],
                          'source': record['source'], 'last_validated': record['last_validated']})
    return {'goal': goal, 'skills': ranked, 'context': config['context'], 'memory': found,
            'open_conflicts': [p for p, c in conflicts(root) if c['status'] == 'open'],
            'next': 'Read relevant sources and selected SKILL.md; routing is advisory.'}


def summarize_log(path):
    counts, errors = {}, []
    for number, line in enumerate(Path(path).read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        require(isinstance(row, dict) and isinstance(row.get('level'), str)
                and isinstance(row.get('message'), str), f'Invalid log row {number}')
        level = row['level'].upper()
        counts[level] = counts.get(level, 0) + 1
        if level == 'ERROR':
            errors.append({'line': number, 'message': row['message']})
    return {'counts': counts, 'errors': errors, 'total': sum(counts.values())}


def grade_quiz(path):
    quiz = load(path)
    require(isinstance(quiz, dict) and set(quiz) == {'questions', 'answers'}, 'Invalid quiz fields')
    require(isinstance(quiz['questions'], list) and quiz['questions'], 'Quiz needs questions')
    require(isinstance(quiz['answers'], dict), 'Answers must be an object')
    ids, correct, feedback = set(), 0, []
    for question in quiz['questions']:
        require(set(question) == {'id', 'prompt', 'expected', 'explanation'}, 'Invalid question')
        require(all(isinstance(v, str) and v.strip() for v in question.values()), 'Empty question field')
        key = question['id']
        require(key not in ids, 'Duplicate question ID')
        ids.add(key)
        passed = quiz['answers'].get(key) == question['expected']
        correct += int(passed)
        feedback.append({'id': key, 'correct': passed, 'explanation': question['explanation']})
    require(not set(quiz['answers']) - ids, 'Unknown answer IDs')
    return {'correct': correct, 'total': len(ids), 'percent': 100 * correct / len(ids),
            'feedback': feedback, 'scope': 'Exact quiz answers only; Codex reviews explanations and transfer.'}


def compare_options(path):
    matrix = load(path)
    require(isinstance(matrix, dict) and set(matrix) == {'weights', 'options'}, 'Invalid matrix')
    weights, options = matrix['weights'], matrix['options']
    require(isinstance(weights, dict) and weights and isinstance(options, dict) and options,
            'Matrix needs weights and options')
    number = lambda n: isinstance(n, (int, float)) and not isinstance(n, bool) and -float('inf') < n < float('inf')
    require(all(number(w) and w > 0 for w in weights.values()), 'Weights must be finite and positive')
    ranked = []
    for name, scores in options.items():
        require(isinstance(scores, dict) and set(scores) == set(weights), 'Scores must match criteria')
        require(all(number(v) and 0 <= v <= 5 for v in scores.values()), 'Scores must be finite, 0..5')
        total = sum(weights[k] * scores[k] for k in weights) / sum(weights.values())
        ranked.append({'option': name, 'weighted_score': total})
    return {'ranking': sorted(ranked, key=lambda r: (-r['weighted_score'], r['option'])),
            'scope': 'Ranking reflects supplied assumptions; confirm constraints separately.'}


def validate_repository(root, allow_journal=False):
    config = load(root / 'harness.json')
    required = config['required_files'] + config.get('v2_required_files', []) + config['context'] + [r['skill'] for r in config['routes']]
    for relative in required:
        require(safe_path(root, relative).is_file(), f'Missing required file: {relative}')
    require(len((root / 'AGENTS.md').read_text(encoding='utf-8').splitlines()) <= 80,
            'AGENTS.md must remain concise (<=80 lines)')
    for item in config['routes']:
        path = safe_path(root, item['skill'])
        text = path.read_text(encoding='utf-8')
        match = re.match(r'---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n', text)
        require(match is not None and match[1] == path.parent.name, f'Invalid skill metadata: {path}')
        require(len(match[1]) <= 64 and not match[1].startswith('-')
                and not match[1].endswith('-') and '--' not in match[1], 'Invalid skill name')
        require(len(match[2]) <= 1024 and '<' not in match[2] and '>' not in match[2]
                and '[TODO:' not in text, 'Invalid/unfinished skill description or procedure')
        for link in re.findall(r'\]\(([^)]+)\)', text):
            if '://' not in link and not link.startswith('#'):
                target = (path.parent / link.split('#')[0]).resolve()
                require(target.is_relative_to(root.resolve()) and target.is_file(), f'Broken skill link: {link}')
    ids = set()
    for path, record in records(root):
        validate_record(root, record)
        require(path == record_path(record), f'Memory path disagrees with metadata: {path}')
        require(record['id'] not in ids, 'Duplicate memory ID across types')
        ids.add(record['id'])
        for revision in range(1, record['revision']):
            prior = root / history_path(dict(record, revision=revision))
            require(prior.is_file(), f'Missing memory history: {prior}')
    for path in (root / 'memory/history').rglob('*.json'):
        old = load(path)
        validate_record(root, old)
        require(path.relative_to(root).as_posix() == history_path(old), 'Invalid history path')
    conflict_list = conflicts(root)
    for path, conflict in conflict_list:
        require(conflict['status'] in ('open', 'resolved') and conflict['collisions'], f'Invalid conflict: {path}')
        validate_record(root, conflict['proposed'])
        require(path == f"memory/conflicts/{conflict['id']}.json", 'Conflict path mismatch')
        for collision in conflict['collisions']:
            require(safe_path(root, collision['path']).is_file(), 'Missing conflicting record')
        require((conflict['resolution'] is None) == (conflict['status'] == 'open'), 'Invalid conflict resolution')
    active = [(p, r) for p, r in records(root) if r['status'] in ACTIVE]
    for i, (path, record) in enumerate(active):
        for other_path, other in active[i + 1:]:
            keys = [k for k in record['claims'] if k in other['claims'] and record['claims'][k] != other['claims'][k]]
            require(not keys, f'Unmanaged contradictory claims: {path} and {other_path}')
    for path in (root / 'reflections/records').glob('*.json'):
        capture = load(path)
        outcomes = capture.pop('outcomes')
        validate_schema(capture, load(root / 'schemas/capture.schema.json'))
        require(len(outcomes) == len(capture['entries']), 'Missing capture outcomes')
        for outcome in outcomes:
            if 'path' in outcome:
                require(safe_path(root, outcome['path']).is_file(), 'Missing captured artifact')
    skipped = {'.git', '__pycache__', '.venv', 'inbox', '.harness.lock', '.harness-transaction.json'}
    scanned = 0
    for path in root.rglob('*'):
        if path.is_file() and not skipped.intersection(path.relative_to(root).parts):
            if path.suffix.lower() in ('.md', '.json', '.jsonl', '.txt', '.py', '.yaml', '.yml'):
                check_secret(path.read_text(encoding='utf-8-sig'))
                scanned += 1
    intake.validate_projects(root, SimpleNamespace(**globals()))
    require(allow_journal or not (root / '.harness-transaction.json').exists(), 'Interrupted transaction requires recovery')
    return {'status': 'passed', 'memory_records': len(ids), 'skills': len(config['routes']),
            'open_conflicts': sum(c['status'] == 'open' for _, c in conflict_list),
            'text_files_scanned': scanned, 'secret_scan': 'heuristic; review Git diff before committing'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Repository or isolated evaluation copy')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('validate')
    sub.add_parser('recover', help='Roll back an interrupted multi-file transaction')
    p = sub.add_parser('route'); p.add_argument('goal')
    p = sub.add_parser('context'); p.add_argument('goal'); p.add_argument('--project')
    p = sub.add_parser('ingest'); p.add_argument('inbox')
    p.add_argument('--review', type=Path); p.add_argument('--apply', action='store_true')
    p = sub.add_parser('memory'); p.add_argument('input', type=Path)
    p.add_argument('--expected-revision', type=int); p.add_argument('--apply', action='store_true')
    p = sub.add_parser('capture'); p.add_argument('input', type=Path); p.add_argument('--apply', action='store_true')
    p = sub.add_parser('resolve'); p.add_argument('id'); p.add_argument('--choice', choices=['current', 'proposed'], required=True)
    p.add_argument('--reason', required=True); p.add_argument('--apply', action='store_true')
    for command in ('log-summary', 'quiz-grade', 'compare'):
        p = sub.add_parser(command); p.add_argument('input', type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == 'validate':
            result = validate_repository(root)
        elif args.command == 'route':
            result = route(root, args.goal)
        elif args.command == 'context':
            result = project_context.context(root, args.goal, SimpleNamespace(**globals()), args.project)
        elif args.command == 'ingest':
            def ingestion_plan():
                return intake.plan(root, args.inbox, SimpleNamespace(**globals()), args.review)
            if args.apply:
                with locked(root):
                    changes, result = ingestion_plan()
                    commit(root, changes, lambda: validate_repository(root, allow_journal=True))
            else:
                changes, result = ingestion_plan()
            result.update(applied=args.apply, files=sorted(changes))
        elif args.command in ('log-summary', 'quiz-grade', 'compare'):
            result = {'log-summary': summarize_log, 'quiz-grade': grade_quiz,
                      'compare': compare_options}[args.command](args.input)
        elif args.command == 'recover':
            with locked(root):
                journal = root / '.harness-transaction.json'
                require(journal.is_file(), 'No interrupted transaction')
                restore(root, load(journal)); journal.unlink()
                result = {'status': 'rolled_back'}
        else:
            def plan():
                if args.command == 'memory':
                    changes, result = plan_memory(root, load(args.input), args.expected_revision)
                elif args.command == 'capture':
                    changes, result = plan_capture(root, load(args.input))
                else:
                    changes = resolve(root, args.id, args.choice, args.reason)
                    result = {'action': 'resolve', 'id': args.id, 'choice': args.choice}
                changes.update(intake.refresh(root, SimpleNamespace(**globals()), changes))
                return changes, result
            if args.apply:
                with locked(root):
                    changes, result = plan()
                    commit(root, changes)
            else:
                changes, result = plan()
            result['applied'] = args.apply
            result['files'] = sorted(changes)
        print(encode(result), end='')
        return 2 if result.get('action') == 'conflict' or result.get('conflicts') or any(o.get('action') == 'conflict' for o in result.get('outcomes', [])) else 0
    except (HarnessError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())

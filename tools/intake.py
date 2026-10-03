"""Exact intake operations. Semantic labels and records are supplied by Codex."""
from datetime import date
import hashlib
from pathlib import Path
import re

TEXT = {'.txt', '.md', '.json', '.jsonl', '.yaml', '.yml', '.log', '.csv', '.xml',
        '.toml', '.ini', '.cfg', '.conf', '.py', '.js', '.ts', '.sh', '.ps1', '.tf',
        '.html', '.css', '.sql', '.go', '.rs', '.java', '.cs', '.c', '.h'}
BINARY = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.pdf', '.docx', '.pptx', '.xlsx'}
CATEGORIES = ('chats', 'docs', 'meetings', 'screenshots', 'config', 'diagnostics', 'code', 'notes', 'other')
LABELS = ('user_statement', 'user_decision', 'user_correction', 'user_confirmed_fact',
          'assistant_recommendation', 'assistant_explanation', 'hypothetical_example',
          'quoted_source', 'command_output', 'tool_output', 'unresolved_speculation')
USER = {'user_statement', 'user_decision', 'user_correction', 'user_confirmed_fact'}
PROVENANCE = ('user-confirmed', 'verified', 'unverified', 'example')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def project_id(value, h):
    h.require(isinstance(value, str) and re.fullmatch(r'[a-z][a-z0-9-]{0,63}', value), 'Invalid project ID')
    h.require(value not in {'records', 'projects', 'sources', 'con', 'prn', 'aux', 'nul'}
              and not re.fullmatch(r'(?:com|lpt)[1-9]', value), 'Reserved project ID')
    return value


def source_id(sha):
    return 'src-' + sha


def manifest_path(pid):
    return f'sources/projects/{pid}/manifest.json'


def blank_manifest(pid):
    return {'version': 1, 'project_id': pid, 'title': pid.replace('-', ' ').title(),
            'aliases': [pid, pid.replace('-', ' ')], 'domain': 'unknown',
            'records': [], 'skills': [], 'questions': ['Project implementation evidence has not been supplied.'],
            'next_actions': ['Supply the current goal, implementation evidence and verification results.'],
            'skill_candidates': [], 'sources': []}


def read_manifest(root, pid, h):
    path = h.safe_path(root, manifest_path(pid))
    return h.load(path) if path.is_file() else blank_manifest(pid)


def discover(root, inbox, h):
    parts = Path(inbox).parts
    h.require(len(parts) == 2 and parts[0] == 'inbox', 'Use inbox/<project-id>')
    pid = project_id(parts[1], h)
    h.require(not (root / 'inbox' / pid).is_symlink(), 'Symbolic project inbox not accepted')
    directory = h.safe_path(root, f'inbox/{pid}')
    h.require(directory.is_dir() and not directory.is_symlink(), 'Project inbox must be a real directory')
    files, data = [], {}
    for path in sorted(directory.rglob('*')):
        if path.name == '.gitkeep':
            continue
        if path.is_dir() and not path.is_symlink():
            continue
        relative = path.relative_to(root).as_posix()
        item = {'input_path': relative, 'status': 'unsupported', 'reason': 'Unsupported file type'}
        try:
            h.check_secret(relative)
        except h.HarnessError:
            item.update(input_path='[redacted filename]', status='blocked', reason='Potential credential in filename')
            files.append(item); continue
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent != root):
            item.update(status='blocked', reason='Symbolic links are not accepted')
        elif not h.safe_path(root, relative).is_file():
            item.update(status='blocked', reason='Not a regular file')
        elif path.suffix.lower() in BINARY:
            item.update(status='blocked', reason='Binary extraction and secret review required; no OCR/Office extraction is configured')
        elif path.suffix.lower() in TEXT or path.name in {'Dockerfile', 'Makefile'}:
            content = path.read_bytes()
            try:
                text = content.decode('utf-8-sig')
                h.require('\x00' not in text, 'Binary content in text file')
                h.check_secret(text)
                sha = digest(content)
                item.update(status='supported', reason=None, sha256=sha, source_id=source_id(sha))
                data[sha] = (content, text)
            except (h.HarnessError, UnicodeError):
                item.update(status='blocked', reason='Potential secret or non-UTF8/binary content; redact or extract before import')
        files.append(item)
    return pid, files, data


def reconcile_references(root, manifest, h, changes):
    """Keep a source's derived link bound to its historical revision after updates."""
    for source in manifest['sources']:
        for i, ref in enumerate(source['derived_references']):
            updated = changes.get(ref)
            if isinstance(updated, dict) and 'source' in updated and updated['source']['ref'] != source['stored_path']:
                prior_path = h.safe_path(root, ref)
                h.require(prior_path.is_file(), 'Missing prior derived revision')
                old = h.load(prior_path)
                archive = h.history_path(old)
                h.require(archive in changes, 'Source change requires preserved revision history')
                source['derived_references'][i] = archive


def refresh(root, h, changes):
    """Update disposable views and revision links after memory/capture/resolve."""
    from project_context import views
    additions = {}
    for path in sorted((root / 'sources/projects').glob('*/manifest.json')):
        manifest = h.load(path)
        before = h.encode(manifest)
        reconcile_references(root, manifest, h, changes)
        if h.encode(manifest) != before:
            additions[path.relative_to(root).as_posix()] = manifest
        for relative, content in views(root, manifest, h, changes).items():
            target = h.safe_path(root, relative)
            if not target.is_file() or target.read_text(encoding='utf-8-sig') != content:
                additions[relative] = content
    return additions


def check_review(root, review, pid, available, manifest, h):
    h.validate_schema(review, h.load(root / 'schemas/intake.schema.json'))
    h.check_secret(h.encode(review))
    h.require(review['project_id'] == pid, 'Review belongs to another project')
    seen, ids, keys = set(), set(), set()
    for source in review['sources']:
        sha = source['sha256']
        h.require(sha in available, 'Review hash not found in safe current inbox')
        h.require(sha not in seen, 'Repeated source review')
        seen.add(sha)
        text = available[sha][1]
        for segment in source['classifications']:
            h.require(segment['evidence'] in text, 'Classification evidence must be an exact source excerpt')
        for candidate in source['candidates']:
            record = candidate['record']
            h.validate_record(root, record)
            h.require(record['id'] == pid or record['id'].startswith(pid + '-'), 'Record ID must be project-scoped')
            h.require(all(k.startswith(pid + '.') for k in record['claims']), 'Claim keys must be project-scoped')
            h.require(record['id'] not in ids, 'Repeated candidate record ID')
            h.require(not keys.intersection(record['claims']), 'Repeated claim keys in review; submit separate revisions')
            ids.add(record['id']); keys.update(record['claims'])
            index = candidate['classification']
            h.require(index < len(source['classifications']), 'Missing classification evidence')
            label = source['classifications'][index]['label']
            h.require(record['source']['status'] == source['provenance'], 'Record and source provenance disagree')
            if record['status'] == 'confirmed':
                h.require(label in USER, 'Assistant, example, quote or output cannot establish user-confirmed memory')
            if record['status'] == 'verified':
                h.require(label in {'tool_output', 'command_output'}, 'Verified memory requires observed output evidence')
            if label == 'hypothetical_example' or source['provenance'] == 'example':
                h.require(record['status'] == 'example' and source['provenance'] == 'example', 'Hypotheticals must remain examples')
            if record['type'] == 'decisions':
                h.require(label in {'user_decision', 'user_correction', 'hypothetical_example'}, 'A recommendation is not an adopted decision')
            if label == 'user_correction':
                h.require(candidate['expected_revision'] is not None, 'Correction needs current revision')
            expected_ref = f"sources/projects/{pid}/{source['source_type']}/{source_id(sha)}"
            h.require(record['source']['ref'] == expected_ref, 'Record provenance must reference the preserved source ID')
    for skill in review['skills']:
        path = h.safe_path(root, skill)
        h.require(skill.startswith('.agents/skills/') and path.name == 'SKILL.md' and path.is_file(), 'Skill must exist')
    return review


def plan(root, inbox, h, review_path=None):
    # All checks and memory planning happen before any repository mutation.
    from project_context import views
    validate_projects(root, h)
    pid, files, available = discover(root, inbox, h)
    manifest = read_manifest(root, pid, h)
    before_manifest = h.encode(manifest)
    review = None
    if review_path:
        h.check_secret(Path(review_path).read_text(encoding='utf-8-sig'))
        review = check_review(root, h.load(review_path), pid, available, manifest, h)
    by_review = {s['sha256']: s for s in review['sources']} if review else {}
    by_hash = {s['sha256']: s for s in manifest['sources']}
    changes, outcomes, duplicates = {}, [], []
    for item in files:
        if item['status'] != 'supported':
            continue
        sha = item['sha256']
        if sha in by_hash:
            source = by_hash[sha]
            duplicates.append({'input_path': item['input_path'], 'source_id': source['source_id']})
            if item['input_path'] not in source['input_paths']:
                source['input_paths'].append(item['input_path'])
                source['input_paths'].sort()
                source['duplicate_status'] = 'duplicates-present'
        else:
            classification = by_review.get(sha)
            category = classification['source_type'] if classification else 'other'
            stored = f"sources/projects/{pid}/{category}/{source_id(sha)}"
            h.require(not h.safe_path(root, stored).exists(), 'Unmanaged preserved source destination exists')
            source = {'source_id': source_id(sha), 'project_id': pid,
                      'original_filename': Path(item['input_path']).name, 'input_paths': [item['input_path']],
                      'stored_path': stored, 'source_type': category, 'sha256': sha,
                      'import_date': date.today().isoformat(), 'processing_status': 'unresolved',
                      'provenance': 'unverified', 'duplicate_status': 'unique', 'extraction_status': 'utf8-text',
                      'derived_references': [], 'classifications': [], 'unresolved': ['Awaiting semantic Librarian review'],
                      'review_sha256': None}
            by_hash[sha] = source
            manifest['sources'].append(source)
            changes[stored] = available[sha][0]
        classification = by_review.get(sha)
        if not classification:
            continue
        review_hash = digest(h.encode(classification).encode('utf-8'))
        if source['review_sha256'] and source['classifications']:
            h.require(source['review_sha256'] == review_hash, 'Processed source review is immutable; supply new correction evidence')
            continue
        # A later review can classify an unprocessed source without relocating its original.
        source.update(source_type=classification['source_type'], provenance=classification['provenance'],
                      classifications=classification['classifications'], unresolved=classification['unresolved'],
                      review_sha256=review_hash, processing_status='reviewed')
        for candidate in classification['candidates']:
            record = dict(candidate['record'], source=dict(candidate['record']['source'], ref=source['stored_path']))
            updates, outcome = h.plan_memory(root, record, candidate['expected_revision'])
            h.require(not set(changes).intersection(updates), 'Two candidates plan the same destination')
            changes.update(updates)
            outcomes.append(dict(outcome, record_type=record['type'], record_id=record['id'], candidate=record, rationale=candidate['rationale']))
            source['derived_references'].append(outcome['path'])
            canonical = h.record_path(record)
            if canonical not in manifest['records']:
                manifest['records'].append(canonical)
    if review:
        for key in ('title', 'aliases', 'domain', 'questions', 'next_actions', 'skills', 'skill_candidates'):
            manifest[key] = review[key]
    # Preserve previously confirmed intake membership without rewriting its JSON.
    legacy = f'projects/records/{pid}.json'
    if h.safe_path(root, legacy).is_file() and legacy not in manifest['records']:
        manifest['records'].append(legacy)
    manifest['records'].sort()
    manifest['sources'].sort(key=lambda s: s['source_id'])
    reconcile_references(root, manifest, h, changes)
    h.validate_schema(manifest, h.load(root / 'schemas/manifest.schema.json'))
    if h.encode(manifest) != before_manifest or not h.safe_path(root, manifest_path(pid)).is_file():
        changes[manifest_path(pid)] = manifest
    generated = views(root, manifest, h, changes)
    for path, value in generated.items():
        destination = h.safe_path(root, path)
        if not destination.is_file() or destination.read_text(encoding='utf-8-sig') != value:
            changes[path] = value
    h.check_secret(h.encode(manifest))
    for value in changes.values():
        if isinstance(value, bytes):
            h.check_secret(value.decode('utf-8-sig'))
        else:
            h.check_secret(value if isinstance(value, str) else h.encode(value))
    for relative in changes:
        path = root / relative
        h.require(not path.is_symlink() and not any(p.is_symlink() for p in path.parents if p != root),
                  'Symbolic destination is not accepted')
    report = {'project': pid, 'files_discovered': files,
              'supported': sum(f['status'] == 'supported' for f in files),
              'unsupported': [f for f in files if f['status'] == 'unsupported'],
              'blocked': [f for f in files if f['status'] == 'blocked'], 'duplicates': duplicates,
              'new_sources': [p for p, v in changes.items() if isinstance(v, bytes)],
              'outcomes': outcomes, 'conflicts': [o for o in outcomes if o['action'] == 'conflict'],
              'classifications': [{'source_id': s['source_id'], 'provenance': s['provenance'],
                                   'classifications': s['classifications']} for s in manifest['sources']],
              'skill_candidates': manifest['skill_candidates'],
              'unresolved': [{'source_id': s['source_id'], 'items': s['unresolved']} for s in manifest['sources'] if s['unresolved']],
              'project_views': sorted(generated), 'questions': manifest['questions'],
              'boundary': 'Semantic labels are reviewed proposals; exact checks do not prove attribution or real deployment state.'}
    return changes, report


def validate_projects(root, h):
    from project_context import views
    total = 0
    for path in sorted((root / 'sources/projects').glob('*/manifest.json')):
        h.require(not path.is_symlink() and not path.parent.is_symlink(), 'Symbolic manifest is not accepted')
        manifest = h.load(path)
        pid = project_id(manifest['project_id'], h)
        h.require(path.relative_to(root).as_posix() == manifest_path(pid), 'Manifest project/path mismatch')
        h.validate_schema(manifest, h.load(root / 'schemas/manifest.schema.json'))
        h.require(len(manifest['records']) == len(set(manifest['records'])), 'Duplicate project membership')
        h.check_secret(h.encode(manifest))
        ids, hashes = set(), set()
        for source in manifest['sources']:
            sha = source['sha256']
            h.require(sha not in hashes and source['source_id'] not in ids, 'Duplicate source in manifest')
            ids.add(source['source_id']); hashes.add(sha)
            h.require(source['project_id'] == pid and source['source_id'] == source_id(sha), 'Source identity mismatch')
            relative = source['stored_path']
            h.require(relative.startswith(f'sources/projects/{pid}/') and relative.endswith('/' + source_id(sha)), 'Source outside project or not hash-addressed')
            original = h.safe_path(root, relative)
            h.require(original.is_relative_to((root / f'sources/projects/{pid}').resolve()), 'Source escapes its project area')
            h.require(original.is_file() and digest(original.read_bytes()) == sha, 'Preserved source missing or hash mismatch')
            h.check_secret(original.read_bytes().decode('utf-8-sig'))
            for classification in source['classifications']:
                h.require(classification['evidence'] in original.read_text(encoding='utf-8-sig'), 'Stored classification excerpt missing')
            for ref in source['derived_references']:
                artifact = h.safe_path(root, ref)
                h.require(artifact.is_file(), 'Derived source reference missing')
                value = h.load(artifact)
                record = value['proposed'] if ref.startswith('memory/conflicts/') else value
                h.require(record['source']['ref'] == relative, 'Derived record/source disagreement')
            total += 1
        for ref in manifest['records']:
            h.require(any(ref.startswith(kind + '/records/') for kind in h.KINDS), 'Invalid canonical membership')
            artifact = h.safe_path(root, ref)
            if not artifact.is_file():
                h.require(any(h.record_path(c['proposed']) == ref for _, c in h.conflicts(root)), 'Project record missing without conflict proposal')
                continue
            record = h.load(artifact)
            h.require(record['id'] == pid or record['id'].startswith(pid + '-'), 'Foreign project membership')
        for skill in manifest['skills']:
            h.require(skill.startswith('.agents/skills/') and h.safe_path(root, skill).is_file(), 'Missing project skill')
        # Views can become stale after a separate memory/resolve command; context always reads JSON.
        for relative in views(root, manifest, h):
            h.require(h.safe_path(root, relative).is_file(), 'Missing project view; regenerate through ingest')
    return total

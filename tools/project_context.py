"""Project-scoped metadata retrieval and disposable Markdown views."""
import re
from datetime import date

from intake import manifest_path, read_manifest, project_id


def project_records(root, manifest, h, changes=None):
    changes = changes or {}
    result = []
    for relative in manifest['records']:
        h.require(any(relative.startswith(kind + '/records/') for kind in h.KINDS), 'Invalid project record membership')
        value = changes.get(relative)
        if value is None:
            path = h.safe_path(root, relative)
            value = h.load(path) if path.is_file() else None
        if value:
            h.validate_record(root, value)
            pid = manifest['project_id']
            h.require(value['id'] == pid or value['id'].startswith(pid + '-'), 'Foreign record in project context')
            result.append((relative, value))
    return result


def project_conflicts(root, manifest, h, changes=None):
    known = dict(h.conflicts(root))
    known.update({p: v for p, v in (changes or {}).items() if p.startswith('memory/conflicts/')})
    pid = manifest['project_id']
    return [(p, c) for p, c in sorted(known.items()) if c['status'] == 'open' and
            (h.record_path(c['proposed']) in manifest['records'] or
             any(k.startswith(pid + '.') for k in c['proposed']['claims']))]


def views(root, manifest, h, changes=None):
    pid = manifest['project_id']
    base = f'projects/{pid}'
    records = project_records(root, manifest, h, changes)
    conflicts = project_conflicts(root, manifest, h, changes)
    intro = ('Generated navigation view. Canonical typed JSON and source manifests are authoritative.\n'
             'Example records describe fixtures; they do not establish the real project state.\n\n')
    def render(items):
        if not items:
            return 'No reviewed records supplied.\n'
        sections = []
        for path, record in items:
            validation = record['last_validated']
            sections.append(f"### {record['title']}\n\nStatus: **{record['status']}**, revision {record['revision']}; "
                            f"source date {record['source']['date']}; last validation "
                            f"{validation['date'] if validation else 'unknown'}.\n\n"
                            f"Record: [{record['id']}](../../{path}). Source: {record['source']['ref']}.\n\n"
                            + record['content'] + '\n')
        return '\n'.join(sections)
    output = {}
    def add(name, title, body):
        output[f'{base}/{name}.md'] = f'# {manifest["title"]}: {title}\n\n' + intro + body
    names = ['current-state', 'architecture', 'source-index', 'decisions', 'incidents', 'lessons', 'open-questions', 'next-actions', 'timeline']
    add('README', 'Project Space', '\n'.join(f'- [{n.replace("-", " ")} ]({n}.md)' for n in names) + '\n')
    state = [(p, r) for p, r in records if r['type'] == 'projects' and r['status'] != 'superseded']
    add('current-state', 'Current state', render(state))
    architecture = render(state) + '\nArchitecture details beyond the supplied records require source evidence.\n'
    for source in manifest['sources']:
        if source['processing_status'] != 'reviewed' or source['source_type'] not in {'docs', 'config'}:
            continue
        original = (changes or {}).get(source['stored_path'])
        if not isinstance(original, bytes):
            original = h.safe_path(root, source['stored_path']).read_bytes()
        excerpt = original.decode('utf-8-sig')[:1200]
        architecture += (f"\n### Supporting {source['source_type']}: {source['original_filename']}\n\n"
                         f"Provenance: **{source['provenance']}**; imported {source['import_date']}. "
                         f"[Original evidence](../../{source['stored_path']}). Review relevance before acting.\n\n"
                         + '\n'.join('> ' + line if line else '>' for line in excerpt.splitlines()) + '\n')
    add('architecture', 'Architecture evidence', architecture)
    for kind in ('decisions', 'incidents', 'lessons'):
        add(kind, kind.title(), render([(p, r) for p, r in records if r['type'] == kind]))
    lines = []
    for source in manifest['sources']:
        lines.append(f"- [{source['original_filename']}](../../{source['stored_path']}) — {source['source_id']}; "
                     f"{source['source_type']}, {source['provenance']}, imported {source['import_date']}, "
                     f"{source['processing_status']}; derived: {', '.join(source['derived_references']) or 'none'}")
    add('source-index', 'Sources', '\n'.join(lines) + '\n')
    questions = list(manifest['questions'])
    questions += [f"{s['source_id']}: {q}" for s in manifest['sources'] for q in s['unresolved']]
    questions += [f"Open conflict {p}; explicit human-reviewed resolution required." for p, _ in conflicts]
    add('open-questions', 'Unresolved questions', '\n'.join('- ' + q for q in questions) + '\n')
    add('next-actions', 'Next actions', '\n'.join('- ' + q for q in manifest['next_actions']) + '\n')
    events = [f"- {s['import_date']}: preserved {s['source_id']} ({s['processing_status']})" for s in manifest['sources']]
    events += [f"- {r['recorded_on']}: {r['id']} revision {r['revision']} ({r['status']})" for _, r in records]
    add('timeline', 'Evidence timeline', '\n'.join(sorted(events)) + '\n')
    return output


def normalize(text):
    return ' '.join(re.findall(r'[a-z0-9]+', text.lower()))


def source_metadata(source):
    # Context carries provenance and references, not potentially long source excerpts.
    result = {k: v for k, v in source.items() if k != 'classifications'}
    result['classification_count'] = len(source['classifications'])
    return result


def context(root, goal, h, explicit=None):
    h.check_secret(goal)
    registry = {}
    for path in sorted((root / 'sources/projects').glob('*/manifest.json')):
        manifest = h.load(path)
        registry[manifest['project_id']] = manifest
    for path in sorted((root / 'projects/records').glob('*.json')):
        record = h.load(path)
        if record['id'] not in registry and record['status'] not in {'example', 'superseded'}:
            manifest = read_manifest(root, record['id'], h)
            manifest['title'] = record['title']
            manifest['aliases'].append(record['title'])
            manifest['records'] = [path.relative_to(root).as_posix()]
            registry[record['id']] = manifest
    detected = []
    if explicit:
        project_id(explicit, h)
        if explicit in registry:
            detected = [explicit]
    else:
        query = ' ' + normalize(goal) + ' '
        detected = [pid for pid, m in registry.items() if any(
            ' ' + normalize(alias) + ' ' in query for alias in [pid, m['title'], *m['aliases']])]
    result = {'original_goal': goal, 'interpreted_goal': goal, 'detected_project': None,
              'detected_domain': 'unknown', 'project_state': [], 'architecture': [], 'decisions': [], 'incidents': [],
              'concepts': [], 'lessons': [], 'skills': [], 'sources': [], 'open_conflicts': [],
              'unresolved_questions': [], 'missing_information': [], 'next_actions': [],
              'retrieval_rationale': [], 'omitted': {},
              'advisory': 'Literal project aliases and metadata search; Codex interprets intent and verifies source meaning.'}
    if len(detected) != 1:
        result['missing_information'] = ['Specify one project ID; project selection is unknown or ambiguous.']
        result['retrieval_rationale'] = ['No unrelated memory was loaded as a fallback.']
    else:
        pid = detected[0]
        manifest = registry[pid]
        h.validate_schema(manifest, h.load(root / 'schemas/manifest.schema.json'))
        result.update(detected_project=pid, detected_domain=manifest['domain'],
                      unresolved_questions=list(manifest['questions']), next_actions=manifest['next_actions'])
        rows = project_records(root, manifest, h)
        terms = set(normalize(goal).split()) - set(normalize(manifest['title'] + ' ' + pid).split()) - {'continue', 'my', 'project', 'from', 'where', 'we', 'left', 'off', 'the', 'implementation'}
        used_sources = set()
        for kind in h.KINDS:
            selected = [(p, r) for p, r in rows if r['type'] == kind and r['status'] != 'superseded']
            def score(row):
                return len(terms.intersection(normalize(row[1]['title'] + ' ' + row[1]['content'] + ' ' + h.encode(row[1]['claims'])).split()))
            selected.sort(key=lambda row: (-score(row), row[0]))
            result['omitted'][kind] = max(0, len(selected) - 8)
            key = 'project_state' if kind == 'projects' else kind
            for path, record in selected[:8]:
                result[key].append({'path': path, 'record': record,
                                    'reason': 'Explicit manifest project membership; ' +
                                    ('task-term overlap' if score((path, record)) else 'project continuation background')})
                used_sources.add(record['source']['ref'])
                if not record['last_validated']:
                    result['missing_information'].append(f"{path}: no validation date/evidence")
                elif record['last_validated']['date'] < date.today().isoformat():
                    result['missing_information'].append(f"{path}: validation predates today; recheck mutable state")
                if record['status'] == 'example':
                    result['missing_information'].append(f"{path}: example only; real project state is unverified")
        for path, conflict in project_conflicts(root, manifest, h):
            result['open_conflicts'].append({'path': path, 'conflict': conflict, 'reason': 'Touches this project membership or qualified claims'})
            used_sources.add(conflict['proposed']['source']['ref'])
        for source in manifest['sources']:
            if source['processing_status'] == 'reviewed' and source['source_type'] in {'docs', 'config'} and len(result['architecture']) < 8:
                result['architecture'].append({'source': source_metadata(source), 'reason': 'Project-reviewed document/config evidence; semantic relevance still requires source reading'})
            if source['stored_path'] in used_sources or (source['processing_status'] == 'reviewed' and len(result['sources']) < 8):
                result['sources'].append({'source': source_metadata(source), 'reason': 'Supports selected memory/conflict' if source['stored_path'] in used_sources else 'Reviewed project source for continuation, including evidence without derived records'})
            result['unresolved_questions'] += [f"{source['source_id']}: {q}" for q in source['unresolved']]
        # Legacy confirmed records can cite conversation provenance rather than a file.
        for ref in sorted(used_sources - {s['source']['stored_path'] for s in result['sources']}):
            result['sources'].append({'source': {'ref': ref, 'extraction_status': 'legacy-reference'},
                                      'reason': 'Legacy record provenance; consult original evidence when available'})
        configured = manifest['skills']
        selected_paths = {item['source'].get('stored_path') for item in result['sources']}
        result['omitted']['supporting_sources'] = sum(s['processing_status'] == 'reviewed' and s['stored_path'] not in selected_paths for s in manifest['sources'])
        result['omitted']['architecture_sources'] = max(0, sum(s['processing_status'] == 'reviewed' and s['source_type'] in {'docs', 'config'} for s in manifest['sources']) - len(result['architecture']))
        routing = h.route(root, goal)['skills']
        selected_skills = configured or [r['skill'] for r in routing]
        if not selected_skills and manifest['domain'].lower() in {'devops', 'kubernetes', 'arc/kubernetes'}:
            selected_skills = ['.agents/skills/devops-troubleshooting/SKILL.md']
        result['skills'] = [{'path': p, 'reason': 'Project-reviewed skill metadata' if p in configured else 'Advisory goal/domain match'} for p in selected_skills]
        result['retrieval_rationale'] = ['Unique literal project alias or explicit project ID',
                                         'Only manifest-linked records and project conflicts; original source bodies are referenced rather than loaded',
                                         'At most eight current records per type, ranked by literal task terms; examples and dates stay visible']
    h.validate_schema(result, h.load(root / 'schemas/context.schema.json'))
    h.check_secret(h.encode(result))
    return result

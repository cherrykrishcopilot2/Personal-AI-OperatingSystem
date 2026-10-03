"""Fixture setup for exact tests and the isolated Elastic Runners demonstration."""
from pathlib import Path
import shutil


def setup(root, h, review_path=None):
    import intake
    directory = root / 'inbox/elastic-runners'
    directory.mkdir(parents=True, exist_ok=True)
    fixture = Path(__file__).parent / 'fixtures/elastic-runners'
    def preserve(path, data):
        h.require(not path.exists() or path.read_bytes() == data, 'Fixture destination contains different material; refusing to overwrite')
        if not path.exists():
            path.write_bytes(data)
    for path in fixture.iterdir():
        preserve(directory / path.name, path.read_bytes())
    nested = directory / 'imperfect/nested'
    nested.mkdir(parents=True, exist_ok=True)
    preserve(nested / 'duplicate-chat.md', (fixture / 'chat.md').read_bytes())
    preserve(directory / 'screenshot.png', b'fixture-image-needs-extraction')
    preserve(directory / 'unsupported.bin', b'unsupported')
    pid, files, available = intake.discover(root, 'inbox/elastic-runners', h)
    chat = next(f for f in files if f['input_path'].endswith('/chat.md'))
    sha = chat['sha256']
    text = available[sha][1]
    quotes = [line for line in text.splitlines() if ': ' in line]
    labels = ['user_decision', 'assistant_recommendation', 'user_statement', 'user_statement',
              'tool_output', 'assistant_explanation', 'user_statement', 'quoted_source',
              'hypothetical_example', 'unresolved_speculation', 'command_output', 'user_confirmed_fact', 'user_correction']
    classifications = [{'label': label, 'evidence': quote, 'rationale': 'Synthetic speaker/intent annotation; independently reviewed in agent evaluation'}
                       for label, quote in zip(labels, quotes)]
    source_ref = f'sources/projects/{pid}/chats/{intake.source_id(sha)}'
    records = []
    rows = [
        ('projects', 'demo-state', 'Example identity validation state', 'phase', 'identity validation', 3,
         'SYNTHETIC EXAMPLE. Validate service account annotation and federated subject using redacted evidence. Cluster, issuer, namespace, live recovery and actual user implementation state are unknown.'),
        ('decisions', 'demo-identity', 'Example Workload Identity decision', 'identity.choice', 'Workload Identity', 0,
         'SYNTHETIC EXAMPLE. Choose Workload Identity over stored client credentials; revisit if token issuance is unsupported. The assistant default-namespace recommendation was not adopted.'),
        ('incidents', 'demo-subject-mismatch', 'Example federated subject incident', 'incident.symptom', 'subject mismatch', 4,
         'SYNTHETIC EXAMPLE. Authentication failed due to a simulated federated subject mismatch. Compare service account identity with issuer, subject and audience; recovery must be verified separately. No real outage or recovery was observed.'),
        ('lessons', 'demo-identity-preflight', 'Example identity preflight lesson', 'lesson.preflight', 'compare issuer subject audience', 6,
         'SYNTHETIC EXAMPLE. Compare issuer, subject and audience before retrying federation. Generalization is limited to identity mismatches, not all authentication failures.'),
        ('concepts', 'demo-federation', 'Example federated subject concept', 'concept.subject', 'service account identity match', 5,
         'SYNTHETIC EXAMPLE. Federated subject binds the workload service-account identity to the configured trust relationship. This explanation does not verify a live configuration.')]
    for kind, suffix, title, key, value, index, content in rows:
        record = {'id': pid + '-' + suffix, 'type': kind, 'title': title, 'status': 'example',
                  'revision': 1, 'recorded_on': '2026-10-03',
                  'source': {'ref': source_ref, 'date': '2026-10-03', 'status': 'example'},
                  'last_validated': None, 'claims': {pid + '.' + key: value}, 'content': content}
        records.append({'record': record, 'expected_revision': None, 'classification': index,
                        'rationale': 'Source excerpt supports this fixture category; no real project fact is claimed'})
    sources = []
    for sha in sorted(available):
        is_chat = sha == chat['sha256']
        name = next(f['input_path'] for f in files if f.get('sha256') == sha)
        category = 'chats' if is_chat else 'config' if name.endswith('.yaml') else 'diagnostics' if name.endswith('.json') else 'meetings' if name.endswith('.txt') else 'docs'
        evidence = available[sha][1].strip()
        sources.append({'sha256': sha, 'source_type': category, 'provenance': 'example',
                        'classifications': classifications if is_chat else [
                            {'label':'hypothetical_example', 'evidence':evidence,
                             'rationale':'Explicit synthetic supporting document/config/diagnostic evidence; no actual implementation is asserted'}],
                        'unresolved': ['Actual cluster implementation and live verification remain unknown'],
                        'candidates': records if is_chat else []})
    review = {'project_id': pid, 'title': 'Elastic Runners', 'aliases': ['elastic-runners', 'Elastic Runners'],
              'domain': 'ARC/Kubernetes', 'sources': sources,
              'skills': ['.agents/skills/devops-troubleshooting/SKILL.md'],
              'skill_candidates': ['Consider an identity preflight procedure only after actual evidence validates its reuse'],
              'questions': ['What is the actual current implementation state and desired outcome?',
                            'Which redacted cluster/identity configuration and verification evidence are available?'],
              'next_actions': ['Request actual redacted configuration and current goal; fixture continuation checks issuer, subject, audience and service-account annotation']}
    review_path = review_path or root / 'elastic-review.json'
    review_path.parent.mkdir(parents=True, exist_ok=True)
    review_path.write_text(h.encode(review), encoding='utf-8')
    return review_path, review

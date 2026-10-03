# Memory contract

Version 1, 2026-10-03. Canonical schema: `schemas/memory.schema.json`. Existing context Markdown remains curated narrative; preserve dates, uncertainty, correction source, and unsettled contradictory wording there too.

| Type | Content |
| --- | --- |
| projects | Outcome, status, next action, owner if known, constraints |
| decisions | Choice, rationale, alternatives, revisit trigger |
| concepts | Explanation, examples, limits; mastery evidence only if observed |
| incidents | Timeline, impact, evidence, diagnosis, action, verification |
| lessons | Observed pattern, generalization boundary, future action |

Canonical records: `<type>/records/<id>.json`. Required fields: `id`, `type`, `title`, `status`, `recorded_on`, `source`, `last_validated`, `revision`, `claims`, `content`. Source has `ref`, `date`, `status`; validation is null or a `date`/`evidence` object. Dates are ISO YYYY-MM-DD. References can be relative file paths, official URLs, or traceable user statements.

Statuses: `confirmed` requires user-confirmed provenance; `verified` requires observed evidence; `unverified` is unsupported/proposed; `example` is synthetic; `superseded` is historical. Confirmed/verified records require validation evidence and matching source status. Read source/validation dates; status does not guarantee freshness.

Claims map stable qualified fact keys to exact strings, e.g. `personal-ai-os.storage = plain-files`. Reuse the same key when correcting the same fact. Example and superseded records are excluded from active factual conflicts. Empty claims are allowed for narrative records, but then automatic contradiction protection cannot cover those facts.

Adapt `templates/memory.json`. IDs are unique across types. New records start at revision 1:

```sh
python tools/harness.py memory path/to/new-record.json
python tools/harness.py memory path/to/new-record.json --apply
```

Read the current record before updating, increment revision, and provide the old revision:

```sh
python tools/harness.py memory path/to/revision-2.json --expected-revision 1
python tools/harness.py memory path/to/revision-2.json --expected-revision 1 --apply
```

Old versions are preserved at `memory/history/<type>/<id>/rNNNN.json`. Stale revisions fail. Changed shared active claim keys (including across IDs) produce exit 2. Apply saves the full proposal/collision list at `memory/conflicts/conflict-<id>.json`, leaving current records intact. Open conflicts make affected knowledge unsettled.

Read both sources before resolving. Use the actual printed conflict ID:

```sh
python tools/harness.py resolve conflict-<32-hex-id> --choice current --reason "Source evidence supporting retention"
python tools/harness.py resolve conflict-<32-hex-id> --choice proposed --reason "Correction source supporting adoption" --apply
```

These commands contain placeholders; adapt them before running. `proposed` archives the target and supersedes other incompatible records. `current` retains current records. Changed revisions make an old conflict stale and require a new proposal. Consequential resolutions also deserve a decision. Differently worded/keyed semantic contradictions need review, not fabricated automatic resolution.

If a writer dies, verify no writer is running, inspect `.harness-transaction.json`, and remove only the stale `.harness.lock`. Then run `python tools/harness.py recover` and `validate`. Recovery rolls back originals/new files; never delete the journal as a shortcut. Runtime files are Git-ignored and may contain memory snapshots. Use Git/backups for long-term recovery.

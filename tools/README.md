# Deterministic operations

`harness.py` is a dependency-free Python 3.10+ CLI. Run `python tools/harness.py --help` from the root. `--root <checkout>` supports isolated evaluation copies; source inputs are read-only and output paths are constrained to that root.

| Command | Purpose |
| --- | --- |
| route | Advisory keyword skill/context/memory retrieval plus open conflicts |
| ingest | Project inbox discovery/scan/hash/deduplication; preview default, reviewed transactional apply via explicit flag |
| context | Literal project aliases and scoped metadata; provenance, dates, conflicts, uncertainty, skills and next actions |
| validate | Required structure, skills/resources, memory/history, capture references, exact-key consistency, heuristic secret scan |
| memory | Preview/apply a schema-valid record with revision/conflict rules |
| capture | Preview/apply a reflection and classified reusable output |
| resolve | Preview/apply an explicit current/proposed conflict decision with a reason |
| recover | Roll back an interrupted transaction after checking stale writer state |
| log-summary | Exact JSON-lines level counts/error line references |
| quiz-grade | Exact-answer scoring; does not assess free-form reasoning |
| compare | Weighted arithmetic over supplied criteria/scores; does not establish suitability |

Do not persist arbitrary secret-bearing logs. The secret guard is heuristic and reports a generic error without echoing a matched token. Inspect diffs. The JSON Schema validator deliberately supports only the keywords used by the checked-in schemas; unknown schema keywords fail instead of being silently ignored.

`python tools/evaluate.py --date YYYY-MM-DD` runs the validator, behavioral suite, routing and three helpers, plus a nonwriting capture preview. It saves exact sanitized results and a repository inventory under `Audit-documentation/evidence/`. This evidence runner writes only its evidence files; memory/skill changes are not applied. Use the client-local date; do not treat example fixture dates as a real task's date.

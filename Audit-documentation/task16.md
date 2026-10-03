# Task16 — Project inbox, sources and transactional ingestion

Date: 2026-10-03, Asia/Calcutta (IST, UTC+05:30)
Status: Completed and verified
Parent: [task14](task14.md)

## Understanding

Implement and verify this workstream under the [V2 contract](../sources/2026-10-03-v2-request.txt), preserving V0.1 guarantees and source/adoption boundaries.

## Implementation

[Architecture and proposed tree](../docs/architecture-v2.md), [resumable plan](../plans/v2.md). Implementation complete; evidence: evidence/v2/evaluation.json and evidence/v2/fresh-agent.md.

## Execution

- Read the complete V2 attachment, repository instructions, current implementation/tests and prior audit allocation. Baseline: 34 tests passed, validator passed. [Baseline evidence](evidence/v2/baseline.md).
- Allocated linked workstreams before implementation. No V2 push is authorized.

### Final verification checkpoint — 2026-10-03, IST

Implemented tools/intake.py and schemas, preview/apply, hash-addressed originals/aliases, secret blocking, immutable populated review, V0.1 candidates/conflicts, source-history binding and exact-byte transaction/recovery. Applied only labeled demo examples. Full suite/validator pass; preserved originals hash correctly; repeated isolated ingestion plans zero writes.

Reproduction: python tools/evaluate_v2.py; python tools/harness.py validate. See [saved checks](evidence/v2/evaluation.json), [fresh-agent evaluation](evidence/v2/fresh-agent.md) and [acceptance](../docs/acceptance-v2.md). V0.1 evidence preserved.

## Result

Implemented tools/intake.py and schemas, preview/apply, hash-addressed originals/aliases, secret blocking, immutable populated review, V0.1 candidates/conflicts, source-history binding and exact-byte transaction/recovery. Applied only labeled demo examples. Full suite/validator pass; preserved originals hash correctly; repeated isolated ingestion plans zero writes.

## Next task

Completed successors: [Librarian/views task11](task11.md), [context task12](task12.md), [delivery task13](task13.md).

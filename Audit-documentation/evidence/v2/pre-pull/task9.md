# Task9 — V2 baseline, architecture and migration proposal

Date: 2026-10-03, Asia/Calcutta (IST, UTC+05:30)
Status: Completed baseline and proposal
Parent: [task8](task8.md)

## Understanding

Implement and verify this workstream under the [V2 contract](../sources/2026-10-03-v2-request.txt), preserving V0.1 guarantees and source/adoption boundaries.

## Implementation

[Architecture and proposed tree](../docs/architecture-v2.md), [resumable plan](../plans/v2.md). Reuse original memory/capture schemas, revision/conflict/reflection primitives, three starter skills and all V0.1 tests. Migrate no canonical JSON. Add ingestion/context modules, necessary transaction byte support, schemas and docs.

## Execution

- Read the complete V2 attachment, repository instructions, current implementation/tests and prior audit allocation. Baseline: 34 tests passed, validator passed. [Baseline evidence](evidence/v2/baseline.md).
- Produced architecture, proposed tree, component reuse and required migrations before code changes.

## Result

Baseline and design prerequisite completed; implementation is tracked by successors.

## Next task

Continue [task10](task10.md).


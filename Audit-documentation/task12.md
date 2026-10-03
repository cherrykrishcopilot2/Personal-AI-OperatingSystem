# Task12 — Scoped Context Package and ChatGPT/Codex workflows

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

Implemented tools/project_context.py and schemas/context.schema.json; project membership/aliases constrain retrieval. Supporting documents without derived records and architecture/configuration evidence are returned as metadata. Reasons, dates, conflicts, uncertainty, skills, next actions and omission counts are explicit. README documents both user workflows and execution boundaries. Independent recheck passed.

Reproduction: python tools/evaluate_v2.py; python tools/harness.py validate. See [saved checks](evidence/v2/evaluation.json), [fresh-agent evaluation](evidence/v2/fresh-agent.md) and [acceptance](../docs/acceptance-v2.md). V0.1 evidence preserved.

## Result

Implemented tools/project_context.py and schemas/context.schema.json; project membership/aliases constrain retrieval. Supporting documents without derived records and architecture/configuration evidence are returned as metadata. Reasons, dates, conflicts, uncertainty, skills, next actions and omission counts are explicit. README documents both user workflows and execution boundaries. Independent recheck passed.

## Next task

Completed successor: [evaluation/delivery task13](task13.md). Await real project evidence.

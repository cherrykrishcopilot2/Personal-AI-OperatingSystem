# Task3 — Memory, provenance, revisions, and conflicts

Date: 2026-10-03, Asia/Calcutta (IST, UTC+05:30)
Status: Completed and verified locally
Parent goal: [task1](task1.md); dependency: [task2](task2.md)

## Understanding

Provide usable project/decision/concept/incident/lesson memory with provenance and exact-key contradiction handling. Preserve both claims until explicit reasoned resolution. Acceptance criteria 3 and 6.

## Implementation

[Memory contract](../docs/memory.md), [schema](../schemas/memory.schema.json), five `records/` directories, and memory/resolve/history functions in [harness.py](../tools/harness.py). Dates/source/status/validation and revision are required. CLI writes retain historical revisions; cross-record contradictory keys generate conflicts.

## Execution

- Added schema, examples, human indexes, guarded mutation, qualified claim keys, and unique IDs across types. Project/decision derive from the direct request; concept/incident/lesson are synthetic and labeled example.
- Initial 31-test suite passed create/update/history, stale revisions, same-/cross-record conflicts, both resolution choices, supersession, example isolation, invalid provenance/date/ID/status, and unmanaged editor contradiction detection.
- Applied the synthetic incident through capture; `python tools/harness.py validate` passed with five memory records and zero real open conflicts. Test-only conflicts remain in temporary copies.

## Result

All five types have usable examples. Tested contradictions preserve current and proposed versions; adopted replacements archive/supersede earlier knowledge. Semantic conflicts under different keys/prose still require review. Direct editor writes bypass CLI guards, with structural/exact-key validation as a later check.

## Next task

Completed successors: [task5: reflection/capture](task5.md) and [task6: final acceptance](task6.md). No further task is requested.

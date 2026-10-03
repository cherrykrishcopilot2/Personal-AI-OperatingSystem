# Reflection and capture

After meaningful work, compare actual evidence to the success condition and classify reusable output. Codex/user judges value; the script enforces persistence.

| Category | Durable value | Behavior |
| --- | --- | --- |
| Memory | Fact/context/decision/concept/incident/lesson | Validate record; write or preserve conflict |
| Skill | Reusable method | Reference complete SKILL.md; author and verify improvements first |
| Tool | Exact reusable operation | Reference tested file under tools/; implement first if needed |
| Automation candidate | Repeated task with a precise trigger | Record trigger/rationale; never schedule |
| Nothing | No durable value | Explain rationale; create no reusable artifact |

Adapt `templates/capture.json` with a unique ID, current date, actual goal/result/evidence, and one or more entries; not every capture needs all five categories. Failed checks and unverified outcomes belong in evidence. Never describe an unrun check as passed. Schema: `schemas/capture.schema.json`.

Run `python tools/harness.py capture <input.json>` to preview, inspect destinations/status, then add `--apply` and run `validate`. Skill/tool artifacts must already exist in the correct area. Verification text is an evidence reference, not proof by itself: Codex must execute and inspect it. Memory updates include `expected_revision`. A capture cannot repeat record destinations or claim keys; submit those updates separately.

Output is saved at `reflections/records/<id>.json` with original evidence/classifications and outcomes. IDs cannot be reused. Planning errors write nothing; ordinary commit failure rolls back, and interruption is recoverable. A valid capture with a memory conflict retains both the reflection and conflict; exit 2 means unresolved knowledge. Do independent work, but do not rely on disputed facts.

Automation candidates need manually tested inputs/outputs, a concrete trigger, and explicit authorization before scheduling or external actions. V0.1 only records them.

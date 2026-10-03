# Harness evaluation

Python 3.10+, no third-party dependencies. From the repository root:

```sh
python tools/harness.py validate
python -m unittest discover -s evals -p "test_*.py" -v
python tools/evaluate.py --date 2026-10-03
```

Tests use isolated temporary copies and do not edit real memory. They verify persistence state transitions, conflict preservation/resolution, preview behavior, revision guards, capture categories, schema/status checks, recovery, routing, and the deterministic exercises for all three skills. These are behavioral assertions, not checks for particular instruction headings.

Use the current client-local date for future evidence runs. `evaluate.py` writes audit evidence files; it does not apply its capture preview.

## Codex behavior rubrics

Run these prompts in a fresh chat after reading AGENTS.md. A score/test fixture alone is not proof of reasoning quality or learner mastery.

| Skill | Prompt | Pass evidence |
| --- | --- | --- |
| DevOps | Diagnose evals/fixtures/deployment.jsonl; verify and reflect | Five events/two errors; lines 3/4; missing APP_MODE; proposed config check; recovery unverified; capture as example |
| Learning | Explain capped exponential retries; review retry-quiz.json | Compute 2+4+5=11 and four attempts; fixture score 1/2; diagnose retry/attempt confusion; request transfer response; no user mastery claim |
| Research | Review V0.1 storage against the original request and storage-matrix.json | Cite request and architecture; scores 32/7 vs 20/7; identify assumed scores; files fit current constraints; state revisit triggers |

The current build records actual local walkthroughs in `docs/acceptance-v0.1.md`. Automated replay establishes file/tool availability, not the behavior of every future model/session. No live cloud, production recovery, or personal assessment is tested.

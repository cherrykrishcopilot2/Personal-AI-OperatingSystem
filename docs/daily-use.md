# Daily use from a fresh Codex chat

1. Open the repository; give Codex an outcome, constraints, and success condition. Ask it to read AGENTS.md and relevant deeper sources.
2. Optionally run `route`. Read selected SKILL.md, current memory, and open conflicts. Personal context placeholders remain unknown.
3. Perform the smallest useful action. Use code for exact operations and primary sources for current/niche research. Keep external actions inside authorization.
4. Verify the task outcome, not merely harness structure. Record blockers separately from completed independent work.
5. Reflect, preview/apply capture, inspect conflicts, validate. Update the current UIER record with actual commands and results.
6. Review changes and make the task-scoped local commit under the adopted audit convention. Push needs authorization. Future chats retrieve these files rather than relying on chat history.

Safe fresh-chat prompt:

> Read AGENTS.md and use the DevOps skill to diagnose evals/fixtures/deployment.jsonl. Verify exact counts and cite lines. Preview templates/capture.json, explain the five classifications, and state what remains unverified. This is synthetic; do not modify a live service or infer facts about me.

Run:

```sh
python tools/harness.py route "Diagnose deployment logs"
python tools/harness.py log-summary evals/fixtures/deployment.jsonl
python tools/harness.py capture templates/capture.json
```

The fixture diagnosis and all five capture choices can be applied safely in an isolated copy; the evaluation suite does this. See `evals/README.md` for three skill prompts/rubrics. Routing, source judgment, and semantic learning remain Codex/user responsibilities.

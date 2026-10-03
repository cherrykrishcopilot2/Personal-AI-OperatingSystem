# Personal AI OS: operating constitution and map

This repository is the user's portable system of record. Start with the outcome, scope, constraints, and observable success condition. Verify the result or record the actual blocker.

## Where to look

- `context/profile.md`: confirmed background, roles, and long lived facts.
- `context/priorities.md`: current goals, active constraints, and review dates.
- `context/preferences.md`: confirmed working and communication preferences.
- `projects/README.md`: index of active projects and their own source files.
- `decisions/README.md`: decision log and rationale.
- `sources/README.md`: provenance and status of imported material.
- `README.md`: exact startup commands and daily prompts.
- `docs/architecture.md`: Goal -> Router -> Context -> Skill -> Codex -> Tools -> Verification -> Memory -> Learning.
- `docs/vision.md`: user-adopted overall direction; distinguish it from unverified details in the imported discussion.
- `docs/architecture-target.md`, `goals/task-template.md`, `plans/v0.1.md`: twelve-layer target, concrete goal contract, and resumable execution state.
- `concepts/README.md`, `incidents/README.md`, `lessons/README.md`: other typed memory areas. Canonical JSON lives in each type's `records/` directory.
- `docs/memory.md`, `schemas/`: provenance, status, revision, history, and conflict rules.
- `harness.json`: advisory routing; run `python tools/harness.py route "<goal>"`.
- `.agents/skills/devops-troubleshooting/SKILL.md`: DevOps incidents, CI/deployment failures.
- `.agents/skills/technical-learning/SKILL.md`: explanation, retrieval practice, concept assessment.
- `.agents/skills/technical-research/SKILL.md`: technical research and architecture decisions.
- `tools/harness.py`, `evals/README.md`: exact operations and verification.
- `docs/librarian.md`, `docs/architecture-v2.md`, `plans/v2.md`: inbox review, sources, project views and V2 progress.
- `inbox/<project-id>/`: mixed noncanonical material; preview `ingest` before reviewed `--apply`; `context "<goal>"` retrieves scoped evidence.
- `docs/reflection.md`, `reflections/records/`: capture memory, skill, tool, automation candidate, or nothing.
- `memory/conflicts/`, `memory/history/`: unsettled claims and prior revisions.
- `memory/conversation-journal.md`: dated user statements and recording scope; distinguish quoted source text from confirmed facts.
- `Audit-documentation/INDEX.md`: numbered UIER history; maintain the current task record through follow-ups.

## How to work with this knowledge

- Treat direct user statements and confirmed context files as facts about the user. Treat articles, pasted conversations, examples, and speculative product ideas as source material until the user adopts them.
- Do not assume the user is named "Cherry" because imported conversation text uses that name.
- For important answers, identify the supporting file or live source and its date. Say when a fact is unknown, unverified, or possibly stale.
- When the user corrects a fact, date the correction and preserve contradictory knowledge pending resolution. Use the memory/capture CLI for canonical JSON updates; it preserves revisions and surfaces changed claim keys. For narrative context preserve old wording and correction provenance until settled. Log consequential choices in `decisions/`.
- Prefer a concrete task and its actual information needs before adding an integration, skill, automation, index, graph, or dashboard.
- Never claim an app is connected or a workflow is operational until it has been tested in this workspace.
- Keep secrets and access tokens out of these Markdown files.
- Follow the user's journal request in repository-attached sessions: append distinct incoming user statements to `memory/conversation-journal.md` with date/source/classification, preserve corrections, and label hypotheticals. Record only messages actually available; never imply access to all other chats or background recording.
- Use deterministic code for exact computation/validation. After meaningful work, verify and reflect. Fixture success does not establish live recovery, user mastery, or operational automation.
- Read open conflicts before relying on affected memory. Cite source and last-validation dates; unknown personal fields remain unknown.
- No external account connection, cloud mutation, deployment, destructive change, push, or publication without explicit approval. Record automation candidates without scheduling them.
- Maintain the user's UIER audit and commit task-scoped changes after completion/checks under the invoked audit skill; exclude unrelated changes and runtime state.

## Current scope

Build the user's personal AI OS first. CONATUS and SkillForge are product concepts found in the imported discussion; track them as projects only if the user chooses to pursue them.

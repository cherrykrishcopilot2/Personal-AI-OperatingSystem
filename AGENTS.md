# Personal AI OS: operating map

This workspace is the user's portable knowledge base and operating map. Keep this file short. Retrieve the relevant source for each task instead of treating this file as the whole memory.

## Where to look

- `context/profile.md`: confirmed background, roles, and long lived facts.
- `context/priorities.md`: current goals, active constraints, and review dates.
- `context/preferences.md`: confirmed working and communication preferences.
- `projects/README.md`: index of active projects and their own source files.
- `decisions/README.md`: decision log and rationale.
- `sources/README.md`: provenance and status of imported material.
- `README.md`: system scope, current state, and build order.

## How to work with this knowledge

- Treat direct user statements and confirmed context files as facts about the user. Treat articles, pasted conversations, examples, and speculative product ideas as source material until the user adopts them.
- Do not assume the user is named "Cherry" because imported conversation text uses that name.
- For important answers, identify the supporting file or live source and its date. Say when a fact is unknown, unverified, or possibly stale.
- When the user corrects a fact, update the relevant context file and date it. Preserve consequential decisions and their rationale in `decisions/`.
- Prefer a concrete task and its actual information needs before adding an integration, skill, automation, index, graph, or dashboard.
- Never claim an app is connected or a workflow is operational until it has been tested in this workspace.
- Keep secrets and access tokens out of these Markdown files.

## Current scope

Build the user's personal AI OS first. CONATUS and SkillForge are product concepts found in the imported discussion; track them as projects only if the user chooses to pursue them.

# Personal AI OS

This is the starting workspace for an AI assistant that can find the right personal context, retrieve current information when connected, carry out repeatable work, and improve through use.

## Current state

- The supplied Nate Herk article and prior AI commentary have been reviewed as **source material**, not as verified facts about the user.
- A routing map and context templates exist.
- No personal profile, live app connection, custom skill, or recurring automation has been verified yet.

## Build order

1. **Context:** confirm the user's identity, work, goals, preferences, and main projects through conversation. Record only facts the user confirms.
2. **Retrieval:** test three real questions against the files, with source references. Fix missing or stale information.
3. **Connection:** connect the one app that serves the first valuable workflow, then verify a read with a real example.
4. **Capability:** document a repeatable procedure after completing it successfully; add a skill when reuse is demonstrated.
5. **Cadence:** schedule a useful recurring workflow after its inputs and output have been tested manually.

Qdrant, an LLM wiki, a knowledge graph, and a dashboard are possible later layers if ordinary files and search stop meeting a real need.

## First quality checks

- Can the assistant answer a question about the user without inventing a fact?
- Can it find a past decision and cite the source?
- Can it complete one recurring task with current information, while clearly naming missing sources?

## Key files

- [Operating map](AGENTS.md)
- [Profile](context/profile.md)
- [Priorities](context/priorities.md)
- [Preferences](context/preferences.md)
- [Project index](projects/README.md)
- [Decision log](decisions/README.md)
- [Source register](sources/README.md)

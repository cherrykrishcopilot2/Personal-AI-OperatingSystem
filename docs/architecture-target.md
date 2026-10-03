# Architecture goal and implementation boundary

Adopted direction: direct user message on 2026-10-03 supplying `sources/2026-10-03-architecture-goal.txt` as the architecture goal. The pasted prior explanation is retained as source evidence. Its inferred name, illustrative projects, current product/API statements, sample cloud topology, and proposed services are not verified personal facts or deployed capabilities.

The repository supplies the persistent control plane: goals, context, memory, procedures, tool contracts, verification, permission boundaries, and feedback. Codex supplies reasoning and execution capabilities within its environment. The model/provider can change while these owned files remain portable.

## Twelve layers mapped to the build

| Layer | V0.1 implementation | Future boundary |
| --- | --- | --- |
| User/intent | Direct request, scoped confirmations, context/preferences | Broader profile stays unknown until confirmed |
| Goal | Thread goal, project record, reusable goals/task-template.md | No global automated goal engine |
| Router | AGENTS plus tested advisory keyword router | Semantic ranking/specialists require actual need |
| Context/librarian | Selective files, source register, indexes, claim-aware search | No dedicated background librarian |
| Skill resolver | Three focused repository skills and resources | Add methods after real use justifies them |
| Reasoning | Codex plans, interprets evidence, chooses actions | No added API server or agent runtime |
| Tool resolver | Local CLI contracts, shell/filesystem/Git | External adapters are unconnected and untested |
| Deterministic compute | Python validation, counts/scoring/comparison, guarded writes | Domain-specific scripts added per concrete task |
| Verification | Task evidence, behavioral tests, independent read-only agent evaluation | Live recovery/user mastery need real inputs |
| Governance | User scope, Codex permissions, safe paths, writer guards, audit | No stand-alone authorization/RBAC service |
| Memory | Five JSON types, narrative preferences, provenance, history/conflicts | Semantic conflict review and retirement remain curated |
| Reflection/learning | Applied five-category captures and reusable assets | Candidates are not scheduled automations |

## Context temperatures

- **Hot:** current goal, open files, current command output and hypotheses; retrieve from the active session and current task audit.
- **Warm:** current project, adopted decisions, active architecture and confirmed preferences; read canonical records and linked task state.
- **Cold:** historical incidents/lessons and prior versions; retrieve only when relevant, preserving dates/status.
- **Frozen evidence:** original imported requests/discussions and captured historical evidence; preserve source copies rather than rewriting them as adopted facts.

These are retrieval conventions, not four additional storage engines. `AGENTS.md` is the boot map; source and canonical records carry knowledge. [plans/v0.1.md](../plans/v0.1.md) makes this build resumable independently of chat history.

## Authorization comes before action

Analyze, read authorized sources, and prepare reviewable artifacts within the requested scope. Reversible local implementation already authorized by the user can proceed. External account connections, cloud mutation, deployment, destructive changes, and publishing need explicit authorization before execution. Destructive targets also require verification. Verification after execution proves outcome; it cannot retroactively authorize an action. This clarifies the pasted conceptual pipeline's late approval gate.

The model evaluates scope but is not the ultimate permission authority. Codex sandboxing and any future service's actual permission system enforce access. V0.1's scripts are not a new security boundary for every possible shell command.

## Build sequence and future architecture

```mermaid
flowchart TB
    Foundation["V0.1 implemented<br/>goals, map, docs, memory, skills, tools, tests"]
    Foundation --> Capture["V0.1 implemented<br/>reflection, provenance, exact conflicts, learning capture"]
    Capture --> Retrieval["Later when measured need exists<br/>richer retrieval, ranking, curated librarian"]
    Retrieval --> Adapters["Later with explicit authorization<br/>external tool adapters and permission contracts"]
    Adapters --> Evals["Extend current evals<br/>real workflow, routing, retrieval, execution, safety"]
    Evals --> Automation["Later after manual proof and approval<br/>scheduled or event-triggered workflows"]
    Automation --> Specialists["Optional later phase<br/>specialists justified by measurements"]
    Specialists --> Cloud["Optional later phase<br/>cloud deployment after local value is proven"]
```

Local evaluation already covers routing, retrieval, deterministic execution, and persistence failure boundaries. The future stages expand real-workflow coverage; they do not postpone V0.1 testing. No later stage above is scheduled, connected, deployed, or approved merely by including it in this architecture.

The architectural north star is resumable work: locate goal, project, relevant knowledge, rationale, procedure, tool, permission boundary, verifier, and reflection. V0.1 demonstrates those sources on safe exercises. Personalized continuation across real projects is the next practical validation, not a reason to build all future infrastructure now.

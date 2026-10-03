# Architecture V0.1

Implemented 2026-10-03. Source: direct user request in `sources/2026-10-03-v0.1-request.txt`.

The subsequent [architecture goal](architecture-target.md) maps the user's supplied twelve-layer design, context temperatures, permission boundaries, resumable plans, and future phases to this implementation. The diagrams here describe current capability; future adapters, services, scheduled jobs, and specialist agents remain deferred.

## Personal AGI vision: the three owned pillars

The user supplied this architecture on 2026-10-03. Memory describes what is known; skills describe how work is performed; tools describe how actions are executed. The harness brings those pillars to a model for reasoning. Exact operations run as deterministic code. Action produces feedback, reviewed memory captures durable value, and future work reuses the accumulated asset.

```mermaid
flowchart TB
    AGI[PERSONAL AGI]
    AGI --> Memory["MEMORY<br/>What I know"]
    AGI --> Skills["SKILLS<br/>How I work"]
    AGI --> Tools["TOOLS<br/>How I act"]
    Memory --> Harness[HARNESS]
    Skills --> Harness
    Tools --> Harness
    Harness --> Model[MODEL]
    Model --> Reasoning[REASONING]
    Reasoning --> Code[DETERMINISTIC CODE]
    Code --> Action[ACTION]
    Action --> Feedback[FEEDBACK]
    Feedback --> CaptureMemory[MEMORY]
    CaptureMemory --> Compounding[COMPOUNDING]
    Compounding -.->|Informs the next task| AGI
```

### Mapping the vision to the repository

| Vision node | V0.1 implementation |
| --- | --- |
| Memory: what I know | context/, sources/, five typed record areas, history and conflicts |
| Skills: how I work | Three focused `.agents/skills/` procedures |
| Tools: how I act | `tools/harness.py`, `tools/evaluate.py`, task-specific commands |
| Harness | AGENTS.md + advisory router + context/skill selection + the Codex session |
| Model and reasoning | Codex interprets the goal, evaluates evidence, and chooses authorized actions |
| Deterministic code | Exact counting/scoring/comparison, schema validation, revision/conflict/capture operations |
| Action | Local task execution and authorized changes |
| Feedback | Observed results, failures, task checks, and evidence |
| Memory after feedback | Reflection/capture with provenance and unresolved conflicts preserved |
| Compounding | Next session reuses verified facts, improved procedures, and tested tools |

The detailed flows below add the operational boundaries needed to make this vision traceable: explicit goals, source status, verification, authorized execution, five capture outcomes, and recovery. Personal AGI is the user's vision label; V0.1's demonstrated capability is the local file-based harness and safe exercises described in the acceptance report.

## Detailed execution and learning flow

```mermaid
flowchart TB
    subgraph Intake[Goal and routing]
        User[User states desired outcome] --> Goal[Scope, constraints, and observable success condition]
        Goal --> Map[AGENTS.md operating constitution]
        Map --> Router[Advisory route command and harness.json]
    end

    subgraph Context[Source-grounded context]
        Router --> Personal[Relevant profile, priorities, preferences]
        Router --> Records[Projects, decisions, concepts, incidents, lessons]
        Router --> Sources[Source register and adopted vision]
        Router --> OpenConflicts[Read open conflicts and source dates]
        Personal --> Facts[Separate confirmed, verified, unverified, example, stale]
        Records --> Facts
        Sources --> Facts
        OpenConflicts --> Facts
    end

    subgraph Procedure[Focused reusable procedure]
        Facts --> Select{Choose the relevant skill}
        Select --> DevOps[DevOps troubleshooting]
        Select --> Learn[Technical learning and concept mastery]
        Select --> Research[Technical research and architecture review]
        DevOps --> Resources[Read needed exercise or supporting resource]
        Learn --> Resources
        Research --> Resources
    end

    subgraph Execution[Codex and deterministic execution]
        Resources --> Plan[Codex chooses the smallest useful action]
        Plan --> Scope{Action within authorization?}
        Scope -->|Yes| Tools[Run local commands or scripts]
        Scope -->|External action needs approval| Proposal[Prepare concrete reviewable proposal]
        Proposal --> Permission{User authorizes the action?}
        Permission -->|Yes| Tools
        Permission -->|Pending or declined| Blocker[Record actual blocker and do independent work]
        Tools --> Exact[Log counts, quiz scoring, weighted comparison, validation]
        Exact --> Evidence[Inspect outputs and task-specific evidence]
        Evidence --> Verify{Success condition met?}
        Verify -->|No, another useful check exists| Plan
        Verify -->|No, blocked or limited| Blocker
        Verify -->|Yes| Result[Record verified outcome and practical limits]
    end

    subgraph Capture[Reflection and classification]
        Result --> Reflection[Prepare goal, result, evidence, and reusable entries]
        Blocker --> Reflection
        Reflection --> Category{What has durable value?}
        Category --> Memory[Memory record with provenance and claims]
        Category --> Skill[Existing or improved verified skill]
        Category --> Tool[Existing or new tested deterministic tool]
        Category --> Candidate[Automation candidate with concrete trigger]
        Category --> Nothing[Nothing: record rationale only]
        Memory --> Preview[Preview capture destinations and outcomes]
        Skill --> Preview
        Tool --> Preview
        Candidate --> Preview
        Nothing --> Preview
        Preview --> Apply[Apply guarded local capture]
        Apply --> Persist[Reflection plus memory or preserved conflict]
        Persist --> Check[Validate repository and inspect diff]
        Check --> Learning[Reusable context, procedures, tools, and lessons]
        Learning --> User
    end

    Audit[Linked UIER tasks and execution evidence]
    Plan -.-> Audit
    Evidence -.-> Audit
    Persist -.-> Audit
    Check --> Commit[Task-scoped local Git commit after checks]
    Commit -.-> Audit
```

Solid arrows describe the workflow; dotted arrows describe audit evidence. `Nothing` creates no additional reusable artifact beyond the reflection. `Automation candidate` does not schedule anything. Failure feeds a useful new check or a recorded blocker, never an invented success.

## Memory writes, conflicts, and recovery

```mermaid
flowchart TB
    Input[Prepared memory or capture JSON] --> Schema[Validate schema, provenance, status, dates, and secret guard]
    Schema --> Revision{Current revision matches expectation?}
    Revision -->|No| Reject[Reject without writing]
    Revision -->|Yes or new revision 1| Claims{Shared active claim keys contradict?}
    Claims -->|No| Normal[Plan new record or update plus prior-version history]
    Claims -->|Yes| Conflict[Plan conflict containing proposal and current revisions]
    Normal --> Preview{Preview or apply?}
    Conflict --> Preview
    Preview -->|Preview| Display[Show destinations and outcomes; no write]
    Preview -->|Apply| Lock[Exclusive writer lock and re-plan against current state]
    Lock --> Journal[Journal originals and atomically replace files]
    Journal -->|Success| Saved[Save records or conflict and reflection; remove journal and lock]
    Journal -->|Ordinary write failure| Rollback[Restore originals and remove newly created files]
    Journal -->|Process interruption| Recovery[Inspect stale writer state, then run recover]
    Recovery --> Rollback
    Saved --> Open{Unresolved conflict exists?}
    Open -->|No| Validate[Validate and use memory with dates and status]
    Open -->|Yes| Review[Read both sources; affected claims are unsettled]
    Review --> Resolve{Explicit resolution with reason and unchanged revisions}
    Resolve -->|Retain current| Retain[Keep current records and rejected proposal in conflict history]
    Resolve -->|Adopt proposed| Adopt[Archive target; supersede incompatible records; save proposal]
    Retain --> Validate
    Adopt --> Validate
```

This second diagram describes CLI writes. Shared claim keys enable exact contradiction checks; semantic conflicts in prose need Codex/user review. History preserves prior record versions. Resolved conflict files preserve the proposed version and decision. Capture may finish with an open conflict and exit 2 so independent evidence is retained without treating the claim as settled.

For `--apply`, planning happens under the writer lock before journaling. The diagram's earlier revision/claim checks also describe preview; they are recomputed for apply. An interrupted journal must be recovered before further writes.

| Stage | Responsibility | Implementation |
| --- | --- | --- |
| Goal | Outcome, constraints, success evidence | User prompt; project and reflection records |
| Router | Narrow context and procedure | AGENTS.md, harness.json keyword rules, route CLI |
| Context | Retrieve facts without inventing details | context/, sources/, five memory types |
| Skill | Focused repeatable procedure | Three repository SKILL.md files and exercises |
| Codex | Reason and execute within scope | Existing chat; no new model process/API wrapper |
| Tools | Exact operations and persistence | Standard-library Python CLI and JSON schemas |
| Verification | Check actual outcome | Task checks, CLI outputs, behavioral tests |
| Memory | Preserve knowledge/provenance | JSON records, revision history, conflicts |
| Learning | Decide what deserves reuse | Reflection with five capture categories |

Markdown holds instructions/narrative; strict JSON holds validated state. Existing context/imports remain intact. Indexes are curated maps; the router enumerates canonical records directly, so missing index entries do not hide memory. No database, cloud, background service, vector store, or multi-agent coordinator is required.

Routing is transparent/advisory: all keyword-matching skills, relevant records, and open conflicts are returned. Codex chooses and reads sources. No-match routing still returns context maps; it does not invent confidence. Unknown user facts remain unknown.

The CLI checks schema, status, provenance, dates, expected revisions, and exact shared claim keys. Changed claims preserve a proposal and current record revisions in a conflict instead of overwriting. Explicit reasoned resolution retains current knowledge or adopts the proposal, archives history, and supersedes incompatible records. Semantic contradictions under different keys or only in prose require human/Codex review.

Preview does not write. Apply plans under an exclusive lock, journals originals, and atomically replaces individual files. Ordinary exceptions roll back; interrupted processes can use `recover`. This guards CLI writers, not arbitrary editor changes or multi-machine synchronization. It is not a backup service.

Tests exercise persistence transitions and deterministic helpers for all three skills. Prompt rubrics assess reasoning separately: fixture success cannot prove live recovery, learner mastery, current vendor claims, or every future Codex session's behavior. UIER documentation records actual actions in `Audit-documentation/task1.md`.

## Keeping the diagrams current

The Mermaid above and the README overview describe the implemented V0.1, not a future cloud platform. Update them when routing, source ownership, skills, tool operations, capture outcomes, conflict handling, or execution authorization changes. Verify each node against `harness.json`, `tools/harness.py`, and the deeper contracts. Record changes in the relevant linked audit task. New integrations or automation require their own concrete task and verified evidence before entering the implemented diagram.

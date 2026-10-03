# V2.0 architecture and implementation contract

Prepared before implementation, 2026-10-03, Asia/Calcutta (IST). Baseline: 34 V0.1 tests passed in 8.774 seconds; validator passed with seven memory records, three starter skills and no conflicts. The [user request](../sources/2026-10-03-v2-request.txt) defines this extension.

Post-pull baseline: `c3f1274`, 34 tests in 9.013 seconds, eight records, three skills and zero conflicts. Pulled provenance confirms active Elastic Runners ARC/Kubernetes work; detailed implementation remains unknown. Original design/drafts are archived. Current V2 audit allocation is tasks11–task17, with [task14](../Audit-documentation/task14.md) tracking the build.

The user places mixed material in `inbox/<project-id>/`. Codex uses the Librarian procedure to interpret the content and produce a hash-bound candidate review. Python discovers, scans, validates, preserves, plans and applies. Git stores the resulting owned record. GitHub does not execute Python; ChatGPT repository access does not imply access to the local Windows shell.

## Proposed tree and responsibility

```text
tools/harness.py                  existing CLI and V0.1 memory/transaction primitives
tools/intake.py                   discovery, review validation, manifests, ingestion plans
tools/project_context.py          deterministic project views and scoped context packages
tools/evaluate_v2.py              isolated mixed-source demonstration and saved checks
docs/librarian.md                 Codex semantic review procedure and attribution rules
schemas/{intake,manifest,context}.schema.json
templates/intake.json
inbox/elastic-runners/            noncanonical, ignored user material
sources/projects/<project-id>/    hash-addressed original bytes and manifest.json
projects/<project-id>/            generated navigation views, not canonical truth
evals/{test_intake.py,fixtures/elastic-runners/}
plans/v2.md
docs/{acceptance-v2,migration-v2,limitations-v2}.md
Audit-documentation/task11.md ... task17.md
Audit-documentation/evidence/v2/  baseline, tests, demo and fresh-agent evidence
```

Reuse unchanged: memory and capture schemas; five canonical record areas; memory revision, history, conflict and resolution behavior; reflection; three starter skills and their router; all V0.1 tests and historical evidence. Necessary changes: binary-safe transaction payloads/rollback for original sources, CLI dispatch to two internal modules, expanded secret patterns and V2 integrity validation. No migration of existing canonical JSON. Version becomes 2.0.0. Project membership is recorded by manifests, never inferred from record keywords.

## Detailed execution flow

```mermaid
flowchart TB
    User[User goal or project material] --> Interface{ChatGPT or Codex}
    Interface --> Repo[Personal AI OS repository]
    Repo --> Rules[AGENTS.md: outcomes, provenance and boundaries]
    Rules --> Librarian[Codex Project Librarian: semantic interpretation]
    Librarian --> Context[Context Package: project-scoped evidence and uncertainty]
    Context --> Skill[Relevant existing skill]
    Skill --> Reasoning[Codex reasoning and candidate proposals]
    Reasoning --> Tools[Python deterministic harness and tools]
    Tools --> Verify[Verification: schemas, tests, source integrity and conflicts]
    Verify --> Reflection[Reviewed reflection]
    Reflection --> Memory[Typed canonical memory with revisions and history]
    Memory --> Git[Git: durable portable record]
    Git -.-> Repo
    User --> Inbox[inbox/project-id: mixed originals]
    Inbox --> Discover[Discover files; validate bounds; hash and scan]
    Discover --> Safe{Readable and secret scan passed?}
    Safe -->|No| Block[Report filename and reason; preserve nothing]
    Safe -->|Yes| Duplicate{Hash already preserved?}
    Duplicate -->|Yes| Existing[Reuse source ID; retain input aliases]
    Duplicate -->|No| SourcePlan[Plan exact original bytes in sources/projects]
    Existing --> Review[Hash-bound Librarian review and evidence spans]
    SourcePlan --> Review
    Review --> Attribution[User statement, decision, correction, fact; assistant suggestion or explanation; example, quote, command, tool or speculation]
    Attribution --> Candidates[Project, decision, concept, incident or lesson candidates]
    Attribution --> Unresolved[Uncertain classification, questions and skill candidates]
    Candidates --> Guards[V0.1 schema, provenance and revision checks]
    Guards --> Conflict{Exact contradictory claim?}
    Conflict -->|Yes| Preserve[Preserve current memory and proposed conflict]
    Conflict -->|No| Writes[Plan canonical records and prior revisions]
    Writes --> Preview[Preview sources, duplicates, candidates, conflicts, views and all writes]
    Preserve --> Preview
    Unresolved --> Preview
    Preview --> Approval{Explicit reviewed --apply?}
    Approval -->|No| Stop[Return plan; no repository mutation]
    Approval -->|Yes| Lock[Writer lock; durable rollback journal]
    Lock --> Apply[Atomic per-file writes; original bytes and manifest]
    Apply --> Views[Generate project views from canonical records and manifest]
    Views --> Validate[Repository integrity validation inside transaction]
    Validate -->|Pass| Finish[Remove journal; return verified result]
    Validate -->|Failure| Rollback[Restore exact original bytes; recover interrupted transaction]
    Finish --> Verify
    Preserve -.-> Human[Separate human-reviewed resolve command]
    Human --> Memory
```

The CLI never interprets natural language as facts. Its role/quote checks validate a supplied semantic review, not whether an LLM correctly identified the speaker. Codex and human review remain responsible for meaning and adoption. Default ingestion without a review preserves safe sources as unresolved; it creates no factual memory. Preview exposes all proposed writes. Apply is explicit; conflict resolution stays separate.

## Source lifecycle and retrieval

Original bytes are content-addressed; a manifest binds project, filename aliases, SHA256, import date, category, provenance, extraction, processing, semantic review, derived references and uncertainty. Repeated imports reuse the source and skip identical reviews. A changed source is new evidence. Previously processed reviews cannot silently be rewritten. Corrections arrive as new source evidence and use V0.1 revisions/conflicts.

Views are regenerated from canonical records and their manifest membership, include status/source/date, and label example material. Context retrieval first selects an explicit project ID or unique alias, then reads only its manifest, linked records, relevant conflicts and skill metadata. It returns candidate evidence with reasons, dates, gaps and next actions. Ambiguous or unknown projects yield missing information; there is no unrelated-record fallback.

Text/code/config formats can be scanned locally. Screenshots and binary documents are discovered but blocked pending extraction and secret review; this build does not claim OCR or Office/PDF extraction. Examples demonstrate Elastic Runners without inventing its real state. Real implementation decisions remain unknown until supplied and reviewed.

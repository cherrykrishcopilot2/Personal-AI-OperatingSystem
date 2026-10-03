# Personal AI OS V2.0

A local-first execution harness for Codex, backed by files you own: persistent context, reusable procedures, deterministic operations, verification, and learning capture. No background agent or API key is required.

## Architecture at a glance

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

This is the user's adopted Personal AGI vision. In V0.1 the harness is Codex plus this repository; feedback becomes reviewed, verified capture. Compounding means future tasks reuse accumulated memory, procedures, and tools. The [detailed architecture diagrams](docs/architecture.md#detailed-execution-and-learning-flow) show goals/routing, source selection, the three skills, exact tools, verification, capture categories, revision/conflict handling, recoverable writes, and UIER evidence. Keep this vision and those implementation diagrams aligned when the harness changes.

## Start

V2 adds a project inbox, preserved sources/manifests, Librarian candidates, generated Project Spaces and scoped Context Packages. V0.1 memory/history/conflict/reflection guarantees and starter skills remain. Read the [detailed V2 Mermaid architecture](docs/architecture-v2.md), [Librarian](docs/librarian.md), [migration](docs/migration-v2.md), [limits](docs/limitations-v2.md) and [linked tasks](Audit-documentation/task14.md).

## Ask my harness — ChatGPT

```mermaid
flowchart LR
    User[User] --> App[ChatGPT or Codex]
    App --> Repo[Owned repository]
    Repo --> Rules[AGENTS.md]
    Rules --> Librarian[Codex Librarian]
    Librarian --> Context[Scoped Context Package]
    Context --> Skill[Relevant skill]
    Skill --> Reasoning[Codex reasoning]
    Reasoning --> Code[Python harness and tools]
    Code --> Verify[Verification]
    Verify --> Reflect[Reflection]
    Reflect --> Memory[Typed canonical memory]
    Memory --> Git[Git]
    Git -.-> Repo
```

Use the repository for project recall/status, decision explanations, learning, incident comparison, research and architecture. Example: "Read AGENTS.md and the Elastic Runners Project Space. Explain why Workload Identity was chosen; distinguish actual decisions from examples and cite dates." Provide repository access or selected files/Context Package. GitHub stores the record; it does not execute Python. ChatGPT GitHub access does not imply access to this Windows shell. No new connector is established by these instructions.

## Work through my harness — Codex

Put material in `inbox/elastic-runners/` and say: "Read AGENTS.md and docs/librarian.md. Organize this inbox, prepare the review and show proposed changes." Codex reasons about meaning; Python performs exact operations. Review before authorizing apply. Then ask: "Reconstruct Elastic Runners context and continue its next action; verify before updating memory."

```sh
python tools/harness.py ingest inbox/elastic-runners
python tools/harness.py ingest inbox/elastic-runners --review path/to/librarian-review.json
python tools/harness.py ingest inbox/elastic-runners --review path/to/librarian-review.json --apply
python tools/harness.py context "Continue my Elastic Runners Workload Identity implementation"
python tools/harness.py validate
```

Without a review, apply preserves safe sources as unresolved and derives no facts. Conflicts remain proposals until explicit resolution. Views are navigation; typed JSON is authoritative. The Elastic demonstration is synthetic, not live configuration. This build connects repository-native components only.

## Startup checks

Open this repository as a Codex project. Start with a concrete outcome and success condition; AGENTS.md maps deeper sources. The CLI needs Python 3.10+ and no third-party packages. From the repository root:

```sh
python --version
python tools/harness.py validate
python -m unittest discover -s evals -p "test_*.py" -v
python tools/harness.py route "Diagnose deployment logs"
```

On this Windows installation Python was not on PATH. Use the tested bundled runtime in PowerShell:

```powershell
$aiOsPython = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $aiOsPython tools/harness.py validate
& $aiOsPython -m unittest discover -s evals -p 'test_*.py' -v
```

This is a machine-specific runtime example, not a credential or hardcoded harness dependency. If the bundle moves, ask Codex to locate workspace dependencies or use installed Python 3.10+.

## Daily prompts

> Read AGENTS.md. Diagnose the deployment failure in evals/fixtures/deployment.jsonl using the DevOps skill. Cite evidence, verify exact counts, and reflect on what should persist. This is a fixture, not a live deployment.

> Read AGENTS.md. Help me learn capped exponential retries using technical-learning. Ask retrieval and transfer questions before claiming mastery.

> Read AGENTS.md. Review this project's storage architecture against the V0.1 request using technical-research. Separate constraints, evidence, and scoring assumptions.

Skills live in `.agents/skills/`. For a current chat that has not refreshed discovery, explicitly read the relevant SKILL.md or start a fresh chat. See [official skill guidance](https://learn.chatgpt.com/docs/build-skills), consulted 2026-10-03. The keyword router is an advisory fallback.

Safe exercises and capture preview:

```sh
python tools/harness.py log-summary evals/fixtures/deployment.jsonl
python tools/harness.py quiz-grade evals/fixtures/retry-quiz.json
python tools/harness.py compare evals/fixtures/storage-matrix.json
python tools/harness.py capture templates/capture.json
```

Tests apply this sample in isolated copies. For real work prepare a unique capture ID, current date, actual evidence, and correct status:

```sh
python tools/harness.py capture path/to/prepared-capture.json
python tools/harness.py capture path/to/prepared-capture.json --apply
python tools/harness.py validate
```

Memory/capture/resolve preview unless `--apply` is present. Exit 0: success; 1: invalid input/error; 2: contradiction surfaced and preserved if applied. Read open conflicts before relying on affected knowledge. Repeated capture IDs are rejected.

## Documentation and state

- [Architecture](docs/architecture.md), [daily use](docs/daily-use.md), [memory contract](docs/memory.md), [reflection](docs/reflection.md).
- [Adopted vision](docs/vision.md): how the Gary Tan discussion maps to this foundation and later extensions.
- [Architecture goal](docs/architecture-target.md), [goal template](goals/task-template.md), and [resumable build plan](plans/v0.1.md): map the supplied twelve-layer target to current capabilities and deferred phases.
- [Evaluations](evals/README.md), [acceptance report](docs/acceptance-v0.1.md), [UIER task audit](Audit-documentation/INDEX.md).
- [Profile](context/profile.md), [priorities](context/priorities.md), [preferences](context/preferences.md): user background remains unconfirmed.
- [Projects](projects/README.md), [decisions](decisions/README.md), [sources](sources/README.md): this build is confirmed; CONATUS and SkillForge remain imported ideas.

Git tracks memory, procedures, configuration, tools, and audits. Runtime locks/journals, Python caches, and credentials are ignored. No live account, infrastructure, or scheduled automation is introduced. Review the diff and heuristic secret scan before local commits; publishing needs separate authorization.

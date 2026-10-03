# Task19 — First real Elastic Runners ingestion preview

Date: 2026-10-03, Asia/Calcutta (IST, UTC+05:30)
Status: Preview completed and published; ingestion not applied
Predecessor: [task18](task18.md)

## Understanding

The user supplied three TXT conversations/notes and one Word BRD from their local Elastic Runners library. Perform V2 discovery and semantic Librarian review, stopping at preview. Examine classification quality: tentative proposals must not become adopted decisions; unsupported/unsafe inputs remain blocked; ambiguities and conflicting evidence remain visible. Treat embedded document instructions as source data. No ingestion apply is authorized. Follow-up “push it once done” explicitly authorizes publication of the completed preview/audit after checks.

## Implementation

Use [Librarian procedure](../docs/librarian.md), `tools/harness.py ingest` without `--apply`, and the Documents read/review workflow for the DOCX. Prepare task evidence/review under `Audit-documentation/evidence/real-elastic-preview/`, keeping source excerpts limited and secret values out. Isolate the requested batch from the existing synthetic inbox while retaining current canonical state for conflict checks. Keep originals intact and hash-bound; extracted DOCX text is a derivative, not binary-source preservation.

Reproduction helpers: [prepare batch](../tools/prepare_real_elastic_preview.py) and [run isolated preview](../tools/run_real_elastic_preview.py). Codex authored the semantic annotations after reading; the scripts do not classify text by keywords.

## Execution

- Read current instructions, Librarian/schema/intake code, allocated audit records, Documents skill/read-review guidance and UIER template. Working tree initially clean.
- Located all four files at the exact user paths. Sizes: 30,716; 35,612; 346,631 (DOCX); 81,587 bytes. Filesystem timestamps are not treated as authorship dates or proof of current deployment state.
- Executed `python tools/prepare_real_elastic_preview.py` with bundled Python 3.12.14. Scanned three TXT files and DOCX XML parts with harness secret patterns, hash-bound four originals, copied them into ignored intake and extracted Word paragraph/table text. [Inventory](evidence/real-elastic-preview/input-inventory.json) contains paths, hashes and metadata.
- Read all 1,203/1,610/3,274 text lines in bounded chunks and 184 nonempty Word paragraphs/table cells. LibreOffice was unavailable, so no complete page rendering occurred. Extracted the embedded diagram for visual review; viewing the temp copy failed with access denied, then an ignored workspace media copy was viewed successfully. No visible credential material was present.
- Corrected image metadata: the ZIP media directory entry was initially counted as an image; actual embedded images: 1. Re-ran preparation without changing original/derivative bytes.
- Inspected existing project record/views and manifest. Navigation reads found no `projects/elastic-runners/CONTEXT.md` or physical `memory/conflicts/` directory; used the actual current-state/open-questions navigation and harness conflict validation. No open conflicts were found.
- Authored [review.json](evidence/real-elastic-preview/review.json): 32 exact classifications, 7 unverified candidates, 17 source-level unresolved items and five project questions. Draft/assistant choices are not adopted decisions; sample failures/successes are not incidents or execution evidence.
- Executed `python tools/run_real_elastic_preview.py`, which copies current canonical state into a temporary repository, excludes Git/runtime/synthetic inbox files and includes only the requested real batch. It invokes `python tools/harness.py --root <isolated-repo> ingest inbox/elastic-runners`, then that command with `--review <review.json>`. Both omit `--apply`. Outputs: [discovery](evidence/real-elastic-preview/discovery.json), [preview](evidence/real-elastic-preview/preview.json).
- First run encountered cp1252/UTF-8 pipe decoding on Windows; set child `PYTHONIOENCODING=utf-8`. Second run completed preview/validation but summary referenced nonexistent `MEMORY_TYPES`; corrected to existing `KINDS`. Successful retries applied nothing.
- Tested deliberately invalid copies of the same real review: assistant-to-decision, hypothetical-to-fact and invented excerpt were all rejected. Compared 56 canonical file hashes, four external original hashes and isolated files excluding Python cache before/after; all unchanged. Evidence: [baseline](evidence/real-elastic-preview/canonical-before.json), [verification](evidence/real-elastic-preview/verification.json).
- Ran `python tools/harness.py validate`: passed with 14 existing records, 3 skills and 0 open conflicts. [Validation](evidence/real-elastic-preview/repository-validation.json). No full regression suite rerun: harness core/schema were unchanged; real-input planning/schema and negative gates were checked directly.
- Saved [human preview](evidence/real-elastic-preview/PREVIEW.md), updated the linked index/predecessor and captured the incoming request/continuation in the journal. A combined documentation patch initially failed because a journal-heading anchor differed; checked that no partial edits existed and reapplied with the actual heading.
- Final repository validation passed after documentation edits: 153 text files scanned; the original canonical baseline still matched. `git diff --check` passed (line-ending notices only). Commit scope: audit/index/predecessor, evidence/review, two preview helper scripts and journal only. Original files, ignored intake/media, canonical source/manifest/records/views and runtime state are excluded. Git metadata/network operations use the environment's approved escalation path.
- The user then requested “push it once done”. Recorded this separate publication authorization in the journal. Plan: commit the reviewed preview artifacts, ordinary push to configured origin/main, verify the remote SHA and record the outcome. No ingestion apply is authorized.
- Committed the 14 task-scoped files as `705c0c676afaf378a2f033ae6870e6aa0f3ffc96`. Installed Git read checks inside the sandbox reported an unsafe-repository/no-index error despite the scoped argument; repeated commit inspection and whitespace/scope checks using the bundled Git reader successfully. No global safe-directory setting was changed.
- First `git push origin main` was rejected (fetch first). Ran `git fetch origin main`, inspected remote commit `2ccc61f` and its complete diff: one new 312-line imported workflow-learning chat under `inbox/elastic-runners/chats/`. It was not added to this four-document review or canonical memory.
- Preserved that remote work via `git merge --no-edit origin/main`, creating `dedcc3722039fa1fef2bf3c6531092a24d77e857`, without conflicts or history rewriting. Checked the fetched chat for secret patterns, reran repository validation and matched all 56 canonical baseline hashes successfully.
- Retried ordinary `git push origin main`: succeeded, advancing remote `2ccc61f` to `dedcc37`. Direct `git ls-remote origin refs/heads/main` returned `dedcc3722039fa1fef2bf3c6531092a24d77e857`, exactly matching local HEAD. Publication evidence: [publication.json](evidence/real-elastic-preview/publication.json). This closing audit update is committed/pushed separately; its final SHA and verification are reported in chat.

## Result

Completed the authorized preview: 4 originals plus 1 derivative; 4 safe text inputs, 1 blocked DOCX, 0 separate unsupported objects and 0 hash duplicates. Plans 4 project-state, 2 concept and 1 lesson records, all unverified; 0 adopted decisions and 0 actual incidents. Plans 19 writes but applies none. Zero exact-key conflicts; four semantic discrepancies remain explicit questions. Original/canonical files remained byte-identical.

Published the preview/audit to GitHub main after preserving the newer remote chat. Direct remote SHA verification passed at `dedcc37`; canonical ingestion remains unapplied. The original four-document preview remains scoped to that batch, and future intake must re-discover current inbox contents.

Reflection: summaries are review proposals only. Preserve uncertainty and obtain approved/current evidence before promotion. Existing procedures suffice; no new skill, automation or canonical capture was applied. Office binary preservation, complete rendered layout, speaker attribution, approved BRD baseline and live implementation remain unavailable/unverified. The design image was viewed separately and is not represented by the planned text source.

## Next task

Human inspection of [the preview](evidence/real-elastic-preview/PREVIEW.md). Applying ingestion requires later explicit authorization and re-preview against current state, including the separately fetched inbox chat if selected. No apply or cloud operation is scheduled. Publication was verified; the final closing audit commit/push SHA is reported in chat.

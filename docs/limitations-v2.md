# V2.0 known limitations

- UTF8 text/code/config extraction only. Screenshots/PDF/Office are discovered but blocked pending extraction and secret review; no OCR.
- Secret scanning is heuristic; obfuscated/split values may escape detection. Blocked inbox originals remain locally. Reports omit matched values.
- Codex/human review supplies meaning, speaker attribution, adoption and semantic claim keys. Excerpt/schema checks do not prove truth or detect every differently named contradiction. No automatic conflict resolution.
- Duplicates use exact-byte SHA256 per project; formatting variants are new sources. Processed reviews are immutable; corrections require new evidence.
- Retrieval uses literal aliases/metadata, capped at eight records per type with omitted counts. It is advisory; targeted source/history reads may be needed. Relationships are supplied explicitly.
- Architecture views quote up to 1,200 characters per reviewed document/config source. Context returns source metadata, not complete excerpts; read originals for full evidence.
- Multi-file writes use a rollback journal and atomic individual replacements, not snapshot isolation. Crashes can leave a lock requiring inspection before recovery.
- Actual Elastic Runners configuration, detailed Workload Identity state and live authentication remain unknown. Demo records are examples; no production repair or cloud mutation is claimed.
- GitHub stores files but does not execute the harness. ChatGPT repository access does not imply local shell access; no new account connector was established/tested.

Deferred: vectors/embeddings, SQL/cloud databases, Azure AI Search, hosted RAG, Kubernetes deployments, UI, events, background fleets, scheduler and autonomous reclassification. Evaluations require none.

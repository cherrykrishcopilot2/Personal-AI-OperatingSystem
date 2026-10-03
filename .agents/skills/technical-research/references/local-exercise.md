# Offline storage review exercise

Read `docs/architecture.md`, the user requirement in `sources/2026-10-03-v0.1-request.txt`, and the matrix in `evals/fixtures/storage-matrix.json`.

```sh
python tools/harness.py compare evals/fixtures/storage-matrix.json
```

The request values portable user-owned files and simple local workflows. The fixture scores are illustrative assumptions, not measured database benchmarks. Recompute rankings and explain that the file option fits the current scope; the architecture must be revisited if concurrent writers, retrieval volume, or relational queries become material requirements. Do not claim that databases are always inferior. Capture an adopted choice only with the user's request or a documented implementation decision as provenance.

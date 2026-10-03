# Offline incident exercise

From the repository root, read `evals/fixtures/deployment.jsonl` and run:

```sh
python tools/harness.py log-summary evals/fixtures/deployment.jsonl
```

The fixture is synthetic. Expect five events, two errors, with errors on lines 3 and 4. `APP_MODE` is absent in the recorded validation step; the deployment aborts before startup. Propose supplying an approved mode to the deployment configuration and rerunning validation. No deployable service or cloud account is supplied, so recovery remains unverified. Persist the diagnosis as `example`, never as a live incident. `templates/capture.json` demonstrates this end to end.

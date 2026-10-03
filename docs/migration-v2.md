# V0.1 to V2.0 migration

No canonical JSON migration. Memory/capture schemas, five types, revisions/history/conflicts/reflections and three starter skills retain their interfaces. Existing CLI commands/tests remain. Version 2.0.0 adds `ingest`, `context` and intake/manifest/context schemas.

Existing project records work without manifests. First ingestion registers an exact matching legacy project ID without rewriting facts. The pulled Elastic Runners record confirms active ARC/Kubernetes work only; implementation state remains unknown.

Transactions accept exact bytes for originals and plain text for views alongside JSON. Recovery restores bytes without decoding/changing BOM or line endings. Ingestion validates inside the transaction. Individual replacements are atomic; multi-file apply is recoverable, not simultaneously visible to arbitrary readers.

Sources use extensionless SHA256 addresses to avoid executable filenames/newline conversion. Manifests hold classifications, membership, provenance and uncertainty. Generated Project Spaces are navigation, not another fact database. Memory/capture/resolve refresh views and move old source links to archived revisions.

Git ignores inbox originals except scaffolding. Repository scanning excludes noncanonical inbox data, separately scanned before preservation. Preserved sources are hash-checked and scanned regardless of extension. V0.1 evidence stays untouched; V2 uses a separate folder. Journals retain the original path/base64 format; inspect stale locks before `recover`. No account, credential, database, cloud or scheduler migration.

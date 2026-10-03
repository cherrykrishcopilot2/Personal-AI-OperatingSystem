# One inbox per project

Put mixed material in `inbox/<project-id>/`, including nested folders. Elastic Runners uses `inbox/elastic-runners/`. Intake originals are noncanonical and ignored by Git; the harness preserves only safe, approved material under `sources/projects/<project-id>/`.

Tell Codex: "Read AGENTS.md and docs/librarian.md. Organize this project inbox; show me the preview and unresolved questions." Apply requires explicit `--apply`; inputs are not deleted. Binary sources require extraction/review. `.gitkeep` is scaffolding and excluded from discovery.

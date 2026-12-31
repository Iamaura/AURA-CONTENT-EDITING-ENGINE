# Local production workspace templates

Read [Workspace Standard](../WORKSPACE_STANDARD.md) first. `layout.json` is the authoritative machine-readable project/directory scaffold. `media-record.template.json`, `asset-record.template.json` and `project-record.template.json` are blank records for local ignored use; copy them into the actual source package/project and fill verified values. `migration-plan.example.json` is a non-executable placeholder until real paths/hashes are provided and the plan is reviewed. Keep all populated private records under `Private/`.

Use `python3 Production/workspace.py init` and `inventory` from root. Use `copy --plan ...` without `--apply` to preflight. This tool does not move or delete originals or relink host projects.

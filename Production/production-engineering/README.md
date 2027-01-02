# AURA Cinematic Research Laboratory — Division 05: Production Engineering

Approved research and implementation direction: 2027-01-01 (ET). Tracking issue [#17](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/17), coordinated with [#1](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/1). Audit baseline `d09a6038c8951fd84ccb3839e43d4c9d9f8a628b` (read-only GitHub inspection). This package establishes engineering requirements, proposed contracts and tests, **not completed runtime capabilities or authorization to alter production files**.

## Mission and invariants

Build a local-first, shot-based, asset-driven independent studio. Resolve Free remains the editorial/finishing master; Fusion remains the native compositing environment; Blender provides geometry, physical animation, lighting and renders. Use existing Python/Lua/C/C++ tools as appropriate. The registered private media drive is the production workspace; public GitHub contains only cleared source, docs, sanitized synthetic fixtures and licensed reference materials permitted by existing policy. No parallel studio tracker or application mandate. Respect artist intent, original audio/performance, kinetic typography and evolving worlds, exact-version approvals and independent QC. The [Workspace Standard](../WORKSPACE_STANDARD.md), [AGENTS.md](../../AGENTS.md), [G0–G6](../QUALITY_GATES.md), [roles](../roles/README.md) and [verification](../verification/README.md) remain authoritative.

## Research and design package

| Document | Purpose |
|---|---|
| [Architecture and research](ARCHITECTURE.md) | Professional patterns, existing repository evidence, proposed production topology and shot flow |
| [Asset and publish contracts](ASSET_AND_PUBLISH_CONTRACTS.md) | Stable identities, discovery, rights, dependency graph, immutable publish/rollback |
| [Interoperability](INTEROPERABILITY.md) | Resolve/OTIO, Blender–Fusion EXR, color and scene-state contracts |
| [Performance and recovery](PERFORMANCE_AND_RECOVERY.md) | Sampling, memory, caching, job isolation, host inventory, delivery and restore |
| [Implementation backlog](IMPLEMENTATION_BACKLOG.md) | 13 dependency-linked work packages, ownership, tests and risks |
| [Acceptance matrix](acceptance-matrix.json) | Stable test IDs and expected evidence; all initial cases not run |
| [Draft schema](contracts/v1.schema.json) and [synthetic example](examples/synthetic-handoff.json) | Proposed additive handoff manifest (shape only; not proof of an implementation) |
| [What is built and proved](STATUS.md) | The tools for PE-001 to PE-003, test results, real measurements and what is still open |
| [Activation prompt](ACTIVATION_PROMPT.md) | Start the agent on #17 with test-first baseline and safe incremental delivery |

## Eight research studies

05.01 professional architecture (initial audit completed); 05.02 asset management/dependency science; 05.03 cross-application interoperability; 05.04 rendering math and optimization; 05.05 automation and reproducibility; 05.06 color and visual data integrity; 05.07 distributed computational production; 05.08 continuity and final qualification. Each new study must add testable knowledge, reference exact existing implementation, state what remains uncertain, and translate research into work on #17 or the already assigned CI issue.

## Status boundary

The audit observed 646 tracked files, 13 specialist playbooks, 18 primary + 6 opt-in upstream candidates, workspace manifests and tools, and existing synthetic verification. The [CI run](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/actions/runs/53231130438) passed at the audit baseline. [Verification status](../verification/STATUS.md) describes limited prior host proof and pending/failing cases. No private drive, application, media, actual color-transfer test, network-render worker or restoration was independently inspected during this research. Treat all proposed new behavior and host tests as pending. Do not infer that a source catalog entry is installed or licensed for every use.

## Release and security

Integrate incrementally using versioned working copies; no moving/deleting source, altering active timelines, preference changes, new dependency installation, third-party tool execution, service/network configuration or external data sharing without separate authorization. Public CI uses synthetic data. Real-media evidence remains in canonical ignored QA/shot directories. Coordinate with #16's scene-state contract, #15 comparison/holdout discipline and #14 final qualification. Never count a manifest or passed fixture as cinematic quality or release approval.

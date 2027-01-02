# Division 05 implementation backlog — issue #17

Approved engineering direction, not release authorization. Coordinate ownership with [#1](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/1), #2–#15 and #16. All packages are pending; independent planning can run in parallel but downstream acceptance needs prior required evidence. Start PE-001/002/003 on synthetic fixtures, add compatibility adapters instead of replacing canonical workspace and verification contracts. Role numbers refer to [13 departments](../roles/README.md). Technical, host, creative and artist evidence are distinct. The [acceptance matrix](acceptance-matrix.json) is the test register; no case is pre-passed.

## PE-001 — Asset resolution and dependency graph (P0)

- **Responsible roles:** 13 / 06.
- **Bottleneck:** Physical paths and scattered legacy dependencies.
- **Existing repository:** workspace.py; workspace asset/media/project templates.
- **Applicable research:** OpenAssetIO logical entity resolution (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Add read-only version resolver, forward/reverse DAG and hash/rights preflight; explicit unknown state, never guess latest.
- **Compatibility / performance:** No new service; current path resolver/drive marker; cross-platform safe containment, approved legacy map only; baseline query latency and index size.
- **Acceptance tests:** PE-001-A: missing, ambiguous, cycle, unsafe path, changed byte, wrong/offline drive; PE-001-B: exact dependency closure and reverse invalidation for duplicate project; measure latency.
- **Dependencies:** #4; #13.
- **Risk, reversible migration:** Optional adapter; no path rewrite until M0–M4 parity; retain old map; fail closed.
- **Initial status:** not_run; production/host proof pending.

## PE-002 — Shot registry and publish engine (P0)

- **Responsible roles:** 02 / 13; 10 review.
- **Bottleneck:** Human-readable records not yet a transactional publish contract.
- **Existing repository:** project-record template; work orders; ROLE_HANDOFF_MATRIX; director_gate.py.
- **Applicable research:** AYON immutable publish, Blender Studio shot outputs (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Add shot/task state, input closure, reservation and authoritative publish receipt; exact selected version and invalidation.
- **Compatibility / performance:** Single writer, atomic verification and no overwrite across hosts; keep existing record schema backward compatible; measure publish time.
- **Acceptance tests:** PE-002-A: concurrent writers, incomplete sequence, stale inputs, overwrite, absent/invalid review; PE-002-B: receiving role reopens approved duplicate publish and reverts selection.
- **Dependencies:** PE-001; #2; #13.
- **Risk, reversible migration:** Additive record projection, no mutation of prior version; restore previous selection; blocked partial output kept isolated.
- **Initial status:** not_run; production/host proof pending.

## PE-003 — Native-rate editorial interchange (P0)

- **Responsible roles:** 09 / 13.
- **Bottleneck:** Duration/timing rounded; transitions skipped; simple picture/song structure.
- **Existing repository:** timeline.py; checks.py; av.py; native Resolve project.
- **Applicable research:** OTIO rational time, media reference and Blackmagic guide (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Preserve exact rational clocks, ranges and instance identities; explicit unsupported/loss report; validate native duplicate round-trip.
- **Compatibility / performance:** Verify installed Resolve Free/OTIO; 24000/1001, 24,25,30000/1001,30,60; VFR explicitly handled/blocked; original audio untouched.
- **Acceptance tests:** PE-003-A: fractional rate, duplicated names, transition, gap, off-by-one, audio trim, unsafe/missing path; PE-003-B: duplicate native Resolve import/export/relink, timing/audio/picture parity.
- **Dependencies:** PE-001; #3; #5.
- **Risk, reversible migration:** Retain legacy simple-cut CLI and native projects; never flatten unsupported silently; no active edit rewrites.
- **Initial status:** not_run; production/host proof pending.

## PE-004 — Semantic asset catalog (P1)

- **Responsible roles:** 06 / 13.
- **Bottleneck:** Asset records exist but discovery across compatible/cleared packages is labor-intensive.
- **Existing repository:** asset template; source.py; asset acquisition policy.
- **Applicable research:** OpenAssetIO traits; Blender asset libraries (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Local disposable catalog/index with semantic tags, geometry/material and clearance filters, explainable matching.
- **Compatibility / performance:** Stdlib search/SQLite candidate; no external service, model installs or uploads; exact filters; p50/p95 latency and rebuild size.
- **Acceptance tests:** PE-004-A: curated query benchmark and zero unknown-rights admits as cleared; PE-004-B: authorized library reuse in two proofs, latency/precision@k/recall@k.
- **Dependencies:** PE-001; PE-002.
- **Risk, reversible migration:** Index derived only; rebuild/drop index without modifying assets; retain registry.
- **Initial status:** not_run; production/host proof pending.

## PE-005 — Blender/Fusion EXR interchange (P1)

- **Responsible roles:** 05 / 08 / 06.
- **Bottleneck:** Flattened/mismatched passes constrain physical integration.
- **Existing repository:** Production README; Fusion comps; effects; roles 05/08.
- **Applicable research:** OpenEXR technical intro; Blender render passes (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Formal channel/frame/alpha/color/depth/vector/camera packet and fallback mattes; coordinate #16.
- **Compatibility / performance:** Actual host Free-compatible import; native resolution/rate; scene-linear float or documented loss; compare numerical tolerance and motion.
- **Acceptance tests:** PE-005-A: synthetic sequence/channel/alpha/window/depth/vector negative controls; PE-005-B: Blender to real Fusion motion/camera/edge/color test with editable graph.
- **Dependencies:** PE-002; PE-003; #6; #16.
- **Risk, reversible migration:** Versioned test comp only; separate image sequences if multilayer/metadata unsupported; restore prior comp.
- **Initial status:** not_run; production/host proof pending.

## PE-006 — Versioned color pipeline (P1)

- **Responsible roles:** 12 / 08.
- **Bottleneck:** Unverified conversion between renderer, compositor and Resolve finishing.
- **Existing repository:** ANALOG_FILM_FINISHING; QUALITY_GATES; OCIO candidate.
- **Applicable research:** OCIO config/display semantics; ACEScg/ACEScct/AP0 (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Pin encoding/config/look/output transform identity; compare native workflow first, evaluate ACES/OCIO if available.
- **Compatibility / performance:** Installed host support verified; float scene values preserved; data passes excluded from color transform; native deliverable tags; measured chart tolerances.
- **Acceptance tests:** PE-006-A: linear ramp/gray/primaries/alpha/HDR, wrong transform twice, data-map negative; PE-006-B: same chart + native motion across actual apps, output tags and independent review.
- **Dependencies:** PE-005; #10.
- **Risk, reversible migration:** Preserve previous config and grade; test duplicate; do not change preferences or active project.
- **Initial status:** not_run; production/host proof pending.

## PE-007 — Reusable procedural component registry (P1)

- **Responsible roles:** 05 / 07 / 11.
- **Bottleneck:** One-off implementations depend on hardcoded settings; reuse evidence incomplete.
- **Existing repository:** effects/effects.json; effects implementations; existing skills and #16.
- **Applicable research:** Native Blender/Python procedural components and reproducible passes (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Catalog interface: bounded param schema, units, input/output versions, effects roles, seed/cache, fallback and qualification tier.
- **Compatibility / performance:** Existing native effects first; no arbitrary code from manifests; native FPS/res and Free compatibility; resource bounds.
- **Acceptance tests:** PE-007-A: invalid params/nonfinite/seed/cache invalidation and legacy regression; PE-007-B: in-motion reuse on two distinct approved proofs with no signature loss.
- **Dependencies:** PE-001; PE-002; PE-005; #9; #11; #16.
- **Risk, reversible migration:** Adapter to legacy CLI; no rewrite/remove earlier effect; pin version and revert.
- **Initial status:** not_run; production/host proof pending.

## PE-008 — On-set capture and metadata (P1)

- **Responsible roles:** 04 / 05.
- **Bottleneck:** Missing or inferred camera/lighting data undermines reconstruction.
- **Existing repository:** roles cinematographer/VFX supervisor; source/workspace media records.
- **Applicable research:** Camera geometry, clean plate, calibrated lighting and physical references (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Local capture checklist and sidecar manifest bound to source IDs, verified lens/time/exposure/scale, rights and uncertainty.
- **Compatibility / performance:** Authorized footage only; preserve camera card/sidecar structure; unknown values honest; no likeness/cloud intake without consent.
- **Acceptance tests:** PE-008-A: reject absent/mismatched metadata and unsupported capture mode; PE-008-B: authorized track/reprojection and edge/integration comparison with and without reference.
- **Dependencies:** PE-001; #7.
- **Risk, reversible migration:** Add manifest only; source stays immutable; fallback bounded 2.5D/manual approach if insufficient.
- **Initial status:** not_run; production/host proof pending.

## PE-009 — Cross-platform host inventory (P2)

- **Responsible roles:** 13.
- **Bottleneck:** Mac-oriented detection and unverified multi-device availability.
- **Existing repository:** studio.py; workspace storage; upstream catalog.
- **Applicable research:** Native host/device probes; Blender render backend concepts (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Read-only capability registry for OS/version/edition/runtime/GPU/backend/RSS/VRAM/disk and feature tests.
- **Compatibility / performance:** Mac/Windows, unsupported or unknown distinguished; no installing probing software; privacy-safe outputs.
- **Acceptance tests:** PE-009-A: mock Windows/macOS, absent tool, unknown VRAM/edition, unavailable drive; PE-009-B: actual authorized host report with observable installed capability.
- **Dependencies:** #4; PE-001.
- **Risk, reversible migration:** Optional probe adapter; preserve studio.py CLI; no preferences/OS changes.
- **Initial status:** not_run; production/host proof pending.

## PE-010 — Resumable isolated render jobs (P2)

- **Responsible roles:** 13 / 07.
- **Bottleneck:** Failed renders/changed settings can waste work or mix versions.
- **Existing repository:** StudioStudies generators; workspace Cache; deliver.py.
- **Applicable research:** Blender Studio render review and isolated jobs (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Frozen job identity, frame/chunk state, reserve staging destination, verify by hashes, retry exact same job and report invalidation.
- **Compatibility / performance:** Existing Blender/native tools only; no services; bounded CPU/RAM/VRAM/disk; restart safety and no overwrite; measure recovery.
- **Acceptance tests:** PE-010-A: interrupt, corrupt/missing frame, version mismatch, retry and collision; PE-010-B: authorized actual small native scene interrupted/resumed, all frames verified and motion checked.
- **Dependencies:** PE-001; PE-002; PE-005; PE-009.
- **Risk, reversible migration:** No active render replacement; isolated test job; rollback previous publish; remove only approved regenerable cache.
- **Initial status:** not_run; production/host proof pending.

## PE-011 — Render performance and memory research (P2)

- **Responsible roles:** 07 / 13; 10 review.
- **Bottleneck:** Unknown cost/quality profile; scaling without measurements.
- **Existing repository:** effects; Blender/C++ generators; benchmarking/evolution framework.
- **Applicable research:** Cycles sampling/adaptive denoise/persistent data; memory estimates (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Profile representative scenes; compare sampling, textures, bounces, render backend and caching; only optimize C/C++ on evidence.
- **Compatibility / performance:** Native resolution/unchanged source; finite resource budget; no promise GPU exists; record p50/p95, peak bytes and quality tolerances.
- **Acceptance tests:** PE-011-A: budget/cache key and out-of-bounds preflight fixtures; PE-011-B: frozen baseline vs one challenger across actual motion, speed and quality reviewed under #15.
- **Dependencies:** PE-009; PE-010; #15; #16.
- **Risk, reversible migration:** One variable at a time; keep champion/settings; revert if quality worse.
- **Initial status:** not_run; production/host proof pending.

## PE-012 — Distributed render feasibility (P2)

- **Responsible roles:** 13.
- **Bottleneck:** Unverified benefit/cross-host parity; drive is not a shared render service.
- **Existing repository:** Flamenco candidate; media-drive path mapping.
- **Applicable research:** Flamenco local shared storage, worker mapping and isolation (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Design local-only frozen job snapshot and scheduler; estimate transfer, isolation, hardware, security; prototype only if separately authorized.
- **Compatibility / performance:** Same approved app/build/addons, compatible paths, network/permissions explicit; no service/network changes; actual end-to-end throughput incl. staging.
- **Acceptance tests:** PE-012-A: synthetic worker/version/path/failure scheduling checks; PE-012-B: approved actual one-vs-two worker test, pixel tolerance, storage and security evidence.
- **Dependencies:** PE-009; PE-010; PE-011.
- **Risk, reversible migration:** Defer if no authorization or gain; local rendering remains supported; remove no existing settings.
- **Initial status:** not_run; production/host proof pending.

## PE-013 — Archive and restoration qualification (P2)

- **Responsible roles:** 13; 10 review.
- **Bottleneck:** Git does not protect private media; real restore not established.
- **Existing repository:** workspace M0–M6; deliver.py; checks.py; project records.
- **Applicable research:** Immutable dependency/publish architecture and production restore discipline (sources linked in [architecture](ARCHITECTURE.md), [interoperability](INTEROPERABILITY.md) and [performance](PERFORMANCE_AND_RECOVERY.md)).
- **Proposed implementation:** Package approved exact dependencies/project/comp/grade/output/evidence and restore procedure; verify copy, clean reopen and representative rerender.
- **Compatibility / performance:** Separate authorized backup/restore target, no media uploads/deletes; exact source audio, native frames/config; measured restore time.
- **Acceptance tests:** PE-013-A: synthetic missing/hash mismatch/path conflicts/stale permission and receipt validation; PE-013-B: independent authorized duplicate restore, relink/reopen/rerender and native audiovisual parity.
- **Dependencies:** PE-001; PE-002; PE-003; PE-005; PE-006; #14.
- **Risk, reversible migration:** Keep existing original/archive, use isolated restore; no retire/delete until separately approved M6.
- **Initial status:** not_run; production/host proof pending.

## Issue closure
Link exact implementation commit, affected files, case IDs, negative controls, actual execution status, version/timebase/source/artifact scope, observed results with units/tolerances, independent review or blocker, and reversible fallback. No production work, dependency installation, app settings, file migration, networking, services, purchases, or release outside approved scope. Use existing #1 acceptance policy and #15 independent challenger/holdout; no marks added to exam for a synthetic fixture. Public evidence sanitized; real media and hashes stay local. No double ownership: coordinate work already tracked in related CI issues.

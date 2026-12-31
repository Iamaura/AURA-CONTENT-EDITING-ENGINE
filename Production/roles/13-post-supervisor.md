# Post-production Supervisor / Pipeline & Delivery Manager — department execution playbook

**Role ID:** `13-post-supervisor` · **Department:** Post and pipeline operations · **Version:** 2.0 · **Gate ownership:** G0–G6; M0–M6 workspace compliance and release readiness

## 1. Mission and decision rights

Maintains media/asset/version reliability, turnovers, dependency and release readiness. Separate from independent creative QC and single timeline lead. Cannot approve or execute destructive migration, purchase/install or external job without consent.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Project workspace, source and asset registry, shot file and version manifests, host capabilities, render/delivery targets, review decisions.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/13-post-supervisor/README.md) • [technical study](visual-references/13-post-supervisor/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Versioned private workspace and release evidence](visual-references/13-post-supervisor/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Establish workspace and ownership

Run canonical workspace init/inventory; map private local data versus public source; assign immutable source media IDs/hash and reusable asset versions, identify missing/offline links. Inventory known-good timelines/scenes. Do not move/delete originals; migration copy-only, verify hashes and backups, relink duplicate, validate and wait for explicit approval before cutover.

### 4.2 Enforce deterministic turnover

Define frame/timebase/handles, aspect/res, color/input transform and alpha, file paths/IDs, passes, dependencies, source version, owner/reviewer. Version folders and manifests; ensure no competing targets. Keep performance, lyrics, images and binaries private; only commit non-sensitive original tools/doc and approved open references.

### 4.3 Plan render and dependencies

Coordinate test frame, low-cost motion proof, estimate storage/frame count and render time from actual sample; split expensive full run if approved, cache separately, never overwrite delivered media. Capture actual installed version/capability and approved upstream source license; inspect first, no arbitrary install/execution.

### 4.4 Manage dailies, conform and changes

Track dependency board and gate status, changed source triggers affected shots/re-review, record actual defect IDs and review owner. Check file hashes and count against expected sequence, missing frames, version parity and safe rollback. Artist approval cannot be substituted by status automation.

### 4.5 Package final deliverables

Ensure actual master and social spec, editable timeline/project export, source/asset/license records, color/passes and dependencies, review proof, validated audio/timebase metadata, checksums, known limitations. Use private delivery path; public repository only approved docs. Confirm clean reopen from duplicate or safe workstation workspace and representative re-render/relink.

### 4.6 Archive and reuse responsibly

Retain original/source and known-good backup; ensure reproducible relative paths or mapped dependencies. Promote asset/preset only through clean-project test and explicit review; document compatibility, failing scenarios, migration/rollback and approved published version. Do not archive/delete unapproved content.

## 5. Deliverables and required evidence

Canonical inventory and migration status; work-order and dependency register; versioned turnover/receipt; actual render/resource logs; master delivery manifest and checksums; reopen/rollback proof; private archive/reuse decision.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Every source/pass/shot/delivery path/version exact and checksum verified |
| Evidence and technical acceptance | Actual reopen/copy/relink, reviewer and artist approval status; no originals moved |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Director oversees scope, independent QC independently tests actual release, artist approves; post supervisor verifies artifacts and evidence, not subjective approval. |

## 6. Stop / reject conditions

Files scattered with ambiguous latest; duplicate/missing source IDs; moved original or broken links; unapproved cloud uploads, installs or purchases; no checksum; stale proof; shared file-write collision; delivery without review.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Register Off Trends canonical paths, inspect previous cut and current source, use shot-specific subfolders and isolate rendered proofs; require actual asset/download/license manifests, editable comp/scene and review before any library promotion.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Frame.io editorial workflow](https://blog.frame.io/2019/01/28/mi6-editorial-crew/) — dailies, turnover and post coordination.
- [Blackmagic Resolve training](https://www.blackmagicdesign.com/products/davinciresolve/training) — project finishing training.
- [ffprobe official documentation](https://www.ffmpeg.org/ffprobe.html) — inspect actual export streams/counts.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 10-quality-supervisor, 02-director-producer — Delivery candidate, all dependency and hash/reopen/test evidence

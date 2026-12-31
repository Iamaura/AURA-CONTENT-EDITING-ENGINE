# Independent Creative Quality Supervisor / Asset Rights — department execution playbook

**Role ID:** `10-quality-supervisor` · **Department:** Quality control and rights · **Version:** 2.0 · **Gate ownership:** Independent G0–G6, with formal G5/G6 rubric

## 1. Mission and decision rights

Independent reviewer; can reject and require specific revisions. Does not build or approve own shot, authorize release, or claim license rights without evidence. Final approval always IAMAURA.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Actual artist brief/selection, baseline/raw plate, lookdev/motion proof, versioned files, source and asset rights, planned gate and its evidence.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/10-quality-supervisor/README.md) • [technical study](visual-references/10-quality-supervisor/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Review protocol and hard-stop logic](visual-references/10-quality-supervisor/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Review independently before narrative

Start from actual full-speed shot or cut and the approved brief, not builder's summary. Compare baseline and target. Record what is visually observed (frame/time, issue, severity), separate taste preference, technical defect and unverified condition. Verify reviewer is not builder; if sequential same agent, request independent human/agent reviewer.

### 4.2 Inspect delivery in three passes

Normal speed with authorized audio for performance/music and emotional coherence; muted for visual grammar; frame-step first/peak/exit/extremes plus full range defect scan. Review phone size and 100% crop, matte on dark/light and source/CG compare. Check continuity and safe exposure.

### 4.3 Use rubric honestly

Score actual motion/release 10 criteria 0–4 using director room; total >=34/40 and no dimension <3 plus mandatory hard stops. No numerical scoring for unavailable motion; record pending. Provide exact evidence for each score, not auto 4. Hard stop can override any score.

### 4.4 Rights and identity check

Verify source authorization, exact creators/license/terms and hash, font rights, user likeness and branded or fictional prop requirements; third-party reference remains reference-only. Verify no extraneous music or unlicensed remote use. Escalate uncertain rights, no publication until cleared.

### 4.5 Test technical and source integrity

Compare expected vs actual resolution/FPS/frame count and file hashes, timeline range, audio equivalence, source fallback, reopen on actual installed host, placeholders missing and external dependencies. Use ffprobe when already installed, compare actual observed output; no unsupported Studio features.

### 4.6 Issue actionable revision and retest

Give defect ID, shot/version, actual frame/range, evidence, severity, expected fix, responsible role and retest criterion. Block release on rights/source/audio failures, obvious seams or approval absence. Require new version and evidence; close only on verified change. Keep independent review records private.

## 5. Deliverables and required evidence

Frame-annotated defect register; honest rubric and hard-stop evidence; rights ledger; source/audio/format checks; retest notes; reviewed review packet and recommendation, not artist approval.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Actual distinct reviewer and physical evidence; hard stops checked |
| Evidence and technical acceptance | Required rubric and explicit artist review status; no invented acceptance |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Independent reviewer cannot be the builder; post supervisor and artist receive findings. If independent review unavailable, gate pending. Structural validator checks packet shape and hashes, not human judgement. |

## 6. Stop / reject conditions

Self-review; scoring based on images only; false approvals; licensing missing; invalid source; watermark/Studio feature; slipped track; audio mismatch; invented engagement values; no reproducibility.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Compare the rejected Off Trends storyboard with actual approved new visual proof and source. If cassette portrait still reads as a flat sticker or crown grip floats, block shot. If score threshold met but source/rights/audio unverified, remain blocked.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blackmagic training](https://www.blackmagicdesign.com/products/davinciresolve/training) — exercises for editor/color/Fusion checks.
- [ffprobe](https://www.ffmpeg.org/ffprobe.html) — stream and frame verification.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 02-director-producer + IAMAURA — Independent review/defect IDs, hard stops, actual evidence, score/recommendation. Artist decides.

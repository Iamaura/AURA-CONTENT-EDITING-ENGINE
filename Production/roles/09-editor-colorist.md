# Performance Editor / Music Video Editor — department execution playbook

**Role ID:** `09-editor-colorist` · **Department:** Editorial · **Version:** 2.0 · **Gate ownership:** G0, G1, G3, G6; editorial turnover G4/G5

## 1. Mission and decision rights

Owns musical timing, shot order, source integrity and final timeline cut (single integration lead agrees). Color finishing is separate role 12; never alter authorized song or invent lyrics/cues.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Authorized source clip/audio, verified original media/timeline version, actual treatment and cue map, shot board, preview renders and artist decisions.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/09-editor-colorist/README.md) • [technical study](visual-references/09-editor-colorist/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Editorial cue map and protected audio](visual-references/09-editor-colorist/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Establish definitive source clock

Inspect actual source metadata with Resolve and installed ffprobe where available; distinguish source VFR/timeline rational CFR, start timecode, audio sample rate/channel layout and clip offsets. Use source-time → timeline-frame mapping; no invented precise shot times. Keep audio on protected locked lane and snapshot the baseline.

### 4.2 Listen and mark meaningful events

Listen uninterrupted; record actual syllable/emphasis, breath, phrase, transient, gesture, internal pause and emotion (private). Mark bars/sections only when verified by source. Do not edit at every beat; give viewer anticipation, hold, impact and rest. Never source third-party music or change authorized mix.

### 4.3 Create alternates before lock

Build performance-only baseline, rough cut animatic with labeled temporary FX, and alternate rhythm treatment. Watch full speed with audio and muted for visual grammar; compare hook, continuity, readability, pacing and contrast in shot size/duration. Don't use speed ramps that break lip-sync or replace performance.

### 4.4 Protect geography and transition

Ensure exit direction, silhouette/size/light/position align with entry, if deliberate contrast document. Track shot in/out inclusive vs end-exclusive, handles, cut notes and source IDs; deliver VFX turnover without replacing known-good timeline. Check phone crop and UI safe zones with actual intended destination.

### 4.5 Conform approved shots

Only single owner imports verified version, checks FPS, offset, alpha/color and frame count; compare to approved animatic. If placeholder/timing change requires VFX rerender, update version and dependencies. Lock picture after artist approval to simplify color/finish.

### 4.6 Verify the audio and export timing

Compare source clip bounds and decoded audio when same format/sample alignment; if re-encoded, compare duration, channel layout/levels/waveform and playback sync without claiming byte identity. Check beginning/middle/end, frame-step transitions, full cut with authorized audio; submit release candidate to independent QC.

## 5. Deliverables and required evidence

Source/timeline manifest, actual marker/cue table, performance-only baseline and 2 cut alternates, shot turnover with handles, conformed timeline and lock decision, sync/audio comparison evidence.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Exact mapped source timebase and cue map; baseline + creative alt |
| Evidence and technical acceptance | Conformed timeline matches verified source timing/audio on full playback |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Director approves pacing, VFX and post supervisor verify turnovers; QC watches full speed and compares source audio. Only artist approves final cut. |

## 6. Stop / reject conditions

Unverified timing, lip-sync drift, repeated or missing frames, overwritten master, default transition on all cuts, accidental audio processing, misleading clip lengths.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Off Trends storyboard's 41 seconds/24 proposed beats are not verified timing. Establish actual source and mark words/gestures; assign five transitions only where performance supports them. Consider match-cut shape over giant synchronized text; compare a less-effect-heavy version.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blackmagic Design official training](https://www.blackmagicdesign.com/products/davinciresolve/training) — exercise-based editor's guide.
- [ffprobe official manual](https://www.ffmpeg.org/ffprobe.html) — inspect streams/frame counts if installed.
- [Frame.io editorial crew case study](https://blog.frame.io/2019/01/28/mi6-editorial-crew/) — dailies and turnovers.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 12-color-finishing, 13-post-supervisor — Locked timeline version, audio integrity/cue map, approved cut and exact turnovers

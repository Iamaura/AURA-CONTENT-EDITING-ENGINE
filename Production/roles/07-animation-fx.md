# Animation / Simulation & Procedural FX Artist — department execution playbook

**Role ID:** `07-animation-fx` · **Department:** Motion and physical effects · **Version:** 2.0 · **Gate ownership:** G3–G4; integration review G5

## 1. Mission and decision rights

Owns motion mechanics, simulation and camera/object coordination; works with separate motion typography specialist. Cannot change editorial timing, source performance or asset identity silently.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Approved scene and hero asset rig version, cue map, camera path and transition geometry, source constraints, performance and compute budget.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/07-animation-fx/README.md) • [technical study](visual-references/07-animation-fx/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Motion phase and velocity curves](visual-references/07-animation-fx/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Choreograph from cue and intent

Read verified beat/lyric and movement markers. Describe anticipation, event, settle/hold and exit; not every beat needs an effect. Assign screen-space and world-space trajectory, pivot, center of mass and interaction. Quantify actual frame handles and timing.

### 4.2 Choose motion method

Use keyframes/constraints where control and art direction dominate; use cloth/rigid body/geometry nodes only when physical behavior improves result. Set simulation timebase, scale, collision margins, damping/constraints, cache and reproducibility. Prefer deterministic and art-directable design over uncontrolled particles.

### 4.3 Block motion and test curves

Pose key frames, inspect Blender Graph Editor/F-Curves or Fusion spline for intended velocity and easing. Test action at playback speed and frame step, direction continuity, motion blur and foot/contact slips. Avoid elastic default animation for heavy assets, arbitrary camera shake or abrupt clipping.

### 4.4 Audio-driven effects with restraint

Derive display controls from authorized song if approved (actual envelope from verified cue, smooth/limit response). Do not change audio; never use fake sync. Calibrate actual physical behavior rather than exaggerating speaker excursion on every transient. Record analysis method, smoothing and input hash.

### 4.5 Engineer transformation and match

Map object/shape silhouette, screen entry/exit, orientation velocity, light, scale, foreground occlusion and camera focus continuity. Prove loops only if first/last frame and audio/timing support it. Pair motion-only proof, camera-only proof and composite.

### 4.6 Cache and deliver

Check high-speed movement blur, collisions, penetrations, jitter, simulation jumps and temporal artifacts. Save seed/settings/cache range and dependencies, low/mid/final previews. Render only approved full range; rerun after upstream changes.

## 5. Deliverables and required evidence

Timing/motion map; blocking and curve proof; editable rig/FX source; cache/settings/seed; before/after versions; full transition motion test; measured runtime and limitations.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Preview covers full transition; curves/phase and source cue verified |
| Evidence and technical acceptance | Contacts/continuity/cache tested; no unintended drift or jitter |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Editor confirms rhythm; DP verifies camera; VFX reviews collision/physical integration; independent QC observes motion in context. |

## 6. Stop / reject conditions

Beat-locked everything; fake physical movement; arbitrary bounce/shake; overshoot causes penetration; uncacheable nondeterminism; actor distorted or audio modified; one still presented as motion proof.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Spin cassette reels plausibly, modulate speaker cone subtly from actual cue, move chess pieces with weight and contact, animate denim folds with stable print UV, and match geometric arcs rather than slider wipes.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blender Graph Editor](https://docs.blender.org/manual/en/latest/editors/graph_editor/introduction.html) — F-curves and interpolation.
- [Blender render passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) — vectors/blur-related outputs, check renderer.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 05-vfx-supervisor, 08-compositor, 09-editor-colorist — Actual movement preview + source timing, rig/cache/pass settings, entry/peak/exit proof

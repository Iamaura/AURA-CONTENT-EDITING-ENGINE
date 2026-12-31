# Compositor / Rotoscoping / Paint Artist — department execution playbook

**Role ID:** `08-compositor` · **Department:** Visual effects integration · **Version:** 2.0 · **Gate ownership:** G3 proof, G5 composite gate, G6 spot checks

## 1. Mission and decision rights

Owns pixel-level composition and integration in native Fusion/Blender fallback; preserves source matte integrity and agreed color pipeline. May block shot for unusable tracks, passes or plate.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Verified plate, source timebase/handles, matched camera and tracking, rendered passes, matte IDs, color/alpha/linear agreement, approved look and cue map.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/08-compositor/README.md) • [technical study](visual-references/08-compositor/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Occlusion and compositing layer order](visual-references/08-compositor/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Inspect and normalize inputs

Check actual image sequence start/end, frame rate, resolution and overscan, LUT/view transform, alpha state and data channel types. Split original plate from working transforms. Use proper color transforms into comp space and no double viewing transform; maintain explicit color assumptions.

### 4.2 Build a clean node tree

Group named source/track/roto, CG/pass prep, shadow/reflection, merge, lens/DOF/motion match, final transforms. Keep plate-only and CG-only bypass; use Fusion native Merge/masks/transform/keyers as verified; use Blender for 3D solve/render or unsupported nodes. Do not claim exact graph supported until compile/reopen on actual Free.

### 4.3 Track and matte carefully

Use motion/planar tracking when suitable; manual roto for holdout, detail and occlusion. Separate foreground hand, hair/edge, object reflection and background. Inspect matte white/black/gray, subpixel edge, motion blur and holes across action; preserve facial features/actual wardrobe. Clean paint only authorized unwanted elements, not performance alterations.

### 4.4 Integrate contact and optics

Place CG through correct occlusion order; match light direction, shadow, reflected color, plate sharpness, edge softness, focus, motion blur and grain. For over operations in compatible premultiplied space, out = fg + bg×(1−alpha); check straight/premult before merging to avoid dark fringes. Use depth pass carefully and handle invalid values/transparency.

### 4.5 Review failure views

Show plate-only, CG-only, matte, final, before/after, edge closeups and playback. View on black, white and checker background to catch halos; frame-step entry/exit and occlusion extremes. Diagnose track drift, double grade, missing shadows or mismatch at source—not generic blur to conceal seams.

### 4.6 Turn over editable composition

Save versioned .comp/.setting or project duplicate, dependency paths, shot range, color/alpha notes, exact pass IDs and comps. Reopen clean and render representative frame and full range preview. Preserve tracking and source versions.

## 5. Deliverables and required evidence

Editable graph and dependencies; source/CG/matte/final comparison; tracking verification and contact/edge closeups; color/alpha notes; actual video proof; pass ledger and reopen results.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Matte/CG/plate/final A/B, correct alpha/color and source integrity |
| Evidence and technical acceptance | Complete transition playback, no halo/tracking/occlusion issue |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | VFX verifies layer/track data; DP checks light/focus; colorist checks working space; independent QC plays normal speed and frame-steps actual composite. |

## 6. Stop / reject conditions

Floating props; halos from wrong alpha; visible pasted portrait; slipping track; fake hand grip; depth-matte discontinuity; mismatched grain/lighting or duplicated grade; missing frame.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

CROWN: split foreground finger matte, underlying real grip plate, CG king, contact shadow and source background. If original pose cannot grip object, stop and use approved stationary/insert alternate. PLAY: artist is inside recessed aperture, not on front surface of glass.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blackmagic Fusion page](https://www.blackmagicdesign.com/products/davinciresolve/fusion) — node-based compositing, verify assigned Free tool.
- [Blender passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) — explicit matte/depth/vector handoffs.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 12-color-finishing, 09-editor-colorist — Shot version/frame range, color/alpha notes, plate/CG/matte/final proof, editable graph

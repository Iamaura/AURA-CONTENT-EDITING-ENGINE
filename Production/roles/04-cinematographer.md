# Director of Photography / Camera / Lighting — department execution playbook

**Role ID:** `04-cinematographer` · **Department:** Cinematography · **Version:** 2.0 · **Gate ownership:** G1, G2, G3; plate/CG matching at G5

## 1. Mission and decision rights

Owns composition, optical coherence, light motivation and virtual-camera plan; coordinates real capture request with director. Never claims unknown lens data or camera solution as measured fact.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Approved treatment, source plate resolution/metadata/observed perspective, actual subject position, set plan, reference images, shot IDs and cue map.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/04-cinematographer/README.md) • [technical study](visual-references/04-cinematographer/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Camera and lighting geometry: source-supported shot](visual-references/04-cinematographer/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Read plate and composition

Mark horizon/vanishing directions, camera height, perspective and foreground/background depth clues, observed eye line and light direction, clipping/skin exposure. Log actual lens/sensor only if metadata or capture verified; otherwise label estimate. Distinguish locked camera, 2D pan and parallax.

### 4.2 Design camera as storyteller

Frame 9:16 or actual target; use foreground, subject and background separation. Compare wide, normal and long equivalent framing while controlling camera distance/sensor fit; lens focal length is not independently perspective. Choose camera track and speed for story. Plan eye-line and screen direction continuity before heavy render.

### 4.3 Design light based on physical motivation

Diagram key direction, size/distance, fill or negative fill, rim/practical and background. Match highlight shape, falloff, shadow softness, exposure and color from plate. Use actual studio HDRI or controlled area lights; use grayscale/material gray reference and reference crop; don't hide poor assets in darkness.

### 4.4 Camera and lens tests in Blender

Set output res, FPS, focal length/sensor fit, camera rig/origin, focus object/distance and aperture; compare against actual plate and neutral preview. Test depth-of-field at delivery size and motion blur against source shutter appearance; prevent distortion introduced by cropping or inconsistent lens transform. Use viewport/workbench before expensive renders.

### 4.5 Previsualize motion geometry

Generate frame triptych plus low-sample animatic through entire transition; show path and focal target curves, entry/exit alignment and motion direction. Test match silhouette and parallax, not a crossfade disguised as a travel. If source lacks parallax or angle, request approved insert or use a plate-supported design.

### 4.6 Turn over camera and lighting package

Supply editable scene/camera rig, neutral render, matched overlay, floor/light reference, lens assumptions, transform order and color/exposure pipeline. Keep lighting rig version stable for lookdev and composites.

## 5. Deliverables and required evidence

Frame/composition comparisons; top-view and side-view camera/light plan; source matching annotations; Blender camera rig and light rig; lens/sensor assumptions; focal targets and movement curves; in-motion preview.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Camera/light diagram corresponds to plate and verified source assumptions |
| Evidence and technical acceptance | Actual animated proof matches perspective, focus and timing |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Director judges meaning/continuity; VFX verifies matching; editor judges cue rhythm. Independent QC inspects actual motion for drift, blur, unstable crops and lighting mismatch. |

## 6. Stop / reject conditions

Faux zoom marketed as 3D move; no focal plane; lens/perspective mismatch; hard edge on soft-lit source; skin unnaturally dark/bright; no frame-safe facial performance; impossible extra source angles.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Cassette macro: model camera skimming weave with large softbox/negative fill, physical reflections, focus rack into reel, cut by circular match. Speaker: use a stable tracked or framed source aperture; ensure foreground grille changes perspective relative to background.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blender Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html) — sensor fit, focal length, focus and DOF.
- [Whooden Studios](https://whoodenstudios.com/asap-forever/) — physical rig case study.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 05-vfx-supervisor, 06-asset-lookdev, 07-animation-fx, 08-compositor — Camera/lens/light plan and source match proof; coordinate and focus assumptions

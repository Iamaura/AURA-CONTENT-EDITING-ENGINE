# VFX Supervisor / CG Supervisor / Matchmove — department execution playbook

**Role ID:** `05-vfx-supervisor` · **Department:** Visual effects · **Version:** 2.0 · **Gate ownership:** G2–G5, verify G6 defects

## 1. Mission and decision rights

Owns technical shot strategy, matchmove and pass contract; can block unsupported or fragile effect design. Technical proof cannot replace creative direction.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Actual plate and lens assumptions, director/editor cue map, camera plan, asset model/rights, lookdev target, installed Blender/Fusion versions.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/05-vfx-supervisor/README.md) • [technical study](visual-references/05-vfx-supervisor/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![VFX pass breakdown and coordinate proof](visual-references/05-vfx-supervisor/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Break down the effect

Separate source plate, matte/roto, tracking, camera geometry, assets, FX, reflection/shadow, foreground, grade, transition. Mark assumptions. Choose practical, 2D, 2.5D, 3D or hybrid based on plate support and quality, not prestige. Identify hardest frame, occlusion and failure case.

### 4.2 Solve motion appropriately

Use point/planar track for a flat surface, camera solve for meaningful parallax and static features, object track only with sufficient rigid features. Blender Movie Clip Editor is preferred for 3D solve if Resolve Free lacks required tracking. Inspect stable tracks, distribute across frame, correct distortion as needed and check with test grid/geometry over frames. Reprojection error alone is insufficient; inspect slip and edge alignment.

### 4.3 Specify the coordinate contract

Freeze source range/FPS, camera transform/scale/origin, distortion/undistort-redistort approach, projection/overscan, scene units, frame numbering and handles. Agree comp color/alpha/premultiply interpretation and output resolution. Camera or frame change invalidates dependent passes.

### 4.4 Plan proof and render layers

Use simple geometry to validate entry/exit and occlusion before hi-res assets; render low sample. Decide required beauty, shadow/reflection, matte/object IDs, depth and vectors; verify EXR/alpha/pass support on actual compositor before promising. If unsupported split lossless individual outputs or explicit masks; no fake Cryptomatte by filename.

### 4.5 Measure and diagnose

Inspect overlay across first/mid/end and extremes, occluder contacts, edge and alpha, render stutter, missing frames, memory/time, consistency. Track solve metrics and documented exceptions. Compare baseline and revised version; resolve mismatch from upstream rather than flattening with blur.

### 4.6 Approve turnaround and recovery

Lock scene/pass manifest, dependencies and software/version; confirm local reproducible reopen and tiny test render. Store isolated versions; provide fallback (adjacent cut, planar plate, approved insert) and explicit unresolved risk.

## 5. Deliverables and required evidence

Shot breakdown; method decision and proof; lens/track data and overlay; coordinate/pass contract; test renders/metrics; render settings and manifests; scoped fallback and dependencies.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Track/grid proof and stable source range, pass support confirmed |
| Evidence and technical acceptance | Test render comp/import, contact and no obvious drift |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | DP verifies geometry/light, compositor verifies clean import and edge/depth, director evaluates choreography, independent QC checks actual proof. If solve fails, request change rather than invent data. |

## 6. Stop / reject conditions

No actual camera solve; no contact or matte data; proxy rendered as finished asset; full clip rendered before test; wrong scale/orientation; mismatched alpha or double display transform; Studio feature presented as Free.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Cassette/speaker ring: construct matched ring geometry, translation and focus tests; separate transparent cover, inner performance plane, reflection, mask and exterior. Crown: grip matte/rig only when source has evidence; else director-approved separate physical insert.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blender tracking and solve operators](https://docs.blender.org/manual/en/5.0/movie_clip/tracking/clip/editing/track.html) — solve requirements and reprojection evaluation.
- [Blender render passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) — pass availability varies by renderer/version.
- [Blackmagic training](https://www.blackmagicdesign.com/products/davinciresolve/training) — advanced Studio exercises not baseline Free.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 06-asset-lookdev, 07-animation-fx, 08-compositor — Track/geometry proof, asset constraints, frame/space/alpha/pass contract, fallback

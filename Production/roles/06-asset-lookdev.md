# 3D Modeler / Texture / Look Development Artist — department execution playbook

**Role ID:** `06-asset-lookdev` · **Department:** CG asset creation · **Version:** 2.0 · **Gate ownership:** G2, G4; asset reapproval after breaking changes

## 1. Mission and decision rights

Builds original reusable geometry, materials and rigs that satisfy art and VFX brief; may acquire eligible free assets under policy. Does not release asset or move approved originals.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Asset ID, physical refs, world bible, camera distances, animation needs, rig/pass contracts, license and storage policy.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/06-asset-lookdev/README.md) • [technical study](visual-references/06-asset-lookdev/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Physically based materials and model preparation](visual-references/06-asset-lookdev/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Inspect before modeling

Open actual reference photos and verified downloadable assets. Compare geometry/material maps, topology, physical scale and needed moving parts; prefer cleared existing production-quality base when useful. If custom modeling, use generic original shape from construction principles and no copied branding.

### 4.2 Block silhouette and construction

Set Blender scene units; annotate measured or estimated dimensions, key offsets and thickness. Model correct body, seams, cavities and functional pieces. Use plausible bevel radius and smoothing; separate animated reel/cone/cloth/king and optical glass; ensure origin and rig axes serve animator.

### 4.3 Build texture/material pipeline

Use UVs, texel density and real-scale coordinates. Connect base color as color data; roughness, metallic, normal and height/displacement as non-color data where the format requires. Ensure normal orientation, varying roughness, micro-bevels, subtle coherent imperfections; differentiate conductor/dielectric and actual thickness/transmission. Use physically plausible materials and neutral test light.

### 4.4 Test at real shot scale

Check neutral studio, intended scene, 3-angle turntable plus macro crop (100% delivery pixels) and silhouette comparison. Inspect seams, UV stretching, jaggies, reflection aliasing, normal inversion, texture repeat, over-beveled cartoon form and displacement artifacts. Compare hero prop and background simplified variants.

### 4.5 Package an animator-ready asset

Name objects/materials and IDs, clean transforms intentionally, define pivots, rigs/shape keys, moving ranges, geometry/LOD policy, texture/material version. Retain source license and hash, no linked absolute missing files; pack or use documented relative links; test re-open from known working directory.

### 4.6 Collaborate and promote only after proof

Supply motion/lighting proof together with DP and animator. Archive variants and prove reuse in separate clean shot scene before promoting to Private/Library/Published. Never overwrite approved asset without separate version.

## 5. Deliverables and required evidence

Asset brief and license receipt; editable .blend; textures map manifest; neutral and shot-lit turntable/crop; material node/UV diagrams; rigs/pivots; render tests and reopen proof; reusable asset version if approved.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Actual three-view neutral and scene-lit lookdev, material macro crop |
| Evidence and technical acceptance | Motion/rig tested and saved; reopen exact asset without missing textures |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Art director verifies actual physical evidence; VFX checks scale/passes; animator checks motion controls; independent QC assesses in-shot integration. |

## 6. Stop / reject conditions

Single roughness everywhere; floating contact; plastic metal; huge scratches; arbitrary density; no actual front/detail comparison; missing resource; no moving parts pivot; branded design or counterfeit currency.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Inspect Poly Haven cassette/chess candidates and denim maps; verify actual geometry. Build spinner/reel and layered glass, correct cone/surround, marble chess pieces, and fabric UV following folds. Compare with actual photos; do not convert reference photo into an online texture without clearance.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blender Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) — material models; verify installed version.
- [Poly Haven license](https://polyhaven.com/license) — retain acquisition receipt.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 07-animation-fx, 04-cinematographer, 05-vfx-supervisor — Reopen-tested asset/scenes, rig pivots, map/UV/scale manifest, lookdev proof, sources and rights

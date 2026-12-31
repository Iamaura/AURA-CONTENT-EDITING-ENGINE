# Colorist / Online Finishing Artist — department execution playbook

**Role ID:** `12-color-finishing` · **Department:** Color and finishing · **Version:** 2.0 · **Gate ownership:** G2 lookdev guidance, G5 match, G6 finishing

## 1. Mission and decision rights

Owns coherent color-managed finishing and approved delivery look. Does not silently retime/crop/reframe source, change audio, or apply look twice. Owns color decisions with director; timeline merge remains designated lead.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Locked approved cut/version, source camera/grade metadata or labeled unknown, CG color/pass manifest, approved look refs, output/platform and review spec.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/12-color-finishing/README.md) • [technical study](visual-references/12-color-finishing/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Color pipeline and shot matching without double transforms](visual-references/12-color-finishing/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Establish color pipeline

Inspect camera media tagging/actual source, working space, input transform and output display requirements; explicitly distinguish scene-linear comp/render from display-referred preview. Use chosen Resolve managed workflow or manual transforms consistently, not both without plan; validate Blender scene/render view handling before import. Record unknowns, no arbitrary LUT as repair.

### 4.2 Balance before look

Compare shots on waveform, RGB parade and vectorscope when supported; adjust exposure, neutral balance and contrast with skin/mids and highlights intact. Use artist's actual complexion/wardrobe; real objects retain plausible materials. Check hue separation and clipped channels, not automatic 'cinematic teal orange'.

### 4.3 Match CG/mixed plates

Use shared reference frame, plate-only/CG/final and global transforms; inspect shadow level, specular rolloff, skin and local contrast. Avoid grading ID masks/depth as color; fix mismatch in comp or lookdev if necessary. Apply output transform once, grain/texture once; intent and ordering documented.

### 4.4 Build sequence look and rest

Develop a look bible with keyframes and neutral alternative, shot groups for world palette, coherent transition contrast. Confirm dark/macro legibility on phone and intended display; avoid crushing blacks, clipping lights, excessive saturation and synthetic skin. Check contrast with captions and safe area.

### 4.5 Online finish and encode

Confirm conformed master exact duration, resolution/FPS, codec and bit depth supported on installed Free host; use project-specific target and color metadata. Verify media is full quality not proxies, titles sharp, no watermark/double grain; use separate versioned master/social output. Preserve authorized audio as editor dictates.

### 4.6 Review and maintain

Compare export against timeline, waveform/scopes and normal-speed viewing on calibrated/known display if available (state conditions); verify metadata, color tags and re-open. Keep grade editable and output transform details so next operator can reproduce. Record actual limitations of monitoring.

## 5. Deliverables and required evidence

Color flow diagram and input assumptions; neutral/approved look stills; shot match notes/scopes; editable grades; master/social render specs; conform/export comparisons; version/metadata and reopen evidence.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Input/output transform and scopes documented; neutral vs look comparison |
| Evidence and technical acceptance | Shot coherence and master encode reviewed on actual host, no double grade |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | DP reviews light intent, compositor reviews CG match, creative director and IAMAURA approve look; independent QC verifies export/duration/audio and visual integrity. |

## 6. Stop / reject conditions

Unknown source transform assumed; double view transform/LUT; crushed blacks and over-sharpening; skin hue contamination; over-processed AI look; missing tag; social proxy used as master; Studio-only noise reduction required.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

Preserve natural performance complexion; distinguish indigo denim, warm acoustic metal and neutral ivory/marble with shared contrast/reference white. Match source lighting before applying sequence look. Compare neutral vs one motivated look and verify actual inter-shot transitions.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Blackmagic official training](https://www.blackmagicdesign.com/products/davinciresolve/training) — Colorist's Guide, official project exercises.
- [Blackmagic Resolve Studio comparison](https://www.blackmagicdesign.com/products/davinciresolve/studio) — advanced NR/AI and other restrictions; verify Free locally.
- [Blender color management](https://docs.blender.org/manual/en/5.0/render/color_management/displays_views.html) — version-specific view/display transforms.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 13-post-supervisor, 10-quality-supervisor — Grade/version/color pipeline, comparison and master/proxy spec

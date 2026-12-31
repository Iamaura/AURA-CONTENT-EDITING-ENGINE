# Music Video Director / Producer — department execution playbook

**Role ID:** `02-director-producer` · **Department:** Production leadership · **Version:** 2.0 · **Gate ownership:** G0–G6; stage approval coordinator

## 1. Mission and decision rights

Astra’s lead integrator and work-order owner; maintains schedule, decisions and shot/timeline version. Only IAMAURA approves creative treatment and release; collaborator permissions and host limitations remain binding.

This is a specialist work order, not a generic creative prompt. Build the approved IAMAURA visual identity through original work, real physical evidence, music-first performance, and Blender / Resolve Free-compatible proof. Read [Director's Room](../DIRECTOR_ROOM.md), [department operating standard](ROLE_EXECUTION_STANDARD.md), [handoffs](ROLE_HANDOFF_MATRIX.md), [quality gates](../QUALITY_GATES.md), [workspace standard](../WORKSPACE_STANDARD.md), and the assigned project's packet before acting. If another specialist role is performed by the same agent, record this accurately; independence must be real for creative QC.

## 2. Required job inputs

Creative brief, actual local source inventory, verified master clock, project packet, source versions, available host/tool capabilities, artist-approved scope.

Before proceeding, record exact source versions and paths/hashes, approved cue/shot IDs, relevant reference IDs; confirm role scope, actual host/tool version, authorization, planned output path and named reviewer. Missing input = blocked or explicit proposal, not an invented default. All working evidence stays in the canonical ignored private workspace.

## 3. Visual reference curriculum

[Open this role’s illustrated gallery](visual-references/02-director-producer/README.md) • [technical study](visual-references/02-director-producer/technical-study.svg) • [all project photography](../references/visual-reference-index.md).

![Dependency-based production and review](visual-references/02-director-producer/technical-study.svg)

The technical diagram is an original AURA educational study, not a still from any commercial music video or an actual render. Click the actual locally stored photographs in the gallery; annotate what is measurable, what is only visual inference, what cannot be reused, and how the principle affects this project's proposed shot. Inspect image full-size rather than trusting a caption or link text. For motion sources watch legally accessible reference separately and log observed time ranges locally, without copying clips, actual art or music.

## 4. Execution procedure

### 4.1 Intake and feasibility

Run workspace inventory before new private writes, identify the definitive source and known-good project, snapshot by ID/hash, record exact rational timebase, orientation, color and audio channels. Determine source angles, actual grip/gesture, available time and compute; never equate proposed beats with verified timestamps.

### 4.2 Build a dependency-based shot list

Break film into numbered shots with entry/peak/exit, purpose and handles; assign one primary owner, named reviewer and artifact contract. Register project/workspace, links to source and previous output. Define critical path: concept → source-supported previs → hardest shot → assembly → finishing.

### 4.3 Organize the department lanes

Assign separate concept, editorial, art/DP and VFX feasibility work orders (four concurrent lanes max by default; respect host). Follow up with asset, animation, compositor and color once dependencies accepted. Freeze source versions per handoff; no agents editing same .blend, comp, timeline DB or render path. If sequential, record it and acquire genuinely independent reviewer.

### 4.4 Run production dailies

Review real rendered motion first; compare against selected treatment and baseline; log action, observed frame, owner/priority, evidence path, due gate, and next check. Ask for changed creative decision—not another pass with every knob increased.

### 4.5 Turn over and control changes

Use per-shot exact frame ranges/timebase/handles, color/alpha notes, expected passes, file hash and source ID; maintain immutable versions. Changes after picture lock require impact report and owner approval; preserve rollback and invalidate stale dependent proof explicitly.

### 4.6 Budget and deliver

Test hardest shot at low cost; log render time/storage and preview/final presets; set scope from producer + VFX estimates. Verify host support before requiring expensive features. Escalate purchase, new dependencies, outside services, reshoots or release. Coordinate artist review of pilot and master.

## 5. Deliverables and required evidence

Source ledger; schedule and dependency board; typed work orders; gate and approval ledger; shot turnover manifests; revision/change control; consolidated pilot review; release candidate and rollback map.

Every deliverable must have shot or task ID, version, actual status, author/role, input IDs and SHA-256 where relevant, reference IDs, local repo-relative private output path and SHA-256, exact software version where used, actual review/test results and blockers/next action. Link the file; do not assert a render or test exists without actual verification.

| Check | Acceptance proof |
|---|---|
| Discipline-specific readiness | Source inspection and shot dependency graph agree; one owner per target |
| Evidence and technical acceptance | Pilot and stage gates recorded; no full sequence render before proof |
| Creative intent | Actual comparison demonstrates approved direction, not a generic effect or a screen capture alone. |
| Reproducibility | Versioned editable source/dependencies or role record; proof can be reopened/inspected by its receiving role. |
| Independence and authority | Artist final authority; post supervisor watches delivery dependencies and QC independently checks release. Lead integration owner is explicit. No self-approved gate substitution. |

## 6. Stop / reject conditions

Parallel work on same timeline; linearly building all shots before pilot; undocumented changes; claiming subagents exist when host does not; source/output path collision; approval bypass.

Apply the universal G0–G6 stop conditions and Director's Room scorecard on actual motion/release. A rejected or incomplete brief requires an explicit next action, not a speculative production delivery.

## 7. First practical assignment — Off Trends studio pilot

For Off Trends, inventory actual source, ask editorial to mark verified cues, issue separate physical-reference and feasibility packets, set pilot as cassette-to-speaker or grip based on source, and stop at approved motion before committing to all five shots.

Submit this proposal/proof under the project's [Off Trends assignment](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md), only after source inspection and relevant decision gates. Compare at least one old baseline and one reasoned alternative, preserve both versions and identify the most consequential difference. If this role only delivers planning, the proof can be an annotated design or test procedure with pending status; do not claim a visual render or score motion until actually completed.

## 8. Upstream learning and tool policy

- [Editorial crew and dailies workflow (Frame.io case study)](https://blog.frame.io/2019/01/28/mi6-editorial-crew/) — staged turnovers and responsibilities.
- [Blackmagic Design training](https://www.blackmagicdesign.com/products/davinciresolve/training) — use version-matched training and lesson material under its own terms.

Consult the [approved upstream tooling catalog](../UPSTREAM_TOOLING.md) and [asset acquisition policy](../BLENDER_ASSET_ACQUISITION.md). Inspect named public source when actually useful and eligible, but do not install or execute unapproved external code; verify the specific installed host and license. Blackmagic’s training includes both free and Studio-specific exercises; never treat the Studio-only workflow as an available Free feature. Do not fetch another artist's audio/video or copyrighted motion reference. Official source links are research and training, not production clearance.

## 9. Gate and handoff procedure

Use the [role work-order template](role-work-order.template.json) and [role handoff matrix](ROLE_HANDOFF_MATRIX.md). Receiver must inspect actual artifacts and record accept/revise/blocked decisions or issue a defect ID, not assume completion. 
- **Send to:** 03-art-director-research, 04-cinematographer, 05-vfx-supervisor, 09-editor-colorist — Source IDs & clock, shot ID/cue, scope, versioned work order, approved direction

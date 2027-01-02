# AURA cinematic production framework • v1.0

Artist and final creative approval: IAMAURA. This is a production operating system, not a replacement for the current source tree. The goal is major-label-level intentionality and craftsmanship with a small, repeatable independent pipeline.

## Build verification and qualification

The [AURA cinematic intelligence implementation epic](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/1) tracks the 14 dependency-linked engineering and qualification initiatives. Use the [verification standard](verification/README.md), [58-case acceptance matrix](verification/acceptance-matrix.json) and [Astra activation prompt](verification/ACTIVATION_PROMPT.md) before engine implementation. This is a test contract, not proof that the build has passed; software, actual host, creative and artist acceptance remain separate.

## Division 07 — DaVinci Resolve Free and Fusion mastery

Use the [research and engineering package](resolve/README.md), [capability map](resolve/CAPABILITY_MAP.md), [Fusion encyclopedia](resolve/FUSION_ENCYCLOPEDIA.md), [interoperability contract](resolve/INTEROPERABILITY.md), [benchmarks](resolve/BENCHMARKS.md) and [activation prompt](resolve/ACTIVATION_PROMPT.md) for applicable workstation and production research. Version-scoped host evidence is separate from static contracts, and Studio-only capabilities are not Free dependencies. Existing quality, artist and workspace gates apply.

## Creative doctrine

**Long-term direction:** [Cinematic Intelligence System](CINEMATIC_INTELLIGENCE_SYSTEM.md), with what exists today and what is only proposed.

**Intelligent kickoff:** [Master activation prompt](MASTER_ACTIVATION_PROMPT.md), [Production Intelligence](PRODUCTION_INTELLIGENCE.md), [research sources](RESEARCH_SOURCES.md) and [Analog Film Finishing](ANALOG_FILM_FINISHING.md). Match resources to the active shot's artistic/technical problem, log actual capabilities and proof, and preserve earlier creative direction. The prompt is subject to the same project, Director's Room, QC and artist approval gates.
Start with the [editor playbook](EDITOR_PLAYBOOK.md): IAMAURA's direct guidance, the world-morphing target, free Resolve workflow and storage rules.

Performance and message first. Use high-fashion editorial composition, documentary intimacy, experimental transitions, truthful materials and purposeful symbolism. The artist's faith and personal world inform metaphors where the lyric motivates them. AURA Press, Reserve, Time, Archives, Dimensions and Transcendence are recurring original visual identities, not mandatory effects. Keep moments of visual rest. Reference other artists for principles, never their expression, exact assets or shot sequences.

## Evolving director personality and visual universe

Start with the [director personality charter](DIRECTOR_PERSONALITY.md) and [activation prompt](director-personality/ACTIVATION_PROMPT.md). The director interprets the source music and performance before developing an original point of view, commits to the chosen artistic vision at the approved scope, and learns from actual critique through versioned [private learning records](director-personality/learning-record.template.json). Every approved production should contribute knowledge and a new artistic question, not a recycled preset. Use the [living visual universe archive](visual-research/iamaura-universe/README.md), especially the artist-prioritized Aura Press / The Aura Times direction, actual existing archived image files and exact-preview recovery ledger. The charter adds to the existing Director's Room, continuity rules and artist approval gates.

## Director's Room (mandatory for cinematic sequences)

Use the [multi-agent production protocol](DIRECTOR_ROOM.md) for divergent concepts, independent specialist role assignments, proof-first motion tests and adversarial review. It complements, never replaces, artist approval and G0–G6. Use the Off Trends pilot to validate the workflow before broad rollout.

**Studio departments v2:** the [13 detailed role playbooks](roles/README.md), [role catalog](roles/role-catalog.json), and role-specific [visual reference curriculum](roles/visual-references/README.md) are now mandatory for delegated work. Use the [execution standard](roles/ROLE_EXECUTION_STANDARD.md) and [handoff matrix](roles/ROLE_HANDOFF_MATRIX.md). Each role has distinct decision authority, source inputs, technical procedure, exact physical image paths, actual evidence and reject conditions. The operating system is a documented framework, not an autonomous agent scheduler.

## The production package
Every video, standalone preset and hero prop lives with a production folder and a clear owner. Source code remains in the existing project directories. Each packet contains:
- AGENT_PROMPT.md — executable assignment with roles, objective, constraints, file map and evidence.
- SHOTS_AND_ASSETS.md — timecode/shot inventory, item IDs, asset build and owner; individual asset brief when complex.
- REFERENCES.md — art-direction board: real-world source pages, observable details, type of use, exact timestamps once actually viewed.
- references.json — project-specific reference IDs, plus shared catalog for exact downloadable licensed stills.
- Review record (local QA/ or approved text-only status) — baseline, comparisons, approval gates, render/test proof and blockers.

Start from [project packet](templates/PROJECT_PACKET.md) and [asset brief](templates/ASSET_BRIEF.md). Apply [roles](roles/README.md) and [quality gates](QUALITY_GATES.md) across every new project, including non-music commercial work as appropriate. For existing studies:
| Project | Assignment | References | Shot/asset plan |
|---|---|---|---|
| Focus (current World Shift opening) | [Prompt](../StudioStudies/Cinema/Focus/production/AGENT_PROMPT.md) | [Board](../StudioStudies/Cinema/Focus/production/REFERENCES.md) | [Plan](../StudioStudies/Cinema/Focus/production/SHOTS_AND_ASSETS.md) |
| Continuum (full cinematic study) | [Prompt](../StudioStudies/Cinema/Continuum/production/AGENT_PROMPT.md) | [Board](../StudioStudies/Cinema/Continuum/production/REFERENCES.md) | [Plan](../StudioStudies/Cinema/Continuum/production/SHOTS_AND_ASSETS.md) |
| Ice (watch / projection / Reserve artwork) | [Prompt](../StudioStudies/Cinema/Ice/production/AGENT_PROMPT.md) | [Board](../StudioStudies/Cinema/Ice/production/REFERENCES.md) | [Plan](../StudioStudies/Cinema/Ice/production/SHOTS_AND_ASSETS.md) |
| Off Trends (director-room pilot) | [Prompt](../StudioStudies/OffTrends/production/AGENT_PROMPT.md) | [Board](../StudioStudies/OffTrends/production/REFERENCES.md) | [Plan](../StudioStudies/OffTrends/production/SHOTS_AND_ASSETS.md) |
| Shared editorial studies | [Prompt](../StudioStudies/production/AGENT_PROMPT.md) | [Board](../StudioStudies/production/REFERENCES.md) | [Plan](../StudioStudies/production/SHOTS_AND_ASSETS.md) |
| AMGL Vol. 1 | [Prompt](../AMGL-Vol1/production/AGENT_PROMPT.md) | [Board](../AMGL-Vol1/production/REFERENCES.md) | [Preset plan](../AMGL-Vol1/production/SHOTS_AND_ASSETS.md) |

## Tangible reference workflow
A reference is evidence, not a mood adjective. Open the exact source item; for physical objects capture/collect approved front, side, macro detail and lighting angle; for motion note exact in/out time and behavior (not guessed); for print note hierarchy, material and texture. Pair each reference with a specific asset or shot, what to borrow at a technique level, and what not to copy. First open the [downloaded visual reference index](references/visual-reference-index.md); curated openly licensed images are checked into each project's `production/visual-references/<asset-id>/` with attribution and hashes. For additional references, put cleared or approved local samples under `Private/Projects/<project-id>/01_Preproduction/References/downloaded/<reference-id>/` (ignored by Git). The separate optional downloader only materializes flagged CC0 original stills and records hashes under that local folder. Never scrape music videos or download product art automatically. For unavailable assets, request user-provided files or license before proceeding; never silently replace.

From repository root, run e.g.:
```sh
python3 Production/materialize_references.py StudioStudies/Cinema/Continuum/production/references.json --dry-run
python3 Production/materialize_references.py StudioStudies/Cinema/Continuum/production/references.json
```
Open the generated local manifest and actual image files. For references that are view-only, use the source page and a personally authored note or storyboard; use a local frame only if authorized. Existing [registry](../StudioStudies/assets/registry.json) remains the production provenance ledger. Do not declare new reference assets production-cleared until terms, trademark/personality rights and intended use are checked.

## Software and handoff
Resolve Free is the editorial master; Fusion for edit-ready comps, mask/planar tracking, layered typography and composites; Blender for geometry, materials, physically motivated animation and renders. Where feasible export transparent or multilayer EXR, mattes, depth and motion vectors or documented equivalent, then grade in a consistent color pipeline. Keep project-specific format/timebase; don't bake in grain or a look twice. Use working copies, deterministic render versioning and explicit source paths. Optional paid software is a proposal, not a dependency.

## Creative decisions

Check [what IAMAURA has decided](CREATIVE_DECISIONS.md) before proposing or revising anything.

## Visual research

Start world-morphing work from the [World Morphing library](visual-research/world-morphing/README.md): sequence breakdowns, Fusion guide, concepts, shoot list and backlog.

**Division 04 computational VFX:** [approved research and implementation plan](visual-research/world-morphing/COMPUTATIONAL_VFX.md) and [Astra activation prompt](visual-research/world-morphing/DIVISION_04_ACTIVATION.md), tracked in [#16](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/16). Build the shared scene-state and generalized SDF foundation first, integrate with existing craft/verification owners; no new installs or unapproved renders. [What is built and proved so far](visual-research/world-morphing/DIVISION_04_STATUS.md).

## Director’s Room pilot

[Off Trends](../StudioStudies/OffTrends/production/AGENT_PROMPT.md) is the departmental pilot. The [editor playbook](EDITOR_PLAYBOOK.md#directing-a-transformation) defines what a transformation must communicate. See the [shot decisions](../StudioStudies/OffTrends/production/SHOT_DECISIONS.md) before choosing a proof. The following Continuum workstream retains its own approval history.

## Continuum pilot
Continuum/World Shift upgrade: preserve the performance and existing sequence; first approve a single hero asset—[Aura Reserve moving portrait counter](../StudioStudies/Cinema/Continuum/production/assets/AURA-RESERVE.md)—before expensive work on other shots. Existing shots, timings and outputs are baselines to inspect, not automatically signed-off finals. Focus is a later variant; do not mix the exported Continuum timing and Focus frame map without verification.


## Required actual reference files
The initial five projects now have asset-specific [downloaded image galleries](references/visual-reference-index.md). Artists must first inspect the actual files, log local image paths and visible detail, compare original lookdev in the relevant asset brief, and preserve license/attribution; use external linked videos for motion research only.

## Production asset acquisition (Blender)

Agents are expected to download and use actual cleared PBR material sets, HDRIs and 3D assets when they improve quality or efficiency, not just open linked previews. Read the [Blender asset acquisition policy](BLENDER_ASSET_ACQUISITION.md) before every asset build. This is separate from the reference-only galleries and their JPEG helper. Eligible free CC0 downloads do not require individual purchase or acquisition approval; all production and lookdev gates still apply.

## Upstream production infrastructure

Read the [open-source tooling policy](UPSTREAM_TOOLING.md) and [original 18-repository catalog](upstream-tools/catalog.json) plus the [six-tool opt-in extension](upstream-tools/extended-catalog.json) before any new shot, effect, preset or pipeline implementation. Astra may select and fetch named public upstream sources for inspection into `Private/Upstream/` with `python3 Production/fetch_upstream.py --fetch <catalog-id>` (no installation or code execution). Use `--extended` for the additional six tool IDs. Consult the project use map, verify licenses and installed host compatibility, and document the proof or blocker. Preserve the production-ready CC0 download permission; keep third-party source and binaries out of public AURA Git history.

## Production workspace and continuous improvements

Follow the [workspace standard](WORKSPACE_STANDARD.md), [layout](workspace/layout.json), and [evolution roadmap](PRODUCTION_EVOLUTION.md) before producing new work. Central shared media/asset vault, per-project shot/edit/review/delivery hierarchy, separate upstream/cache and versioned published assets. All actual media remains private and ignored. Start with local inventory and dependency audit; preserve existing source code paths and run M0–M6 migration gates, including copy-only hash validation and duplicated-application relink before any cutover. Do not relocate anything on the basis of filename alone. New writes use canonical paths. Use tool/asset/preset choices to satisfy creative and technical shot gates, not as decorative complexity.

## Creative intelligence research (Division 06)

The [Division 06 curriculum and examination protocol](verification/division06/README.md) extends the existing verification epic, particularly #2, #5, #8 and #11–#15. It provides role exercises, controlled experiments, independent review reliability, transfer, creative memory and audience research. Activate through [the execution guide](verification/division06/ACTIVATION.md). Diagnostics never confer production or benchmark approval.

## Production engineering research (Division 05)

[Division 05 — Professional VFX production architecture](production-engineering/README.md) and [issue #17](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/17) define the local-first asset resolver, shot/publish lifecycle, native-rate editorial interchange, Blender–Fusion pass and color contracts, procedural components, capture records, host/renderer performance, isolated jobs and restoration pathway. Use the [13-work-package backlog](production-engineering/IMPLEMENTATION_BACKLOG.md), [26-case acceptance register](production-engineering/acceptance-matrix.json) and [agent activation](production-engineering/ACTIVATION_PROMPT.md). These are additive proposals, not established installed capabilities; preserve current workspace/roles/QC, coordinate with existing initiatives, verify on the actual approved Free/Blender host and do not modify production media, configure services or install dependencies without separate authorization.

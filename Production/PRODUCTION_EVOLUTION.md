# AURA Production Evolution: from scattered edits to a repeatable studio pipeline

## Objective

Quality means deliberate visual storytelling, authentic materials, believable light, technically coherent composites and clean audio/timing; it does not mean adding every available effect. Our system should make Astra work more like a director, producer, asset lead, editor, compositor and QC reviewer, while IAMAURA retains creative control. Professional-grade execution is a target, not a literal $100M production budget or guarantee. Keep original artist identity and broad technique inspirations; never copy another artist's exact shot sequence, art, brand identity or music.

## Evidence from the current repository

- Current motion graphics library has three native editable Fusion titles; files are generated from source. Protect control compatibility and hand edits.
- Current World Shift studies have shared and variant-specific plates, props and hard-coded source locations. Local private source media and render dependencies are unavailable from the public repo. Priority is workspace/identity/reproducibility before automation expansion.
- Five existing production packets and their actual per-asset reference images support lookdev, but are not rights clearance for incorporation. The sixth logical shared workspace serves cross-variant code and assets.
- Existing 18-source upstream catalog is discovery and review infrastructure, not a test-certified installed effects suite. Use source/asset evidence, not add-on counts, to judge progress.

## Next horizon

The [Cinematic Intelligence System](CINEMATIC_INTELLIGENCE_SYSTEM.md) sets the long-term order: skills, agents, commands, automatic checks, creative memory, then a research lab. It is recorded direction; no part of it is approved to build yet.

## Sequenced initiatives

Apply the [capability selection and audit standard](PRODUCTION_INTELLIGENCE.md) and [master activation prompt](MASTER_ACTIVATION_PROMPT.md) to each initiative. The [new research sources and six optional tool candidates](RESEARCH_SOURCES.md) support staged proofs: artist mask/depth, camera/spatial match, worlds and words, high-resolution [analog finishing](ANALOG_FILM_FINISHING.md). No unapproved scope changes, installs, or render/creative acceptance claims.

| Priority | Workstream | What Astra should build/evaluate | Acceptance evidence |
|---|---|---|---|
| P0 | Workspace migration | Run the workspace utility, inventory actual files, adopt source/asset IDs, link duplicate projects, fix legacy paths in versioned code after proof. | Inventory, verified copy receipts, no offline clips, rollback, original preserved. |
| P0 | Asset Operations | Build a local searchable media/asset inventory over approved records: thumbnails/contact sheets, tags, material/asset dimensions, PBR map completeness, license, version, shot usage, quality gate. Do not send media externally. | One actual hero asset package for each needed type; reuse in two proofs without re-download and record dependencies. |
| P0 | Project & Shot tracking | Stable project, shot, media and asset IDs; shot status and owner, brief/reference evidence, versioned scene/comp/publish, comments and approval gates. Derive from source project plans. | Actual shot map for Focus or other selected active project; no guessed timelines or duplicate approval. |
| P1 | Native Motion Graphics & VFX | Audit installed Fusion and Blender; selectively review MP Comp and Reactor; design our original editable text, layer occlusion, freeze-frame editorial, layout typography and transitions; balance silence/rest with motion. Native Free-compatible graphs first; no bypass of Studio-only features. | One polished original title and one cinematic composite with controls, real assets, still/motion proof and repeatable tests. |
| P1 | Cinematography & color | Establish exposure/white balance, lens perspective, physically plausible materials, lighting, contact shadows, grain and intentional color. Test OCIO/scene and Resolve color conventions without double transform. | Original approved style frame, color chart/reference validation, rendered shot compared with source footage. |
| P1 | Editorial automation | Use installed FFmpeg/ffprobe for stream metadata and previews; evaluate PySceneDetect for existing footage cut suggestions, librosa for beat/onset cue JSON based on owned music, OTIO for reviewable clip/marker data only. | Verified frame-rate/timebase, cue accuracy and sync, manual approval of edit decisions; unchanged original audio and tested imports. |
| P1 | Delivery & QA | Build consistent shot preview, contact-sheet version, offline-media checks, checksum manifest, resolution/FPS/color/audio/export verification, alternate aspect ratios only when requested. | Repeatable delivery package, verified playback and restore; faults reported, not hidden. |
| P2 | Scene & Render automation | Prefer installed Blender Python and native render layers; evaluate BlenderProc patterns, audited local MCP and later Flamenco queue. Specify scene inputs, file hashes, render settings, output paths and job status. | Reproducible tiny Blender proof, then scale one shot; identify failed frames, cache rules, compatible host paths; no unapproved installers. |
| P2 | Performance capture & segmentation | Trial SAM 2 mask transfer on owned performance and FreeMoCap only with appropriate captures/consent/hardware. Use local processing and visual/manual QC. | Temporal mask edge comparison or rig movement proof; no external upload/false realism claims. |
| P3 | Library publishing & reuse | Promote approved models, materials, lighting setups, camera rigs, overlays, Fusion title controls and original graphics with version, poster, license, compatibility and dependencies; set up optional native Blender Asset Browser on reviewed path. | Published asset package reopens in clean test scene/project, documented fallback, one-click discoverability (host support verified). |

## Creative quality upgrades

1. Build the shot around one visual thesis and the performance/lyric rather than a pile of effects. Reference exact tangible imagery and documented techniques, develop original design; don't scrape third-party videos or mimic actual scenes.
2. Material realism: prefer verified real-life PBR, photos and assets over cartoon placeholders. Use actual detail at shot scale, avoid excessive filters, respect legal/brand and asset licenses.
3. Cinematography: motivate camera, lens, focus, light, interaction, occlusion, shadows, grade and texture through each cut; establish continuity.
4. Typography: typefaces have editorial hierarchy, legibility and purposeful movement; control scale, spacing, pace, depth and masking to complement the lyric. Verify licenses per font family; do not distribute font binaries.
5. Motion: design anticipation, acceleration, hold and settle with real timing; use rhythm selectively, not on every transient. Validate at chosen aspect and frame rate.
6. Compositing: separate foreground/midground/background, track and mask where necessary, match grain, exposure, perspective and motion blur; avoid obvious seams, clipping or arbitrary global effects.
7. Show proof early: original style frames and short lookdev tests, then one full representative shot before scaling. Artist review determines approval.
8. Maintain durable building blocks: source and working projects, asset identity and rights, versioned native presets, clean release artifacts, reproducible paths and test logs.

## First migration pilot

Pick the currently active edit from the actual local Resolve project (Focus is the documented latest opening, not a claim about the user's current timeline). Do P0 first and preserve the known-good version. Complete M0–M2 with verified copies and dependency mapping, then ask for approval to relink a duplicate and produce parity evidence. Do not move or delete original media; do not start a massive add-on install or migrate all projects at once. Only after successful parity should Astra repeat the pattern for the other variants and AMGL. Continue normal artistic work on the protected original/working copy until cutover. Use actual project packets, [workspace standard](WORKSPACE_STANDARD.md), [source policy](UPSTREAM_TOOLING.md), [asset acquisition](BLENDER_ASSET_ACQUISITION.md), and [QA gates](QUALITY_GATES.md).

## Metrics to report (baseline first)

- Percentage of active input file references mapped to stable IDs and confirmed online.
- Missing/offline media count, unmapped project/shot dependencies, orphan media candidate count, exact duplicate bytes (review only).
- Verified source / render / asset hash count, licensed asset percentage, number of approved published reusable assets, asset reconstruction/reuse time.
- Shot progression, rejected/approved visual tests, proof differences, render duration/cache hit where meaningful, failed frames.
- Export audio sync and frame-count/FPS/aspect/codec metadata, visual review failures, backup restore test and rollback status.

Do not invent target numbers or savings before measuring the workstation. Record actual baseline and subsequent improvement, and only declare "organized" when physical files, app links and source/registry agree.

## Director-led creative redesign

Use [Director's Room](DIRECTOR_ROOM.md) for the Off Trends pilot and future cinematic sequences. Three distinct treatments, independent role work orders, artist selection, source-based pilot proof and adversarial review before scaling. Expand library components only after actual shot-level visual approval, proof, reopen and provenance.

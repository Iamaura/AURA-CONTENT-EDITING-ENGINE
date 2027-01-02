# AURA cinematic production intelligence

**Status:** Resource-selection and verification standard, 2026-12-31. This is an additive layer of the existing AURA Content Editing Engine, not a replacement pipeline, new app, or approval to install software or render an unapproved treatment.

Start with [AGENTS](../AGENTS.md), the [editor playbook](EDITOR_PLAYBOOK.md), [Director's Room](DIRECTOR_ROOM.md), [quality gates](QUALITY_GATES.md) and [master activation prompt](MASTER_ACTIVATION_PROMPT.md). IAMAURA's performance, faith-informed artistic identity and the narrative lead. Industry-leading experimental music video craft is a quality target, not a guaranteed budget or permission to copy specific works. AURA should build its own recognizable world.

## Resolve/Fusion capability selection

Consult [Division 07](resolve/README.md) and its [machine-readable capability map](resolve/capabilities.json), [node encyclopedia](resolve/nodes.json) and [benchmark contract](resolve/benchmarks.json) for post-production decisions. These are version-aware research targets; actual host tests and artist qualification remain distinct. The January 1 audit in [CAPABILITY_MAP](resolve/CAPABILITY_MAP.md) records newer registry counts; inspect the live catalogs instead of relying on either historical snapshot.

## Repository audit: documented capability versus actual readiness

Audit snapshot against main at `0ce534c23c017338fa3108f4211c7007905fd5cd` (2026-12-31). The repository is public; workstation contents, source media, captures, installed software and render quality were not independently verified in this audit. Use the live registries and local inventory for operational decisions; these numbers are historical, not a quota.

| Resource | Audit count / finding | Source of truth |
|---|---|---|
| Original upstream tool catalog | 18 candidates; 7 marked source_fetched, 11 candidate_not_installed | [catalog](upstream-tools/catalog.json), [policy](UPSTREAM_TOOLING.md) |
| New complementary tool catalog | 6 candidates, all not installed/tested by this change; 24 total catalog entries when both are read | [extended catalog](upstream-tools/extended-catalog.json) |
| Music video visual research | 144 indexed stills, 48 sequences, 8 videos; private stills referenced by manifest | [world-morphing manifest](visual-research/world-morphing/manifest.json) |
| Proposed research VFX systems | 12, with ranked backlog; proof status must be checked per system | [guide](visual-research/world-morphing/FUSION_GUIDE.md), [backlog](visual-research/world-morphing/BACKLOG.md) |
| Original IAMAURA concepts | 10 proposed, not artist-selected by this audit | [concepts](visual-research/world-morphing/CONCEPTS.md) |
| Departments | 13 documented roles, not 13 actual agents | [role catalog](roles/role-catalog.json) |
| Native Fusion titles | 3 editable AMGL Vol. 1 templates | [manifest](../AMGL-Vol1/manifest.json) |
| Production asset records | 16 records, including private source paths and derivatives; not 16 independently verified local packages | [registry](../StudioStudies/assets/registry.json) |
| Physical photographic references | 37 unique licensed raster references, 154 placements, 30 groups in 5 original project areas; 7 additional Off Trends references (do not assume all unique across galleries) | [index](references/visual-reference-index.md), [Off Trends gallery](../StudioStudies/OffTrends/production/visual-references/README.md) |
| Role-specific reference curriculum | 13 galleries, 27 reused canonical photos and 13 original technical studies | [role visual galleries](roles/visual-references/README.md) |
| Active work areas | Focus, Continuum, Ice, Off Trends, shared StudioStudies, AMGL Vol. 1 | [production overview](README.md) |
| Production gates | G0–G6, separate director-room and independent-review requirements | [quality gates](QUALITY_GATES.md) |

The editor playbook records Resolve Free (editorial), Fusion (compositing/typography), Blender (photoreal 3D), Lua (in-application assembly), Python/C/C++ (procedural source and plates), FFmpeg/ffprobe (media checks/encodes). Inspect actual workstation versions and API/feature availability. The status of upstream source fetches does not establish that a tool binary is installed: FFmpeg, for example, may be an existing host binary even while its source catalog entry is candidate_not_installed. Never equate a registry item, a fetched Git tree, a screenshot, or a previous render with current host support or creative approval.

### Original resource map

- VFX and typography: MP Comp, Reactor, Fusion Title Macros (reference only until file-level license is verified), Shaderfuse, SAM 2, Google Fonts.
- Assets and 3D automation: Poly Haven Assets, Poly Haven Public API, Blender MCP, BlenderProc, FreeMoCap.
- Editorial, color and delivery: OpenColorIO, librosa, PySceneDetect, OpenTimelineIO, FFmpeg, Blender Studio Tools, Flamenco.
- Extended computational cinematography candidates: Depth Anything V2 Small, fSpy, RAFT via torchvision, COLMAP, OpenCV, OpenEXR. Read [research sources](RESEARCH_SOURCES.md) and the [extended catalog](upstream-tools/extended-catalog.json); source-level inspection does not authorize execution.

The asset registry includes vintage video camera, portable cassette player, digital wristwatch, antique pocket watch, archival Muybridge movement studies, historical architecture and engraved artwork, denim, worn wood, paper maps, Plastic012B, a metal office desk and studio_small_03 HDRI. Some entries are derivatives or reference-only, and paths reflect a legacy layout. The editor playbook mentions more local items (boombox, chess set, watches, additional denims) that need physical inventory. Do not acquire another copy if a usable, cleared asset already exists. Original performance and master audio remain private, unchanged and authorized.

## Resource-aware production process

Before selecting technology, describe a shot in terms of visual intention, musical cue, observable source movement, the physical or optical rule driving the transformation, placement of artist and text, camera continuity, and required delivery. Choose the least complicated **high-fidelity** method that meets the approved brief. Explore higher-value combinations when a simple 2D effect fails realism, depth or meaning; never add software or effects merely because they are available. An existing proven workflow is preferable to an unnecessary new dependency.

| Production problem | First-choice available workflow (verify host) | Complementary research option | What proves quality |
|---|---|---|---|
| Music-led edit and cue map | Resolve edit/Lua, manual lyric and beat verification on owned audio | librosa, PySceneDetect, OTIO | Verified frame/timebase, readable words, no sync drift |
| Artist separation and occlusion | Native Fusion Polygon/planar tracking, manual matte and clean plate | SAM 2, local vision-based tools | Stable hair, face, mic, hands, edge/motion at speed |
| Real depth and camera match | Blender camera tracking, calibrated lens, physically matched plate | fSpy for still perspective; COLMAP for appropriate multiview capture; Depth Anything Small for approximate depth | Stable tracked test object; believable parallax; no fabricated hidden angles |
| Photoreal world/prop | Original Blender geometry, PBR maps, HDRI, material and lighting study | Approved CC0 assets, BlenderProc ideas, Smithsonian CC0 scans | 3-view + close-up lookdev, realistic scale/roughness/contact shadows |
| World morph plus words | Blender rig/simulation, Fusion layered Text+, AMGL, shared Progress control, custom source plates | MP Comp, reactor candidates, optical flow via OpenCV/RAFT, Shaderfuse ideas | Entry/peak/exit with coherent velocity, focus, occlusion, reading window, stable artist |
| Optical/temporal effect | Blender compositor, tested native Fusion effects, deterministic plate generators | OpenCV/RAFT, Depth Anything for mask support | Motion remains coherent; protect face; test reveal at source fps |
| Composite and color | Native exposure/grade, Blender/Fusion renders, matte/CG/plate comparisons | OpenColorIO, OpenEXR interchange, verified color paths | No mismatched lens/lighting, bad alpha, double transform or grain |
| Analog film finish | [Native Free-compatible analog finish](ANALOG_FILM_FINISHING.md), Blender/custom treatment | MP Comp only after approval and proof, Kodak/Blackmagic research | Full-res original-to-treated A/B, coherent grain and skin/type detail |
| Rendering and delivery | Blender image sequences, Resolve/Lua, FFmpeg/ffprobe | Flamenco, OTIO where appropriate and approved | Reopen cleanly, frame count/resolution/timebase/color/audio checked, rollback available |

### New capability research priorities

1. Artist isolation + clean plate and estimated depth: improve master matte before relying on automated segmentation; compare against hand matte.
2. Camera/spatial understanding: build a camera matched simple set first, then more advanced reconstruction only where source capture supports it.
3. Kinetic typography + physical transformation: link the world and word to one action/clock; use real 3D spatial continuity and meaningful physical forces.
4. Photochemical finishing: test 35mm-inspired and Super 16mm-inspired looks and a signature hybrid, preserving resolution and detail.
5. Publish only the approved reusable pieces; grow the system from demonstrated shot-level improvements, not a tool count.

## Tool choice record (per significant effect)

Use the existing project packet and role work-order/handoff records. Add a concise entry with:

- Shot ID, revision, visual thesis, source-media ID/hash, timebase, cue, reference IDs and observations.
- Proposed method and one viable alternative; why the selected method fits the brief and quality constraint.
- Selected tool ID, exact version/commit, local availability status, relevant feature, license/asset clearance, approval state, expected inputs/outputs, compute/cost, fallback.
- Existing asset/package ID and dependency/rights state, or plan for acquiring only a qualifying free CC0 file under the existing policy.
- Baseline, experiment, comparable still/motion evidence, frame ranges, actual results, blocker, reviewer/approval, reproducibility.
- Isolate test assets, preserve the known-good version. Record candidate → source_fetched → reviewed → approved_for_trial → tested → integrated (or blocked) in the local evidence ledger, not by assuming an outcome in the shared catalog.

Before applying new creative direction, follow the Director's Room. Lesson/intake may be read-only; pitch three distinct directions only when there is a new-direction assignment. For approved edits preserve selected treatments and target the latest authorized correction. Do not infer permission for motion production or scope expansion. Approved pilot motion precedes scaling. A runner can be assigned multiple role passes honestly, but independent QC is separate and must see the actual work. G0–G6 and ≥34/40, every dimension ≥3/4, all hard stops clear and artist approval apply as documented.

## Audit and delivery

Read actual relevant reference images, study restricted third-party video visuals via authorized viewing only with audio muted, and use internal notes/timecodes, not copied shots, music, artwork or downloaded full media. Keep third-party stills, private source/media, and any eligible downloads outside public Git as directed. Use references for broad craft principles and original design. Record the motion/quality proof in the canonical external-drive project folder; update relevant versioned documentation and manifests with non-sensitive data. Report which resources were chosen and why, which were considered but not selected, what was actually built, which gates passed, and what still requires access/artist approval. Never claim studio equivalence or completed renders on documentation alone.

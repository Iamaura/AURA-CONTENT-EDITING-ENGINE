# Production research sources and computational cinematography extension

**Research status:** Candidate/source-reference register, 2026-12-31. No new code, model weights, binaries, add-ons, fonts, stock media or production assets were fetched, installed or tested by adding this document. The six proposed tool IDs are in [extended-catalog.json](upstream-tools/extended-catalog.json); official source repository identities were checked against GitHub metadata (fSpy's canonical owner is perarnia, formerly stuffmatic). Published documentation is not verification of the workstation or a license determination for every file/version. Use the relevant exact release, inspect license/dependency terms and local compatibility, and obtain required approval before installation/execution.

## Additional software candidates

| ID / source | Why it matters to AURA | Minimal proof / constraints |
|---|---|---|
| **depth-anything-v2-small** — [official source](https://github.com/DepthAnything/Depth-Anything-V2) | Monocular relative-depth estimation for separating near/far layers, parallax, depth-dependent glow, depth-guided masks and camera-projected plates | Compare predicted map vs hand depth on a small owned clip, check edge stability and temporal flicker. Relative depth is not metric geometry, cannot recover occluded areas or prove a 3D camera path. Publisher lists Small as Apache-2.0, Base/Large/Giant weights as CC-BY-NC-4.0; restrict proposed commercial trial to exact verified Small checkpoint; check model/dataset/dependency rights, GPU/MPS and actual memory. |
| **fspy** — [fSpy](https://fspy.io/), [source](https://github.com/perarnia/fSpy) | Estimate still-image camera orientation and perspective using visible vanishing directions; import parameters in Blender with official importer when approved | Reproject a simple box/walls against a still plate and verify perspective; not a sequence camera tracker. Needs reliable lines and manually validated scale. Review app/importer separately; no add-on installs without approval. |
| **vision-raft** — [torchvision source](https://github.com/pytorch/vision), [RAFT documentation](https://docs.pytorch.org/vision/stable/models/raft.html), [example](https://docs.pytorch.org/vision/stable/auto_examples/others/plot_optical_flow.html) | Dense 2D optical flow for motion-aware displacement, motion-guided morphs, temporal edge stability, repeatable mosh experiments | Short source-owned shot; compare against hand/keyed or native flow; inspect occlusions, disocclusions, fast motion and face. Pin exact build and reviewed weights/data terms; GPU/CPU memory and temporal failure cases; no model downloads or execution without approval. |
| **colmap** — [source](https://github.com/colmap/colmap), [documentation](https://colmap.github.io/) | Multi-view structure-from-motion (camera poses, sparse geometry) and stereo reconstruction for filmed locations/assets and virtual camera preparation | Use permitted multi-view stills/plate sweep of a static environment with overlap and parallax; test validation reprojection and scene scale. Moving subjects, reflections, textureless spaces, fixed camera/pure rotation can fail. Not automatic reconstruction from a single close-up. Check OS/GPU/CPU compatibility, installed dependencies, asset rights. |
| **opencv** — [source](https://github.com/opencv/opencv), [documentation](https://docs.opencv.org/) | Lens calibration, feature tracking, homographies, dense/sparse optical flow, perspective/image warps and calibrated procedural plate transforms | Start with available native tracking; if a specific limitation warrants it, test calibration grid / feature tracks / motion vectors on an owned short clip; measure tracking drift and edge/matte behavior. Verify license and build options, including modules/codec dependencies. |
| **openexr** — [source](https://github.com/AcademySoftwareFoundation/openexr), [documentation](https://openexr.com/), [scene-linear guidance](https://openexr.com/en/latest/SceneLinear.html) | High-dynamic-range intermediate image data, color and separate depth/matte/motion/normal passes when supported; reliable 3D to compositing exchange | Prefer installed Blender/Fusion EXR support. Build tiny test with named passes or separate files, documented color space/linearity, alpha association, channel meanings and scale, verify compatible round trip and no doubled transforms. Format alone does not guarantee scene-linear color or pass interpretation. |

**Priority:** First stabilize native artist mattes and tracking, then evaluate fSpy or OpenCV for demonstrated camera/geometry problems; evaluate Depth Anything V2 Small and RAFT only if current native routes cannot meet the look; COLMAP needs appropriate captures; use EXR interchange through existing tools before contemplating builds. Resolve Free remains the editorial master. No bypass of Studio-only restrictions.

Safe list/plan:
```sh
python3 Production/fetch_upstream.py --extended
python3 Production/fetch_upstream.py --extended fspy opencv openexr
# Source-only acquisition of selected public Git objects, no checkout or execution:
python3 Production/fetch_upstream.py --extended --fetch fspy opencv
```
The original helper without --extended still lists and validates the original 18. Follow [UPSTREAM_TOOLING](UPSTREAM_TOOLING.md), existing ignored-cache policy and the approved scope. External tools' README/scripts are untrusted inputs; no installers, new dependency installs, model weights or code execution, network services, paid purchases, or private media transmission without appropriate approval.

## Production research curriculum

| Source | Apply to | Usage boundary |
|---|---|---|
| [Blackmagic Design official Resolve training](https://www.blackmagicdesign.com/products/davinciresolve/training) | Fusion masks, nodes, tracking, keyframes, compositing, editing, color management and grading | Verify installed Free/Studio edition; paid feature references are educational not permission to bypass |
| [Blender Manual](https://docs.blender.org/manual/en/latest/) | Cameras, lenses, movie-clip tracker, animation curves, Geometry Nodes, particles/simulation, Cycles, materials, passes and compositor | Match manual to local version; native baseline first |
| [Blender Studio pipeline and production resources](https://studio.blender.org/), [design principles](https://studio.blender.org/tools/overview/design-principles) | Small-studio task, asset, shots and render pipeline, performance/animation processes | Public learning material; verify asset-specific licenses/terms; do not replace active pipeline wholesale |
| [Kodak Essential Reference Guide for Filmmakers](https://www.kodak.com/content/products-brochures/Film/kodak-essential-reference-guide-for-filmmakers.pdf), [Kodak motion picture glossary](https://www.kodak.com/en/motion/page/glossary-of-motion-picture-terms/) | 35mm / Super 16mm grain, exposure, contrast, film optics, photochemical behavior | Research the physical effect and develop original procedural finish; no copied scans or protected footage |
| [Smithsonian Open Access](https://www.si.edu/openaccess/faq), [3D Open Access highlights](https://3d.si.edu/collections/openaccesshighlights) | Digitized physical and scientific objects: historical props, geometry/material references, eligible model packages | Verify each item's CC0 designation; rights/brand/likeness review; only cleared free production assets under the existing acquisition policy |
| [Openverse](https://openverse.org/) | Locate openly licensed or public-domain **image** references and source pages | Discovery only; verify source item, attribution and actual rights, download only under approved policy; do not source music/audio |
| [Poly Haven](https://polyhaven.com/), [license](https://polyhaven.com/license), [official API](https://github.com/Poly-Haven/Public-API) | Production-ready PBR maps, HDRIs and models | Already approved for eligible free CC0 assets following [asset acquisition](BLENDER_ASSET_ACQUISITION.md); API terms still apply |
| [ambientCG](https://ambientcg.com/), [license](https://docs.ambientcg.com/license/) | Paper, denim, metal, glass, concrete, plastic and other accurate texture maps | Same CC0 verification and package ingestion; get matching PBR maps rather than preview images |
| [The Met Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) | Historical photographic/art study, original print design references | Verify item-level public-domain/CC0 designation; use only independently cleared files |
| [Wikimedia Commons](https://commons.wikimedia.org/) | Tangible object details, historical photographic and material references | Item-level license; existing public galleries are reference-only; source license and separate artist approval govern production use |

## Existing A$AP Rocky/A$AP Mob visual study

Use [documented research](visual-research/world-morphing/README.md), not newly retrieved music or video. The manifest indexes 144 internal reference frames and 48 sequences as of 2026-12-31:

| Video | Indexed frames | Research focus |
|---|---:|---|
| A$AP Forever | 24 | Continuing camera arcs and spatial handoffs; practical capture informs post |
| Tailor Swif | 24 | Surreal physical events, restrained performance, environment design |
| Kids Turned Out Fine | 24 | Visual continuity, spatial transitions and dream-state montage |
| L$D | 18 | Color, optical/reflection transitions and fluid portals |
| Yamborghini High (A$AP Mob) | 18 | Motion-led digital displacement and datamoshing |
| Sundress | 12 | Selective relative movement, temporal and window/portal research (do not claim a demonstrated frozen world) |
| Fukk Sleep | 12 | World design, lighting and title metamorphosis |
| Praise the Lord (Da Shine) | 12 | Synchronized parallel worlds, matched composition and labels |

Use exact observed sequence IDs/player times from the manifest and the private gallery. The A$AP study is internal reference-only; no media import, no protected music fetching, no cloning of distinctive artwork, shot sequences or branded assets. Original AURA visual storytelling must be grounded in the actual performance. Study broad craft principles, metadata, official production descriptions or muted authorized visual playback; keep unapproved third-party stills out of public Git.

Research source examples (credits/methods, not footage): [Whooden Studios, A$AP Forever production notes](https://whoodenstudios.com/asap-forever/) (practical camera rig), [D&AD Tailor Swif archive](https://www.dandad.org/work/d-ad-awards-archive/aap-rocky-tailor-swif) (surreal art direction), [Dexter Navy L$D director portfolio](https://www.dexternavy.com/new-page), [Airship Yamborghini High post/VFX project notes](https://airship.nyc/projects/yambo.html). Compare confirmed production notes with hypotheses and never present guessed node graphs as original filmmakers' implementation.

## Research acquisition record

For a new candidate/source record: resource ID, approved use, publisher and item/release URL, license and date checked, exact version/hash or source reference, local path/availability, OS/hardware compatibility, required approval, bounded proof, baseline/fallback, reviewer/outcome. Record actual source/model/asset rights separately. Keep public metadata non-sensitive; actual assets/weights/upstream source and review renders stay in Git-ignored production storage. Revisit selected sources when a shot demands them, not all at once.

## Helper verification recorded 2026-12-31

In an isolated temporary directory, Python syntax compilation and read-only CLI regression checks passed: original list 18, opt-in list 24, selected three IDs correctly listed, extended ID without opt-in rejected, bulk-fetch without explicit IDs rejected, no Private cache created. No actual network clone, install, third-party execution, model inference, workstation render or creative validation was attempted. Re-run read-only checks on the production host before sourcing actual dependencies.

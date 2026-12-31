# AURA Production Workspace Standard v1.0

**Owner:** IAMAURA · **Applies to:** all current and future videos, studio studies, assets and preset library work. · **Decision:** keep the Git source tree stable; consolidate private production files into one canonical workspace, with media on IAMAURA's external drive (approved 2026-12-31).

## 1. Why this change is required

Repository inspection on 2026-12-30 found six logical workspaces with mixed dependencies. Source code and documented legacy media locations are scattered; the public repository does NOT include or prove availability of the actual workstation media. Examples:

| Existing code / records | Observed documented legacy dependency | Target category (not an automatic move) |
|---|---|---|
| [Focus build](../StudioStudies/Cinema/Focus/README.md) | `../AMGL-Vol1/Private/Studio-clean.mp4` relative to StudioStudies | Library/Media/Footage (source or derived classification pending) |
| [Focus build](../StudioStudies/Cinema/Focus/README.md) | `StudioStudies/assets/paper.jpg`, `StudioStudies/worlds/watch.png`, `press.png` and Continuum portrait JPEGs | Library/Assets for cleared source package; project shot/asset workspace for authored derivatives |
| [Continuum review script](../StudioStudies/Cinema/Continuum/src/review.sh) | `StudioStudies/renders/Continuum.mp4`, root `Video.mp4`, deliverable beside source code | Library/Media for authorized originals; project Delivery or Review depending on approval |
| [Ice finishing script](../StudioStudies/Cinema/Ice/src/finish.zsh) | Shared `Cinema/plates`, per-project plates, `renders/IceCut.mp4`, local `.drp` | Shot Plates/Passes, Edit/Resolve project exports |
| [Visual source notes](../StudioStudies/SOURCES.md) | Poly Haven model renders and Lighting.blend under `AMGL-Vol1/Private/Period/` | Library/Assets package + approved Published/Blender asset or project-specific derivative |
| [AMGL source](../AMGL-Vol1/README.md) | Title settings, source graphs and previews split across source tree and local host | Git retains editable source and generators; local versions/previews/published packages in canonical workspace |

The old code contains hard-coded filenames and relative paths (and some Resolve scripts assume exact project/bin names and start renders). A global rename or naive drag-and-drop would break builds, media links and shot timing. **Never relocate, rename or delete originals as the first step.** We will inventory, create the new structure, copy with hashes, relink a duplicate, compare and then seek approval before retiring legacy paths.

## 2. One canonical workspace, three data classes

The AURA Git checkout holds the source. **The external drive is the official home for media.** `Private/...` stays the portable name for every private path, but it now covers two places:

| Logical path | Real location |
|---|---|
| `Private/Library`, `Private/Projects`, `Private/Cache`, `Private/Archive` | The registered media folder on the external drive |
| `Private/Admin`, `Private/Upstream` | Git-ignored `Private/` on the computer |

- Each computer registers its folder once with `python3 Production/workspace.py storage --set "<folder on the drive>"`. The location is saved in ignored `Private/Admin/LocalConfig/storage.json`; never commit a real drive path.
- `python3 Production/workspace.py where Private/Projects/off-trends` prints the real location. Use it for Blender, Resolve, FFmpeg and any script that opens files directly. Do not create `Private/Projects`, `Library`, `Cache` or `Archive` by hand inside the repository.
- The tools check a marker file on the drive. If the drive is missing or is not the registered one, stop and ask for it. Never fall back to the internal disk.
- Do not use symlinks. Eject the drive before unplugging; ExFAT has no journaling.
- The drive is the working copy, not a backup. Keep a second copy of originals and masters elsewhere.
- Existing folders on the drive stay put: `Cinema/` holds earlier World Shift and Off Trends work, and `Library/BlenderAssets/` is the existing CC0 asset library. Treat both as legacy locations to use and reference, not to move.

```text
AURA-CONTENT-EDITING-ENGINE/
├── Production/                       # tracked policy, tools, catalogs, templates
├── StudioStudies/                    # existing tracked source + project packets
│   └── Cinema/
│       ├── Continuum/
│       ├── Focus/
│       ├── Ice/
│       └── src/
├── AMGL-Vol1/                        # existing tracked title source + generator
└── Private/                         # logical name; media folders resolve to the external drive; NEVER commit
    ├── Admin/
    │   ├── Inventory/                # local media inventory and duplicate candidates
    │   ├── Migration/                # reviewed mapping, receipts, relink/rollback
    │   └── LocalConfig/              # machine-specific paths; no public secrets
    ├── Library/
    │   ├── Media/
    │   │   ├── Footage/              # source takes, camera cards, authored originals
    │   │   ├── Audio/                # original masters, stems, vocal takes
    │   │   └── Stills/               # original camera/imported stills
    │   ├── Assets/
    │   │   ├── 3D-Models/
    │   │   ├── Materials/            # complete PBR packages
    │   │   ├── HDRI/
    │   │   ├── Textures/
    │   │   ├── Photography/
    │   │   ├── Illustration/
    │   │   ├── Fonts/
    │   │   ├── Motion-Elements/
    │   │   └── LUTs/
    │   └── Published/                # tested, approved and reusable AURA assets
    │       ├── Blender/
    │       ├── Fusion/
    │       ├── Resolve/
    │       ├── Graphics/
    │       └── Presets/
    ├── Projects/
    │   ├── world-shift-focus/
    │   ├── world-shift-continuum/
    │   ├── world-shift-ice/
    │   ├── world-shift-shared/
    │   ├── studio-studies/
    │   └── amgl-vol1/
    ├── Upstream/                     # separate audited third-party Git acquisitions
    ├── Cache/<project-id>/           # regenerable caches, test scratch, intermediates
    └── Archive/                      # approved frozen copies + retirement receipts
```

**Category rules**

- Original media: one logical master per source ID in Library/Media; do not rename original camera files or detach their sidecars/card structure. Preserve raw card directories when needed. For professionally delivered audio, retain original sample rate/bit depth, channel layout and exact source file. A project references source IDs; do not duplicate full-resolution originals for each edit except explicit portable archive/backups.
- Acquired production assets: one package folder in Library/Assets/<category>/<asset-id>/<source-version>/ with `original/`, `license/`, `asset.json`, optional `preview/`, and only cleared derivatives in `working/`. Preserve glTF .bin, texture filenames, UV maps, HDRI, ZIP content and other paired files together. Use consistent categories: complete PBR under Materials; the same denim set must not also live as three separate asset copies. Provider screenshots are not production material. Public approved reference-only galleries remain in the tracked project production directory; local supplementary reference evidence is separate in project 01_Preproduction/References. The updated optional materializer stores additional stills at project 01_Preproduction/References/downloaded/<reference-id>; it validates and copies a matching legacy references-for-assets/ still when present without removing the original. Legacy cache evidence stays local, not in final asset library.
- Published library: only approved reusable **versioned** derivative assets can be promoted here; never promote raw downloads, test variants, protected artwork or a reference image just because it is available. Authoring masters remain in the originating project or existing public source folder as appropriate. Promote by copying/packaging with manifest, preview, version, compatibility, attribution, and dependency list. For Blender, use the reviewed Published/Blender folder as the optional local Asset Browser library (not broad raw source root); retain a pinned version per shot and do not automatically update linked hero assets. Do not change user preferences without approval.
- Cache: regenerable only; no unique source, master, unbaked simulation or irreplaceable lookdev. Include cache key and rebuild instructions; invalidate safely only after review.
- Archive: backups/frozen release and migration retirement records; not a dumping ground. Store a verified backup on a separate owned volume or approved backup service; ignored files are NOT protected by Git. Do not sync private files externally without explicit authorization.

### Project-local structure

```text
Private/Projects/world-shift-focus/
├── 00_Admin/                      # project.json, dependency/decision records
├── 01_Preproduction/
│   ├── Briefs/                     # local production briefs
│   ├── References/                 # local cleared/private visual evidence
│   ├── Storyboards/                # storyboard and treatment (original)
│   └── Shot-Plan/
├── 02_Media/
│   ├── Links/                      # manifest maps library media IDs -> local paths
│   ├── Proxies/
│   ├── Selects/
│   └── Working-Audio/              # derivative cues if approved, never overwrite master
├── 03_Assets/
│   ├── Custom/                     # original project-specific objects, artwork
│   ├── Derived/                    # adapted lookdev, versioned outputs
│   └── Links/                      # asset IDs, versions, rights records
├── 04_Shots/
│   └── sh-020/                     # example; only create from approved actual shot IDs
│       ├── 01_Input/               # approved shot plate/link and metadata
│       ├── 02_Blender/             # versioned .blend working scenes
│       ├── 03_Fusion/              # editable .comp/settings as appropriate
│       ├── 04_Plates/              # clean or rendered shot plates, distinct from originals
│       ├── 05_Passes/              # organized render passes/image sequence per version
│       ├── 06_Composite/           # shot publication and comp output
│       └── 07_QA/                  # specific proof and comparison
├── 05_Edit/
│   ├── Resolve/
│   │   ├── Project-Exports/        # .drp exports / explicitly approved .dra archives
│   │   └── Timeline-Exports/       # OTIO/EDL/AAF if supported and reviewed
│   ├── Fusion/
│   ├── Graphics/
│   ├── Color/
│   └── Audio/
├── 06_Review/
│   ├── Lookdev/
│   ├── Previews/
│   ├── Contacts/
│   └── QA/
├── 07_Delivery/
│   ├── Masters/
│   ├── Social/
│   ├── Stills/
│   └── Checksums/
└── 08_Backup/                      # local checkpoint exports; not sole backup
```

Do not move, manipulate or copy the active Resolve project library database itself while it is in use. Use native project export/archive/backup and restore into a separate test project via the installed Resolve UI. Local `.drp` export does not include all source media; a project archive depends on selected options. Validate a restore before any legacy cleanup. Do not assume `.otio` holds media or preserves all Fusion effects; retain corresponding editable scene/comp/project exports.

## 3. Stable names and manifests

| Entity | Examples |
|---|---|
| Project ID | `world-shift-focus`, `amgl-vol1` |
| Source media ID | `med-000001` (stable, independent of filename) |
| Library asset ID | `ast-denim-fabric-polyhaven` |
| Shot | `sh-020` or existing approved project identifier; record mapping to prior shot names |
| Working scene | `world-shift-focus_sh-020_lookdev_v003.blend` |
| Published shot image sequence | `.../05_Passes/v003/beauty/world-shift-focus_sh-020_beauty_v003_000001.exr` |
| Review export | `world-shift-focus_review_v012_1080x1920_30fps.mp4` |
| Delivery master | `world-shift-focus_master_v004_1080x1920_30fps.mov` |

Use portable lower-case ASCII slugs, zero-padded version and frame digits, no “newfinalfinal” names, no overwrite of approved outputs. Preserve original filenames/PBR package member names. Do not rename content-addressed files without updating manifests. Version working scenes, plates, comp, title controls and export separately; maintain current approved IDs in the project manifest instead of ambiguous “latest” folders. Declare FPS as numerator/denominator, actual frame count/timebase, frame numbering start, source clip offset, in/out semantics and audio range. No presumed 30 fps on unrelated videos; verify actual input.

Use [local manifest templates](workspace/) for media, assets, projects and explicit migration mapping. Project-specific original source and timing belong in ignored Private data; tracked repository contains non-sensitive source paths/schema and approved creative documentation. A media record maps source ID to original filename, verified local relative path or authorized external identifier, SHA-256, byte size, stream properties (codec, rate, dimensions, audio, timecode where present), rights and status. An asset record includes package members, per-file hashes, exact item/license/retrieval, preview, technical characteristics, dependencies and approvals. A shot record links stable IDs and selected versions to project timebase, working scene/comp, passes, review and approved output; record actual paths and status. Prefer existing provenance ledgers for historical assets and cross-reference them rather than silently replacing them. Never store private absolute paths in Git.

## 4. Run the organization tools locally

From the AURA Git checkout (on Windows substitute `py -3` if appropriate):

```sh
# Once per computer, with the external drive connected:
python3 Production/workspace.py storage --set "/path/to/media-folder"

# No filesystem changes:
python3 Production/workspace.py init --dry-run

# Create the directory structure for all registered projects on the drive:
python3 Production/workspace.py init

# Create only a selected project and confirmed shot ID:
python3 Production/workspace.py init --project world-shift-focus --shot world-shift-focus:sh-020

# Inventory recognized untracked media across the repo.
python3 Production/workspace.py inventory

# If needed, add an explicitly authorized media folder/drive path and hash files.
python3 Production/workspace.py inventory --hash --scan-root "/path/to/authorized/media-folder"

# Draft actual mappings from the inventory using migration-plan.example.json.
# Save the reviewed plan inside Private/Admin/Migration; never commit it.
python3 Production/workspace.py copy --plan Private/Admin/Migration/focus-plan.json
python3 Production/workspace.py copy --plan Private/Admin/Migration/focus-plan.json --apply
```

The last command copies only explicitly named regular files with expected SHA-256 into Library/Projects, validates output bytes, refuses conflicting destinations, records a receipt and retains originals. It requires `reviewed_for_copy: true` in the plan. Nothing automatically categorizes, moves, deletes, updates a project, opens an attachment, or executes an upstream package. Never apply an unreviewed plan. Inventory excludes tracked files, third-party checkout cache, admin outputs, transient root cache and symlink dirs; reports recognized media candidates (extension hints, not source-ownership classification). A `.dra` directory is flagged for manual review; packaged projects/card structures need complete mapping, not partial copying. Full hashes can take substantial time; run non-hash first and hash candidate sources before copying. It does not recursively scan unspecified volumes, inspect Resolve databases, detect all formats, decode stream properties, or determine approval. Use installed ffprobe/Resolve/Blender manually for stream/property validation. Copy preflight checks free space on the media drive; separately verify backup capacity and concurrent writers. Do not run while original files are changing. Treat duplicate hashes as review candidates, never permission to delete.

## 5. Migration & validation gates (Astra)

| Gate | Agent responsibility | Required evidence |
|---|---|---|
| M0 inventory | Confirm actual workstation checkout/location, media drives, Blender version, Resolve edition, active project and known-good render. Inventory all authorized locations; identify files not owned/eligible for production. | Private inventory; counts, total bytes, exceptions; no guessed filenames. |
| M1 plan | Classify originals vs derivatives, working vs published, archived vs scratch; trace every active script and application reference. Propose exact destination for each file/package, version and owner; resolve duplicates via hashes, keep card/PBR/scene bundles intact and check disk/backup. | Reviewed copy plan, dependency map, backup receipt, unresolved paths. |
| M2 copy | Initialize workspace, verified copy using actual hashed mappings. Keep old files in place; do not regenerate originals. | Copy receipts; all required files verified and present. |
| M3 relink in duplicate | Export backup of active Resolve project using supported UI; duplicate/import only test project. Relink source clips, bin mapping, proxy links and plate references; update working-copy Blender external dependencies using relative paths where sensible; inspect missing files and render. Parameterize source scripts with explicit local path config, maintain compatibility for old project until approved. | No offline/missing media, verified scene dependencies, project version, updated test paths, tests for path-with-spaces and cross-host mapping. |
| M4 parity | Re-render representative still/motion and final baseline from duplicate. Confirm source audio unchanged, correct frame count/offset, aspect/FPS, colors, transforms, frame start/end and audio sync. Compare known-good baseline visually and checksum comparable decoded audio/frame streams when feasible; document nondeterministic renders rather than promise identical bytes. | Shot proof, ref and path records, QA sign-off. |
| M5 cutover | Owner accepts new location and duplicate. Update local project mapping/bin labels/scripts with preserved source and verified rollback; use canonical workspace for new files only thereafter. | Signed-off relink checklist + backup and rollback instructions. |
| M6 retire | **Separate explicit owner approval** for any legacy rename/move/deletion after backup restore and all dependent projects have validated. Archive eligible old copies as agreed; never remove original master solely because duplicates exist. | Final source integrity and restore verification, approved retirement receipt. |

### Resolve media pool bins (target for the duplicated project; not active project edits)

Use names that match on-disk role and stable IDs: `01_Source_Footage`, `02_Source_Audio`, `03_Proxies_And_Selects`, `04_Graphics_And_Stills`, `05_VFX_Plates`, `06_VFX_Composites`, `07_Timelines`, `08_Review`. The existing World Shift assembly scripts look in the root bin by exact names; refactor lookups non-destructively before reorganizing any established bin. Organize by shot/version where appropriate; do not reuse clip names for different files. Preserve user timeline grades/tracking/Fusion graphs.

### Existing pipeline adaptation

Never bulk-edit path strings. Inventory all current local paths used by scripts/UI, manifest, Review.html/Catalog.html and Blender/Fusion dependencies. Introduce a local compatible path mapping with project stable IDs, an explicit `legacy` read fallback, and target destination resolved before writing. Source scripts should use the mapping only after verified migration; fail on missing or ambiguous inputs; never silently fall back to an unrelated file. Commit source code changes and non-sensitive schema in a separate project migration commit after parity, not personal local path maps. Keep the existing Git paths so Astra can still find the production packets and source generators. All current production prompts must start with this workspace audit and continue the source acquisition policy.

## 6. Reference implementation sources

- [Blender Studio — project file structure](https://studio.blender.org/tools/pipeline/file-and-naming-conventions/project-files-folder-structure) and [project folder setup](https://studio.blender.org/tools/tools/scripts/project-tools/folder_structure_setup): distinguish production assets/shots from exploratory work, use an intentional project hierarchy.
- [Blender Asset Libraries manual](https://docs.blender.org/manual/en/4.5/editors/preferences/file_paths.html): local asset libraries reference directory locations; verify current Blender version and asset link behavior before changing preferences.
- [DaVinci Resolve reference manual](https://documents.blackmagicdesign.com/UserManuals/DaVinciResolveReferenceManual.pdf): project exports, archiving and media options. Test on installed Free version.
- [OpenTimelineIO docs](https://opentimelineio.readthedocs.io/en/latest/): interchange tracks/time information with external media references; test Resolve support and loss cases.

Read [Production improvement roadmap](PRODUCTION_EVOLUTION.md) for the next initiatives beyond folder cleanup and [Upstream tooling](UPSTREAM_TOOLING.md) for candidate tools. This standard does not claim any real workstation files have already been moved or that any host application has been relinked.

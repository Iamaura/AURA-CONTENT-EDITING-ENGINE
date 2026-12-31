# Blender production asset acquisition

## Standing authorization

Astra should actively source and download real production files, not merely view asset webpages or copy their thumbnails. Independently acquire free, verified CC0 materials, models, and HDRIs from official sources when they are useful for the assigned project. Import, customize, light and animate them locally in Blender; use the resulting original compositions in project lookdev and eligible commercial videos. Do not wait for individual download approval for qualifying files. This authorization does not waive the artist's review gates or clear a third-party brand, likeness, recording or other independently protected material.

## Approved source starting points

| Asset | Official source | Get the actual production files |
|---|---|---|
| Denim fabric | [Poly Haven](https://polyhaven.com/a/denim_fabric) | Full PBR map set; use fine weave and physically plausible roughness on clothing. |
| Worn wood | [Poly Haven](https://polyhaven.com/a/wood_table_worn) | Texture set; use true-scale grain, worn finish and surface variation. |
| Vintage video camera | [Poly Haven](https://polyhaven.com/a/vintage_video_camera) | Complete model and associated texture files; inspect and avoid unauthorized branding in final art. |
| Portable cassette player | [Poly Haven](https://polyhaven.com/a/portable_cassette_player) | Complete model and texture set; use credible proportions and hardware details. |
| Digital wrist watch | [Poly Haven](https://polyhaven.com/a/digital_wrist_watch) | Complete model package; adapt the display and detailing to the original asset brief. |
| Paper 001 | [ambientCG](https://ambientcg.com/view?id=Paper001) | Verify current CC0 terms and acquire PBR package for paper/print lookdev. |
| HDRI studio and location lighting | [Poly Haven HDRIs](https://polyhaven.com/hdris) | Select an appropriate rights-cleared environment; acquire an HDR/EXR environment rather than a JPEG preview. |

License evidence: [Poly Haven asset license](https://polyhaven.com/license); [ambientCG license](https://docs.ambientcg.com/license/). Verify current terms and exact item before use. This list is a starting point, not an exclusive catalog or an instruction to force every asset into every scene.

## Acquisition and ingestion workflow

Check the existing CC0 library before downloading anything: open `Library/BlenderAssets/registry.json` in the media folder on the external drive. `Private/Library/...` paths below resolve to that drive.

1. Inspect the project's asset brief and checked-in visual references. Identify the exact material, prop or lighting environment needed; use sources that match physical references and shot scale.
2. Open the official asset page, verify license and download options, select the complete package. Prefer 2K for ordinary lookdev, 4K for close-up hero materials where justified, and higher only when the shot and available memory require it. Download the missing maps/mesh dependencies, not just the diffuse JPEG; use the provider's download mechanism or documented API, never guessed CDN paths.
3. Store raw packages and extracted files in the canonical `Private/Library/Assets/<category>/<asset-id>/<source-version>/` (Git-ignored); original package under `original/`, license evidence under `license/`, optional preview and local asset record. Preserve original files and relative dependencies; keep production files separate from `production/visual-references/`. Never publish model binaries or texture packs to this public repository without separate authorization.
4. Record source/creator, asset ID, item and license URLs, retrieval date, file names, hashes, selected resolution/format, target project/shot, local relative paths, and rights review/usage status. Retain license evidence and update the existing `StudioStudies/assets/registry.json` provenance ledger (or project's established compatible registry). Do not mark a file complete until downloaded and opened.
5. Import supported geometry into Blender, including all dependencies; inspect topology, dimensions, normals, UVs and material slots. Prefer non-executable asset formats when possible; do not enable automatic scripts, install add-ons, or execute bundled code. Keep the source immutable and adapt a versioned copy.
6. Assemble PBR materials using the correct image color spaces: color textures such as base color generally use sRGB; roughness, metalness, normal and displacement maps are data (Non-Color). Connect a Normal Map node with the correct convention. Set physically credible mapping scale, test displacement where required, and set lighting via the appropriate HDRI/world nodes when applicable. Avoid broken textures or missing mesh dependencies.
7. Produce a still and/or short motion proof with actual scene lighting and camera distance. Compare it to the physical/reference brief (surface texture, proportion, lighting, shadow/contact and lens behavior). Record imported file names, Blender version and the proof path. Keep materials reusable, name them consistently, and prepare the render for the existing Resolve/Fusion workflow. Iterate before final rendering; do not substitute a cartoon placeholder without approval.

## Guardrails

- Do not spend money, install software/dependencies, download executable add-ons, scrape music-video media, or accept restrictive/unknown licenses automatically. Flag unavailable assets or access restrictions rather than bypassing them.
- CC0 production assets are distinct from the reference-only galleries. Copyright clearance for a mesh or photo is not automatic clearance for an identifiable person, trademark, product trade dress, or real currency reproduction. Follow the existing original-design and fictional-film-prop specifications.
- Preserve the artist's audio and source media; retain the approved visual direction, versioned working copies, and review/QA requirements. Download files locally; commit documentation and provenance metadata only unless separate permission allows more.
- Report actual downloads/imports/render results, not just links or intentions. If network or software access prevents ingestion, report the exact blocker and an actionable handoff.

## Supporting upstream tooling

Consult [AURA Open-Source Production Infrastructure](UPSTREAM_TOOLING.md) and the [18-repository catalog](upstream-tools/catalog.json) for Poly Haven's official Asset Browser add-on/API, Blender MCP, BlenderProc, compositor tools, and production pipeline candidates. Actual eligible CC0 asset acquisition remains authorized. Source review/fetch does not authorize add-on installation or external code execution: use existing tools or request approval for new integrations. Store source repositories under ignored `Private/Upstream/`, production asset files under ignored `Private/Library/Assets/`. Legacy `Private/BlenderAssets/` and scattered project assets remain intact until verified migration. See the [Workspace Standard](WORKSPACE_STANDARD.md).

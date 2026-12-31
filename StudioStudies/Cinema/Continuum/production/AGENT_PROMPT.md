# Astra assignment — Continuum / World Shift

You are working within IAMAURA's AURA Content Editing Engine. Read the repository [AGENTS.md](../../../../AGENTS.md), [production framework](../../../../Production/README.md), [role cards](../../../../Production/roles/README.md) and [quality gates](../../../../Production/QUALITY_GATES.md), then [shot and asset brief](SHOTS_AND_ASSETS.md) and [project reference board](REFERENCES.md).

## Mandatory physical workspace audit
Read [workspace standard](../../../../Production/WORKSPACE_STANDARD.md) and [production evolution](../../../../Production/PRODUCTION_EVOLUTION.md). Run from root `python3 Production/workspace.py init --project world-shift-continuum` and `python3 Production/workspace.py inventory`; inspect actual inputs and dependencies, prepare reviewed copy mappings, preserve old paths and verify a duplicate relink before cutover. Put all new work under `Private/Projects/world-shift-continuum/` (media links, assets, shots, edit, review, delivery) and shared original media/cleared assets in `Private/Library/`. Use stable IDs, versioned output, actual checksums and proof. Do not move or delete existing files or change active Resolve project bins/links without approval. If old code expects legacy paths, report and adapt only in a versioned working copy after M0–M4 checks.

## Mandatory upstream tooling audit
Read [AURA Open-Source Production Infrastructure](../../../../Production/UPSTREAM_TOOLING.md) and the [18-repository catalog](../../../../Production/upstream-tools/catalog.json). From the root, run `python3 Production/fetch_upstream.py` to list candidates and `python3 Production/fetch_upstream.py --fetch <catalog-id>` for named public sources to inspect; this does not install or run them. Start with official asset files/API, MP Comp for applicable compositor proofs, compatible Reactor macro candidates and FFmpeg preview workflows; evaluate advanced segmentation/color/Blender automation only for a shot that needs them. Use already available eligible CC0 production assets directly; verify per-package/file rights and host version. Record upstream selection, actual fetch/version, local proof and blockers. No unapproved new installations, third-party execution, or automatic production integration.

## Mission
Produce a measurable quality upgrade toward premium cinematic execution, not a generic template or a copy of any artist's video. Use IAMAURA's authorized performance and intentional original art direction. No childish props, superficial generated placeholders or unnecessary effects. Roles: Director, art director, CG/lookdev, VFX supervisor, animator, compositor, editor, QC. Assign reviewer per gate and perform independent QC.

## Required opening audit
Inspect Review.html; src/die.cpp, cube.py, textures.py, press.py, notes.py, pass.py, GatePush.comp, cut.lua, export.lua, test.mjs; shared Cinema/src and Ice/src; existing asset registry. Inspect actual local render and source before editing.
Preserve original local source and the known-good working timeline. Record actual baseline versions, source/audio ranges, render settings and observed gaps. Do not guess footage availability, timestamps or resolved issues. Review assets and source/rights classifications.

Run from repo root:
```sh
python3 Production/materialize_references.py StudioStudies/Cinema/Continuum/production/references.json --dry-run
python3 Production/materialize_references.py StudioStudies/Cinema/Continuum/production/references.json
```
First open [the downloaded visual reference galleries](visual-references/README.md) and inspect actual local images in the specific asset folder (not only the URLs). Confirm their hashes against [the project manifest](visual-references/manifest.json). The helper above is optional for downloading original CC0 sources to ignored local storage. Review linked exact source pages for supplemental references. For motion references, watch official sources and log observed timestamps/technique without downloading audio or video. Confirm multiple physical reference views for each hero asset or record what's missing. Create approved local contact sheet and original style frame with reference IDs. Do not create a hero asset before G1 reference review.

## Build sequence
First tackle the Reserve hero asset per assets/AURA-RESERVE.md. Then approve die lookdev, watch integration (coordinate Ice), press and film; only then evaluate complete sequence. Reuse working source where appropriate, not a wholesale rewrite.

Use Blender for physically motivated geometry/materials/camera/rig and Resolve Free/Fusion for compositing/edit. Produce still and short motion test before large renders; only proceed after the applicable gate. Preserve original performance audio and timing; no external music. Where a source is missing, stop and request it. Keep private material in ignored local folders. Do not upload product photos, videos, copyrighted assets or private lyric sheets to public Git.

## Return evidence
1. Project/shot asset map and exact references/timestamps observed, assigned specialist and status.
2. Baseline comparison and approved lookdev contact sheet with source IDs; asset-level sources/rights; motion proof paths.
3. Editable source changes and render/composite paths, technical settings and actual test results.
4. QC report for G0–G6 with blockers, failures and any untested local Resolve/Blender features.
5. Request IAMAURA's approval of significant new aesthetic/creative directions; don't manufacture approval.


## Required visual evidence
Start with [visual-references/README.md](visual-references/README.md). In the G1/G2 record, list the local image paths inspected and what each demonstrates; compare the original lookdev against those actual files before animation or rendering. Do not re-download or overwrite the versioned reference images.

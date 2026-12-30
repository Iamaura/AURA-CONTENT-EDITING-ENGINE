# Shared reference catalog and galleries

Open the [downloaded visual reference index](visual-reference-index.md) and [full image manifest](visual-reference-manifest.json). These curated images are now physically available under every project's `production/visual-references/<asset-id>/` — not just links. Per-file sources, creators, license URLs, exact hashes and preview transformations are recorded. Galleries are reference-only and independently licensed.

[Machine-readable catalog](catalog.json) contains exact item links and reference use/anti-use notes. Each project selects its own subset in production/references.json. Motion references must be viewed via original sources and exact in/out logged by the assigned agent. No copyrighted audio/video gets copied or downloaded. The optional materializer's direct downloads remain limited to explicitly marked CC0 JPEGs; links to real objects are for observation only unless separately cleared. Existing source registry hashes are expected where known; fresh dice photo has no pinned content hash yet and must be verified at first acquisition.

The materializer writes local `references-for-assets/<ID>/reference.jpg` and local `manifest.json`, never a production registry or a public media commit; it does not replace the curated versioned galleries. Inspect actual files and approved reference sheets before lookdev. A missing file is a blocker, not approval to invent. For other stills or angles, capture original photographs or collect specifically authorized source files locally and record source, author and license. The project boards document their intended application.

## Reference versus production assets

The curated JPEG galleries and their optional materializer are for visual research. They do not restrict Astra from acquiring complete, rights-cleared production asset packages from official sources. For full Blender PBR maps, HDRIs, and meshes, follow [Blender asset acquisition](../BLENDER_ASSET_ACQUISITION.md). Record their independent provenance in the production registry; never treat a reference gallery entry as automatic production clearance.

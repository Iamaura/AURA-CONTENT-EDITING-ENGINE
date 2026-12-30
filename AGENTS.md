# AURA agent operating instructions

This repository is IAMAURA's content editing engine. Preserve its music-first artist identity, owned performance, and existing DaVinci Resolve Free / Fusion / Blender workflow. Read [Production/README.md](Production/README.md) before work.

## Mandatory before building ANY video, preset, or asset
1. Open the closest project's `production/AGENT_PROMPT.md`, `SHOTS_AND_ASSETS.md`, and `REFERENCES.md`. For a new project, instantiate the [packet template](Production/templates/PROJECT_PACKET.md) and asset briefs. Do not start an unbriefed asset.
2. Read the [role handbook](Production/roles/README.md); specify which specialist responsibilities are being performed and which role independently reviews the output. An agent may fill multiple roles, but review evidence is mandatory.
3. Inspect the existing source, local footage and audio timing; preserve the known-good edit and work on a versioned duplicate. Never invent timestamps or claim to have watched footage that is not accessible.
4. First inspect the actual checked-in files under the project's `production/visual-references/<asset-id>/` and the accompanying manifest and gallery. Annotate visual evidence before lookdev. If additional original CC0 sources are needed, materialize designated licensed stills locally with `python3 Production/materialize_references.py <project>/production/references.json`. Open linked motion/production references and record observed timestamps manually. Treat third-party videos/product photography as reference only, never as edit assets without clearance; do not download their audio or video. Get the visual brief approved before expensive rendering.
5. For every hero asset: inspect tangible physical references (front/side/detail or equivalent), show an original still/lookdev test and a short motion test, obtain acceptance before full shot production. Do not substitute vague prompt adjectives or cartoon placeholders.
6. Follow [shot gates, handoffs and QA](Production/QUALITY_GATES.md). Record actual version, input hashes, reference IDs, test results, outstanding blockers and approvals. No claims of completion without evidence.

## Hard constraints
- Do not overwrite a user's timeline, source media, manually edited preset, approved render, local database, or shared asset.
- Keep footage/audio/lyrics, review exports, model binaries and unapproved licensed media/reference photos local per .gitignore. This is a public source repository. The artist has authorized the curated openly licensed reference-photo galleries in `production/visual-references/`; keep their per-file attribution and reference-only status. Do not commit other imagery without separate authorization and license review.
- Keep authorized original audio unchanged unless IAMAURA requests audio changes. Do not use external music as a substitute.
- Draw inspiration from broad techniques; no copying a reference video's actual artwork, scenes or sequence. Use original design or documented rights-cleared assets. Royalty-free does not mean unrestricted redistribution.
- Physical realism is a target, not permission to reproduce legal tender, platform artwork or branded product trade dress. The Aura Reserve asset must follow its [fictional film-prop specification](StudioStudies/Cinema/Continuum/production/assets/AURA-RESERVE.md). Invented engagement values are clearly fictional in context.
- Prefer Resolve Free-compatible native Fusion graphs and Blender first. Test on the actual installed host; label unverified/Studio-only features. No purchase or dependency installs without approval.

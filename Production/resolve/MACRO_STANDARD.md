# Reusable Fusion macro and preset development standard

Native AMGL Vol. 1 is the existing packaging precedent. AVFX (original visual effects) and AFL (film looks) are proposed namespaces only, not new shipped libraries. Do not create a competing pipeline. Extend existing asset and effects registry, one qualified system at a time.

## Phase gates
1. R&D: choose supported nodes from [registry](nodes.json), verify host availability, source/license and artistic necessity. Prefer tiny editable graph.
2. Build: use synthetic fixtures, typed inputs, deterministic seed as needed; no global preferences or production media changes.
3. Package: save ungrouped source and a selected-control Macro .setting. For Edit titles/transitions/effects, verify actual template category/path on the installed host; do not blindly overwrite existing AMGL. See Fusion manual chapter 6 and AMGL manifest.
4. QA: test exact version/edition, clean scratch project and relocated roots; missing dependency fails with useful error. Test alpha, raster, font, aspect, fps, handles, minimum/maximum duration, single frame, preview vs final, repeated render and controls.
5. Promote: versioned artifact/hash, preview, independent motion review and artist approval; no implicit G0–G6 bypass. Rollback = keep existing approved macro unchanged.

## Manifest contract
- Stable macro ID, human name, semantic version, category, source graph relative path and hash, packaged .setting path and hash.
- Tested Resolve edition/build, OS/hardware, source commit, exact tool and port IDs, plugin/font versions and licenses (no unauthorized binary redistribution).
- Inputs/outputs (image, alpha, data, point, scalar, 3D), alpha association, color space, intended raster/fps, supported durations, source handles.
- Each public control: stable internal identifier, artist-facing label, purpose, data type, units, default, min/max, animation policy, dependency/range validation. Progress normalized to [0,1]; seed fixed by explicitly published value. Group advanced knobs behind simple artistic controls; limit controls to useful ones.
- Test fixtures, acceptance, observed results and limitations, resource/performance notes, fallback, preview evidence and approval status. Do not store private paths/media in public manifests.
- Version migration rules: additive compatible controls are minor; breaking port/default/layout behavior requires major and explicit migration; a patch preserves contract and passes regression. Never silently change shipped settings.

## Recommended controls
Progress, timing, amplitude/strength, world/word coupling, edge softness, optical or physical scale, protection matte, quality/diagnostic mode, seed and reduced motion as appropriate. One clear primary action. Defaults meaningful but not a universal artistic treatment. For a transition first/last frame maps precisely, except one-frame state policy documented. Stable operator names for expressions, no accidental references to MediaIn1 if input is actually independently supplied.

Store original code and graphs, not unlicensed third-party packages. Inspect Reactor/Fuses individually per upstream policy; no install/execution without approval. Macro metadata and source are not proof that embedded Resolve Free loads it. Use FUS-004, FUS-003, PERF-001 and relevant motion/creative cases.

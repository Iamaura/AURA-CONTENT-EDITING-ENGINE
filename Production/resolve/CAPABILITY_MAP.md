# Resolve Free capability audit

## Baseline and evidence

Last repository-recorded authoring environment is **DaVinci Resolve Free 21.2.2 build 9** ([AMGL manifest](../../AMGL-Vol1/manifest.json), [GatePush](../../StudioStudies/Cinema/Focus/src/GatePush.comp)). Blackmagic's official release notes list Free 21.2.2. Current workstation edition/build/access must be verified separately; no local Mac access or test occurred in this audit. The official 21.1 feature and codec comparison is a documented baseline, not an exhaustive 21.2.2 entitlement guarantee. See [sources](sources.json).

At audit baseline, AURA had 3 AMGL titles, 41 effect records (24 tested, 9 ready, 4 plan, 3 in-cut, 1 shoot) and 27 main upstream catalog entries (7 tested, 6 source_fetched, 13 candidate_not_installed, 1 built_into_host). These are historical counts, not new validations. Read live [effects](../effects/effects.json) and [tools](../upstream-tools/catalog.json); some historical notes use earlier counts. A still-image test is not motion qualification. Current source includes original Python/C++/Swift plates, Lua assembly and exported Fusion comps.

## Classification

| Class | Meaning | Policy |
|---|---|---|
| documented_free | Conventional native capability documented for Free | Current exact-host check required |
| studio_only | Edition-restricted in official comparison/notes | Never select as native Free route; use fallback or stop |
| host_check | Individual tool, platform, codec, method or patch uncertainty | Check installed tool/port and supported legal invocation first |
| external_route | Independent authorized tool can solve problem | Check existing approval, version, rights, resources and outputs |
| aura_development | Original AURA component/contract, not implied completed | Implementation and proof separate |

Every registry row has stable ID, page, category, source references, benchmark and route. All start host_status=not_run. A separate private run may record pass/fail/blocked/not_applicable; these mean only the described bounded operation on stated host. No old build, generic manual, provider marketing, registry status, or existence of a .comp is a current test.

## Operational decision table

- **Edit:** standard trims, multicam, markers, compound clips, keyframes, conventional retiming, cache/proxies. Validate offsets, frame endpoints, audio tracks and nested timeline behavior. AI beat, transcription, scene cut, Speed Warp and AI assisted editorial features excluded from Free dependencies. Existing local musical intelligence must use authorized audio, human-verified lyrics and frame cues.
- **Fusion:** core nodes, manual roto/key, point and planar tracking, Text+, macro/graph workflow; verify individual 3D, particles, Warp/Fuse/OFX/USD and version-dependent ports. Camera tracker, Magic Mask, specialized vector warp, deep-image and Cryptomatte workflows and advanced multilayer pipeline are Studio-restricted. Render independent Blender beauty/data passes or approved external matte/flow where needed.
- **Color:** conventional primary/secondary correction, scopes and managed transforms. Film Grain, Halation, Film Look Creator, advanced NR and DCTL are Studio-restricted; use original independent photochemical-inspired curves, localized diffusion and procedural grain instead. Not an algorithm clone.
- **Fairlight:** monitor locked artist master; conventional mixer, buses, meters and automation. Don't alter master; Elastic Wave limited to separately authorized non-master material. Timeline sample rates >=96 kHz restricted by comparison; preserve high-quality original and disclose unavoidable conversion.
- **Media/Deliver:** image sequences, proxies, cache and render-in-place; general Free ceiling UHD / 60 fps (verify exact portrait raster, output codec/profile, OS and bit depth; no claim that all encodes at the ceiling work). Above UHD or >60 fps timeline/render is a Studio boundary. Keep high-resolution sources/plates; conform deliverable to licensed supported range, no bypass. Specific alpha, EXR channel/profile, hardware encode/decode and bit depth require round trip. No proxy-quality final exports.
- **Automation:** official comparison lists scripting API as Studio-restricted; reference manual labels external control preference Studio only. Existing Workspace > Scripts Lua route is historical AURA implementation, not a blanket promise. Verify each permitted method on a scratch project using official in-host documentation. No external connection, preference patch, hidden API or license circumvention. OTIO/manual import is an independent fallback, not full Fusion/grade transfer.

## Host preflight (authorized workstation only)

1. Confirm current branch and source version, private storage standard and approved scope; stop if required media drive absent. Do not reset uncommitted work or touch a known-good edit.
2. Read About Resolve for actual edition/version/build and installation distribution; record OS, GPU/RAM, free disk and Blender/FFmpeg versions from read-only [studio.py](../studio.py). Version claims require actual observation. The existing inventory reports app version, not license entitlement.
3. Inspect relevant Effects Library entries and exact internal tool ID/input types in installed documentation or a permitted scratch graph; verify by rendered synthetic test, not a menu screenshot alone.
4. Verify exact frame/codec/alpha/color options with representative synthetic sequence; record any restrictions rather than enabling paid features.
5. Only if authorized, copy [host-evidence template](host-evidence.template.json) to ignored Private workspace. Add one result per capability or node: target_type, id, outcome, method, observed, log_ref, benchmark_id; node passes also record internal_id when it is an actual operator (the generic controls/packaging entries may record verified display context as internal_id). Block studio_only native Free pass. A manual result is a record, not independently authenticated evidence.
6. Run checker against evidence locally; share only sanitized status and blocker summary. Retest on version/edition/OS/distribution, relevant GPU/driver, plugin, source graph or workflow change.

## Selection rule

Start with the cheapest verified native route compatible with artistic goal; compare approved external route for hard limitations; add new original code only for a measured gap. Unknown support = don't depend on it. Log method, source/license, proof, best alternative, cost, fallback and approval. If existing feature can produce the same output at required quality and precision, don't build a duplicate engine.

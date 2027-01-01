# AURA high-resolution analog film finishing

**Creative direction:** IAMAURA wants an organic, grainy 1990s hip-hop film feeling without lowering source resolution or using a generic PREQUEL/VHS-like filter. The attached booth animation reviewed in chat had warm red-brown/tungsten colors, metallic detail, vintage type, visible grain and light leakage; a compressed preview is not the full-resolution original or a grading master. New looks are proposed until artist accepts a motion proof.

## Artistic routes to test

| Proposed treatment | Character | What must remain |
|---|---|---|
| AURA Cinema 35 | A 35mm-inspired refined photographic response, fine animated grain, subtle halation, rich controlled contrast | Eyes, lips, hair, mic details and kinetic typography |
| AURA Underground 16 | Super 16mm-inspired more evident grain/texture and earthy intimate contrast | Do not confuse larger apparent grain with downscaling, block noise, global blur or crushed black |
| Signature IAMAURA hybrid | Fine 35mm-inspired base with carefully selected 16mm-style texture and restrained warm highlight response; adapt to actual song/world | AURA identity, physically consistent material/skin, coherent moving worlds |

Further optional look families for future consideration: Golden Era (warm/soulful), Noir (deep shadow), Dream State (soft optical glow), Archive (purposeful physical print/film character). These are names/directions, not shipped presets or mandatory looks.

## Reusable non-destructive signal path

1. Preserve the original master media and baseline. Inspect resolution, frame rate, color encoding, existing grain, compression and any baked effects. Apply to a high-quality duplicate, not repeatedly to a compressed export.
2. Normalize correctly once: source/log/display handling, white balance, exposure and natural skin; manage Blender/Fusion/Resolve interchange and document color transforms. Do not bake a look twice or assume an EXR is scene-linear.
3. Construct a film-inspired tonal and color response, preserving local contrast and saturation. Use a restrained toe/shoulder and roll highlights rather than crushing shadows or clipping whites. Avoid generalized sepia.
4. Build localized optical behavior: subtle red/amber halation around suitable high-contrast highlights, highlight bloom/light diffusion separate from grain; match lens and light across plate, CG and type. Protect eyes and lips where necessary. Avoid a global blur or arbitrary overlays.
5. Add time-evolving fine film texture at the intended final raster; independently control size, temporal behavior/seed, strength and luminance distribution; typically compare predominantly luminance noise vs restrained chroma. Smaller negative formats can produce more visible projected grain. Avoid stationary overlay texture, compression blocks, double grain, harsh digital noise, or texture moving with an object artificially; inspect actual output encode.
6. Optional optical/gate artifacts (minimal weave, flicker, chromatic separation, vignette, light leak) only if motivated and reviewed. Off by default when they harm continuity, lettering or performance. VHS scan lines, resizing to low resolution, or deliberate loss of detail are not the desired default.
7. Grade and finish **once over the final composite**, applying coherent optics/texture to artist, world and typography; resolve role 11/12 share one approach. Evaluate optical effects in the correct color space and before the single final grain/delivery stage. Export at verified project resolution/FPS and appropriate codec/bitrate; a higher resolution export does not recreate detail lost in the source.

## Implement within the existing free-edition baseline

Resolve Free is still the approved editor. The full Studio-only Film Grain/Halation/Film Look Creator features are not dependencies or a reason to bypass licensing. Check the actual installed version and native node availability on a scratch project. Use documented available Fusion operators for localized blur/masks/curves and original animated noise; alternatively generate a deterministic high-resolution effect in Blender compositor or the existing Python/C++ plate pipeline, cache/hand off with an appropriate intermediate. Evaluate MP Comp only after the source/license/installation and proof gates. Preserve separate controls, editability and reversible versions. No new install, purchase or external execution without approval. Reference [Fusion guide](visual-research/world-morphing/FUSION_GUIDE.md), [RESEARCH_SOURCES](RESEARCH_SOURCES.md) for Kodak and Blackmagic, [WORKSPACE_STANDARD](WORKSPACE_STANDARD.md), and [QUALITY_GATES](QUALITY_GATES.md).

## Proof and acceptance

This is an optional finishing direction when it supports the artist and project; never silently change an accepted look. Before broad processing, propose the three variants above if no look is selected and obtain artist permission for a short comparison. For an existing approved direction, keep its status and review the requested adjustment only. Test baseline, subtle sample, and stronger sample on the same full-resolution owned frame range, matched display transform/exposure. Show 100% crops of skin, fabric/metal and text, same-size phone review, dark/midtone/highlight crops and full-speed motion. Check frame count, dimensions/timebase, no new unwanted strobing/flicker, visible grain after final delivery encode, no doubled grain/grade, audio unchanged. Record shader/node settings, version/seed, input hash, proof paths and reviewer. Artist accepts look and relevant QA gates before applying across a sequence or publishing a reusable preset. Do not report any of the above as built/tested based on this specification.

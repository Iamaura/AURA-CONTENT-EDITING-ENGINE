# Free-compatible cinematic effect implementation and world-morphing architecture

Extend [the existing 12-system guide](../visual-research/world-morphing/FUSION_GUIDE.md), [ranked backlog](../visual-research/world-morphing/BACKLOG.md), [effect registry](../effects/effects.json), and [AMGL](../../AMGL-Vol1). Do not replace or duplicate them, do not claim a recipe is built. Corruption, fluid opening and type-world experiments have existing scoped records; retrieve proof before reuse. Every new treatment needs artist scope and actual performance/lyric evidence.

Coordinate transformation science with [Division 04](../visual-research/world-morphing/COMPUTATIONAL_VFX.md) and evaluate through [Division 06](../verification/division06/README.md); use [Division 05](../production-engineering/README.md) contracts for runtime handoff. The following fields are a conceptual checklist, not a new competing shot/asset schema.

## Shared architecture

Director intent + authorized lyric/gesture cues -> shot transform contract -> choose native Fusion / Blender geometry or approved independent computation -> typed plates + matte/track data -> editable Fusion integration -> Resolve editorial/color/master -> existing G0–G6 and independent review. No proprietary effect cloning. Original word motion is a physical participant, not a caption pasted afterward.

Contract fields: project/shot/creative approval IDs, source hash, source and comp frame origins, rational fps, raster/pixel aspect, handles, normalized progress, action/reading windows, artist protected zones, camera/scale/lens, world entry/peak/exit, text material/occlusion, required passes and channel metadata, selected capability IDs and host evidence, baseline/artifact hashes, render and independent review scope. Private shot contract stays in ignored workspace. Only plan with synthetic fixtures until motion proof authorized.

| Existing system | Native path to investigate | External/physical alternative | Key proof |
|---|---|---|---|
| Occlusion Handoff | Mask/Track + Merge + directional blur | Blender foreground object | Cover is motivated, entry/exit velocities match, reading window |
| Frame Portal | Planar track/Corner Positioner + Merge + Transform | Project clip onto real 3D surface | Correct corners, plausible parallax/reflections |
| Fluid Aperture | Fast Noise, matte, Displace, rim composite, Text+ | Independently generated Blender fluid/CPU maps | Refraction, coherent opening, face and words |
| Still Point | Artist matte + background time/grade + anchored type | Blender world with fixed performer | Edge continuity, time separation, gesture protection |
| Motion Mosh | Specific flow/distortion only if verified Free | Existing independent flow and block plates | No corrupt frames, controlled disocclusion |
| Gravity Orbit | 2D/2.5D pose only inside known limitations | Physical capture or matched Blender 3D | Camera freedom evidence, no invented hidden performer |
| Room Train | Tracked cards/3D if host supports | Real wall geometry in Blender | Parallax and speed maintained |
| Twin Worlds | Split/matte + aligned action + grade | Matching capture or scene geometry | Horizon/lens/gesture continuity |
| Living Contact Sheet | Duplicate/Transform/time offsets | Moving film geometry and UVs | Synchronized frames, actual optical behavior |
| Melt to Object | Procedural text/distortion and match transition | Mesh morph or physical simulation | Correspondence, material and silhouette |
| Whip Chain | Matched transforms and directional blur | Motivated capture | Consistent motion vector, readable landing |
| Quiet Impossible | Tracked clean plate, shadows, type | Photoreal Blender render / practical rig | Weight, lighting, perspective, narrative restraint |

## First bounded macro study: Fluid Aperture

Prerequisites RES-001, FUS-001/002/003/004/005. Existing artist matte and clean plate are highest-leverage prerequisite. Start synthetic A/B plates, high-contrast original lettering, ground-truth face-protection region. No private footage is included here.

1. Normalize A and B to same compositing space. Source runtime frame range and handles explicit.
2. Generate stable time-seeded procedural scalar field; use Text+ alpha as opening seeds, then evolving threshold and soft boundary. Use a monotonic progress driven by approved frame cues.
3. Derive transition matte M, subtract/intersect protect matte in right polarity. Rim = M minus eroded M, separately controlled falloff. Test alpha channels directly.
4. Warp B using a signed displacement field with documented units/direction; constrain disocclusions and edge behavior; fade refraction as opening fills. Avoid unverified licensed vector warp.
5. Composite B over A with M, integrate rim via localized glow/color and match lens/shutter, then artist protection. Type passes into material physically; ensure readable on entry/exit. Match grade and grain once.
6. Publish progress [0,1], fluid scale (normalized), turbulence, refract magnitude (document units), rim intensity/hue, typography coupling, protection mask input, duration curve and deterministic seed, plus diagnostic matte output. Exact controls and native IDs must be confirmed before packaging.
7. Compare zero/one endpoints, short/long/trimmed shot, black/white BG, face-edge masks, negative wrong-flow and hidden-type controls. Render only synthetic until artist's motion proof is authorized; require independent motion and acceptance record before library promotion.

Each effect reuses source recipe if it already meets the goal; otherwise choose a bounded improvement hypothesis, baseline and motion challenger, not effect-stacking by default. Preserve approved previous effects using versioned artifacts and exact hashes.

# Fusion node and compositing research encyclopedia

The [node registry](nodes.json) is the first structured catalog of 49 study targets. The [Fusion 21 reference manual](https://documents.blackmagicdesign.com/UserManuals/Fusion21_Manual.pdf) covers both embedded Fusion and standalone Studio. Its contents do not grant Free entitlement. Read chapters 5–12 (graphs, masks, macro controls, keyframes/splines, modifiers/expressions), 16–24 (raster, color, channels, layers, masks, paint, tracking, plugin constraints), 25–28 (3D, particles, camera tracking and optical flow), then the relevant effects chapters. Use [core training](https://www.blackmagicdesign.com/products/davinciresolve/training) for Free-compatible lessons; advanced coursework can require Studio.

## Dataflow model

Nodes are functions on typed streams: RGBA images, scalar masks, auxiliary data channels, tracking coordinates, particle streams, 3D scene streams or scalar controls. A graph should be a directed acyclic dependency network with explicit output. Label intended BG, FG and mask ports; 3D and particle streams require a supported renderer before 2D Merge. Never connect based on a node's name alone. Use viewer A/B, inspect alpha and values before output, bypass branch by branch, keep debug outputs and isolate failure earliest.

```text
PlateA -> Normalize --------------------------------> Merge (BG) -> Match -> MediaOut
PlateB -> Normalize -> Transform/Displace ----------> Merge (FG)
Text+ -> Matte/Animation -> Warp/Mask --------------> Merge (effect mask)
Protect matte -> invert/combine as needed ----------> matte branch
```

Check transform chain order: crop/domain, translation, pivot, rotation, scale and resampling differ. Consolidate spatial resampling when appropriate; inspect normalized vs pixel coordinates, pixel aspect, portrait/landscape safe area and overscan. Use resolution-aware controls, not baked pixel positions.

### Alpha and channels

For straight colors F and B with alpha a_f and a_b, premultiplied RGB is C_p = a_f F + (1-a_f) a_b B, alpha = a_f + (1-a_f)a_b. When BG opaque, C = a_f F + (1-a_f)B. These relations require appropriate linear-light compositing for physically meaningful blending. Premultiplied RGB is already associated with alpha; don't multiply it again. Unpremultiply only where valid, guard zero alpha, apply relevant color operation and re-associate exactly once if required. Inspect transparency over black, white and saturated backgrounds. Keep depth, normals, ID, flow and matte data out of display color transforms. A channel named Z does not establish units.

Example synthetic control: linear red (1,0,0) at .5 opacity over opaque linear blue (0,0,1) yields (.5,0,.5), alpha 1. Test both known straight and premultiplied input. Inspect semi-transparent edge, clipping, negative/out-of-range values and color-space assumptions. Gamma-encoded blends will differ from linear-light results.

### Rotoscope / key / matte

Start with manual masks and tracked shapes for separate body, hair, mic, hands and occlusions. Maintain topology and purposeful feather. Key and despill separately from edge color. Protect artist identity, motion blur and contact shadows. Produce clean plate when authorized; missing view is unknown, not inventable. Composite environment behind artist and typography in/behind/through world using separate front/back matte logic; inspect at native raster and phone size. No Magic Mask dependency.

### Tracking and projective geometry

Point tracks give 2D features. Planar homography maps a planar surface between images; at least four non-collinear correspondences for a general homography. Check reprojection residual r_i=||p_i'-H(p_i)||, drift, holdout features, occlusion and reference frame; reject degenerate surface or unrealistic parallax. Planar Transform/Corner Positioner attach native type or material. True 3D camera pose requires adequate parallax, calibrated or solved lens, correct axes, scale witness and validation, using Blender if Studio camera tracker unavailable. Depth from single image is relative, not ground-truth geometry.

### Animation and timing

Use a canonical half-open frame range [start,end), explicit rational fps n/d, source handles, local comp offset and approved lyric/music cues. For N>1, u=clamp((frame-start)/(N-1),0,1); for N=1 define a documented single-frame state (default completion when it is a transition endpoint). Smoothstep u²(3-2u) offers zero slope at ends; camera movement uses physical motivation, not generic easing. Shared Progress drives word and world; independent controls preserve reading window. Test trim, one frame, different fps and duration, no divide-by-zero. Existing GatePush expression uses 17 intervals, not reusable duration independence: scale=1+0.042*sin(pi*(time-comp.RenderStart)/17)^2. At endpoints scale=1, midpoint ~1.042. Verify actual host expression parser and time evaluation. Don't modify legacy comp until separately authorized.

### 3D and particles

Camera3D, ImagePlane3D, Shape3D, Merge3D, Renderer3D, materials/lights and particles: individual host test. Separate lens focal length, sensor, camera pose, scene units, near/far and image plane; match camera and plate exposure. Card parallax breaks with large rotation, use physically valid geometry or capture. Particle seed, spawn interval, lifetime, local/world position, gravity/turbulence, integration and shutter; cache and compare repeated runs. Use Blender geometry/simulation and render beauty/alpha/data separately when native path fails. Avoid Studio 3D camera solve and deep-pixel dependencies.

## Encyclopedia growth protocol

Each entry records actual internal ID/port names, host/version/edition/capability, units/ranges/defaults, alpha and color semantics, deterministic and temporal behavior, graph neighbors, licensed assets/dependencies, runtime/cache observations, AURA use, known failures, synthetic fixture and evidence path. Keep registry IDs distinct from host tool IDs (only Transform internal ID observed in audited source). Generic grouped study targets may be split into precise operators. Do not mark available because a manual mentions it. Each new node needs smallest supported synthetic test and a negative control. Document actual host inputs/output before making a reusable macro.

As operator tests mature, use [benchmark plan](benchmarks.json), [macro standard](MACRO_STANDARD.md), [existing Fusion recipe library](../visual-research/world-morphing/FUSION_GUIDE.md) and [compositor handbook](../roles/08-compositor.md).

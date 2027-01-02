# Lua, Python, C++, Blender and external-tool interoperability

The [Division 05 editorial/Blender/Fusion interchange standard](../production-engineering/INTEROPERABILITY.md) is the shared production handoff authority; use its normalized contracts and [schema](../production-engineering/contracts/v1.schema.json). This document specifies Resolve-host proof and operator-specific cautions, not a conflicting schema.

## Version-specific automation boundaries

Resolve is the editorial authority, not an unrestricted automation server. Blackmagic 21.1 edition comparison labels scripting API Studio; the reference manual's external local/network scripting setting is Studio-only. Existing [Focus cut.lua](../../StudioStudies/Cinema/Focus/src/cut.lua) uses in-application Resolve methods; [run.sh](../../StudioStudies/source/run.sh) writes a Utility script and can operate menus, so **do not run it during census**. A prior comp is evidence of historical assembly only. Authorized scratch testing must use installed scripting documentation/console and supported Workspace > Scripts invocation. If unavailable, use native manual import/OTIO; never patch preferences, bypass license, infer permission from source, or use automation to enable restricted methods.

Candidate operations for method-level qualification (not guaranteed API inventory): project identification, read timeline start/length and media metadata, controlled scratch timeline creation, media import/append at record frame, marker, AddFusionComp/AddTool with supported node, connect supported ports, save/export a scratch comp, export an approved scratch render. For each exact method record documented signature, tested context, return/exception, failure handling and rollback. Refuse missing access, nil return, missing media, timeline mismatch or wrong edition.

Existing Focus script asserts an expected project, checks clip durations, creates a Fusion comp and starts H.264 render with ExportAudio=false. Treat this as a picture-only study, **not** an audio-preserving release recipe. Its hard-coded shot timing, local paths, and repeated output connection need a future scoped audit; do not execute or modify it in existing production. For new automation use explicit dry plan, exact target project and unique scratch name, no global settings, idempotency/duplicate detection, no overwrite, verify all returned values and actual timeline ranges. UI menu automation is not a licensing workaround.

## Responsibilities
- Python orchestration: frame-based shot specification, metadata, CPU vision, Blender bpy and packaging; Python outside Resolve has no assumed external Resolve entitlement.
- Lua: only supported embedded context and approved scoped methods, verified on exact build; scratch project first.
- C++/Swift: existing computational plate generation/host-native vision, deterministic input/output contract, version and build/runtime proof. No new install/execution without approval.
- Blender: real geometry, camera tracking, independent materials/light, simulation and render sequences. Check actual source/lens parallax and matching camera. Prefer already approved tooling.
- OTIO: native import/export candidate, interchange of editorial intent (clips/tracks/gaps/transitions/rational time), not a complete Resolve graph/grade/FX format. Do not bundle private media into public OTIOZ. Validate imported scratch timeline against original plan; document relinks and any lost effects; use DRT duplicate/manual conform when appropriate.
- FFmpeg/ffprobe: existing approved binary and exact build; source/frame/PTS/profile/alpha/audio validation and approved delivery encode. No automatic app install. Verify decoded output, not metadata alone.

## Typed handoff contract
| Field | Rule |
|---|---|
| IDs | Project/shot/pass/version, exact input and artifact hashes |
| Time | Rational fps n/d, half-open frame range, source/record origins, clip offset, pre/post handles, sample rate |
| Raster | Width/height, pixel aspect, orientation, chosen output ceiling, source crops/overscan |
| Color | Source encoding/primaries/transfer, working color space, display/view transform, output transform, config hash/version |
| Alpha | Straight or premultiplied declared; RGBA beauty separately from data |
| Data | Separate depth (positive distance units, near/far), position/normal (space & axes), motion vector (pixel or normalized, sign/time), matte (scalar range/polarity), IDs (integer or declared encoding) |
| Geometry | World units, axes/handedness, camera transform, focal length/sensor/principal point, distortion, scale witness |
| Delivery | Named sequence, frame padding, format/codec/profile/bit depth, compression, exact supported alpha and log; complete numbered frames only |
| Review | Baseline/observed result and evidence, method/tool/host versions, blocker and independent proof |

Use Blender scene-linear render with explicitly documented space and transforms, not merely an EXR extension. EXR beauty RGBA then separate masks/depth/normals/flow sequences first, because advanced multilayer/deep/Cryptomatte paths may be restricted. Inspect actual Free channel import and math. If EXR unavailable, choose independently validated supported intermediate or lossless image sequence with separate data, preserving required precision; not assume PNG represents HDR or that ProRes/DNx alpha works across systems. Avoid double view transform. Use synthetic chart and known geometry, compare linear samples, edges, frame numbers and display image. No copying/removing original assets or altering known-good links.

## Version and cache boundary
Each output has input hash, source commit, exact host/dependency, graph and parameters, deterministic seeds, frames/raster and actual color contract. Cache miss on any relevant change; test cold/warm reopens, missing pass, wrong gamma, wrong axis, drift and wrong sequence. Proxies for playback only; render verified full-raster imagery in licensed range. Keep private artifacts within workspace, not Git. Link FUS-005, AUT-001, PERF-001 and AV-001 to existing verification.

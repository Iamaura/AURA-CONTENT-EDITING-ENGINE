# Interoperability: editorial, Blender, Fusion, color and capture

## 1. Editorial authority and exact time

Resolve Free owns the approved editorial timeline and native editable project; OTIO is an interchange/inspection layer, not a complete native-project export. [OTIO architecture](https://opentimelineio.readthedocs.io/en/latest/tutorials/architecture.html) defines time/ranges, adapters and media references. [Blackmagic Resolve 18.5 guide](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_18.5_New_Features_Guide.pdf) documents OTIO import/export; it is historical evidence, not proof of installed edition/version or feature parity.

Current `../timeline.py`: simple cut JSON with scalar fps, duration multiplied and rounded, comparisons round values, transitions skipped, video keyed by names, mostly one picture/song track, media references contain physical URIs. Test limitations before modifying. Add versioned normalized representation preserving:

- Exact integer rational rates (24000/1001, 24/1, 25/1, 30000/1001, 30/1, 60/1); source PTS/timebase and frame/sample index, record VFR or unsupported explicitly. Use integer/fraction arithmetic, not decimal approximations; OTIO adapter's float rate needs explicit mapping/tolerance and collision tests.
- Inclusive/exclusive convention: canonical range is [start, end_exclusive); frames = end - start. Existing project records' inclusive range convert explicitly; log source timecode including drop-frame flag separately from frame-rate arithmetic.
- Stable shot/clip instance identity separate from display name, repeat-use clips, source and timeline ranges, handles, track ordering, gaps, overlap, transitions, trim, speed changes and markers. Keep source clock and edit clock separate; audio sample rate/channel layout and exact owned source ID.
- Native Resolve project/timeline export for fidelity, OTIO only where verified. Output metadata-only OTIO stays private; OTIOZ may include full media and is not for public sharing.
- Report loss: supported/exact, mapped/tolerated (with recorded rational error), unsupported/blocked. Transitions, nested tracks, retimes, Fusion nodes, grading, audio plugins and generated media require explicit proof or unsupported report; retain original native project. Never silently flatten or omit a feature; fail closed for material changes.

### Round-trip test

Create synthetic timelines (exact cut, duplicate name, multi-track/gap, handles/transition, audio offset, fractional fps, VFR unsupported). Export, inspect/normalize, import into duplicate Resolve project only when supported/authorized, export again, compare clip instances, ranges, transitions and audio; decoded duration/frame count and unchanged source samples or approved codec tolerance through existing checks. Verify relink with spaces and different OS path mapping. Reject missing media, ambiguous ID, off-by-one, dropped transition and unexpected audio replacement. Record known unsupported features; preserve native .drp/.drt and last approved edit; compare actual motion at native rate.

## 2. Blender to Fusion exchange

[OpenEXR](https://openexr.com/en/latest/TechnicalIntroduction.html) supports floating channels, data/display windows and metadata; Blender [render passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) include Combined, Cryptomatte and AOVs. Support in the installed Free-version Fusion graph must be demonstrated, never inferred.

| Representation | Meaning | Handoff requirements |
|---|---|---|
| Beauty/Combined | Rendered scene color | Linear working encoding and float precision, no accidental view transform |
| Alpha | Matte coverage | Straight vs premultiplied, alpha-zero behavior and unpremult before nonlinear color operations where appropriate |
| Depth | Distance/depth data | Units, origin, camera convention, invalid/background values, normalized or physical, no color transform |
| Normals | Orientation | Coordinate space and axis/handedness, channel encoding, no color transform |
| Motion vectors | Temporal displacement | Direction, pixels or normalized units, raster origin, scale and target adjacent sample/time, not color managed |
| Shadow / holdout | Light integration | Defined layer and compositing operation, compare to plate; no claim that arbitrary render passes reconstruct Combined |
| Cryptomatte | Object/material isolation | Channels/metadata intact; use only if read/tested by Fusion; fallback to explicit current-shot mattes |
| Emission / AOV | Additional authored data | Exact channel names, semantics, ranges, data vs color |

Each packet: scene/camera and source IDs + versions, transforms/unit/handedness, pixel origin and raster/data+display window, resolution/PAR, render range incl. handles and frame-number mapping, exact native rate, channels/roles/precision/compression, color/alpha conventions, required pass list, bytes/hash per member or a manifest hash over per-frame identities, actual application/edition/version, editable graph, receiving-role validation and fallback. Use #16 shared scene state for transform/camera/motion attributes rather than independent conflicting definitions.

Pilot: synthetic moving sphere/card + holdout, colored light, semi-transparent edge, depth steps, moving arrow/matte. Test all consumed passes with the actual host; compare opaque and partial-opacity reconstruction, edge halo, frame numbering, projection, vector direction and color chart. Detect missing/duplicate/corrupt frames, NaNs or out-of-contract channels/windows. Precision-specific thresholds set and freeze before comparison using reference values; signed values/HDR are not errors by themselves. Prefer EXR lossless compression for correctness proof; fallback separate pass files or native matte and plate sequence with documented loss if needed. Never rename existing sequences or replace approved comps. A still cannot qualify temporal pass behavior.

## 3. Color management

[OCIO reference/display concepts](https://opencolorio.readthedocs.io/en/latest/concepts/overview/overview.html), [ACES overview](https://docs.acescentral.com/encodings/overview), [ACEScg](https://docs.acescentral.com/encodings/acescg/). ACEScg is a scene-linear AP1 CGI/compositing encoding; ACES2065-1 AP0 interchange/archive and ACEScct log grading are distinct. Do not conflate an encoding, gamut, transfer function, display transform or grade. Existing project may already use a different working color pipeline; preserve it.

```mermaid
flowchart LR
  A[Camera/source encoding] --> I[Verified input transform]
  I --> W[Scene-referred working space]
  W --> B[Blender lighting / Fusion comp]
  B --> G[Resolve creative grade]
  G --> V[Output/display transform]
  V --> M[Tagged delivery master]
  P[Data passes: depth, matte, normals, vectors] --> B
```

Declare input/working/output encodings, OCIO config ID and hash if used, ACES variant/version if used, input transform and grade/LUT version, view/display transform identity, gamma/data-vs-color, tone/gamut behavior and output metadata. Separate monitor viewing from stored scene-linear values and final encoding. Avoid baked view or look twice. Base-color texture color-space must be explicit; data maps stay non-color. Alpha should be treated consistently across transform/comp. Verify exposure response to doubling linear light, neutral/primary/ramp/chromatic/negative/HDR patch handling, alpha edges, decode/display twice-negative control, native output tags and side-by-side actual motion. Test Blender and Fusion both under current native managed pipeline first; compare ACES/OCIO only if available and approved. Record per-patch numerical tolerance and viewing conditions, not arbitrary universal thresholds. Make changes only in versioned duplicate; restore previous config/grade via untouched originals.

## 4. On-set VFX capture and production metadata

Before a planned shot, define scene coordinate origin, actor clearance, framing and lighting; collect clean plates at matched exposure/focus, camera/lens and sensor/crop, focal length, focus distance, aperture/shutter/ISO, frame rate/timebase and rolling-shutter notes if known, lens distortion/calibration grid where useful, white balance/gray/color chart, gray/chrome ball/photos or equivalent lighting directions, location measurements/physical scale, camera movement and registration anchors, reference texture details, occlusion/performance coverage. Mark absent/inferred metadata, don't invent lens values or calibrations. Preserve card structure and sidecars, exact audio, privacy and source rights; no cloud upload or likeness capture outside authorized assignment.

Acceptance: compare authorized tracking/scene reconstruction with/without a reference where applicable; reprojection error (pixels and resolution), blur/occlusion/skin-light match, temporal matte edges and motion, checkholds/reject reasons under role 04/05/08 and #7. Only attempt digital reconstruction supported by actual source evidence; no missing clean plate fabricated as recovered footage. Store real capture manifest locally, use synthetic examples publicly; roll back to original shot and bounded fallback if insufficient.

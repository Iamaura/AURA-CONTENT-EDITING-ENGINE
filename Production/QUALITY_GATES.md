# Production gates & evidence

| Gate | Owner / reviewer | Evidence required | Stop condition |
|---|---|---|---|
| G0 intake | Producer / director | canonical source media ID/path, verified runtime, source FPS/aspect/color, audio excerpt and frame map; version snapshot | missing authorized media or conflicting timing |
| G1 treatment | Creative director / IAMAURA | original story premise, shot list, actual references and timecodes, notes distinguishing inspiration from implementation | no shot-purpose or unreviewed reference |
| G2 asset lookdev | Art director / VFX supervisor | reference contact sheet (approved local files), 3-angle beauty/contact sheet, close material crop, A/B baseline, asset registry; fictional-prop review where applicable | childish proxy, unapproved asset, incoherent material or rights |
| G3 previs and motion | Cinematographer / editor | animatic or 12–30+ frame test, in/out cue, motion curves, framing, fit and continuity | drift, unreadable key word, weak physical action, lost performance |
| G4 rendering | CG supervisor / compositor | render settings, frame range, seed, scene inputs, frame count, passes, contact sheet; texture/motion blur/DOF checks | missing frames, flicker, broken alpha, clipping or unexplained render change |
| G5 integration | Compositor / colorist | matte and edge view, plate-only / CG-only / final A/B; focus, shadow, matching grain, color transform, tracking | cutout halo, slipping, flattening, double grade, mismatched grain/lighting |
| G6 cut and finish | Editor / QC / IAMAURA | full playback with authorized audio, beat/lyric cue table, frame-step checks, source audio compare; master and social proxy spec; versioned delivery manifest/checksums and reopen/restore evidence as applicable | lip sync error, unapproved added audio, false metrics, rights failure, unsatisfied brief |

All seven gates are pass/fail, not a single average score. Artist explicitly approves treatment and important visual looks; mark pending rather than guessing. Work on one shot/hero asset at a time until approved. Render a representative crop and short motion proof before committing full render resources.

## Director-room creative gates

Apply [Director's Room](DIRECTOR_ROOM.md) to cinematic sequences in addition to G0–G6. G1 requires three genuinely distinct visual concepts and recorded artist selection; G2/G3 require source-supported comparative visual and motion proof with explicit entry/peak/exit; G5/G6 require independent review with observed defects and rubric >=34/40, no dimension below 3, no hard-stop failure, plus the ordinary gate evidence. Use the structural packet validator; it cannot score visuals or authenticate approvals. A gate cannot pass through self-scoring alone. Keep creative tests versioned and private.

Consult [department playbook acceptance and rejection criteria](roles/README.md) before each role's handoff. Require the [role-specific work order](roles/role-work-order.template.json), gallery observations, relevant actual evidence and receiving department check. The [role matrix](roles/ROLE_HANDOFF_MATRIX.md) defines exact inputs/outputs; role specialization complements (never replaces) the common G0–G6 gate logic.

## Acceptance checklist
- **Continuity:** compared with the last version and the [creative decisions](CREATIVE_DECISIONS.md), nothing approved has disappeared without IAMAURA's agreement. Kinetic typography and world morphing are both present and moved by the same force.
- **Narrative:** a viewer understands what the effect means; performance visible at selected beats; text legible at the target phone size. No effect solely for spectacle.
- **Object:** silhouette and construction believable against real photos; photographic material texture, correct scale relationships, appropriate bevels, roughness, contact shadows and reflection. No flat stock sticker, generic icons, oversized cartoon bevel or artificial glow unless deliberately authorized.
- **Motion:** mass, inertia, deformations, collision and frame progression coherent. No jumps, lip-sync slips, stretching, reverse playback unless requested, or clipping.
- **Optics:** coherent focal length/perspective, camera motion, lens blur, exposure and film characteristics; correct occlusion and edge treatment.
- **Tech:** inspect start, transition, peak, exit and end plus frame-step full render; measure exact frame count and resolution against current project rather than default assumptions; zero missing/duplicated unintended frames. Keep source audio unmodified and compare time range, duration, levels/waveform or decoded PCM if same codec/sample format.
- **License and truthfulness:** provenance of every outside asset and font; no trademarks, portraits or media reused without authority; actual media and engagement figures cannot be misrepresented; visibly imaginary props.
- **Delivery:** editable .blend / .comp / .setting or current code and local versioned outputs where applicable, masters + social export, source/asset manifest, dependencies, build commands, known limitations and review evidence. Tests that require the local Mac/Resolve must be marked unverified until run there.

## Handoff record (per shot)
ID • revision • assigned role • reviewer • source version/hash • in/out frames and timebase • lyric/beat cue (private if unpublished) • reference IDs and observed in/out • asset IDs and clearance • approved still/animatic paths • render/composite paths • color pipeline • actual QA results • changes • blockers • approval/date. Keep personal media, shot QA and review evidence in the canonical ignored workspace (per-shot 07_QA or project 06_Review/QA), commit only non-sensitive notes. When reorganizing existing assets, follow the independent M0–M6 [workspace migration gates](WORKSPACE_STANDARD.md) and maintain original sources, verified copy receipts, duplicate-app relink/parity and rollback. No existing project cleanup before owner approval.

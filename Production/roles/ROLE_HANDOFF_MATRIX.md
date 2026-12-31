# Department handoff contract

A handoff is a reviewed versioned artifact, not a message that says "done." Producer coordinates, receiving department verifies input/hash and fit before work; record acceptance, revise or blocked with evidence. Use single timeline/scene integration owner, stable isolated role/shot version paths and no destructive migration. Actual source cue times and private footage stay local.

| From role | Receiving role(s) | Required payload |
|---|---|---|
| [01-creative-director](01-creative-director.md) | 02-director-producer | Approved thesis / selection; distinct proposals and constraints; artist decision record |
| [02-director-producer](02-director-producer.md) | 03-art-director-research, 04-cinematographer, 05-vfx-supervisor, 09-editor-colorist | Source IDs & clock, shot ID/cue, scope, versioned work order, approved direction |
| [03-art-director-research](03-art-director-research.md) | 04-cinematographer, 06-asset-lookdev, 11-motion-typography | Annotated physical refs, design bible, material + geometry specs, exact source/license/candidate |
| [04-cinematographer](04-cinematographer.md) | 05-vfx-supervisor, 06-asset-lookdev, 07-animation-fx, 08-compositor | Camera/lens/light plan and source match proof; coordinate and focus assumptions |
| [05-vfx-supervisor](05-vfx-supervisor.md) | 06-asset-lookdev, 07-animation-fx, 08-compositor | Track/geometry proof, asset constraints, frame/space/alpha/pass contract, fallback |
| [06-asset-lookdev](06-asset-lookdev.md) | 07-animation-fx, 04-cinematographer, 05-vfx-supervisor | Reopen-tested asset/scenes, rig pivots, map/UV/scale manifest, lookdev proof, sources and rights |
| [07-animation-fx](07-animation-fx.md) | 05-vfx-supervisor, 08-compositor, 09-editor-colorist | Actual movement preview + source timing, rig/cache/pass settings, entry/peak/exit proof |
| [11-motion-typography](11-motion-typography.md) | 08-compositor, 09-editor-colorist | Native graph or physical type passes, cue/read-time, licensed font, no-type A/B, preset limits |
| [08-compositor](08-compositor.md) | 12-color-finishing, 09-editor-colorist | Shot version/frame range, color/alpha notes, plate/CG/matte/final proof, editable graph |
| [09-editor-colorist](09-editor-colorist.md) | 12-color-finishing, 13-post-supervisor | Locked timeline version, audio integrity/cue map, approved cut and exact turnovers |
| [12-color-finishing](12-color-finishing.md) | 13-post-supervisor, 10-quality-supervisor | Grade/version/color pipeline, comparison and master/proxy spec |
| [13-post-supervisor](13-post-supervisor.md) | 10-quality-supervisor, 02-director-producer | Delivery candidate, all dependency and hash/reopen/test evidence |
| [10-quality-supervisor](10-quality-supervisor.md) | 02-director-producer + IAMAURA | Independent review/defect IDs, hard stops, actual evidence, score/recommendation. Artist decides. |

## Shared payload (all tasks)

- Project and run IDs; work-order ID, parent, role ID, agent identity and independent reviewer identity; shot/concept/asset IDs and exact revision.
- Inputs: canonical local path/ID and SHA-256, actual source origin and frame/timebase; reference IDs, licenses and application limits; tools/version, scopes and assumptions.
- For shots: frame ranges and handles, coordinate origin/units, camera and lens, asset rig version, alpha/color workflow, resolution/FPS, actual verified cue map. For graphics: text/copy and font license, controls, duration/read time, aspect/crop; keep private copy local.
- Outputs: versioned local paths and SHA-256 for editable source, proof and manifests; rendering settings/cache/seed where relevant; before/after actual evidence, review comments and risks.
- Review: specific observed frame/evidence, defect ID, severity, reason, owner, actual next action and acceptance criteria; reviewer cannot be shot builder at motion/release.
- Status: pending, active, blocked, revise, delivered-for-review or accepted; artist approvals recorded separately. Change in input version invalidates relevant dependent proofs; update matrix and retest.

## Required reverse pass
The receiver must validate frame bounds/timebase/format/paths/license and actual media quality **before** committing work. Send back if incorrect. Never use placeholder IDs or guessed frame numbers as observed fact. A structural validation pass does not imply approval. See G0–G6 and Director's Room. 

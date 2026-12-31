# Ranked development backlog

Proposed, not approved. Score = value (1-5) x 2, minus effort (1-5), plus 2 if it runs on current footage or 1 if it does so in part. "Seen in" counts how many of the 48 sequences rest on that system.

<!-- table: written by build_library.py -->

| Rank | System | Family | Score | Value | Effort | Current footage | Seen in |
|---|---|---|---|---|---|---|---|
| 1 | [Occlusion Handoff](FUSION_GUIDE.md#occlusion-handoff) | Portal | 10 | 5 | 2 | Yes | 3 |
| 2 | [Frame Portal](FUSION_GUIDE.md#frame-portal) | Portal | 9 | 5 | 3 | Yes | 8 |
| 3 | [Fluid Aperture](FUSION_GUIDE.md#fluid-aperture) | Metamorphosis | 9 | 5 | 3 | Yes | 4 |
| 4 | [Still Point](FUSION_GUIDE.md#still-point) | Temporal | 9 | 5 | 3 | Yes | 2 |
| 5 | [Motion Mosh](FUSION_GUIDE.md#motion-mosh) | Signal | 7 | 4 | 3 | Yes | 6 |
| 6 | [Gravity Orbit](FUSION_GUIDE.md#gravity-orbit) | Reality | 7 | 5 | 4 | Partly | 5 |
| 7 | [Room Train](FUSION_GUIDE.md#room-train) | Portal | 7 | 5 | 4 | Partly | 4 |
| 8 | [Twin Worlds](FUSION_GUIDE.md#twin-worlds) | Portal | 7 | 4 | 2 | Partly | 4 |
| 9 | [Living Contact Sheet](FUSION_GUIDE.md#living-contact-sheet) | Portal | 7 | 4 | 3 | Yes | 2 |
| 10 | [Melt to Object](FUSION_GUIDE.md#melt-to-object) | Metamorphosis | 7 | 4 | 3 | Yes | 2 |
| 11 | [Whip Chain](FUSION_GUIDE.md#whip-chain) | Portal | 6 | 3 | 1 | Partly | 1 |
| 12 | [Quiet Impossible](FUSION_GUIDE.md#quiet-impossible) | Reality | 4 | 4 | 4 | No | 7 |

## Order of work

This follows the score, except where one piece unlocks others or serves the recommended first concept.

1. **Artist matte and clean plate (shared base).** Hand-made matte of the booth take, plus a clean curtain plate. Still Point, Motion Mosh and Fluid Aperture all need it. Done when edges hold on hair, cap and mic at full speed on a phone.
2. **Fluid Aperture.** Fusion macro with controls for progress, shape size, refraction, rim colour and a face-protect matte. Letters act as the first openings, on the same progress control. Done when one letter in the curtain opens for two seconds, the word reads on a phone and the face is untouched.
3. **Occlusion Handoff.** Fusion macro with edge angle, softness and blur. Done when a viewer cannot point to the cut on first watch.
4. **Frame Portal.** Fusion macro with four corner points, screen texture, reflection and pull-back curve, nesting up to three levels.
5. **Still Point.** Lua script that steps background worlds on beat markers under the matte.
6. **Living Contact Sheet, Melt to Object.** Extend the film-gate and watch studies we already have.
7. **Motion Mosh.** Our own plate generator, so it is repeatable and can protect the face.
8. **Room Train, Twin Worlds, Gravity Orbit, Quiet Impossible.** Wait for connector shots or a new shoot.

Each system is built with its word move from the start, not added later. A system joins the published library only after IAMAURA approves the motion, it reopens cleanly from a saved file, and it comes with a preview, version and notes.

## The five AURA engines
The names in the brief describe families, not separate programs to build.

| Engine | Systems |
|---|---|
| Reality | Gravity Orbit, Quiet Impossible |
| Portal | Occlusion Handoff, Frame Portal, Room Train, Whip Chain, Living Contact Sheet, Twin Worlds |
| Temporal | Still Point |
| Metamorphosis | Fluid Aperture, Melt to Object |
| Signal Distortion | Motion Mosh |

---
name: grade
description: Colour a shot or a whole video - film-stock looks, matching a reference, haze, focus, grain and glow - and export look files for DaVinci Resolve. Use when IAMAURA types /grade, or asks for colour grading, a film look, a filter, a LUT, grain, or for shots to match each other.
---
# Colour it

**Start here:** run `python3.12 Production/connect.py brief grade` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. `$ARGUMENTS` is the shot and the feeling, or a reference still.

1. Balance first. Shots should match each other before any look goes on. Judge skin, black level and the brightest point.
2. Choose a direction:
   - From a reference: `python3 Production/effects/looks.py match --ref ref.png --plate ours.png --out look.cube`
   - From film stock (293 looks): `looks.py film portra --plate ours.png --out sheet.jpg`, then `looks.py film "<exact name>" --out look.cube --strength .6`
3. Show three choices on the same frame, beside the ungraded one. Do not choose for IAMAURA.
4. Finish in this order: look, haze or focus (`looks.fog`, `looks.focus`, with a map from `depth.swift`), glow (`looks.halation`), lens dirt or scratches from the library, grain last. `looks.py grain` makes a loop.
5. Check the whole scene, not one frame, then check on a phone.

Rules
- Read `Production/VISUAL_SIGNATURE.md` first. IAMAURA chose the Hybrid finish, which already has film response, glow and grain. If a shot goes through Hybrid, do not add a film look, glow or grain here as well. Film looks are alternatives to show, not replacements.
- `looks.focus` can leave a faint glow beside fast or thin edges such as an arm. Check at full size and lower the size, or use the cutout as a mask.
- Look files expect normal-looking (Rec.709/sRGB) pictures. Convert log footage first.
- Real skin stays real. Lower the strength before you fix skin by hand.
- One world, one palette. Use a different palette when the world changes.
- In Resolve, put the .cube in the LUT folder and apply it on its own node. Test on a duplicate timeline.
- Film names describe the look only. We are not connected to those companies.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

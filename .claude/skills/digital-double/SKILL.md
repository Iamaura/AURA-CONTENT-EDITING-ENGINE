---
name: digital-double
description: Turn the artist into a 3D CGI character that repeats the recorded performance, so the camera can zoom all the way out, show the full body and travel all the way round. Use for zoom-outs, orbits, full-body wides, giant or tiny scale, or a chrome, stone, gold or glass version of the artist.
---
# The artist as a 3D character

**Start here:** run `python3.12 Production/connect.py brief digital-double` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

The phone saw one side of half a body. A real pull-out or orbit needs a body that exists in 3D. The character repeats the recorded gesture; the real footage stays for the close shots.

## Pipeline

1. **Motion.** `pose3d.swift` reads 17 joints per frame from the take.
2. **Body.** Either the sculpted stand-in, which works today, or IAMAURA's own scan (below).
3. **Match.** `double.py` finds where the phone stood by lining up the joints. In the first test they lined up within 0.6% of the picture height.
4. **Move.** From that exact view the camera pulls out or goes round. Each key needs a `why`.
5. **Hand over** from footage to character. Hide it in one of: the break, liquid running over the body, a letter passing the lens, a whip, or the material itself spreading across the artist (skin to chrome). Never dissolve.
6. **Come home.** End on the matched view again to return to the real face.

```sh
swiftc -O Production/effects/pose3d.swift -o pose3d && ./pose3d <plate folder> pose.json 944 1008
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/double.py -- double.json --out <folder> --scale 25 --samples 16 --frames 1,30,60
```

## Scan, from a phone

- 60 to 120 photos, three loops: waist, head, slightly above. Overlap each by two thirds.
- Arms a little away from the body, fingers relaxed. Hold still; have someone else walk round.
- Flat, even light. No flash, no shiny or plain black clothes. Textured clothes scan best.
- Also take one straight front photo for the rest pose.
- `scan.swift` builds the model on this Mac. Nothing is uploaded. Scans and photos are private and stay on the media drive.

## Rules

- The character is clearly CGI: chrome, stone, gold, glass, ink, or a stylised scan. Do not pass it off as footage.
- Only gestures from the take. Do not make the artist appear to do or say something they did not.
- No lip-sync in the wide. Keep the face small, turned or covered by material; the real take carries the words.
- Only scan someone who has agreed.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Motion, matching and the stand-in were tried on small frames. Scanning needs IAMAURA's photos. Rigging a scan is written but untried. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

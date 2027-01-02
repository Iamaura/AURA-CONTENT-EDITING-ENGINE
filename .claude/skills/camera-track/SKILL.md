---
name: camera-track
description: Follow how a real camera moved so words, signs and objects stay stuck to a wall, floor or object in the take, or steady a drifting shot. Use for handheld footage, signs on real walls, or when an added object slides.
---
# Stick it to the real place

**Start here:** run `python3.12 Production/connect.py brief camera-track` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Find the surface: flat, with texture, seen for the whole shot. A curtain or plain wall will slip.
2. Track it with the artist masked out:

```sh
python3.12 Production/effects/matchmove.py track --in take.mov --mattes <folder> --box 100,60,900,700 --out track.json
python3.12 Production/effects/matchmove.py stick --in take.mov --track track.json --art word.png --corners 200,300,700,280,720,460,210,470 --mattes <folder> --out stuck_v001.mov
```

3. Read the doubt it prints. Over 1.5 pixels, pick a better surface. Do not hide slipping with blur.
4. Play it at double size and watch one corner of the added thing against one mark on the wall.
5. `steady` locks a drifting take before `clean-plate`.

This follows surfaces. A camera that walks through a room needs Blender's own camera tracker, set up by hand.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Found a known movement within a tenth of a pixel in a made-up test; not yet on a handheld take. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

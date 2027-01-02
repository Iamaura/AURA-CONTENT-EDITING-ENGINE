---
name: room-train
description: Slide the camera sideways through real wall edges, each room with its own light, surface and word. Use for memory, routine, chapters of a life.
---
# Room Train

**Start here:** run `python3.12 Production/connect.py brief room-train` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** chapters, routine, a life in rooms

**How:** Real walls with thickness. The edge passes near the lens and hides each change. The camera never quite stops. Any room can hold a picture of the take on its back wall.

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/rooms.py -- set.json --out <folder> --frames 1,24,40,60 --scale 25
```

**The word:** stands in each room; the wall wipes one into the next

**It fails when:** every room has the same light, or the slide has one even speed

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Room Train](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#room-train). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

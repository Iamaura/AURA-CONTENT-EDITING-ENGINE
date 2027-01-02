---
name: gravity-orbit
description: Swing the camera from straight overhead down to street level while one world becomes another and the word stands up. Use for gravity, surrender, rising or the world turning over.
---
# Gravity Orbit

**Start here:** run `python3.12 Production/connect.py brief gravity-orbit` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** surrender, rising, losing the ground

**How:** The word lies on the ground. The lens arcs down as the word stands. Ground A becomes ground B in a ring from the word while only ground is in view. Put the artist in with `digital-double`, or cut to the take when the arc lands.

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/rooms.py -- set.json --out <folder> --frames 1,24,40,60 --scale 25
```

**The word:** is the ground first and a monument after

**It fails when:** sky shows during the swap, or the swing eases in and out like a slideshow

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Gravity Orbit](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#gravity-orbit). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

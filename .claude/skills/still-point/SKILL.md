---
name: still-point
description: Keep the artist exactly still while place, light and words change around them on the beat. Use for conviction, isolation, being the only constant.
---
# Still Point

**Start here:** run `python3.12 Production/connect.py brief still-point` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** conviction, being the only constant

**How:** Hard changes on the cues. No easing. The light on the artist changes on the same frame as the place.

```sh
python3.12 Production/effects/joins.py still --a take.mov --a-out 12.4 --b w1.mov --b w2.mov --mattes <folder> --cues 6,12,16 --out still_v001.mov
```

**The word:** changes with each place, or holds while places change

**It fails when:** skin light does not change, or the artist is cut loosely

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Still Point](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#still-point). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

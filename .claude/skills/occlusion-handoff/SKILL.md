---
name: occlusion-handoff
description: Hide the change behind something that passes the lens - a giant letter, an arm, a mic, a pillar. Use for an invisible cut from place to place.
---
# Occlusion Handoff

**Start here:** run `python3.12 Production/connect.py brief occlusion-handoff` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** momentum, moving on, no looking back

**How:** One giant letter crosses. World A is ahead of its stem, B behind. With real footage, use the forearm or mic the same way: track it and split the world along it.

```sh
python3.12 Production/effects/joins.py letter --a a.mov --a-out 12.4 --b b.mov --b-in 3.0 --out join_v001.mov --sheet proof.jpg --word L
```

**The word:** is what passes. Read the full word after it lands

**It fails when:** the letter has no solid upright, the edge is sharp while the world is blurred, or it moves at a constant slide

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Occlusion Handoff](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#occlusion-handoff). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

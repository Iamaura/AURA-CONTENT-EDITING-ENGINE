---
name: melt-to-object
description: Turn solid letters into an object that matters to the lyric, or an object into the word. Use when a word becomes a thing - money, a ring, a road, a key.
---
# Melt to Object

**Start here:** run `python3.12 Production/connect.py brief melt-to-object` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** a word becoming a thing

**How:** Cast both in one material. The letters sag, run together, pull toward the object and land a little too far before they settle. The object can be a ring, a sphere or any library model.

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/melt.py -- melt.json --out <folder> --frames 10,24,30,36,42,60 --scale 20 --samples 12
```

**The word:** is read whole before it softens

**It fails when:** the in-between is a blob with no direction

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Melt to Object](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#melt-to-object). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Word to ring tried on small frames; not yet with a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

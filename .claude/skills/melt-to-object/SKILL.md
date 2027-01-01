---
name: melt-to-object
description: Turn solid letters into an object that matters to the lyric, or an object into the word. Use when a word becomes a thing - money, a ring, a road, a key.
---
# Melt to Object

**When:** a word becoming a thing

**How:** Cast both in one material. Soften, lose the shape, settle with weight. Today: `typeworld.py` breaks and rebuilds letters; `joins.py open` melts them. A true liquid metal settle has to be made by hand in Blender from the saved file.

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/typeworld.py -- shot.json --out <folder> --frames 972,981,990 --scale 30
```

**The word:** is read whole before it softens

**It fails when:** the in-between is a blob with no direction

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Melt to Object](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#melt-to-object). Borrow how it works, never the scene.

**State:** Partly built: break and melt exist, letter-to-object settle does not. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

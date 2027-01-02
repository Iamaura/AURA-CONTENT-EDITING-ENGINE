---
name: quiet-impossible
description: Place one impossible thing in an ordinary scene with exact light and shadow, and let nobody react. Use for dry humour, unease, a calm surreal verse.
---
# Quiet Impossible

**Start here:** run `python3.12 Production/connect.py brief quiet-impossible` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** dry humour, unease, calm surrealism

**How:** Ordinary room, one broken rule, steady camera. Needs a clean empty plate. Build the thing with `world`, light it from the room, add its shadow and reflection.

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/world.py -- --light polyhaven:birbeck_street_underpass --prop <id>=2.4 --word LATE --move slide --frames 60 --out <folder>/%04d.png
```

**The word:** is a real thing there: a sign, tape, a shadow

**It fails when:** the camera points at the joke

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Quiet Impossible](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#quiet-impossible). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Planned. Needs an empty plate from the next shoot. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

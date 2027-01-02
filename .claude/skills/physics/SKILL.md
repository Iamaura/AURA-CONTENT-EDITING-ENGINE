---
name: physics
description: Let real weight move a word or object - letters dropping, being knocked down, or covered by cloth. Use when a gesture should hit, drop, push or uncover something and hand-made movement would look weightless.
---
# Weight you can feel

**Start here:** run `python3.12 Production/connect.py brief physics` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Name the force and who makes it. The artist's hand, a kick drum, gravity. The hit frame is the gesture's frame.
2. Name the stuff: stone is slow and does not bounce, rubber bounces, steel slides and rings.
3. Run it:

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/simulate.py -- sim.json --out <folder> --frames 1,12,18,30,45 --scale 20 --samples 12
```

4. `drop` lands letters in reading order. `strike` knocks a standing word. `cloth` covers it.
5. A fallen word cannot be read. Let it be read for 8 frames before the strike, or use a low `tumble` so it lands standing.
6. Real physics is a take, not a law. Run three and choose the one that acts best.

Physics moves things, never the artist.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** All three kinds tried on small frames. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

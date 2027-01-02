---
name: whip-chain
description: Throw the camera so fast that one world smears into the next. Use for speed, chaos, a list of places, a punch-in on a beat.
---
# Whip Chain

**Start here:** run `python3.12 Production/connect.py brief whip-chain` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** speed, chaos, a list

**How:** One whip is 5 to 8 frames. Chain three in the same direction with a 6 to 10 frame look between. Direction follows the hand.

```sh
python3.12 Production/effects/joins.py whip --a a.mov --a-out 12.4 --b b.mov --b-in 3.0 --out join_v001.mov --sheet proof.jpg --word RUN --frames 8 --side -1
```

**The word:** stretches with the smear and snaps back as the lens lands

**It fails when:** it slows down softly, or changes direction without a cause

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Whip Chain](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#whip-chain). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

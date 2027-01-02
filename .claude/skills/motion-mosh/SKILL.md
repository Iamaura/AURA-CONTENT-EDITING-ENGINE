---
name: motion-mosh
description: Let movement drag one world's colours into the next, or break both with Corruption, IAMAURA's favorite effect. Use for the strongest change in a song.
---
# Motion Mosh

**Start here:** run `python3.12 Production/connect.py brief motion-mosh` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** the strongest change in the song

**How:** Cut the artist out, place the word in each clip, then drag colour and corrupt. Face stays solid through `--mattes`.

```sh
python3.12 Production/effects/worldbreak.py --a a.mov --a-out 12.4 --b b.mov --b-in 3.0 --mattes <folder> --out break_v001.mov
```

**The word:** is smeared by the gesture and settles sharp

**It fails when:** it covers the mouth, lasts past the phrase, or is used twice in a section

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Motion Mosh](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#motion-mosh). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tested on the take; awaiting a full shot. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

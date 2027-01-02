---
name: contact-sheet
description: Shrink the shot into one frame of moving film, slide the strip and enter another frame. Use for choices, other versions, looking back at a whole story.
---
# Living Contact Sheet

**Start here:** run `python3.12 Production/connect.py brief contact-sheet` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

**When:** choices, other lives, looking back

**How:** Pull out to the strip, slide, enter another frame. Fill the other frames with other takes and grades so each is worth seeing.

```sh
python3.12 Production/effects/joins.py sheet --a a.mov --a-out 12.4 --b b.mov --b-in 3.0 --out join_v001.mov --sheet proof.jpg --word GOLD --frames 36
```

**The word:** sits one to a frame; the line is read across the strip

**It fails when:** every frame shows the same picture

The artist's gesture starts it. Check the join on every frame, then at speed. Fusion steps and the reference moments: [Living Contact Sheet](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md#living-contact-sheet). Borrow how it works, never the scene.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool built and tried on still frames; not yet on a performance. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

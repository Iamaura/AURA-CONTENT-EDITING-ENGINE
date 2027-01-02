---
name: photo-collage
description: Build cut-paper collage with real edges, glue shadow, halftone and torn paper, with pieces that slap down on the beat. Use for editorial looks, memory, many lives at once, or Aura Press pages that feel handmade.
---
# Made by a hand

**Start here:** run `python3.12 Production/connect.py brief photo-collage` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. What does putting these pictures together say that one alone does not? No answer, no collage.
2. Use our own takes, library engravings and cleared pictures. No one else's photos.
3. Write `layout.json`, biggest idea first, then:

```sh
python3.12 Production/effects/collage.py layout.json --out page_v001.png
```

4. Mix cuts on purpose: `scissors` for the artist, `torn` for memory, `clean` for facts.
5. Each piece has its own height off the page (`lift`). Same shadow everywhere looks digital.
6. Pieces land on consonants. Two frames in the air, one overshoot, flat.
7. To travel over it, use the page as a floor or wall in `world`.

For real page design, grid and headlines, use [editorial-world](../editorial-world/SKILL.md).
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tried as a still page; not yet moving. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

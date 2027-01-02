---
name: clean-cutout
description: Cut the artist out of a take at full quality and check the edges - hair, fingers, headphones, motion blur. Use before any composite, or when edges shimmer, glow or look cut with scissors.
---
# A clean cutout

**Start here:** run `python3.12 Production/connect.py brief clean-cutout` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. `matte.swift <movie> <folder> <first> <last>` for the accurate macOS cutout.
2. `looks.refine` pulls it to the real edge; `looks.clean_edge` removes the old background's colour.
3. Check full size, every third frame: fingers, hair, cap brim, headphone cable, gaps between arm and body, fast hands.
4. Check over mid grey, then over the brightest and darkest world it will meet.
5. Edge flicker: compare with the frames either side. Fix those frames by hand rather than blurring all of them.
6. Motion blur must stay soft. A sharp edge on a blurred hand looks cut out.

Where the cutout drops a real object, such as a cable, either paint it in on every frame or remove it cleanly on every frame.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Used in the benchmark. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

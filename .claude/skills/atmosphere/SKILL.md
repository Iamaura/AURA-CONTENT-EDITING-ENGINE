---
name: atmosphere
description: Add haze, dust, rain, smoke, sparks or falling paper with depth, so air exists between the lens and the world. Use when a place feels empty, flat or too clean.
---
# Air between things

**Start here:** run `python3.12 Production/connect.py brief atmosphere` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

- Three layers: near the lens (large, soft, few), around the artist, far away. One flat layer looks like an overlay.
- Everything reacts: to the gesture, the break, the camera move. Random drift is wallpaper.
- Light shows air. Put haze where a lamp passes through it, not everywhere. In the benchmark, haze over .01 turned night to fog.
- `looks.fog` with a depth map for real footage; `haze` in `shot.json` for sets; overlays from `/source` only when their light agrees.
- Keep the face clear on sung words.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Haze tried in the benchmark; the rest is written. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

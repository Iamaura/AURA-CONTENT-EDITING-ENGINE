---
name: time-play
description: Show time bending in the picture - ghosts of earlier moments, a place frozen or stepping, rows from different seconds - while the song and lips stay true. Use for memory, repetition, regret, or a moment that stops.
---
# Bend time, never the song

**Start here:** run `python3.12 Production/connect.py brief time-play` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. What does time do in this line: repeat, stop, lag, split? Choose one.
2. The artist's own frames are never retimed on sung words. The **world** changes time around them.

```sh
python3.12 Production/effects/timeplay.py echo --in shot.mov --mattes <folder> --amount 8 --out echo_v001.mov
python3.12 Production/effects/timeplay.py freeze --in shot.mov --place world.mov --mattes <folder> --at 20 --out freeze_v001.mov
```

3. `--place` is the world without the artist. Without it a second frozen artist would show behind the live one, so the tool refuses.
4. Start on a word and end on a word. Time that bends for no reason looks like a fault.
5. Ghosts stay behind the artist and never cross the mouth.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Echo and slit tried on still frames; freeze and step have been tested on made-up frames only. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

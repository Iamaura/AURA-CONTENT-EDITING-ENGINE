---
name: clean-plate
description: Rebuild the empty place behind the artist from a steady take, and know honestly which parts are guesses. Use when the artist must be moved, removed for a moment, or replaced by the 3D character, or when something needs to sit behind them.
---
# The room without the artist

**Start here:** run `python3.12 Production/connect.py brief clean-plate` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Best: film it. Ten seconds of the empty place, same spot ([shoot-plan](../shoot-plan/SKILL.md)). Nothing rebuilt is as good.
2. The camera must be still. If it drifts, use `matchmove.py steady` first.

```sh
python3.12 Production/effects/cleanplate.py --in take.mov --mattes <folder> --out plate_v001.png
```

3. Open `plate_v001-guess.png`. White was never seen and is painted in. On our standing test take that was 27% of the picture.
4. Keep guessed areas behind the artist, in the dark, out of focus or under something real.
5. Use a longer piece of the take where the artist moves more. More movement shows more wall.
6. Add the take's own grain back. A plate made from many frames is too smooth.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tried on the take. The seen part is clean; the guessed part is soft and would not survive being shown. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

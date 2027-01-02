---
name: optical-distortion
description: See the world through impossible or broken glass - prism split, mirror fold, fluted glass, heat, miniature - with the artist's face kept true. Use for doubt, pressure, desire, or a world that cannot be trusted.
---
# Glass with a reason

**Start here:** run `python3.12 Production/connect.py brief optical-distortion` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

| The line is about | Glass |
|---|---|
| Two minds, temptation | `prism` |
| Facing yourself, symmetry, power | `mirror` |
| Hidden, seen from outside | `ribbed` |
| Pressure, anger, distance | `heat` |
| Small world, control, fate | `tilt` |

```sh
python3.12 Production/effects/optics.py ribbed --in shot.mov --from 10 --to 24 --mattes <folder> --out glass_v001.mov
```

1. Use `--mattes`. The place bends; the face does not. We do not reshape the artist.
2. Put the word in the picture first so it bends with the world. Read it before or after.
3. It rises and falls between two frames. Set those to a word and its release.
4. One glass per section. Two together look like a filter pack.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Five kinds tried on still frames. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

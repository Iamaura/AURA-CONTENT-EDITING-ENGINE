---
name: lens-language
description: Choose how the glass sees the artist - focal length, distance, bend, colour fringe, falloff and focus breathing - and keep one lens per world. Use when a shot looks like a phone, when worlds need different ways of seeing, or when an effect shot is too perfect.
---
# The lens is a point of view

**Start here:** run `python3.12 Production/connect.py brief lens-language` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Say what the lens feels about the artist: close and involved, far and watching, wide and unstable.
2. Distance shapes a face, not the lens alone. The take was filmed from one place, so its face cannot become a true wide or long-lens face. Choose the **world's** lens to agree with it.
3. Build sets with the phone's own view (`rooms.lens` and `double.py` start there). A different lens behind the artist is why composites float.
4. Give every world one glass and keep it:

```sh
python3.12 Production/effects/optics.py lens --in shot.mov --out shot_lens_v001.mov --barrel .06 --fringe 1.5 --falloff .3 --breathe .01
```

5. Apply glass after the artist and the world are together, before grain. One lens for the whole picture is what joins them.
6. Distance blur comes from a depth map (`looks.focus`), never from a blurred edge round the artist.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tool tried on still frames. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

---
name: transition
description: Choose and render a transition between two clips from 499 working moves - melt, burn, glass, glitch, ink, print, light, whip - or the signature world break. Use when IAMAURA types /transition, or wants to get from one shot, place or world to the next.
---
# Move between two worlds

**Start here:** run `python3.12 Production/connect.py brief transition` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. `$ARGUMENTS` is the two shots and the word or beat.

1. Ask what causes the change: a hand, a word, an object, a light. If nothing causes it, use a straight cut.
2. For the strongest change in the video, use the world break (`worldbreak.py`, match-effect skill). It is IAMAURA's favorite.
3. Otherwise look through the picture menus, `Transitions-01.jpg` to `-11.jpg`, in `Private/Projects/off-trends/06_Review/Previews/effects-lab-v001/Menu/`, or search: `python3 Production/effects/transition.py --list glass`.
4. Try six on the real frames at the join:
   `python3 Production/effects/transition.py --sheet <scratch>/try.jpg --a-still a.png --b-still b.png --fx LiquidFill --fx InkBleed ...`
5. Pick one or two. See the settings with `--fx <name> --controls`, then render:
   `python3 Production/effects/transition.py --fx <name> --a one.mov --a-out 12.4 --b two.mov --b-in 3 --frames 16 --out move_v001.mov`
6. Play it at speed with the song. Put the word in the clips first, so it changes with the world.

Rules
- Two or three kinds of move in a whole video. Repeating one on purpose looks directed; using twenty looks like a template.
- These cover the whole frame. To keep the artist solid, move only the background and comp the artist back on top.
- Save with a new version number. The files have no sound; the original audio stays as it is.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

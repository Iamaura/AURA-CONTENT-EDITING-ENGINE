---
name: camera-move
description: Give a stand-still performance a camera move that means something - push, pull back, arc, rise, low swing, operator breath - with real parallax. Use for any locked-off or standing take, when a shot feels still or flat, or when IAMAURA asks for zoom, movement or more engagement.
---
# Move the camera for a reason

**Start here:** run `python3.12 Production/connect.py brief camera-move` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

IAMAURA's note, 2027-01-01: the takes are standing still, so the camera must move in a meaningful way.

**A move says something.** Write it as: *the camera does ___ because the artist ___.* No reason, no move.

| The line is about | Move | Start to end |
|---|---|---|
| A private thought | Slow push | chest to close, over the whole phrase |
| Something bigger than one person | Pull back | close to wide, landing on the word |
| Turning point | Arc | the world slides behind; the face stays |
| Power | Low swing | drop and come in, the word towers |
| Doubt | Drift with no landing | small arc, never settles |
| Arrival | Push, then stop dead | stop on the sung word |
| Being watched | High and far, still | use once |

## Pick the right body for the move

| How far | Use | Limit seen in tests |
|---|---|---|
| Up to 8 degrees, or closer in | Flat cutout, `camera.path` in `shot.json` | Cannot go wider than it was filmed |
| Up to 12 degrees | Depth relief: `relief.py` | At 22 degrees the nose and profile changed shape. That alters the artist's face, so it is out |
| Any zoom-out, full body, full orbit | [digital-double](../digital-double/SKILL.md) | It is a CGI character and should look like one |

## Steps

1. Find the gesture, the sung word and the release. Keys go there, not at even spaces.
2. Write `camera.pivot` (the face in the picture) and `camera.path`. Every key has a `why`.
3. `python3.12 Production/effects/moves.py shot.json`. It refuses moves with no reason, moves that outrun a hand, moves too small to feel, and moves that miss the music.
4. Set `seen_at` on any word that is read after the move, so it is framed for where the lens will be.
5. Look at six small frames. Foreground, artist, word and far background must all shift by different amounts. If they do not, it is a zoom, not a move.
6. Carry speed across the join. The next shot begins with the motion the last one had.

Rest matters: after a big move, let the camera hold for a breath.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Tried on small frames of the benchmark: tight start, pull back on the word, arc after the break. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

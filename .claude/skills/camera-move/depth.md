# Camera move: the detail

Starting points come from craft practice and our small tests. They are not rules, and IAMAURA's eye beats all of them.

**Why it works.** The eye reads a move by parallax: near things slide more than far ones. With no parallax a push is only a zoom, and feels like a phone.

**Start from**

- Push: 1.0 to 1.25 over 2 to 4 s
- Arc on a cutout: 4 to 8 degrees; on relief: up to 12
- Low swing: small rise change, 12 to 20 frames
- Rest after a big move: 15 frames or more

**Example.** Made up to show the thinking; not a planned or approved shot.

> Key 0 close 1.35 *he is talking to himself*. Key at the sung word, close 1.0 *the thought gets bigger than him*. Key at the end, arc 7 *he has changed sides*.

| What you see | Usual cause | Fix |
|---|---|---|
| Feels like a slideshow | Even ease in and out | Start late, land on the word, stop dead |
| Word drops out of frame | Aimed for the first position | Set `seen_at` on the word |
| Artist slides on the floor | Cutout moved too far | Less arc, or use the 3D character |

**Pass only if:** Hide the word and the effects. The move alone still tells you which moment matters.

**Our own examples.** None approved yet. When IAMAURA approves or rejects a shot, `learn.py` keeps it with the file; look there with `python3.12 Production/learn.py find camera`.

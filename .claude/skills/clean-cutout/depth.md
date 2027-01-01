# Clean cutout: the detail

Starting points come from craft practice and our small tests. They are not rules, and IAMAURA's eye beats all of them.

**Why it works.** The edge is where belief is lost. Viewers do not see a bad edge; they feel a cheap video.

**Start from**

- Check at 100% size, every third frame
- Edge softness 1 to 2 pixels when still
- Hand edge as soft as the hand's own blur

**Example.** Made up to show the thinking; not a planned or approved shot.

> Frames 960 to 968: hand fast, edge sharp, looks like paper. Soften only those frames along the direction of movement, and remove the curtain's grey from between the fingers.

| What you see | Usual cause | Fix |
|---|---|---|
| Edge crawls | Mask differs between frames | Fix single frames; do not blur all |
| Grey outline | Old background left in | `looks.clean_edge` |
| Cable comes and goes | Thin object | Paint it in everywhere or take it out everywhere |

**Pass only if:** Over pure white and pure black, at full size, no frame shows an outline.

**Our own examples.** None approved yet. When IAMAURA approves or rejects a shot, `learn.py` keeps it with the file; look there with `python3.12 Production/learn.py find clean`.

# Color pipeline: the detail

Starting points come from craft practice and our small tests. They are not rules, and IAMAURA's eye beats all of them.

**Why it works.** Most bad colour is not taste. It is the same picture converted twice, or not at all.

**Start from**

- One look transform
- Rec.709 tags on every movie
- Difference under 1% in the colour test

**Example.** Made up to show the thinking; not a planned or approved shot.

> A Blender shot looks grey in the edit. Not a grade problem: EXR was read as a finished picture. Read it as linear, convert once, and it matches.

| What you see | Usual cause | Fix |
|---|---|---|
| Washed out on the phone | Tags missing | Export again with tags; `checks.py export` |
| Too much contrast | Two looks | Remove one |
| Skin shifts between apps | HDR phone take not converted | Convert the take once, at the start |

**Pass only if:** The same frame in Blender, the edit and the phone file cannot be told apart.

**Our own examples.** None approved yet. When IAMAURA approves or rejects a shot, `learn.py` keeps it with the file; look there with `python3.12 Production/learn.py find color`.

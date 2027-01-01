# Lyric transcribe: the detail

Starting points come from craft practice and our small tests. They are not rules, and IAMAURA's eye beats all of them.

**Why it works.** A wrong word in giant letters is the worst mistake this system can make.

**Start from**

- Trust nothing under 0.6
- Check every word that will be seen
- Write times in source frames

**Example.** Made up to show the thinking; not a planned or approved shot.

> Draft says "river" at 412, sure 0.89. Ear says the R starts at 410. Lips open at 411. Frame 410 is kept, `checked` is true.

| What you see | Usual cause | Fix |
|---|---|---|
| Wrong but confident | Slang, names, singing | Compare with the written lyrics |
| Times drift | Frame rate given wrongly | Pass the clip's own rate |
| No words | Loud beat | Use a vocal-only track if IAMAURA has one |

**Pass only if:** IAMAURA has read the words that will be on screen and said yes.

**Our own examples.** None approved yet. When IAMAURA approves or rejects a shot, `learn.py` keeps it with the file; look there with `python3.12 Production/learn.py find lyric`.

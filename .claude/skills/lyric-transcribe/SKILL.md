---
name: lyric-transcribe
description: Make a first draft of the lyrics with a time for every word, on this Mac only, then correct it by ear. Use when a take arrives without lyrics, or before marking words for type.
---
# A draft, never the truth

**Start here:** run `python3.12 Production/connect.py brief lyric-transcribe` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Ask IAMAURA for the written lyrics first. They are right; this is not.
2. Otherwise, or to get times:

```sh
swiftc -O -parse-as-library Production/effects/transcribe.swift -o <scratch>/transcribe
<scratch>/transcribe take.mov <drive folder>/words.json en_US 30
```

3. It runs on the Mac with a language already installed. Nothing is uploaded or downloaded.
4. `python3.12 Production/lyrics.py align words.json --lyrics written.txt --out cues.json`. The written words win. A word that was not heard gets no time. Anything under 0.6 `sure` is a guess.
5. Singing fools it. On our test take it found 110 words and was unsure of 28. Against 121 hand marks, 102 lined up and only 25 were within two frames; the middle one was about 4 frames late.
6. Move every word that will carry type to its exact frame by ear and lip ([word-sync](../word-sync/SKILL.md)), with `lyrics.py mark cues.json --word 12 --start 31.47 --by <name>`, then `lyrics.py frames cues.json --clip take.mov`. `lyrics.py ready` must pass before type is built on a word.
7. IAMAURA confirms the words before they appear on screen. Lyrics stay on the media drive.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Run on the take; not yet corrected by IAMAURA. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

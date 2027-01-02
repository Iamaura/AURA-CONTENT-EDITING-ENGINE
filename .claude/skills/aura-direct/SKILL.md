---
name: aura-direct
description: Read a performance and recommend a vision for the video. Runs when IAMAURA types /aura-direct.
---
# Direct

**Start here:** run `python3.12 Production/connect.py brief aura-direct` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. [production-report](../production-report/SKILL.md): what we have.
2. [performance-select](../performance-select/SKILL.md) then [lyric-transcribe](../lyric-transcribe/SKILL.md) if no lyrics came, and [lyric-reading](../lyric-reading/SKILL.md).
3. [treatment](../treatment/SKILL.md): hand it to the `creative-director` agent. Three visions, one recommendation.
4. Write the brief as a private file on the drive and run `python3.12 Production/lyrics.py brief <file>`: what was heard and seen, with times, and which of it each vision uses.
5. Show the three as pictures made from the real frames, side by side. Ask which one.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

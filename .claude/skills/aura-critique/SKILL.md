---
name: aura-critique
description: Get three independent reviews of a shot or cut. Runs when IAMAURA types /aura-critique.
---
# Critique

**Start here:** run `python3.12 Production/connect.py brief aura-critique` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Start three agents at once, each with only the video and the reference stills, never the plan, the maker's notes or each other's view:

- `cut-critic`: originality, emotion, composition, identity. Uses [score-cut](../score-cut/SKILL.md).
- `technical-critic`: edges, tracking, light, material, artefacts, camera.
- `music-critic`: lyric, timing, performance, picture and sound.

Report where they agree first, then where they differ. Give the lowest score for each category, not the average. End with the three fixes worth most. IAMAURA's ears and eyes outrank all three.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

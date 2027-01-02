---
name: aura-build-shot
description: Build one approved shot from plan to motion proof. Runs when IAMAURA types /aura-build-shot.
---
# Build a shot

**Start here:** run `python3.12 Production/connect.py brief aura-build-shot` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Needs an approved board row. One shot at a time.

1. `checks.py source`. A drifting take: [camera-track](../camera-track/SKILL.md). [word-sync](../word-sync/SKILL.md). [clean-cutout](../clean-cutout/SKILL.md).
2. New versioned folder on the drive. Write the settings file. `moves.py` must pass.
3. Six small frames. Fix layout and light here.
4. Full render, then `checks.py frames`. Composite, then `checks.py movie` and `sound`. `typecheck.py` if there are words.
5. Look at the before-and-after sheet, then at every third frame through the join, then play it.
6. `cut-critic`, `technical-critic` and `music-critic`, each alone. Fix the top three. One more pass, then show it.
7. `deliver.py` copies it as a preview. Never name it master, final or release. Show new beside old, with what is still weak.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

---
name: score-cut
description: Score a finished AURA cut or shot out of 40 against its references and turn every lost point into a named fix. Use when IAMAURA types /score-cut, asks how close a video is to the references, or wants to know what stands between a cut and 40/40.
---
# Score a cut

**Start here:** run `python3.12 Production/connect.py brief score-cut` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

1. Play it at speed with sound, then silent, then step every third frame through fast parts. Look at it phone-sized too.
2. Put each scene beside its reference still from the World Morphing boards.
3. Score the ten categories 0-4 with one visible reason and a time each: narrative, performance, art direction, composition, light and material, motion, typography, integration, musical timing, originality.
   - 3 is professional. 4 means a viewer would remember it and nothing in the frame breaks it.
   - Do not raise a score because a tool was used. Score what is on screen.
4. For every point lost, write: time, defect, effect id from `effects.json`, and how we will know it is fixed.
5. Order fixes by points gained for the time they take. Three fixes, not thirty.
6. The maker's own score is a self-check. For a release score, give the video to a fresh reviewer who has not read the plan, and report both.

Compare with the last version: what improved, what disappeared, who approved the removal. The pass mark in `Production/QUALITY_GATES.md` stays 34/40 with no category under 3; 40 is the aim in `Production/FORTY_PLAN.md`.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

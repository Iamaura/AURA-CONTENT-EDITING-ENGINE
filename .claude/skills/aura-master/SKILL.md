---
name: aura-master
description: Check approvals, colour, timing, sound and export, then deliver. Runs when IAMAURA types /aura-master.
---
# Master

Stop at the first failure and say what it is.

1. IAMAURA's yes for this exact version. A yes to an earlier version does not count.
2. [film-finish](../film-finish/SKILL.md) done once.
3. Record that yes against the file with `learn.py add --verdict approved`. [color-pipeline](../color-pipeline/SKILL.md). `checks.py movie`, `checks.py sound`, `checks.py export`, `checks.py kept`.
4. Watch the exported file itself from start to end, not the timeline.
5. Assets used have their licence recorded. Credits written.
6. `python3.12 Production/deliver.py <project> <file>` must print `delivered`.

Give the full path. Posting anywhere needs its own yes.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

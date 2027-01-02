---
name: aura-master
description: Check approvals, colour, timing, sound and export, then deliver. Runs when IAMAURA types /aura-master.
---
# Master

**Start here:** run `python3.12 Production/connect.py brief aura-master` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Stop at the first failure and say what it is.

1. IAMAURA's yes for this exact version. A yes to an earlier version does not count.
2. [film-finish](../film-finish/SKILL.md) done once.
3. [color-pipeline](../color-pipeline/SKILL.md). `checks.py movie`, `checks.py sound --report <drive file>`, `checks.py export`, `checks.py kept`. Planned black, freezes or flashes go in an exceptions file, each with a reason and who approved it.
4. Watch the exported file itself from start to end, not the timeline.
5. Assets used have their licence recorded. Credits written.
6. Record the release yes: `learn.py add --verdict approved --scope release --evidence <the exact file>`. Liking a shot is not a release.
7. Fill the [packet](../../../Production/director-room/review-packet.template.json) at stage `delivery`. Each review is its own [record](../../../Production/director-room/review-record.template.json), by someone else, in another run, naming the exact file's sha256. The yes must be newer than the last review.
8. `python3.12 Production/deliver.py --master <packet.json> --song <original> <project> <file>` must print `delivered`. An `.mp4` master also needs `--like <the render it came from>`, because damage in it can be invisible.

Give the full path. Posting anywhere needs its own yes.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

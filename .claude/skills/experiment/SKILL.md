---
name: experiment
description: Run one small, controlled visual experiment in the AURA lab - world morphing, optical, material or temporal - and save what it taught. Use when IAMAURA asks to try something new, or a shot needs a technique we do not have.
---
# One experiment

**Start here:** run `python3.12 Production/connect.py brief experiment` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Needs IAMAURA's go-ahead. Four labs: **world morphing, optical, material, temporal**.

1. Write one question: *Can ___ make a viewer feel ___?*
2. Change one thing. Keep the same take and frames so results compare.
3. Set a stop: 48 frames, half size, one hour.
4. Render three settings: too little, right, too much. Too much teaches the most.
5. Put them beside the plain version.
6. Say what happened: works, works if, or does not and why. A failure with a reason is a result.
7. Only after IAMAURA reacts: `python3.12 Production/learn.py add`. If it works, turn it into a tool setting or a skill.

Save under `Private/Projects/effects-lab/`. Nothing enters a real video from the lab without approval.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Written. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.

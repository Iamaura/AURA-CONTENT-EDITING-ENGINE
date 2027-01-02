---
name: production-report
description: Open a new AURA video or scene the way the Cinematic Production Protocol asks - check what is really installed and owned, match resources to each shot, and give IAMAURA a short plan with approvals and blockers. Use when IAMAURA types /production-report, starts a new video, hands over a clip, or asks what we have to work with.
---
# Production report

**Start here:** run `python3.12 Production/connect.py brief production-report` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. Follow `Production/CINEMATIC_PROTOCOL.md`.

1. `git fetch`, then `git status -sb`. Merge only if it is clean to do so; never discard local work.
2. `python3 Production/studio.py`. Stop if the drive is missing. It separates documented, downloaded, installed and tested. Keep those words honest: nothing is production-ready until IAMAURA has approved a shot that used it.
3. Read the decisions (`Production/CREATIVE_DECISIONS.md`), the project's packet and its latest approval. An approved direction is not reopened.
4. Watch the clip: length, size, frame rate, light, camera movement, hands, mouth, edges. Get the word or beat from IAMAURA, or mark it by hand.
5. For each main shot, answer: the result we want; what makes it hard; what we own that solves it; the best combination; what must be built; whether this footage can do it, or what to film. Choose references for the technique, from the 144-frame library.
6. New direction: three different treatments. Approved direction: go to the hardest shot and make the proof.

Report to IAMAURA as a short numbered list: goal and where we are; what we will use; the references; the plan; the tests and approvals; blockers. End with one question. Then do the work that is already approved.

Never install software, send footage anywhere or spend money without a yes.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

---
name: aura-audit
description: List what the system can really do, what is broken and what is unproven. Runs when IAMAURA types /aura-audit.
---
# Audit

1. `python3.12 Production/studio.py` for tools and storage.
2. `cd Production && python3.12 -m unittest test_system` for skills, agents, commands and links; `test_craft` and `test_effects` for the tools.
3. `python3.12 Production/exam.py list` for what is proved.
4. Sort everything into: **proved** (IAMAURA approved a shot), **tried** (ran on our frames), **written** (never used). Read each skill's State line; correct any that is out of date.
5. Name the gap that hurts the current video most.

Reply to IAMAURA as a short numbered list in plain words, ending with the one question or next step. This command never grants an approval.

# AURA Research Coverage Map

This is the canonical map from the research chats to repository packets, implementation areas and verification owners.

| Division | Repository packet | Primary issue / owner | Status |
|---|---|---|---|
| 01 Artistic Intelligence | [artistic-intelligence](artistic-intelligence/README.md) | [#19](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/19), #12, #13, #15 | Research packet consolidated; qualification remains open |
| 02 Human Perception & Musical Intelligence | [human-perception](human-perception/README.md) | [#20](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/20), #2–#5, #15 | Research packet consolidated; real-motion perceptual validation remains open |
| 03 Cinematography & Visual Design | [cinematography](cinematography/README.md) | [#21](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/21), #6, #7, #10, #15 | Research packet consolidated; photographic qualification remains open |
| 04 Computational Visual Effects | [world-morphing](visual-research/world-morphing/README.md) | #16 | Research and implementation plan present |
| 05 Production Engineering | [production-engineering](production-engineering/README.md) | #17 | Research and acceptance register present; cases unrun |
| 06 Creative Intelligence & Evaluation | [division06](verification/division06/README.md) | #1, #11–#15 | Curriculum and diagnostics present; qualification remains open |
| 07 DaVinci Resolve & Fusion | [resolve](resolve/README.md) | #1, #6, #10, #17 | Capability registry and benchmarks present; host validation remains open |

## How commands use it

[connections.json](connections.json) ties each skill, command and agent to the parts of these packets it needs. `python3.12 Production/connect.py map` lists the commands by division, `brief <name>` opens one, `find "<words>"` searches everything, and `check` fails when research is left unused. The latest [catch-up report](CATCH_UP.md) says what is known, unknown, blocked and next.

## Consolidation issue

Use [Issue #22](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/22) as the catch-up and coverage audit entry point for a new agent.

## Shared evidence rule

A document, prompt, source list, synthetic test or self-review is research evidence—not proof of production mastery. Promotion requires the applicable issue’s implementation evidence, actual host/motion evidence, independent review, regression checks and exact artist approval.

## Required agent reading order

1. Root AGENTS.md
2. Production/README.md
3. Production/CINEMATIC_PROTOCOL.md
4. Production/MASTER_ACTIVATION_PROMPT.md
5. This coverage map
6. The division packet relevant to the task
7. Linked GitHub issues and verification registers
8. The actual project prompt, source media, approvals and current worktree state

## Known residuals

- Research screenshots and private footage remain local/private unless explicitly approved; public Git contains only safe indexes and metadata.
- Exact Aura Press / The Aura Times source-image recovery is still tracked in the visual-reference archive.
- A$AP Rocky/AWGE references are inspiration and must be translated into original IAMAURA decisions.
- The main 58-case verification matrix, the 26-case Production Engineering matrix and 14 Resolve benchmarks begin as not_run.
- No agent may claim the engine is qualified or 40/40 from documentation alone.

## Catch-up invariant

Before editing, the agent must inventory the repository, read the relevant packet and linked issue, inspect current tool/host capability, identify blockers, and report the planned evidence. It must not install tools, modify active production media, publish private references or close issues without the required approvals.

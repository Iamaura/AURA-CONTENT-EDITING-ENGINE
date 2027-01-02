# AURA build verification and cinematic qualification standard — v1.0

Established 2027-01-01 (ET). Audit snapshot: `236279b4a672f09184d3512c853891038922d7b8`. Tracking epic: [#1](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/1). This is an implementation and test contract, **not a claim that the engine has been tested or qualified**. The existing [Cinematic Intelligence System](../CINEMATIC_INTELLIGENCE_SYSTEM.md), [Director Personality](../DIRECTOR_PERSONALITY.md), [Director's Room](../DIRECTOR_ROOM.md), [G0–G6](../QUALITY_GATES.md), [Workspace Standard](../WORKSPACE_STANDARD.md) and [AGENTS.md](../../AGENTS.md) remain authoritative. Strengthen the existing system in place, never replace it with a parallel bureaucracy. The [activation prompt](ACTIVATION_PROMPT.md) starts the work; the [acceptance matrix](acceptance-matrix.json) defines traceable test cases.

## Engineering goal

The director interprets the actual authorized performance and lyrics, chooses an original visual thesis, and develops a physically believable world where words and environments transform together. The system must prove that artistic intent, source integrity, cinematic quality, independent review and exact-version approval survive every stage. Software test success is necessary but cannot establish visual quality. Cinematic tests do not replace artist decisions.

## Work register

| Initiative | GitHub | Priority | Workstream | Dependencies (acceptance) |
|---|---|---|---|---|
| AURA-CI-001 | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2) | P0 | Independent review and release-approval integrity | — |
| AURA-CI-002 | [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3) | P0 | Full-duration audiovisual verification and frame integrity | — |
| AURA-CI-003 | [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4) | P0 | Fail-closed safeguards, privacy and automated CI | — |
| AURA-CI-004 | [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5) | P0 | Source-first lyric, musical timing and performance intelligence | — |
| AURA-CI-005 | [#6](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/6) | P1 | Photorealistic compositing and artist integration | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5) |
| AURA-CI-006 | [#7](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/7) | P1 | Camera freedom, digital double and capture validation | [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5), [#6](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/6) |
| AURA-CI-007 | [#8](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/8) | P1 | World-morphing final exam: 12 original motion challenges | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5), [#6](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/6), [#9](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/9), [#10](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/10) |
| AURA-CI-008 | [#9](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/9) | P1 | Physical kinetic typography and continuous world-evolution engine | [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5) |
| AURA-CI-009 | [#10](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/10) | P1 | Native-resolution cinematic color, optics and finishing | [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4) |
| AURA-CI-010 | [#11](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/11) | P2 | Skill and command maturity, capability audit and behavioral regression | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4) |
| AURA-CI-011 | [#12](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/12) | P2 | Director personality learning and scoped creative memory | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5), [#11](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/11) |
| AURA-CI-012 | [#13](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/13) | P2 | Director-led orchestration, specialist handoffs and experiment lab | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5), [#11](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/11), [#12](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/12) |
| AURA-CI-013 | [#14](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/14) | P3 | Independent end-to-end production qualification and regression release gate | [#2](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/2), [#3](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/3), [#4](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/4), [#5](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/5), [#6](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/6), [#7](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/7), [#8](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/8), [#9](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/9), [#10](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/10), [#11](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/11), [#12](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/12), [#13](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/13) |

P0 must be reliable before unrestricted production. Begin on #2–#5 with tests first; coordinate interfaces and implement safe, small changes. P1: validate compositing, typography and color before qualifying original benchmark shots; validate artist-capture/double modes only where sources exist. P2: turn existing agents, skills and learning records into genuinely verified behavior. P3: qualification, not automatic release. Independent planning, synthetic tests and non-conflicting research can proceed while dependencies remain open; downstream **acceptance** depends on the required upstream evidence. If any prerequisite is blocked, preserve it and link the blocker; no forced execution order that invents success.

### Findings carried forward
- `exam.py`: synthetic audit reproduced same declared builder/reviewer being accepted and an earlier artist yes surviving rescoring; approval must attach to immutable evidence. Existing `director_gate.py` supplies useful structural validation, not identity authentication, visual judgment or rights verification.
- `checks.py`: audit observed audio comparison requested only 20 seconds and downsampled to mono; malformed hook payload returned 0. Later edits, channel differences and silent critical-check failures need tests.
- `deliver.py`: checksums and non-overwrite are valuable; acceptance scope and preview/master must stay distinct.
- `test_system.py`: some checks are structural or local-state-dependent; the audit did not observe push workflow runs for its commit. Establish clean-checkout CI plus separate local host tests.
- Existing source performance alignment needs verified lyric and gesture cues, not inference from beats alone. Some effects hardcode vertical 1080×1920/30.
- [FORTY_PLAN](../FORTY_PLAN.md) documents inconsistent artist relighting, low-resolution cutout and static framing; source availability and actual host constraints matter.
- Inventory, learning records and benchmark results need evidence/maturity. The benchmark document's 0% reported state is not live verification of the private drive. Existing positive artist feedback is scoped preference, not release approval.

## Test architecture

| Tier | Environment | How to prove it |
|---|---|---|
| T0 contract | Public-safe, clean checkout | Validate schema, issue/matrix coverage, dependencies, links, skill/agent metadata, path constraints. Deterministic and no media drive. |
| T1 unit/negative | Public-safe, synthetic fixtures in temp directory | Test invalid inputs alongside success. Assert meaningful failures, exact hashes/timing and no silent bypass. Run normal and adversarial cases with named fixtures. |
| T2 integration | Public-safe where possible | Simulated render/probe/role adapters, end-to-end versioned fixture packet, full A/V checks on programmatically generated test media where available. Mock behavior is labeled as mock, never host proof. |
| T3 host | Actual authorized Mac/media workspace, installed Blender/Resolve Free and approved local tools | Journal exact versions, commands, source IDs, degree of access, native format, actual renders/reopen and measured outcomes. Stop if workspace is disconnected or tools unapproved. |
| T4 creative/artist | Authorized, scoped production proof | Real motion, baseline A/B and independent reviews; G0–G6, artist's recorded scoped decision, learning record and new frontier. Never substitute a still or self-rating. |

Every acceptance case in the matrix is **not run** initially. Split into concrete unit/fixture/host subcases as needed, preserving stable case IDs. The test implementation chooses justified threshold values and records units, tolerances, calibration, fixture expectations and false-positive limits. Do not weaken historical quality requirements; a threshold change requires stated rationale and review. The critical structural checks must fail closed; creative ambiguity is marked uncertain/needs review, not silently declared defective or accepted.

### Core safeguards for work and testing
- Public source and fixtures: generated color charts, geometry, abstract types, synthetic event logs, test tones/noise, non-personal metadata. Do not add private media, transcripts, credentials, full local logs, source hashes containing private paths, likeness scans, copyrighted reference frames or licensed assets without authorization. Tests that need binaries use approved installed tools or report a blocker. CI never attaches or seeks private drive data.
- Actual source: run `python3 Production/workspace.py storage`, then approved init/inventory only when working with authorized local media. Stop before media work if unavailable. Use duplicate versioned project, verify source hashes and backups; don't modify source, audio, approved timelines, assets or delivery. Preview/review output cannot be labeled master. No new dependencies/services, software installation, data uploads, purchases or broad rendering without permission already established in AGENTS.
- Test original behavior, not reference expression. No downloading third-party videos/music, copying protected designs/scenes or using someone else's likeness. Archive licensed reference images with attribution and descriptive annotations per current policy; preserve Aura Press / The Aura Times priorities, not generic templates.
- Native rational timing: include project FPS numerator/denominator, timebase/PTS, dimensions, color/alpha and sample/channel layout in evidence. Handle variable rates or explicitly block unsupported inputs. Preserve true source audio for authorized interval; no substitution.
- Frame coverage: partition all expected frames exactly once into integrated evolution, integrated anticipation/settlement or specifically approved rest. Flag gaps/overlaps and evaluate actual footage at full speed and frame-step. An approved rest is a creative choice, not a loophole. Technical ledger alone cannot demonstrate that motion and text are meaningful.
- Independent review: reviewers receive actual source and motion proof, timing and constraints needed for their discipline, not the builder's self-score. Reviewers record observed timecodes, defects and independent conclusions; actual role/run identity must differ. If independent reviewers unavailable, mark pending. A string equality test is not identity authentication; declare assurance level, owner confirmation and remaining limitations.
- Prior feedback remains scoped: evidence and exact-version decisions are immutable, superseded records retained. A different artifact or new substantive review needs appropriate re-review and renewed approval; never silently carry forward the artist's yes.

## Status and evidence contract

Track each case as **not_run**, **pass**, **fail**, **blocked**, or **not_applicable**. A case can be not applicable only with reason and reviewer agreement, and never to waive an applicable hard stop. For multiple subcases report the worst applicable state; pending/blocked is not a pass. Evidence refers to the exact commit, test environment, fixture/source version, test invocation and artifact version; rerun affected checks after changes. Store private test records in canonical ignored shot/project QA directories under the workspace standard. Public CI logs contain only vetted synthetic data; public issue updates cite sanitized results.

Minimum evidence for each test:
- initiative/case ID, run ID, implementation commit, scope, tier, UTC timestamp, actual host/tool versions;
- fixture/input identifier and version, required approvals, expected outcome/tolerance, observed outcome/exit code, artifact/log IDs and hashes where appropriate (private real-media hashes/paths stay private);
- failure details/timecodes, affected criteria and reproducible steps, independent reviewer/run ID and review status, remaining blocker/next step;
- for host tests, exact format/FPS/timebase/color/audio parameters and actual motion/reopen evidence; for creative tests, original intent, comparative full playback, role-specific review, scorecard, hard-stop decisions, exact-version artist decision or pending state.

### Issue closing criteria

1. An implementation commit/PR is linked, with the exact files and regression tests.
2. All applicable acceptance cases are run on required tiers; results and evidence are cited. Do not mark host/creative cases pass with mocks. A blocked essential test keeps the issue open.
3. Independent reviewer examines the actual evidence, negative outcomes and limitations. Fix defects or document them as blockers; avoid self-certification.
4. Real output is scoped and approved where required; the last test/report is for the exact artifact/commit. A signed-off engineering issue is not blanket release authorization.

## Quality ladder and completion

L1 documented; L2 executable on supported environment; L3 representative behavior/motion verified; L4 production-proven independent review and scoped artist acceptance; L5 reproducible signature craft across distinct approved productions. Maintain per-skill and per-mode evidence, distinguish stills from actual motion. Do not inflate statuses on documentation alone.

Current artistic release threshold remains >=34/40, no dimension below 3, every applicable G0–G6 gate passed, no hard-stop failure and the owner explicitly approves release for the artifact. The [12-challenge exam](../benchmark/exam.json) has a separate 100% target: all four-point independent categories and artist yes on every challenge. Do not confuse a pilot passing release threshold with completion of the exam, or with a promise of Hollywood quality. The final independent qualification (#14) reports technical status, creative status, exact scope, benchmark progress and artist approval separately. Keep failed experiments and the lessons; creative ambition is raised by evidence, not score inflation.

## First execution report

Start with baseline commit and current branch/worktree, actual repo/tool/drive inventory, re-run audit reproductions and sanitized test log, ordered issue owners/dependencies, proposed first small P0 change and tests. Read existing docs/code and protect current state. Use actual specialist run identities where supported; do not simulate independence. If private media is unavailable, continue public synthetic engineering only; explicitly leave media/host/creative proof blocked. Post real issue progress with links, exact test cases, outcomes and remaining gaps. Do not close the epic until its acceptance is proven.

## Comparative development

[Evaluation and evolution](EVALUATION.md) extends the existing exam, test runner, role contracts and scoped learning process. [Implementation audit](EVALUATION_AUDIT.md) separates observed inventory and measured tests from pending qualification.

## Division 06 — Creative Intelligence & Evaluation

The [Division 06 research and practical examinations](division06/README.md) extend this matrix (58 cases, including six under [#15](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/15)). #15 depends on #2–#5 and #8–#13 and now explicitly feeds #14. Use its [activation guide](division06/ACTIVATION.md) and the existing evidence tiers; the read-only study calculators report derived observations, not a pass, creative judgment or approval. All newly specified cases remain not_run until their required evidence exists.

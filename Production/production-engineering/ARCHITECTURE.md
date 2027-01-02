# Professional VFX studio architecture and AURA target

## Research basis and deliberate adaptation

| Source and pattern | AURA fit | Decision |
|---|---|---|
| [Blender Studio edit-centric workflow](https://studio.blender.org/tools/pipeline/workflow), [shot builder](https://studio.blender.org/tools/pipeline/project-workflow/usage-build-shot) and [publish into edit](https://studio.blender.org/tools/pipeline/project-workflow/usage-import-playblast) | Editorial establishes shot timing; linked assets and stage outputs feed subsequent tasks; preview in context before final render. | Keep Resolve as editorial master; port the principle, not the application setup. |
| [AYON publishing](https://help.ayon.app/en/articles/7070980-about-ayon-pipeline) | Validated, immutable versioned outputs, distinct from in-progress work. OpenPype is historical, not a recommended new installation. | Extend local shot/asset/role records with publish receipts and dependency validation; do not require AYON/Kitsu servers. |
| [OpenAssetIO](https://docs.openassetio.org/) and [entity traits](https://docs.openassetio.org/OpenAssetIO/entities_traits_and_specifications.html) | Logical, versioned references resolve to usable paths and metadata instead of hardcoded host locations. | Implement a minimal local resolver first; evaluate direct API only if existing workflow needs it. |
| [OpenTimelineIO architecture](https://opentimelineio.readthedocs.io/en/latest/tutorials/architecture.html) | Timing, media references and adapter interchange. | Strengthen existing timeline.py; explicit conversion/loss policy, never claim native project equivalence. |
| [OpenEXR](https://openexr.com/en/latest/TechnicalIntroduction.html), [OCIO terminology](https://opencolorio.readthedocs.io/en/latest/concepts/overview/overview.html), [ACES encodings](https://docs.acescentral.com/encodings/introduction) | Scene-linear floating images with channels, explicit display/view transforms and interchange semantics. | Test on installed Blender and Fusion/Resolve Free; do not change established color settings without proof and approval. |
| [Flamenco shared storage](https://flamenco.blender.org/usage/shared-storage/) and [Quickstart](https://flamenco.blender.org/usage/quickstart/) | Job scheduling, cross-host paths and isolated job dependency snapshots. | Local job runner first; distributed feasibility only after proof and separate service/network permission. |

## Baseline evidence

| Domain | What exists at audit baseline | Gap |
|---|---|---|
| Workspace | `workspace.py`: external-drive marker, safe_local, inventory, reviewed copy plan and SHA-256 receipts; [layout](../workspace/layout.json) | Resolve logical identity and versions everywhere; prove dependency mapping and duplicate relink; no wholesale migration. |
| Asset library | [asset template](../workspace/asset-record.template.json), [media template](../workspace/media-record.template.json), production-grade CC0 acquisition, registries and reference-only distinction | Queryable metadata, exact publish versions + reverse graph, rights review separated from technical health. |
| Project / shots | [project record](../workspace/project-record.template.json), production packet, 13 departments, [handoff matrix](../roles/ROLE_HANDOFF_MATRIX.md) | Machine-readable lifecycle and validated stage artifacts. |
| Timeline | `timeline.py` builds OTIO from basic picture/song cut, probes duration and compares named clips; durations and rows rounded; transitions skipped in compare | Preserve rational source and editorial clocks, multi-tracks, transitions, known unsupported constructs, verified conform. |
| Tools | [24 upstream candidates](../UPSTREAM_TOOLING.md), `studio.py` macOS hardware probes, native effect generators, Resolve Lua examples | Host-specific known/unknown capability and repeatable execution contracts. |
| Color/pass exchange | Existing framework advises EXR/alpha/mattes/depth and no double grade | Actual app version/edition/channel/color proof; color chart and motion test. |
| QA & delivery | `checks.py`, `av.py`, `deliver.py`, `director_gate.py`, `run_tests.py`, public CI, qualification matrix | Extend, not duplicate; exact artifact dependency proof, sequence completeness, reopen, archive recovery, and long real-cut evidence. |

## Target architecture (logical; not deployed)

```mermaid
flowchart TD
  D[Artist direction and Director's Room] --> E[Resolve editorial and approved timing]
  E --> S[Versioned shot and task records]
  S --> B[Blender scene, animation, simulation, render]
  S --> F[Fusion comp and physical typography]
  B --> P[Validated plates and EXR passes]
  P --> F
  F --> V[Versioned shot publish and preview]
  V --> E
  E --> C[Color and finishing]
  C --> Q[Independent verification and artist decision]
  Q --> O[Delivery and restore receipt]
  A[Private library: logical asset IDs and pinned versions] --> B
  A --> F
  A --> S
  S --> G[Dependency and publish registry]
  G --> P
  G --> V
  G --> O
  H[Public Git: source, contracts, fixtures and tests] --> G
```

The registry is a proposed small extension of the existing project/asset/work-order records, not a second authority. All private paths, media hashes, real shot timings, names and approval records remain local. Git history does not back up private media. The director, producer, editor and role 13 own stage integration; role 10 independently reviews evidence; the artist decides release.

## Handoff flow

1. Producer records approved brief, source media IDs, source timebase and editorial revision; role 09 owns timeline.
2. Role 05 determines pass/space/alpha/fallback; 04 gives camera/lens/light references; 06 builds assets pinned to source versions.
3. Role 07/11 builds actual motion and world/type proof; no two agents write the same mutable scene, cache, project database or output.
4. Blender publishes a versioned render package (editable scene plus passes, exact input identities and review evidence). Fusion consumes the specified version after validation; record exact channel mapping and timing.
5. Role 08 publishes composite, checked in the actual edit at native rate; role 12 handles grade/display transform once. A change creates a new turn, not silent automatic substitution.
6. Role 13 preflights and packages explicit preview vs master; role 10 tests and reviews independent evidence; artist approval separately binds exact version.

## Coordination and adoption

First build identity/dependency, publish/shot and timeline contracts (PE-001–003); coordinate #13 and #2–#5 rather than implement competing records. Adopt EXR/color/capture/component contracts with #6, #7, #9, #10, #11 and #16. Extend existing qualification #14 and blind-comparison #15 with new cases. Begin on synthetic fixture projects, then authorized versioned duplicate of a single active production after M0–M4; no active project migration. Treat installed capabilities as unknown until the real host is inspected. No new applications solely because a studio reference uses them.

# AURA Cinematic Research Laboratory — Division 07: Resolve & Fusion Mastery

Established 2027-01-01 ET. Source audit baseline: `d09a6038c8951fd84ccb3839e43d4c9d9f8a628b`. This is a living implementation contract and research library, not an approval to render, install, alter a production project, create GitHub issues, or award creative qualification. Resolve Free stays the editorial master. Apply [root AGENTS](../../AGENTS.md), [master prompt](../MASTER_ACTIVATION_PROMPT.md), [workspace](../WORKSPACE_STANDARD.md), [verification](../verification/README.md), [Director's Room](../DIRECTOR_ROOM.md), and [quality gates](../QUALITY_GATES.md).

## Entry points

| Resource | Purpose |
|---|---|
| [Capability audit](CAPABILITY_MAP.md) · [registry](capabilities.json) | 51 classified capabilities with source, route and test; live status starts not_run |
| [Fusion encyclopedia](FUSION_ENCYCLOPEDIA.md) · [node registry](nodes.json) | 49 research targets, data contracts, operator behavior and fixture |
| [Effects and world-morphing architecture](EFFECT_IMPLEMENTATION.md) | Original systems grounded in our existing effect library |
| [Macro standard](MACRO_STANDARD.md) | Source graph, editable controls, compatibility and packaging |
| [Interoperability](INTEROPERABILITY.md) | Lua/Python/C++/Blender/OTIO and EXR contracts |
| [Finishing research](FINISHING.md) | Native-resolution film-inspired treatment, color and source master |
| [Benchmarks](BENCHMARKS.md) · [machine-readable plan](benchmarks.json) | 14 experiments, negative controls, acceptance and upstream case links |
| [Development packets](DEVELOPMENT_PACKETS.md) | Issue-ready drafts mapped to existing #1 and #2–#14; no new issues implied |
| [Sources](sources.json) | Official primary research references; edition comparison overrides generic manuals |
| [Agent activation](ACTIVATION_PROMPT.md) | Start the next authorized development assignment |
| [Host evidence template](host-evidence.template.json) · [checker](../resolve_lab.py) | Separate static validation from actual host results |

## Coordinate with the other laboratories

Division 04 [computational VFX](../visual-research/world-morphing/COMPUTATIONAL_VFX.md) owns the transformation science; Division 05 [production engineering](../production-engineering/README.md) owns the shared shot/asset/publish contracts and [interoperability](../production-engineering/INTEROPERABILITY.md); Division 06 [creative intelligence/evaluation](../verification/division06/README.md) owns comparative evaluation and independent creative assessment. Division 07 scopes those systems to actual Resolve/Fusion operators, licensing, portable graphs and native host evidence. Reuse these contracts rather than creating new competing data schemas or score systems. Coordinate with existing tracking issues #1, #15, #16 and #17.

## Read-only starting point

From repository root:

```sh
python3 Production/resolve_lab.py validate
python3 Production/resolve_lab.py report
python3 -m unittest discover -s Production -p test_resolve_lab.py -v
```

These require Python standard library only and never launch Resolve, install anything, alter a project, or claim host readiness. `report --evidence /approved/private/path/host.json` validates and summarizes a separately recorded actual-host census. A report is not a license check, cryptographic proof of machine identity, or creative approval. Do not commit host evidence. See [benchmark instructions](BENCHMARKS.md).

## Standing doctrine

Words and worlds move as one; music-first edits preserve the approved original master; verify source/timebase and camera limits; native Free first, already approved/qualified external alternatives second, original AURA development where needed. Studio-only tools remain outside the Free plan. Do not bypass licensing or copy reference artwork, assets or sequences. Use existing AMGL, effect registry, verification cases, and specialist roles; no parallel production system. No installation, live project changes or issue creation without authorization.

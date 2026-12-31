# New project production packet

Copy the following as three project-local files and a references.json manifest; use [asset brief](ASSET_BRIEF.md) for each hero object. Do not share private media in Git.

## AGENT_PROMPT.md
Project / stable workspace ID / artist / outcome / owner / reviewer:
Before building, use Production/WORKSPACE_STANDARD.md and workspace/layout.json; scaffold the project, inventory physical inputs, map media/asset IDs, and verify shot IDs and offline-media status. Use Private/Projects/<project-id> for local working files, Library for canonical assets, and source/asset manifest templates. Do not migrate original files or application links until copy/verification and duplicate relink pass.
Read AGENTS.md, Production/README.md, Production/UPSTREAM_TOOLING.md, its 18-source catalog at Production/upstream-tools/catalog.json, and role docs. Shortlist relevant upstreams before inventing tools; fetch named sources locally for inspection as needed, and verify applicable licenses, host compatibility and proof. Do not install or execute new third-party code without approval. Inspect current source and authorized local assets, identify baseline and working copy. Review Production/DIRECTOR_ROOM.md; for cinematic sequences deliver three genuinely distinct visual proposals, independent role work orders and artist-approved treatment, shot plan and tangible reference board before building. Use its review packet and proof/revision gates. Provide a still and short animated comparison before production. Build Resolve Free/Fusion and Blender-compatible outputs, preserve audio and media. Pause if evidence/rights/assets are missing. Do not overwrite approved material. Provide QA and handoff evidence at every gate.
List specific roles, exact files to inspect, ordered deliverables, no-go constraints, format and approval decisions.

## SHOTS_AND_ASSETS.md
Project ID, revision, actual source resolution/FPS/frame count (pending until verified), audio range, aspect, format.
| Shot ID | In–out inclusive / timebase | Lyric cue | Story function | Asset IDs | Reference IDs | Owner/reviewer | Next gate |
|---|---|---|---|---|---|---|---|
| S01 | TBD | local | TBD | A01 | TBD | editor/director | G0 |

## REFERENCES.md
| ID | Exact item/source link | Observed frames/timecodes or image detail | Apply | Do not copy | Rights/use | Local file/status |
|---|---|---|---|---|---|---|
| REF-... | specific item, not search results | TBD if unwatched | technique | actual artwork | reference only or cleared | pending |

Include one visual of the real object and at least one detail/alternate angle or personally captured approved photo before lookdev. For motion, log actual watched start/end of the relevant shot. For every item destined for production, update the registry with creator, URL, download info, terms, attribution, usage and hash. Do not silently replace missing sources.

## references.json
```json
{"schema_version":1,"project":"NewProject","reference_ids":["R-PAPER"]}
```
Use catalog IDs in Production/references/catalog.json; add source-verified items where necessary. Only the explicit licensed stills flagged by catalog can be downloaded by the helper; rights are checked again before use. Use the project's ignored Private/Projects/<project-id>/01_Preproduction/References/downloaded/ for supplemental stills and receipts; legacy references-for-assets/ remains read-only during migration. New projects must register a unique ID or pass --project-id to the materializer.


## Visual gallery folder
Create `production/visual-references/<asset-id>/README.md` with actual approved downloadable reference files (at least two complementary views or detail/lighting studies per major asset) and a per-project manifest containing exact local path, source URL, creator, license, SHA-256 and intended inspection detail. Check in only explicitly authorized, openly licensed public references; other samples remain under ignored project 01_Preproduction/References/. Read the [existing visual index](../references/visual-reference-index.md). Keep motion/video links separate.

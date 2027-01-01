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

### Visual signature

**Director’s reading** — Which observed moment changes the meaning of the line? Record the verified words, uncertainty, vocal phrasing, gesture and musical turn separately from your interpretation. Name the film you recommend, the reason this take needs it and the alternative readings. Cite prior decision or lesson IDs, one success to build on, one failure to avoid and one new question with a small proof and a reason to stop.

Follow [the signature guide](../VISUAL_SIGNATURE.md). Keep the completed notes with the private shot plan. Use the existing shot IDs and cue sheet, including source-to-edit offsets.

**Once per song** — emotional arc, three treatments, selected direction and decision record, photographed skin reference, shadow and highlight references, recurring type relationship, palette by world, intended return, clean and finished comparison frames, finish version and owner.

**For each change** — copy the line below. A gaze, a breath or a shadow can be the action. Mark unsupported gestures and missing angles explicitly.

> S01 · cue and source frame / edit frame · observed action → visible contact → change to performer → word changes the space → what remains in the next shot · first readable frame / last readable frame · light on the artist · owner and evidence

**Before scaling** — show the hardest transition with surrounding beats. Record the version, input color space, viewing transform, finish, protected face area, phone read, first-time viewer observation, independent reviewer and artist decision. Mark untested items pending.

### Sequence state ledger

Keep separate planned and observed copies with the private shot plan. Identify the cut, frame rate, first frame and source mapping. Use inclusive ranges. Link each row to the change above for cue, action, depth, lighting and readability. Split a row when the state changes, including across a cut or loop.

| Shot / cue | Source frames | Edit frames | State | Shared force and timing | Performer, camera and material | Word action and readable frames | What persists into the next interval | Evidence or pending check |
|---|---|---|---|---|---|---|---|---|
| S01 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |

Cover each output frame once. Total integrated evolution, integrated anticipation/settlement, explicit rest and uncovered frames against the cut length. Resolve overlaps. For a rest record the reason, any missing pillar, the planned exit and artist agreement for any departure. Report gaps as uncovered. Keep unreviewed intervals pending. Record actual playback, sampling and frame inspection separately from planned coverage.

After review, save the [private learning record](../director-personality/learning-record.template.json) with links to the ledger, compared versions, critique and artist decision. Carry the next question into the [editor playbook workflow](../EDITOR_PLAYBOOK.md#carry-a-lesson-into-the-next-film).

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

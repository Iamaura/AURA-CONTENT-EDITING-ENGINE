# Catch-up report: research, commands, skills, tools and assets

For [#22](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/22), measured on IAMAURA's Mac on 2027-01-01. Start from the [coverage map](RESEARCH_COVERAGE_MAP.md). "Connected" means a command is told to read it. It does not mean the work made with it is good.

## Known

| What | State |
|---|---|
| Seven research divisions | Every packet opens, and its links to other files in this repo work. 83 documents are in use or listed with a reason in [connections.json](connections.json) |
| 45 skills, 23 commands, 16 agents | Each one now opens its own brief first. Before this, most of the research was named by none of them |
| Research cards | All used by at least one brief: 48 reference sequences in 12 world changes, 41 effects, 51 Resolve notes, 49 Fusion nodes, 12 study programs, 11 craft lenses, 29 open tools, 13 roles |
| Owned assets | 208 on the media drive: 72 models, 62 materials, 42 lighting places, 23 fonts and 9 others. Each one is offered by at least one brief |
| Effects | 24 tested, 9 ready, 4 planned, 3 used inside a cut, 1 to be filmed |
| Open tools | 7 tested, 3 installed but not tested, 1 inside Resolve. The rest are only written down |
| Timelines through free Resolve | Cuts, trims, markers and song come back exactly; clip names do not. See [Division 05](production-engineering/STATUS.md) |

## Unknown

- Whether any of it makes a better video. The twelve-part final exam has no entries: 0%.
- Most of the 51 Resolve notes have not been tried on this Mac. "Free" comes from the manual.
- Websites and papers named in the research were not opened again for this report.
- Whether agents always read what a brief names. The tool can show it; it cannot make them.

## Blocked

- **Real project records.** No project has its originals filed in `02_Media`, and no project has a dependency record, so nothing can be traced from a real shot yet.
- **Claims about timing and feeling** ([#20](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/20)) and **photographic quality** ([#21](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/21)) need real motion, an independent reviewer and IAMAURA.
- **Two test names** are missing from `verification/qualification.json`, so one test fails on `main`. The fix is on the branch `op15-proof-v01`.
- **Space on the Mac:** 2.6 GB free. The media drive has 1,360 GB.

## Next, and what would prove it

| Next | Proof |
|---|---|
| One performance through the whole chain: direct, storyboard, morph, build, critique | A finished proof, independent scores and IAMAURA's yes or no, saved with `learn.py` |
| Enter the strongest world change in the exam | `exam.py status` above 0% |
| Bring in the Division 04 shape-change tools when that branch is merged | `connect.py check` names anything new until it is added to a brief |

## Keep it true

`python3.12 Production/connect.py check --library` fails when a document, card, skill, agent or owned asset is left out, or when a pointer is wrong. The tests run the same check without the drive.

# Division 05: what is built and what is proved

Results for the [test register](acceptance-matrix.json) under [#17](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/17). The A cases use made-up files. The B cases need real projects and real apps. Passing tests say nothing about how a picture looks, and none of this is approval to release.

| Case | Result | Still open |
|---|---|---|
| PE-001-A exact versions | Pass, 18 tests | Nothing for the listed tests |
| PE-001-B on a real project | Blocked | No real `project.json` or `media.json` exists yet, so there is no real chain to follow. The library alone was read (below) |
| PE-002-A publishing | Pass, 27 tests | Two computers on one drive, and a real power cut. A crash in the instant a record is saved leaves an empty lock folder; the tool names it, and a person removes it |
| PE-002-B a real handoff | Not run | A real shot published, reopened by the next role, and taken back |
| PE-003-A exact time | Pass, 20 tests | Drop-frame timecode and sound channel layout are not read |
| PE-003-B through Resolve | Cuts pass, clip names do not (below) | Transitions, speed changes, switched-on effects, colour, and comparing the rendered picture |
| PE-004 to PE-013 | Not run | Not started |

Each test group also has deliberate breaks: the code is broken on purpose and the named test must notice. Two reviewers who did not build this tried to break it, in three rounds. They confirmed 13, 11 and 5 faults, several of them false "ok" answers. All were then fixed and given tests. No reviewer has looked at the last five fixes again.

## The tools

| To | Run |
|---|---|
| Find a version, and prove its files and rights | `python3 Production/registry.py list asphalt`, then `check ID@VERSION` |
| See what a change would touch | `python3 Production/registry.py affected ID@VERSION` |
| Hand a shot piece to the next role | `python3 Production/publish.py begin`, `submit`, `review`, `select`, `status` |
| Check an edit, or a trip through another app | `python3 Production/timeline.py check`, `compare`, `parity`, `report` |

- `registry.py` only reads. It uses the records already beside the files. Two records for one version, a missing file, a changed byte, unclear rights or the wrong drive all block. It never picks "the latest".
- `publish.py` keeps work in `<version>.partial` until the receiving role accepts it, then the whole version appears at once. Published versions are never changed. Going back means choosing an older version.
- `timeline.py` counts in exact fractions. What it cannot carry is listed as blocked. Private notes from other apps are compared but listed as unread, because it cannot tell what they mean.
- Picture clips are now counted frame by frame, and a clip whose own frame rate changes is refused until its shot says `"uneven": true`.

## Through Resolve and back, 2027-01-01

Resolve 21.2.2, run from its own Scripts menu, on a copy of a real project. The eight existing projects and the saved original kept the same hashes.

| Trip | Result |
|---|---|
| 31 timelines from a real project, out, in and out again | No difference in any of them |
| Made-up edits at 30 and 24000/1001, with trims, a marker and a song | Every cut, trim, marker, rate and the song came back exactly. Every clip came back with its file's name instead of its shot ID |
| A change of one frame, made on purpose | Noticed |

What the trip taught, now in the code and its tests:

- Resolve refused the whole timeline when media was written as `file://`. `build` now writes plain paths, and both forms are read as one file.
- Resolve renames clips after their files. `parity` says "renamed", and still counts it as a difference, so shot IDs must be read from our own timeline file.
- Resolve writes a switched-off Dynamic Zoom on every clip. That is no longer called a loss. A switched-on effect still blocks.
- A still picture held on screen is no longer called missing frames.
- A timeline with no start time comes back starting at one hour.

The real timelines left Resolve and returned to the same project, so this does not show that another app would read them the same way.

## Measured on the real library, 2027-01-01

Read only, on the 8-core Mac with the USB drive. 208 versions, no unreadable record and no version recorded twice. One asset, an archive film, has rights still to check.

| What | Time |
|---|---|
| Read every record | 0.5 s typical, 6.5 s the first time. Up to 75 s was seen while other work was overloading the Mac and drive |
| Compare every file's size | 2.9 s |
| Hash 154 versions, 1.2 GB, all matching | 41 s |

The remaining 54 versions, about 2.3 GB, were not hashed in this run.

## Limits

- Names and run IDs are typed in. Records that agree do not prove who typed them.
- A receipt's fingerprint shows an edit. Someone who redoes every fingerprint can hide one, except in a version already chosen with `select`.
- Colour, alpha and pass checks belong to PE-005 and PE-006. Publishing a pass sequence checks its frames, not its picture.

To go back: these are added files. Removing them, and restoring the earlier `timeline.py`, leaves every project and record as it was.

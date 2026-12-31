# World Morphing research

How eight A$AP Rocky and A$AP Mob videos change the world around a performer, and how IAMAURA can build its own version. We borrow principles, never scenes.

| Read | For |
|---|---|
| [Fusion guide](FUSION_GUIDE.md) | 12 reusable systems with Resolve, Fusion and Blender steps |
| [Concepts](CONCEPTS.md) | 10 original IAMAURA ideas, proposed |
| [Production](PRODUCTION.md) | What current footage can do and what to film next |
| [Backlog](BACKLOG.md) | What to build first |
| [manifest.json](manifest.json) | Every still: time, link, credit and checksum |

Breakdowns: [A$AP Forever](BREAKDOWN_ASAP-Forever.md), [Tailor Swif](BREAKDOWN_Tailor-Swif.md), [Kids Turned Out Fine](BREAKDOWN_Kids-Turned-Out-Fine.md), [L$D](BREAKDOWN_LSD.md), [Yamborghini High](BREAKDOWN_Yamborghini-High.md), [Sundress](BREAKDOWN_Sundress.md), [Fukk Sleep](BREAKDOWN_Fukk-Sleep.md), [Praise the Lord](BREAKDOWN_Praise-The-Lord.md).

## What the research says

1. **The join is hidden in one of four places:** darkness, blur, something near the lens, or a flat colour.
2. **Motion never stops at the join.** The next world enters at the speed and direction the last one left.
3. **One thing stays the same.** A pose, a colour, a shape or a position in the frame carries the eye across.
4. **Physical work is a big part of the look.** The arcs in "A$AP Forever" are reported to come from an analog rig on 16mm film.
5. **Restraint sells the impossible.** In "Tailor Swif" nobody reacts to what happens.
6. **Freezing time is rare here.** We found no clear frozen world. The nearest is one "Sundress" scene, where a woman holds her place while the room changes. That leaves IAMAURA room to own it.

7. **Words can be part of the change.** Several videos already do this: the "Fukk Sleep" title melts into liquid, "NIGHT" and "DRESS" are drawn over a changing room in "Sundress", a road sign swallows a scene in "A$AP Forever", and "Praise the Lord" labels its two matched cities.

**For IAMAURA, words and worlds always move together.** Every system and concept here has a word move, built on the same control as the world. See [Words and worlds move as one](../../EDITOR_PLAYBOOK.md#words-and-worlds-move-as-one).

Each sequence is rated by what its stills prove: clear transformation, effect or reveal inside one scene, or weak as a transition. Weak ones stay in the library for composition and staging.

## Where the pictures are

Stills and boards stay on the media drive because they are other people's work and this repository is public:

`python3 Production/workspace.py where Private/Projects/world-morphing-research/01_Preproduction/References/IAMAURA-Visual-Research/World-Morphing`

Open `02-Inspiration-Boards/Library.html` there to filter all sequences by video, section or system. `Master-Board.jpg` shows the 12 strongest.

## How it was made

- Official uploads only, playback muted. No music or video was downloaded.
- Each still was taken from the paused video frame at a checked time, with no player controls. Stills are 1278 pixels wide; the player's source was up to 1920. Times are player times and can differ by a frame or two from an edit timeline.
- We sampled frames across each video and looked closer at the transitions. We did not study every frame.
- "Likely method" is our reading unless a source is named. Credits come from the page linked in each breakdown.

## Updating

Edit `sequences.json` or `systems.json`, then run `python3 Production/visual-research/world-morphing/build_library.py`. Add `--check` to test the library without changing it. It needs Pillow and the media drive.

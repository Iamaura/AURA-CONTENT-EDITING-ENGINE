---
name: type-morph
description: Design and build a world change and its words as one move - solid letters standing in a real 3D place, broken and rebuilt by the artist's gesture, with light, reflection, shadow and occlusion, then checked for legibility. Use when IAMAURA types /type-morph, asks for kinetic typography, 3D words, words in the world, world morphing with type, or when any shot in a music video needs its word designed.
---
# Words and worlds in one move

**Start here:** run `python3.12 Production/connect.py brief type-morph` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. Read `Production/CREATIVE_DECISIONS.md` and [the playbook section](../../../Production/EDITOR_PLAYBOOK.md#words-and-worlds-move-as-one) first. Then [choreography.md](choreography.md) for the craft, [shot-file.md](shot-file.md) for the settings, [benchmark.md](benchmark.md) for the test shot and what it taught us.

**The test for every shot:** take the word out. If the world change still makes complete sense, the word was a caption. Redesign it.

## Steps

1. **Read the take.** Pull the exact frames. Run `matte.swift` and `track.swift`. Write down the frame where the gesture starts, peaks and throws. Mark the sung words by ear; `cues.py` cannot find words.
2. **Write the move in one line:** *sung word, force, what the world does, what the word does, when it is read, what stays the same.* If one force does not explain both halves, stop and rethink.
3. **Choose how it breaks** from the table below. Pick by what the lyric means.
4. **Plan the picture and the [camera](../camera-move/SKILL.md).** Find the clear areas around the artist. Give each word a box that stands on the ground, with at least half of every letter clear of the head.
5. **Write `shot.json`** in a new versioned folder on the media drive.
6. **Six small frames first** (`--scale 30 --samples 16`, about 20 seconds). Look at: word one readable, first break, peak, word two locking, word two readable, last frame. Fix light and layout here, not at full size.
7. **Render, composite, check.** Commands below.
8. **Watch it** at full speed with the song, then silent, then every third frame through the break.
9. **Show IAMAURA** the new version beside the old one. Name what is still weak. Only IAMAURA approves.

## Ways to break

| Word and world | Use when the line is about | Tool | State |
|---|---|---|---|
| **Shatter:** the gesture breaks the place into blocks; the letter pieces fly through and lock into the next word | Breaking out, power, a turn in the verse | `typeworld.py` | Benchmark made, awaiting IAMAURA |
| **Corruption:** word and place break up as one damaged signal | The strongest change in the song. IAMAURA's favorite | `worldbreak.py`, word placed in the clips first | Tested. Word breaks with the picture but is flat |
| **Liquid:** the strokes of the word are the first openings into the next place | Flow, calm, something giving way | `looks.aperture(letters=...)` | Stills only |
| **Through the letter, past the lens, room to room, melt to object** | See the [morphing guide](../../../Production/visual-research/world-morphing/FUSION_GUIDE.md) | Not built | Design only |

## Commands

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/typeworld.py -- \
   <folder>/shot.json --out <folder>/test1 --frames 972,977,981,984,987,1000 --scale 30 --samples 16
$B ... -- <folder>/shot.json --out <folder>/render --samples 40 --save
python3.12 Production/effects/typeworld_comp.py <folder>/shot.json --render <folder>/render --plate <folder>/plate --matte <folder>/matte \
   --audio <take> --audio-at <seconds> --out <folder>/shot_v001.mov
python3.12 Production/effects/typecheck.py <folder>/shot.json --render <folder>/render --matte <folder>/matte --movie <folder>/shot_v001.mov
```

- Use a new `--out` folder after changing `shot.json`. Finished frames are kept, so old and new would mix.
- `--clean` leaves out glow and grain when the shot gets its finish in Resolve. Never finish twice.
- `--save` keeps the `.blend`, so a shot can be art-directed by hand.

## Must be true before showing it

- [ ] One force moves the word and the world, and it comes from something the artist does.
- [ ] `typecheck.py` prints an empty `fix` list.
- [ ] Letters touch the ground: shadow or reflection meets the base.
- [ ] The artist is in front of the word and behind some of the pieces.
- [ ] The light on the artist changes with the world.
- [ ] Eyes and lips are clear on every sung word. Original audio is untouched.
- [ ] The second word is read before the next lyric needs the eye.
- [ ] No approved element from the earlier version disappeared without being named.
- [ ] Scored by someone other than the maker ([score-cut](../score-cut/SKILL.md)). 34/40 with nothing under 3.

Do not put private frames, lyrics sheets or exact cue files in this folder. They stay on the media drive.

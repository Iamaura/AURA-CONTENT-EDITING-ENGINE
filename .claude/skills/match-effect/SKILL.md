---
name: match-effect
description: Recreate the look of a reference effect on IAMAURA's own footage - world breaks, datamosh, liquid, glass skin, grades, grain, halation, VHS, print, light and textures - and prove it with a side by side. Use when IAMAURA types /match-effect, shows a still or clip and wants that look, names an effect, or asks to make a shot feel like a music video reference.
---
# Match an effect

**Start here:** run `python3.12 Production/connect.py brief match-effect` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. Read `Production/CREATIVE_DECISIONS.md` and `Production/VISUAL_SIGNATURE.md` first.

1. **Look.** Open the reference still or frames. Write down what you can see: what changes, what stays, where the light comes from, black level, colours, grain, edge. Mark guesses as guesses.
2. **Name it.** Match it to an id in `Production/effects/effects.json` (`python3 Production/source.py effect` lists them). Most looks are two or three together. If none fits, add an entry after it works.
3. **Get the parts.** `python3 Production/source.py effect <id> --get --for <project>:<shot>`.
4. **Fix the base first.** Sharp cutout, then light from the new world. An effect on a cutout that does not belong still looks cheap.
   - `swiftc -O Production/effects/matte.swift -o <scratch>/matte`, then run it on the exact frames.
   - `looks.refine`, `looks.clean_edge`, `looks.relight`, `looks.comp`.
5. **One frame, then the move.** Try three strengths on the peak frame and choose. Then render about two seconds at full size with the original audio.
6. **Words in the same move.** Put the word in the picture before the effect, so it breaks, melts or bends with the world. Readable before or after the join.
7. **Show it.** Version before, version after, reference still, same size. Step every third frame through the fast part. Name what is still weaker than the reference.

Tools
- World break between two clips (the Yamborghini High technique): `worldbreak.py`. Use `--mattes` so the face stays solid, keep `--pace` near 0.15, and try several `--clock` values. Put words in the clips first.
- Blender effects pack (CC0, about 150 effects): `mp_fx.py`. `--names` lists, `--controls` shows settings, `--set "Effect Opacity=0@958,1@966,0@984"` moves a setting over time. The pack is at `Private/Library/Assets/Motion-Elements/ast-github-mp-comp/v4.1.0/original/MP_Composite.blend`.
- Our own: `looks.py` (light, water, liquid opening, colour drag, engraving, grain, halation, colour match).
- 499 transitions: `transition.py` (transition skill). 3D places: `world.py` (world skill). Film looks, haze, focus: `looks.py` (grade skill).
- Where things are: `track.swift` finds hands, mouth, eyes and body in each frame; `depth.swift` makes a near-to-far map. Compile them like `matte.swift`. The depth model is at `Private/Library/Tools/models/depth-anything-v2-small/DepthAnythingV2SmallF16.mlpackage`.
- Timing: `cues.py` suggests a beat grid. It cannot find words; mark those by hand.

`Private/Library` and `Private/Projects` live on the media drive: `python3 Production/workspace.py where <path>` prints the real folder.

Rules
- Borrow the technique, never their artwork, scenes or frames.
- Corruption is IAMAURA's favorite. Lead with it on the strongest change; do not put it everywhere.
- Work in versioned folders on the media drive. Never replace an approved shot.
- A test is not approval. Record a choice only when IAMAURA makes it.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

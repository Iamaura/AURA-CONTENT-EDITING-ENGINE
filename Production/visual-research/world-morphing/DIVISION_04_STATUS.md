# Division 04: what is real, what is proved

Results for [issue #16](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/16), D04-01 and D04-02, measured 2027-01-01 on an M1 with 8 GB, Blender 5.3.1 and OpenVDB 13.0.0. The engine was measured on geometry; one small motion test has since been rendered, below. **That is one ball and one ring, not proof for words, places or a finished video.** The plan is in [COMPUTATIONAL_VFX.md](COMPUTATIONAL_VFX.md).

## Audit of what we already have

`effects.json` lists 41 recipes: 24 tested, 9 ready, 3 in a cut, 4 plans, 1 needing a shoot. "Tested" often means still frames. No capability is production-qualified: all 84 skills, agents and commands are at L1 and blocked for evidence, and no exam challenge has been entered.

| Tool | Exists and runs | Automatic tests | Motion proof | Production-qualified |
|---|---|---|---|---|
| melt.py | Yes | New: old output pinned on two frames | One small ball-to-ring test | No |
| typeworld.py, typeworld_comp.py | Yes | Only typecheck.py, on drawn shapes | One benchmark shot | No |
| worldbreak.py, mp_fx.py | Yes | None | 65 frames | No |
| matte.swift | Yes | None | 65 frames; fast fingers need a hand check | No |
| world.py, rooms.py, simulate.py | Yes | None of their pictures or physics | No; small set frames | No |
| looks.py, joins.py, optics.py, timeplay.py, matchmove.py, cleanplate.py | Yes | Yes, on made-up pictures | Mostly stills or made-up clips | No |
| depth.swift, pose3d.swift, double.py, relief.py | Yes | Little or none of their output | Not checked in this audit | No |

## D04-01: the shared shot description

`effects/scene_state.py` and its [example](../../verification/scene-state-fixture.json). It fixes one meaning for axes, metres, lens, pixel centres, frame times, mattes, depth, flow, materials, cues and frame plans, and refuses anything unclear. It reuses `evolution.ledger` and `av.clock`. It never approves anything.

- Our lens maths agrees with Blender's own to 0.0009 pixel over 60 random views, upright, wide and square.
- OpenCV tools count pixels from the centre of the first one, Blender from its corner. Half a pixel apart; the contract now makes each layer say which, and converts.
- **Not in it yet:** objects that move by their own transform, per-frame confidence, occlusion masks, depth scale, type read windows, physics state, render passes. Only melt.py's new mode writes it; the other tools do not read it.

## D04-02: the shape-change engine

`effects/morphplan.py` (cost, timing, judging), `morphfield.py` (fields), `morphlab.py` (experiments) and an optional `"solver"` in melt.py. Without it, melt.py gives exactly what it gave before: the builder compared 7 frames and the reviewer 14, all identical.

"Old" is melt.py as it stands. Every method saw the same shapes, cell and clock.

| Change | Old | New: one travelling box, planned volume |
|---|---|---|
| Ball to a ball beside it, 17 frames, cell .02 | Gone for 5 frames, 14 faults | Never below 99% of its size, no faults |
| Ball to ring, 17 frames, cell .02 | 3 pieces, down to 76% of the smaller end, a 9-cell jump; 7 faults | No faults |
| GOLD to ring, 25 frames, cell .014, each with its own clock | 20 faults: sinks 1.9 cells into the floor, comes apart again, a pocket, a 12-cell jump, extra holes | 9 faults, all extra holes in the letters up to u .275 |
| Change of speed on landing | 0.063 of the whole move per frame | 0 with the settle clock |
| Peak memory, GOLD to ring, all of Blender | 533 MB | 284 MB |
| Time per frame, GOLD to ring, three jobs at once | 1.96 s | 1.06 s |

**What helps.** Each remedy was also tried alone. The box does most of the work. Planned volume adds less: without it the ball-to-ring has one 4-cell jump and GOLD at cell .02 has one extra break.

**Found on the way**
- The old mesh is inside out (Blender measures its volume below 0). Metal hides that; glass would bend light wrongly. The old path is left as it was; the new one faces outward.
- Blender lists a shape's faces in a different order at each start, which moved the surface by up to 0.001 of a cell. Input is now sorted; nine separate runs then gave identical shapes.
- The G of Anton closes on itself as a solid. At cell .014 GOLD starts with 4 holes, at .007 with 3; the letters have 2. A smaller cell helps in part only.

**Memory plan.** The first estimate was too low: a repeated test caught 90 MB used where 54 MB was planned. It was raised from measurements; 15 runs over 5 settings then stayed inside it. It is deliberately high, up to four times real use when shapes do not share a box.

**Independent review.** A separate reviewer ran its own probes on commit `3f27c06` and reported 13 findings. The worst: a frame that failed inside Blender was skipped and the shot filmed empty. Every frame is now worked out and judged before the first is filmed, and a fault stops the job unless a reason is written down. Also fixed: dense meshes missing from the memory plan, a target that ignored the chosen cell, a description that did not match the filmed size or settings, overwritten descriptions, blind spots in the judge, unclear states accepted, twisted or overlapping meshes accepted, and a suggested cell that did not fit. **These fixes have new tests but have not been reviewed again.** Limits in the judge were made stricter after the first results were seen; both methods were then measured again.

**Still open**
- The letters. Until they start clean, GOLD to ring needs a written reason to be filmed.
- `aura_share` says how far each point has changed material, but no shader uses it, so metal to glass is not built.
- Motion blur is off in melt.py, because the faces change every frame.
- Not built: restoring true distances after mixing, level-set transport (this Blender's Python has no tool for it), self-intersection checks, preview and final sizes, time and memory per stage, a limit on cache size, architecture pairs.
- Some deliberate breaks the reviewer tried still pass the tests, such as a looser weld distance.

## Run it

```sh
python3.12 Production/run_tests.py            # all, with Blender and the media drive
python3.12 Production/run_tests.py --public   # what GitHub runs: the contract, planning and judging
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/morphlab.py -- trial word box+volume --frames 24 --clock settle --cell .014
```

GitHub has no Blender or numpy, so the engine itself is tested only on the Mac.

## First motion test: ball to ring, old against new

Approved by IAMAURA. 60 frames at 30 fps, 270x480, same camera, light, metal and clock. All shapes made by us; the renders stay on the media drive.

- **Blind result:** one independent reviewer, given shuffled clips, chose the new way with high confidence. It worked from enlarged frames and frame-to-frame change, not from watching at speed. IAMAURA has not judged it yet.
- **Scores out of 10, new then old:** weight 7 and 3, continuity 6 and 2, surface 7 and 4, landing 5 and 3.
- **Neither is good enough for a finished video.** In the new way the hole snaps open over frames 31 to 33, which the geometry check had flagged (5 cells in one frame; filmed with a written reason). The size also pops at frame 43 and shrinks back by 46, because both clips used the old clock to keep the test fair.
- **Time:** about 80 seconds for the new way and 3 to 3.5 minutes for the old, two jobs at once.

**Two faults only rendering could show**
- *Cracked frames.* Five frames of the first new render (42, 44, 56, 57, 58) came out torn though their geometry was sound. Each had exactly as many points as the frame before, and Blender 5.3.1 then drew stale faces. melt.py now adds one unused point when that happens. Frames rendered in order and every other frame now match exactly, and a test covers it. The first render is not part of the comparison.
- *A hang.* One old-way job stopped for good inside OpenVDB, which the old way calls during the render. Seen once; the frames were rendered again. The new way does that work before filming. Not fixed in the old way.

## Next experiment, needs IAMAURA's yes

Same shot, new way only: settle clock, and the hole opened over 6 to 8 frames instead of about 3. Passes if the hole widens in similar steps, nothing pops after landing, and a blind reviewer prefers it. After that, the word, once the letters start clean.

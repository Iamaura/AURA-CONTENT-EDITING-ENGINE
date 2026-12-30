# World Shift • Focus

The review uses 252 frames at 1080 × 1920 and 30 fps. Frame zero corresponds to source frame 480. The final review copies 8.4 seconds of the authorized source audio starting at 16 seconds.

| Frames inclusive | Picture |
| --- | --- |
| 0–17 | Live booth framing |
| 18–30 | Push into the face |
| 31–59 | Fixed, full-screen dark post with likes rising from 3.5K to 3M, comments and reposts |
| 60–73 | The live post becomes a face of the rotating die |
| 74–112 | The die bounces out of frame |
| 113–151 | Travel through the Ice dial |
| 152–197 | Moving cover splits open into a film gate |
| 198–251 | Counter, moving portrait notes and return to the booth |

## Rebuild the opening

Run from StudioStudies on macOS with Python 3, Pillow, NumPy, FFmpeg, Clang and the system fonts used by the shot. Install nothing through the scripts. Supply these local inputs before rendering.

- A 1080 × 1920, 30 fps graded-input take at `../AMGL-Vol1/Private/Studio-clean.mp4`, starting at the excerpt's first frame.
- `assets/paper.jpg`, `worlds/watch.png` and `worlds/press.png` for shared scene initialization. The paper record is in assets/registry.json. The earlier Blender prop builder is source/props.py.
- Continuum portrait textures in `Cinema/Continuum/die/portrait0001.jpg` through `portrait0014.jpg`. The original texture script uses a private, locally supplied post.jpg.
- Seven control crops under `Cinema/Focus/ui` named heart, comment, repost, send, save, tag and mute, all PNG. Supply approved artwork. The optional controls.sh takes a local screenshot path and uses the original layout coordinates. Adjust them to suit the input. Confirm platform permissions before release.

```sh
mkdir -p Cinema/Focus/{proof,die,plates,ui}
clang -O3 -dynamiclib source/paper.c -o source/paper.dylib
clang++ -std=c++17 -O3 -dynamiclib Cinema/Continuum/src/die.cpp -o Cinema/Continuum/src/die.dylib
PYTHONPATH=source:Cinema/src:Cinema/Continuum/src python3 Cinema/Focus/src/focus.py
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames Cinema/Focus/plates/FocusPost.mp4
```

Expect 56 frames and a proof/counts.csv file under Cinema/Focus. The public source was checked against the original plate with the authorized local inputs. The decoded frame hash and counter data matched.

## Timeline assembly

The in-app Lua assembly in src/cut.lua imports the new plate and expects the existing AURA - Five Studies project with Video.mp4, Codex.mp4, RollThrough.mp4, IceTime.mp4, SplitPress.mp4 and ReserveLift.mp4 in the root media bin. It expects the host variables prepared in source/run.sh and a new timeline name. It starts a render. Review the paths and project names before use. The executable scene builders for Ice and Continuum target Blender with Metal on the authoring Mac. The standalone Fusion .comp exports have relative media paths and may need relinking. A clean-machine Resolve import has not been verified.

# shot.json

Positions are in picture pixels on a 1080 x 1920 frame, measured from the top left. Distances in the set are metres. Frames are source frame numbers at 30 a second.

| Setting | Meaning | Advice |
|---|---|---|
| `cues.start`, `end` | First and last frame | Leave at least 12 frames after the last lock |
| `cues.rise` | Word one rises from the ground, from and to | Follow the gesture |
| `cues.lit` | Lamps of world A reach full | The sung word |
| `cues.hit` | The break starts | The gesture's peak |
| `cues.lock` | First and last letter of word two are whole | Around its sung frame |
| `camera.height`, `horizon` | Lens height, and where the horizon sits in the picture | Both worlds share them. Lower horizon number means more floor |
| `camera.pivot`, `path`, `breath` | The face in the picture, the reasoned move around it, and a hint of hand movement | See [camera-move](../camera-move/SKILL.md). `words[].seen_at` frames a word for where the lens will be |
| `camera.push` | Move forward after the hit | Small. The artist is a flat cutout and cannot be orbited |
| `artist`, `wall` | Distance of the artist and of the breaking picture | The tool refuses a wall that the floor would cut through |
| `face` | Box around the face: left, top, right, bottom | Pieces in front are sent away from it |
| `force.from`, `push` | The hand, and the direction of its throw | From `track.swift` or by eye |
| `force.speed`, `spread`, `toward` | Speed, frames until the far corner breaks, share flying to the lens | 6-11, 6-9, .1-.2 |
| `cell` | Size of the letter pieces | 36-60. Smaller is slower and turns to dust |
| `seed` | Another arrangement of the same break | Try three |
| `words[]` | `text`, `font` (library id), `box`, `thick`, `sung`; the first word also sets `colour`, `rough`, `metal`, `coat` for both | The bottom of the box must be below the horizon; the word stands there. Keep the box close to the font's own shape |
| `a`, `b` | The two places: `light` (library id), `turn`, `strength`, `show`, `sky`, `floor`, `tile`, `tint`, `wet`, `lanes`, `haze`, `lamps[]`, `props[]` | `show: true` lets the lens see the panorama. Haze over .01 turns a night into fog |
| `lamps[]` | `at`, `to`, `watts`, `colour`, `angle`, `size`; `seen` adds a visible bulb | A strong lamp facing the lens burns a hot spot into a wet floor |
| `performance` | `tint`, `level`, `rim`, `colour`, `gamma` for the artist; `glow`, `grain` for the finish | Keep skin natural first. Judge these at full size; small frames hide halos |

Find places and materials with `python3.12 Production/source.py list`. To aim a panorama, view it flat: a point `u` across it (0 left, 1 right) faces the lens when `turn = -360 * (u - .25)`.

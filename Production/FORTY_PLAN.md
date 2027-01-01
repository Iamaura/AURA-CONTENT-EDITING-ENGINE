# The plan from 29 to 40

Different 18.1 scored itself 29/40. This is what each missing point needs, what we now have for it, and what proves it. 40 is the aim; the release rule stays 34 with nothing under 3. A point counts when someone who did not make the shot can see it.

## Why we were at 29

The ideas and performance were already strong. The picture gave three things away:

1. **The artist looked pasted on.** The same warm light stayed on skin and shirt in a purple city, on a blue track and inside a red record. The cutout was 384 x 512 stretched to 1080 x 1920.
2. **The world changed behind the artist, never through them.** In the references the body, clothes and words are part of the break.
3. **The framing barely moved.** Mostly chest-up, same size, while the background did the work.

## Point by point

| Category | Was | What takes it to 4 | Use | Proof |
|---|---|---|---|---|
| Visual storytelling | 3 | The gesture causes the change. Nothing starts before the hand | `liquid-contour`, `corruption` landed on the gesture | Explain the shot with words hidden |
| Performance | 4 | Keep it. Face solid through every break | `worldbreak.py --mattes` | Lips readable on every sung word |
| Art direction | 3 | A different place for each idea. Save the landmark for its payoff | New places: cinema, mosaic tunnel, mirrored hall, dance hall | First, middle and last frames side by side look like different places |
| Composition and depth | 2 | Three sizes of the artist per verse, something near the lens, real camera travel | `lens-pass`, `lens-dirt`, `gravity-turn`, `room-train` | Contact sheet shows close, chest and full |
| Light and materials | 2 | The set lights the artist, every shot | `set-light`, `grade-match`, `wet-street`, one finish | Cover the background: you can still guess the place from the skin |
| Motion and transitions | 3 | One signature break, used once at the top of the song | `corruption` with `color-drag` | First-time viewer cannot point to the cut |
| Kinetic typography | 3 | Words do something physical. Second SOUND is cut by the needle | `cut-type`, `liquid-opening` with letters, words inside the break | Remove the word and the shot stops working |
| VFX integration | 2 | Sharp cutout, clean edges, light spill, contact, no soft close-ups | `clean-cutout`, `set-light`, `engraved-portrait` | Full-size edge check every third frame |
| Musical timing | 3 | Change lands on the word, not before it | Hand-marked words. `cues.py` only for a beat grid | Within two frames of the hand-marked word |
| Originality and reuse | 4 | Keep our objects and story. Borrow how, never what | Save approved setups | No scene could be mistaken for theirs |

## Order of work

1. **The clip IAMAURA has for Corruption.** Cut it out, find the break on the beat, make three versions, IAMAURA picks.
2. **Re-light Different.** Run the sharp cutout and set light through every shot with a composited artist. This touches the two weakest scores at once and changes no edit decision.
3. **Fix four named moments.** Track appears before the hand (28.9 s). Banknote goes soft (20.17-20.27 s). Skyline is seen too early. Second SOUND repeats the first.
4. **Build two new worlds.** One with a big camera move, one with wet reflections. Motion proof first.
5. **Fresh score.** A reviewer who has not read this plan.

## What editing cannot fix

Some of the last points need a camera. One angle cannot give us a real orbit, a full-body wide or a quiet impossible room. On the next shoot, get: a close, a chest-up and a full-body take of the same verse; a hand pass right across the lens both ways; ten seconds of the empty set; one pass with a moving coloured light; locked exposure and focus.

## Commands

| Say | It does |
|---|---|
| `/source wet asphalt` | Finds and downloads free, cleared assets, with a record of where each came from |
| `/match-effect` + a still | Rebuilds that look on our footage, with a side by side |
| `/world` + a place and a word | Builds a 3D place with real light, floor, props and the word, and films it |
| `/transition` + two shots | Tries moves from 499 that work here, on the real frames |
| `/grade` + a shot | Film stocks, colour match, haze, focus, glow, grain, and files for Resolve |
| `/production-report` + a clip | Checks what we have and gives the plan for that video |
| `/score-cut` + a video | Scores it out of 40 and names the next three fixes |

Six specialist agents carry bigger jobs: `effect-matcher`, `asset-scout`, `world-builder`, `transition-designer`, `colorist`, and `cut-critic`, who scores without seeing the plan. Recipes for all 48 reference moments are in [effects.json](effects/effects.json), each marked tested, ready, in-cut, plan or shoot.

## Tools decided

| Tool | Decision |
|---|---|
| MP Comp 4.1.0 | In. CC0. Runs in our Blender 5.3.1 |
| librosa, OpenCV | In, on the media drive only. OpenCV runs our effects. librosa gives a beat grid; it failed our vocal test |
| GL Transitions, ModernGL | In. Open licence. 499 moves run on this Mac |
| Depth Anything V2 Small | In. Haze and background blur from ordinary footage |
| RawTherapee film looks | In. 293 looks. Credit the authors if the look files are shared |
| fSpy, COLMAP, RAFT | Studied, not installed. Reasons are in the [tool catalog](upstream-tools/catalog.json) |
| PySceneDetect, OpenTimelineIO | On the drive, not used yet |
| SAM 2 | Not now. Needs more memory than this Mac has; the macOS cutout does the job |
| Reactor light wrap, Shaderfuse, Fusion Title Macros | Out until their licences are clear. Our own light spill replaces the first |
| Blender MCP, FreeMoCap, Flamenco, BlenderProc | Not needed for these shots |

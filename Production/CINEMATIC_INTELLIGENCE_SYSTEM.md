# AURA Cinematic Intelligence System

Shared by IAMAURA as a lesson on 2027-01-01. **Status: built on 2027-01-01, at IAMAURA's word; not yet proved on a full song.** Distributed rendering is left for later, as the lesson says. Existing decisions, approvals and [quality gates](QUALITY_GATES.md) stay in force.

**The idea:** stop relying on one editor who knows a lot. Turn what we know into tested abilities, so the engine works like the creative and technical leadership of a film studio. The tools are available to everyone. Our advantage is original work, techniques we developed, a director who understands IAMAURA, and years of recorded feedback.

## The layers

Creative identity → executive director → specialist agents → skills → commands → tools → independent review → creative memory. Each layer feeds the next, and memory feeds back into the director.

| Part | Its job | What we have |
|---|---|---|
| Personality | Taste and philosophy | [Director personality](DIRECTOR_PERSONALITY.md), [visual signature](VISUAL_SIGNATURE.md) |
| Agent | Owns a production role | 16 agents covering all 13 roles, three critics, the 3D character and the lab |
| Skill | Repeatable expertise | 45 craft skills. Each has a depth guide (starting values, example, faults, pass mark) and a State line: written, tried or proved |
| Command | Starts a workflow | 13 `/aura-` commands. Any skill can also be called by its `/name` |
| Tool | Does the operation | Blender, Fusion, FFmpeg and our scripts in `effects/` |
| Hook | Enforces a rule automatically | [checks.py](checks.py), run automatically by the settings file; see [automatic checks](#automatic-checks) |
| Memory | Keeps approved knowledge | [Creative decisions](CREATIVE_DECISIONS.md), [playbook](EDITOR_PLAYBOOK.md), [learn.py](learn.py) records on the media drive, shown when a session opens |
| Evaluation | Tests the work | [score-cut](../.claude/skills/score-cut/SKILL.md), three separate critics, and the [final exam](benchmark/exam.json) |

Keep knowledge in plain files and scripts that Claude, Codex or any later agent can use. Only thin wrappers should belong to one platform.

## What makes a skill real

A skill holds the knowledge **and** the means to apply it. "Make it beautiful" is not a skill. A finished one has:

1. Instructions: when to use it, the steps, and the choices that need judgment.
2. Theory and references, with what was actually observed in them.
3. Working files: scripts, Fusion or Blender setups, templates.
4. Approved examples and rejected examples, each with the reason. Only IAMAURA's decisions fill these folders.
5. Tests and a quality standard, judged on a rendered result.

Private footage and likeness stay on the media drive; the skill links to them by ID. Add a folder only when it has something in it.

**First model to follow: environmental kinetic typography.** It picks words from the music, turns them into physical material, gives them their own motion curves, places them in the scene with real light, shadow, reflection and occlusion, moves artist and type in one camera space, then renders and judges the result. It never separates from the morph: [words and worlds move as one](EDITOR_PLAYBOOK.md#words-and-worlds-move-as-one). IAMAURA said to start it on 2027-01-01. It is [type-morph](../.claude/skills/type-morph/SKILL.md), judged on [one benchmark shot](../.claude/skills/type-morph/benchmark.md).

## Skill families

45 exist, inside the 40–60 target. An untested skill is only a document, so the next step is use, not more skills.

| Family | Covers | Starting point |
|---|---|---|
| Creative direction | Lyric reading, story, visual mythology, concepts, storyboards, experiments | Director personality |
| Cinematography | Lenses, camera moves, light, framing, tracking, virtual camera | `world`, `camera-move`, `lens-language`, `camera-track`, `light-match`, `digital-double` |
| Visual effects | World and object morphs, time and space, simulation, destruction, optics, depth | `match-effect`, `transition`, twelve joins, `melt-to-object`, `physics`, `time-play`, `optical-distortion` |
| Compositing | Masks, isolating the performance, CG integration, shadows, edges, blur, clean plates | `clean-cutout`, `clean-plate`, `light-match`, `atmosphere` |
| Motion graphics and type | Type in the environment, physical letters, editorial, collage, invented publications | `type-morph`, `editorial-world`, `photo-collage`; Aura Press is the priority world |
| Color and finishing | Film look, skin, grain, halation, lens character, color management, mastering | `grade`, `film-finish`, `color-pipeline`, [analog finishing](ANALOG_FILM_FINISHING.md) |
| Musical editing | Lyrics, structure, rhythm, performance, exact sync, emotional arc | `lyric-transcribe` (a draft), `word-sync`, `edit-structure`, `performance-select` |

## Departments

All 13 are written up in the [role catalog](roles/role-catalog.json). All now have an agent. The director wakes only the roles a sequence needs and gives each one deliverable and a clear boundary. Typography (11) still joins every music video from the pitch.

## Commands

All thirteen were built on 2027-01-01, before any was used on a video, as IAMAURA asked. The last column shows what each grew from.

| Command | Does | Grew from |
|---|---|---|
| `/aura-direct` | Reads the performance and recommends a vision | New skills |
| `/aura-research` | Techniques, references, licensed assets | `/source` covers assets |
| `/aura-storyboard` | Shot-by-shot visual plan | New skills |
| `/aura-morph` | World change and type designed together | Pieces: `/match-effect`, `/world`, `/transition` |
| `/aura-lookdev` | Light, material and photographic look | Pieces: `/world`, `/grade` |
| `/aura-build-shot` | Runs departments on an approved shot, returns motion proof | New skills |
| `/aura-dailies` | Package of renders, defects and progress | New skills |
| `/aura-critique` | Independent review | `/score-cut` |
| `/aura-push` | Names what holds an edit back | Partly `/score-cut` |
| `/aura-experiment` | One controlled prototype | New skills |
| `/aura-learn` | Saves feedback and lessons | Feedback template |
| `/aura-master` | Final check of approvals, color, timing, source and export | `deliver.py` copies and verifies only |
| `/aura-audit` | Lists tools, assets and abilities | `/production-report`, `studio.py` |

Extend or rename what works; do not build a second version beside it. A command never grants an approval.

## Automatic checks

Rules that can be measured should not depend on an agent remembering. Taste stays with skills and people.

| When | Check | How it runs |
|---|---|---|
| A clip is first used by a tool | Size, frame rate, sound, details remembered | By itself |
| A timeline file is written | Gaps, missing media, song changed since the last version | By itself |
| A shot is rendered | Missing, damaged or frozen frames; black, frozen or flashing moments | By itself |
| An effect is made from a clip | Before-and-after sheet beside the movie | By itself |
| An asset is fetched | Source and license recorded | `source.py` |
| A command or the file editor would delete, move or overwrite a kept version | Stopped, including inside loops, pipes and nested shells. A safety net, not a lock: it cannot see what a script or program does inside itself | By itself |
| A release master is delivered | The Director's Room packet, an independent review and IAMAURA's release yes, all for that exact file, then export, movie and sound checks | `deliver.py --master` refuses without them |
| IAMAURA reacts to work | Reminder to save the exact words with the file | By itself |
| A push to GitHub | Every file in every unsent commit: no media, private files or keys, even renamed or deleted later | By itself, and by Git (`.githooks/pre-push`) |

"By itself" means a Claude hook in `.claude/settings.json`, active in new sessions. The main content folder above this repo has its own copy of that file. Hooks see what the agent does through commands and edits. They cannot see work done by hand in Resolve, or paths hidden inside other scripts; for those, run [checks.py](checks.py) or [timeline.py](timeline.py) directly. A passing check is not approval. `python3.12 Production/run_tests.py` tests the checks themselves; what is proved so far is in [verification/STATUS.md](verification/STATUS.md).

## Independent criticism

Three separate views, none held by the maker:

- **Creative:** originality, emotion, composition, identity.
- **Technical:** tracking, compositing, light, materials, artifacts, timing.
- **Musical:** lyric meaning, performance, rhythm, picture and sound together. Agents cannot hear the feel of a track, so IAMAURA's ears decide.

The pass mark stays 34/40 with nothing under 3. Add benchmark scenes for our hardest problems: digital double, continuous morph, type on physical material, complex camera, clean artist edges, film look, and light continuity. Progress means a visibly better render than our own earlier one, not a higher self-score.

## Research laboratory

Experiments outside commissioned videos, in four labs: **world morphing, optical, material, temporal**. A success becomes a reusable AURA technique. A failure becomes a recorded lesson. Each experiment is small, reversible, has a stop point, and needs IAMAURA's go-ahead.

## Film industry tools

Study the Academy Software Foundation tools and ACES, then test one at a time against our Resolve Free and Blender versions.

| Tool | Could give us | Note |
|---|---|---|
| OpenColorIO, ACES | The same color in every app | Inside Blender. `colorflow.py`: Blender, OpenColorIO and FFmpeg agree within 0.1%. Resolve's side still needs one import by hand |
| OpenEXR | High-quality layers between apps | Inside Blender. Written and read back in the same test |
| OpenTimelineIO | Shot and marker exchange | `timeline.py` builds, checks and compares cuts in exact time. Importing one into Resolve is not tested |
| OpenVDB | Smoke, fog, atmosphere | Inside Blender. `melt.py` uses it to turn a word into an object. Smoke is heavy for an 8 GB Mac |
| OpenImageIO | Image inspection and processing | Inside Blender. Used in the color test |
| OpenCue | Rendering across machines | Future; compare with Flamenco |
| OpenAssetIO | Linking assets between apps | Future; our registry comes first |

Blender Studio's linked assets, publishing and render approval are the workflow to study. Installs still need a yes.

## How it should feel

IAMAURA hands over a performance and calls `/aura-direct`. The director reads it, compares three concepts and recommends one. IAMAURA chooses. The needed departments plan together, the hardest shot is proved in motion, independent critics name what is weak, and IAMAURA reviews. What worked is kept and the next experiment is proposed. IAMAURA makes the artistic choices and never has to manage the technical ones.

## Order

Items 1 to 3 are built. Use and proof come next.

1. Critical: skills library first, then operational agents, then commands.
2. High: automatic checks, creative memory and retrieval, deeper tool integration.
3. Expansion: research laboratory, benchmark scenes.
4. Future: rendering across several computers.

**Editor's note, for IAMAURA to weigh:** start with three or four deep skills instead of many thin ones, and keep one benchmark shot beside each from day one. Without it we cannot tell whether a skill improved the work.

## The final exam

IAMAURA, 2027-01-01: build the whole system, then test and refine it until our editing is one of one beside the A$AP Rocky storyboards.

`exam.py` turns the 48 mapped moments into 12 challenges. Each is our own original answer to what a technique achieves, never a copy of a scene. An independent critic can give at most 90%. The last 10% is IAMAURA's yes. Anything that could be mistaken for a reference scores zero. Today: 0%, because nothing has been entered.

## Three bodies for one performance

| Camera wants to | Use | Tool |
|---|---|---|
| Come closer, drift, lean up to 8 degrees | The cutout | `moves.py`, `typeworld.py` |
| Arc up to 12 degrees with real depth | Depth relief | `relief.py` |
| Pull all the way out, show the whole body, go all the way round | The 3D character, driven by the recorded gesture | `pose3d.swift`, `scan.swift`, `double.py` |

## Evaluation commands added after the original thirteen

[Evaluation and evolution](verification/EVALUATION.md) adds benchmark, compare, regression, gap-scan, evolve, frontier, calibrate, qualify, curriculum and promote under the same /aura- prefix. Use the live qualification inventory for current evidence.

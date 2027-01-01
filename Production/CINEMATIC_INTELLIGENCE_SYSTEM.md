# AURA Cinematic Intelligence System

Shared by IAMAURA as a lesson on 2027-01-01. **Status: direction to learn from, not a build order.** Nothing marked *new* below exists yet. Building starts when IAMAURA says so, one piece at a time. Existing decisions, approvals and [quality gates](QUALITY_GATES.md) stay in force.

**The idea:** stop relying on one editor who knows a lot. Turn what we know into tested abilities, so the engine works like the creative and technical leadership of a film studio. The tools are available to everyone. Our advantage is original work, techniques we developed, a director who understands IAMAURA, and years of recorded feedback.

## The layers

Creative identity → executive director → specialist agents → skills → commands → tools → independent review → creative memory. Each layer feeds the next, and memory feeds back into the director.

| Part | Its job | What we have |
|---|---|---|
| Personality | Taste and philosophy | [Director personality](DIRECTOR_PERSONALITY.md), [visual signature](VISUAL_SIGNATURE.md) |
| Agent | Owns a production role | 16 agents covering all 13 roles, three critics, the 3D character and the lab |
| Skill | Repeatable expertise | 36 craft skills, each with a State line: written, tried or proved |
| Command | Starts a workflow | 13 `/aura-` commands. Any skill can also be called by its `/name` |
| Tool | Does the operation | Blender, Fusion, FFmpeg and our scripts in `effects/` |
| Hook | Enforces a rule automatically | [checks.py](checks.py), run automatically before a push and after a file edit. Shot, sound and export checks run inside the commands |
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

The long-term target is 40–60 skills. Each should grow out of a real shot; an untested skill is only a document.

| Family | Covers | Starting point |
|---|---|---|
| Creative direction | Lyric reading, story, visual mythology, concepts, storyboards, experiments | Director personality |
| Cinematography | Lenses, camera moves, light, framing, tracking, virtual camera | `world` |
| Visual effects | World and object morphs, time and space, simulation, destruction, optics, depth | `match-effect`, `transition` |
| Compositing | Masks, isolating the performance, CG integration, shadows, edges, blur, clean plates | `matte.swift`, `looks.py` |
| Motion graphics and type | Type in the environment, physical letters, editorial, collage, invented publications | `type-morph`, AMGL titles; Aura Press is the priority world |
| Color and finishing | Film look, skin, grain, halation, lens character, color management, mastering | `grade`, [analog finishing](ANALOG_FILM_FINISHING.md) |
| Musical editing | Lyrics, structure, rhythm, performance, exact sync, emotional arc | Hand-marked words; `cues.py` gives a beat grid only |

## Departments

All 13 are written up in the [role catalog](roles/role-catalog.json). All now have an agent. The director wakes only the roles a sequence needs and gives each one deliverable and a clear boundary. Typography (11) still joins every music video from the pitch.

## Commands

All thirteen were built on 2027-01-01, before any was used on a video, as IAMAURA asked. The last column shows what each grew from.

| Command | Does | Today |
|---|---|---|
| `/aura-direct` | Reads the performance and recommends a vision | New |
| `/aura-research` | Techniques, references, licensed assets | `/source` covers assets |
| `/aura-storyboard` | Shot-by-shot visual plan | New |
| `/aura-morph` | World change and type designed together | Pieces: `/match-effect`, `/world`, `/transition` |
| `/aura-lookdev` | Light, material and photographic look | Pieces: `/world`, `/grade` |
| `/aura-build-shot` | Runs departments on an approved shot, returns motion proof | New |
| `/aura-dailies` | Package of renders, defects and progress | New |
| `/aura-critique` | Independent review | `/score-cut` |
| `/aura-push` | Names what holds an edit back | Partly `/score-cut` |
| `/aura-experiment` | One controlled prototype | New |
| `/aura-learn` | Saves feedback and lessons | Template exists, no command |
| `/aura-master` | Final check of approvals, color, timing, source and export | `deliver.py` copies and verifies only |
| `/aura-audit` | Lists tools, assets and abilities | `/production-report`, `studio.py` |

Extend or rename what works; do not build a second version beside it. A command never grants an approval.

## Automatic checks

Rules that can be measured should not depend on an agent remembering. Taste stays with skills and people.

| When | Check |
|---|---|
| Source imported | Metadata, original version, resolution, frame rate |
| Timeline changed | Length, timing, original audio unchanged |
| Shot rendered | Missing or broken frames |
| Effect integrated | Before-and-after preview made |
| Asset acquired | Source and license recorded (`source.py` already records this) |
| Project saved | Previous working version kept |
| Export requested | Approvals and technical spec |
| Feedback given | The actual lesson saved with its evidence |

Write each check as a script first, then attach it as a hook. Hooks run only in the agent platform that supports them, and they cannot see edits made by hand inside Resolve. The script also lets Codex or a person run the same check.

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
| OpenColorIO, ACES | The same color in every app | Blender already manages color through OpenColorIO. Test the Blender-to-Resolve round trip first |
| OpenEXR | High-quality layers between apps | Built into our host apps |
| OpenTimelineIO | Shot and marker exchange | Installed, not tested |
| OpenVDB | Smoke, fog, atmosphere | Blender supports it. Heavy for an 8 GB Mac |
| OpenImageIO | Image inspection and processing | Overlaps with OpenCV and FFmpeg |
| OpenCue | Rendering across machines | Future; compare with Flamenco |
| OpenAssetIO | Linking assets between apps | Future; our registry comes first |

Blender Studio's linked assets, publishing and render approval are the workflow to study. Installs still need a yes.

## How it should feel

IAMAURA hands over a performance and calls `/aura-direct`. The director reads it, compares three concepts and recommends one. IAMAURA chooses. The needed departments plan together, the hardest shot is proved in motion, independent critics name what is weak, and IAMAURA reviews. What worked is kept and the next experiment is proposed. IAMAURA makes the artistic choices and never has to manage the technical ones.

## Order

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

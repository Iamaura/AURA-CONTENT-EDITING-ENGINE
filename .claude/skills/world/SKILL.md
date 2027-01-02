---
name: world
description: Build and film a 3D place for a music video from our own library - street, tunnel, cinema, club, studio - with real light, floor, props and a solid word. Use when IAMAURA types /world, wants a new place, set, background, 3D word or camera move, or a scene to put themselves in.
---
# Build a place

**Start here:** run `python3.12 Production/connect.py brief world` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder. `$ARGUMENTS` is the place, the word and the feeling.

1. Say the shot in one line: the place, the word, the move, and what the artist is doing in it.
2. See what we hold: `python3 Production/source.py list --type hdri` (places and light), `--type model` (props), `--type material` (floors), `--type font`. Missing something? Use the source skill.
3. Try one still at half size first:

   ```
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
     --python Production/effects/world.py -- --light polyhaven:mosaic_tunnel --floor ambientcg:Asphalt025C --wet .8 \
     --prop polyhaven:street_lamp_01=3.2 --word OUT --font fonts:anton --metal --move push \
     --size 540x960 --still 40 --out <scratch>/still.png
   ```

   Moves: push, pull, slide, rise, orbit, roll. `--turn` rotates the light and background. `name=height` sizes a prop in metres.
4. Look at it. Is the word readable, is anything cut off, does the light have a direction, is there room for the artist? Try three versions.
5. `--save scene.blend` and art-direct by hand from there. The command makes a start, not a finished set. Match lens height and light side to the footage.
6. Render the full move to a new folder on the media drive, then put the artist in with the match-effect skill (cutout, relight, comp).

Rules
- The word belongs in the place: lit by it, reflected in it, blocked by things in front of it.
- Background photos do not move like real space. Keep big sideways moves short, or build nearby props.
- Check logos, signs and faces in a place before using it.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

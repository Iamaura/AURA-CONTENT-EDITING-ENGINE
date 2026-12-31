# DaVinci Resolve and Fusion guide

How to build the 12 systems from the research in our setup: Resolve 21.2.2 (free), Blender 5.3.1 and our own Python/C++ plates. None of these node graphs has been built or tested yet. Each needs a short motion proof first, under the [Director's Room](../../DIRECTOR_ROOM.md).

## What free Resolve can and cannot do

Checked in the manual that ships with our installed version.

| Need | Status in our version | Use instead |
|---|---|---|
| Magic Mask, Depth Map effect, Surface Tracker, Lens Distortion effect, Warper, Film Grain, Halation, Motion Blur effect, Object Removal | Marked "Studio Version Only" on the Color page or in Resolve FX | See the rows below |
| Vector Warp toolset, Cryptomatte in Fusion | Marked "Studio Version Only" | Render mattes from Blender as separate files |
| Magic Mask, Depth Map and Surface Tracker nodes in Fusion | Same features; treat as paid | Hand-made Polygon mattes; Blender depth pass; Grid Warp by hand |
| Camera Tracker in Fusion | The manual does not mark it. Outside comparisons list it as paid | Blender's camera tracker |
| Optical Flow, Planar Tracker, Displace, Grid Warp, Time Stretcher, Vector Distortion, the 3D nodes, Fast Noise | Not marked as paid | Place each on a test clip once and confirm there is no watermark or upgrade notice |
| Python scripts from outside Resolve | Restricted in the free edition from 21.1 | Lua from Workspace > Scripts, as in our existing cuts |
| Export above UHD | Outside comparisons say paid | Not needed for 1080 x 1920 |

## Shared rules

1. **Order.** Match exposure and colour of both worlds first. Build the join second. Add grain once, at the end, over everything.
2. **Join.** Hide the change in one of four places: darkness, blur, something near the lens, or a flat colour. The research uses these four again and again.
3. **Continue the motion.** The speed and direction leaving A must equal the speed and direction entering B. Check by stepping through the five frames on each side.
4. **Protect the face.** Keep lips and eyes free of distortion on key words, using a hand-made matte.
5. **Render heavy work to ProRes or EXR** on the media drive and import it. Free disk space on the Mac is very low.
6. **Vertical first.** Our timeline is 1080 x 1920 at 30 fps. Most references are wide, so redesign the move: vertical travel, rolls and pushes read better than long sideways slides.

## Joining the word to the world

Follow [Words and worlds move as one](../../EDITOR_PLAYBOOK.md#words-and-worlds-move-as-one). Every system below has a **Words** line. To make the link real in Fusion, not just similar:

1. **Drive both from one control.** Put one Progress slider on the macro. The world's move and the word's position, melt or stretch all read from it.
2. **Put the word inside the scene, before the lens work.** Text+ (or a Blender letter pass) goes under the camera move, blur, grade and grain, so it receives all of them. A word added last always looks pasted on.
3. **Use the letter as the matte when it opens a world.** Text+ shape into the mask of the Merge that reveals world B.
4. **Pass things in front.** Use the artist matte above the word so cap, mic and hands cover it.
5. **Keep a reading window.** The word is sharp and still enough to read outside the join. Check on a phone at full speed.

Solid letters with real light and shadow come from Blender. Flat, printed or cut-out letters can start from our own Mixed Typeface, Punchline Impact and Magazine Cutout titles.

<!-- systems: written by build_library.py from systems.json -->

## Gravity Orbit

The camera arcs over the subject until the ground becomes the sky, and the next world begins at the top of the arc. Family: Reality.

- **Resolve Edit page:** Cut on the darkest or most blurred frame of the arc. Match rotation speed on both sides with the Retime curve. Put a 2-4 frame dissolve only inside the blur.
- **Words:** The word is laid on the ground of the first world. As the camera rolls over, it turns with the ground, and lands upright as a skyline or wall sign in the next.
- **Fusion:** MediaIn A > Transform (Angle and Size keyed, edges Mirror) > Directional Blur (angle follows the rotation) > Merge FG. MediaIn B > same chain with the angle continuing from where A stopped > Merge BG. Brightness Contrast on each side dips to near black at the join.
- **Blender or other route:** Blender: project the plate on a camera-matched card inside a simple set, then orbit the camera about 25 degrees at most. A flat plate breaks past that. Full orbits need a real rig or a 3D set.
- **Plan before the shoot:** For a full orbit: overhead arm or weighted pole rig, 24-28 mm lens, ground texture with no crew in the arc, same start and stop marks in every location.
- **On footage we have:** A roll and push on the booth take works now. A true overhead orbit does not: the take only shows one side view.
- **Seen in:** AF_S01 Overhead to street level; AF_S02 Ground becomes sky; LD_S03 Upside-down lounge; LD_S04 Inversion to mirror; SD_S02 Rolling over the wall

## Occlusion Handoff

Something close to the lens covers the frame, and the world behind it has changed when it leaves. Family: Portal.

- **Resolve Edit page:** Stack A over B. Trim both so the cover peaks on the beat. Animate a mask along the covering edge on the Color page, or in Fusion for fine edges.
- **Words:** A single oversized letter is the thing that passes the lens. World A is on one side of its stroke, world B on the other. The full word is read once it has moved away.
- **Fusion:** MediaIn A > Merge FG with a Polygon mask keyed to the covering edge (Soft Edge follows the motion blur). MediaIn B > Merge BG. Add Directional Blur to B for the first 3-5 frames so both sides move alike.
- **Blender or other route:** Blender: a foreground card or real object (mic, tree, curtain) with Shadow Catcher, rendered with alpha and motion blur over both plates.
- **Plan before the shoot:** Pass a sleeve, mic, door edge or tree within 10 cm of the lens. Hold the same direction and speed in both locations.
- **On footage we have:** Yes. The raised forearm and the mic in the booth take already cross the frame.
- **Seen in:** KT_S03 Lens edge to daylight; KT_S04 Tree trunk pass; FS_S03 Mask to laser street

## Frame Portal

The full picture turns out to be an image on an object in the next world: a screen, sign, print, phone or billboard. Family: Portal.

- **Resolve Edit page:** Build the join in Fusion as one clip. Time the reveal of the object's edge to the beat, not the start of the move.
- **Words:** The word is the frame. Push through the hole in an O, A or D and the next world is inside it. On a pull-back, the world we were in turns out to be the inside of a letter.
- **Fusion:** World B plate > Planar Tracker (or a still) > Corner Positioner holding World A > Merge over B > one Transform that scales the finished comp from 'A fills the frame' out to 'B full view'. Add reflection and dust with a Merge set to Screen. Recurse by feeding the result into the next Corner Positioner.
- **Blender or other route:** Blender: the plate as an emissive material on real geometry (TV, booth window, print). Move the camera, not the image. Gives true reflections and depth of field.
- **Plan before the shoot:** Shoot World B with the object facing the lens, held steady, with a matte dark or tracking-marked surface. Shoot World A wide enough to survive the crop; 4K helps.
- **On footage we have:** Yes. The booth take can be the image inside the object.
- **Seen in:** AF_S03 Night room to riverside through a TV; AF_S04 Portrait becomes a street sign; AF_S05 Poster chain; AF_S06 One room, two colours, one TV; AF_S07 Through the eye; LD_S05 Face to silhouette on a screen; SD_S01 Peephole to party; SD_S03 Memory is on a phone

## Fluid Aperture

A liquid or iridescent film opens in the picture. The next world is seen bent through it, then the film grows until it is the world. Family: Metamorphosis.

- **Resolve Edit page:** Import as a finished clip. Grade both worlds first so the coloured rim is the only new hue.
- **Words:** The openings start inside the letters. The word is read first, its edges soften, the letters join, and the new world shows through them.
- **Fusion:** Fast Noise (slow Seethe) > Brightness Contrast (hard threshold) > Blur = matte M. World B > Displace (map = blurred M, refraction eased to 0 as M fills) > Merge over World A, masked by M. Rim: M minus an eroded M (Erode Dilate, Channel Booleans) > colour ramp > Merge Screen.
- **Blender or other route:** Blender: metaballs or a simulated film with thin-film glass (Principled BSDF, Thin Film) over the plate as background. Practical: film oil, soap or dish liquid on glass over a black tray and use it as M.
- **Plan before the shoot:** Optional macro insert: oil and water on glass, lit from below, locked camera, 60 fps or higher.
- **On footage we have:** Yes. It needs no camera data and no clean plate.
- **Seen in:** LD_S01 Glass turns to rainbow; LD_S02 Oil blobs open a new room; LD_S06 Street melts to foil; FS_S04 Light melts to creatures

## Motion Mosh

One shot's motion drags another shot's colours, so a person or place paints itself into the next. Family: Signal.

- **Resolve Edit page:** Generate outside Resolve and import as ProRes. Do not re-encode the damaged file, or the effect may heal.
- **Words:** The word is smeared by the artist's gesture in the same direction as the picture, then settles sharp in the new world. Read it before and after, not during.
- **Fusion:** Controlled version: Clip B > Optical Flow > use its vectors to move the last frame of A (Vector Distortion), accumulated over time. Mask with Polygon to keep the face clean. Test speed on this Mac; cache to EXR.
- **Blender or other route:** Our own Python/C++ plates: block-based optical flow that pushes frame A by the motion of B, with block size, decay and a face-protect matte as controls. Gives a repeatable result, unlike removing I-frames from a file. FFmpeg can make the raw version.
- **Plan before the shoot:** Strong directional movement in the incoming shot, saturated flat colour in the outgoing one, and high shutter speed for clean vectors.
- **On footage we have:** Yes, but the booth take is dark and low in colour. Grade it brighter first, or mosh a coloured world into it.
- **Seen in:** AF_S08 Body dissolves into the city; YH_S01 Pink board to blue crowd; YH_S02 Robes to blue crowd; YH_S03 Crowd builds a new body; YH_S04 Dancer bursts into the road; YH_S06 Paint storm to portrait

## Room Train

The camera slides sideways forever. Every wall edge leads to another room, season or memory. Family: Portal.

- **Resolve Edit page:** Lay rooms as clips on alternating tracks. Keep one constant slide speed for all of them and place wall edges on the beat.
- **Words:** Each room has its own word on a wall, painted, lit or carved. The wall edge that hides the join also wipes one word into the next.
- **Fusion:** 3D version: one Image Plane 3D per room, side by side with thin dark wall slabs (Shape 3D) in front > Merge 3D > Camera 3D moving on X only > Renderer 3D. 2D version: Transform on each plate at the same px/frame, with a dark soft-edged divider on top at 1.3x speed.
- **Blender or other route:** Blender: build doorway sections with real thickness and put each plate behind them. Parallax on the wall edge hides the flatness.
- **Plan before the shoot:** Slider or dolly at one marked speed, one height, one focal length, same subject distance. End every take on a wall, tree or door edge. Overshoot both ends by 2 seconds.
- **On footage we have:** The booth can be one room if it stays in the middle of the move. Other rooms must be built or filmed.
- **Seen in:** KT_S01 Studio wall into a home; KT_S02 Blue kitchen to red washroom; KT_S05 Lawn to line-up; KT_S06 Night street to red room

## Whip Chain

A fast pan smears the frame. The eye accepts a new world as the next thing the camera found. Family: Portal.

- **Resolve Edit page:** Cut inside the smear. Match pan direction and blur length. Keep the first readable frame of B on the beat.
- **Words:** The word stretches along the whip and snaps back to normal width as the camera lands. Keep it to one short word.
- **Fusion:** Transform with Center X keyed fast (edges Mirror) > Directional Blur matched to the speed, on both sides of the cut.
- **Blender or other route:** Blender: not needed, unless both worlds share one 3D set.
- **Plan before the shoot:** Pan out of and into every setup in the same direction, at 180 degrees shutter.
- **On footage we have:** A fake whip works on a static take when it is short (4-6 frames).
- **Seen in:** TS_S06 Street whip chain

## Living Contact Sheet

The shot shrinks into one cell of a moving film strip, the strips slide past, and the camera enters another cell. Family: Portal.

- **Resolve Edit page:** Import as a finished clip. Keep cell changes on the beat and strip speed constant.
- **Words:** Each small frame holds one letter or one word. Pulling back lets the line be read; pushing into a frame makes that word the next world.
- **Fusion:** Performance > Transform > Duplicate (vertical copies with time offset) = one strip. Four or five strips at different speeds and tints > Merge > one master Transform that pulls out of cell A and pushes into cell B.
- **Blender or other route:** Blender: film strips as curved geometry with animated UVs, backlit, with real perforations and gate shadow. Links to our existing film-gate study.
- **Plan before the shoot:** Several short performance angles, all with the head at the same height in frame.
- **On footage we have:** Yes. One take can fill every cell with different time offsets and grades.
- **Seen in:** KT_S07 Shot becomes film strip; KT_S08 Strip opens into fog

## Still Point

The artist holds one position while colour, objects, light and words change around them. Family: Temporal.

- **Resolve Edit page:** Duplicate the take. Top copy has the artist cut out; the lower copy gets the changing world. Step the world on 2s or 3s and leave the artist at full rate.
- **Words:** Two versions: the word holds still with the artist while worlds change behind it, or the word changes with every world and stops when the voice stops.
- **Fusion:** Artist matte (rotoscoped Polygon, tracked) > Merge over changing plates. Hue changes: Color Corrector on the background only, keyed with Step In/Out. Words: Text+ or hand-drawn paint strokes behind the matte.
- **Blender or other route:** Blender: 3D set around a card of the artist, with the set animated on constant interpolation. Practical: locked camera and stop-motion set changes.
- **Plan before the shoot:** Locked camera, clean plate of the empty set, even edge light on the artist, 5-10 seconds of controlled stillness.
- **On footage we have:** Yes. The booth camera barely moves and the curtain is plain. A hand-made matte is still needed; captions burned into the take must stay covered or a clean master must be used.
- **Seen in:** YH_S05 Robe colour cycle; SD_S04 Room keeps moving around her

## Twin Worlds

Two places share one frame, one action and finally one street or one person. Family: Portal.

- **Resolve Edit page:** Two tracks with crop, actions aligned on the same frame. Slide the divider on the beat, then remove it.
- **Words:** One word spans the dividing line, half in each world and in each world's material. When the line fades the word becomes whole.
- **Fusion:** Two MediaIn > Merge with a Rectangle mask, Center X keyed. For a seamless join, replace the straight edge with a Polygon along a pole or wall and match grade across it.
- **Blender or other route:** Blender: only for joining two sets behind one foreground.
- **Plan before the shoot:** Same lens, height, horizon line and action in both places. A vertical object (pole, door frame) at the join.
- **On footage we have:** One half can be the booth. The other half needs a matching profile shot.
- **Seen in:** PL_S01 Two currencies; PL_S02 Sliding divider; PL_S03 One dance, two cities; PL_S04 Ceiling opens to the city

## Quiet Impossible

One impossible thing sits in an ordinary room. Nobody reacts, and the camera does not point at it. Family: Reality.

- **Resolve Edit page:** Hold the shot longer than feels safe. No glitch, no sound effect, flat natural grade.
- **Words:** The word is a real thing in the street: a shop sign, a shadow, tape on the road. It changes quietly and nobody reacts.
- **Fusion:** Locked or tracked plate > clean plate patch > element with matched grain, blur and black level > contact shadow on Multiply > Merge.
- **Blender or other route:** Blender: modelled object with an HDRI from the location, shadow catcher and matched lens. Practical first: hidden seat, cut-out furniture, forced perspective.
- **Plan before the shoot:** Clean plate for every setup, grey and chrome ball or a phone HDRI, lens and height notes, tracking marks if the camera moves.
- **On footage we have:** Limited. A still object could be added to the plain curtain side of the booth.
- **Seen in:** TS_S01 Rockets behind the flats; TS_S02 Toilet cabin falls from the sky; TS_S03 Man in the floor; TS_S04 Folded into the cabinet; TS_S05 Fridge computer; TS_S07 Calm on a burning couch; TS_S08 Down the building

## Melt to Object

Lettering or a solid object loses its shape and settles as the next object. Family: Metamorphosis.

- **Resolve Edit page:** Import as a finished clip with alpha.
- **Words:** The word is cast in the same material as the object. Both soften together, and the letters pour into the new shape.
- **Fusion:** Text+ > Displace with a growing Fast Noise map > Blur and threshold (makes edges merge like liquid) > Merge. Cross to the real object while the shape is small and bright.
- **Blender or other route:** Blender: text to mesh, Displace or remesh with animated noise, chrome or gold material, shape settling onto the real prop.
- **Plan before the shoot:** The real prop filmed on black, turning slowly, lit by one hard source.
- **On footage we have:** Yes, as a graphic over or between takes.
- **Seen in:** FS_S01 Title melts to a coin; FS_S02 Glass skin

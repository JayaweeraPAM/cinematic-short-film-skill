# Cinematic camera

Every move needs a reason in the shot list's `why`: reveal, follow, press in, pull away, threaten, or rest. If there is no reason, lock the camera off.

## Choosing
| Feeling | Move | Lens |
|---|---|---|
| Discovery, awe | crane up or slide past a foreground object | 24-35 mm |
| Tension | very slow push in, 0.1-0.4 m/s | 35-50 mm |
| Speed, chase | low, close to the ground, moving with the subject, foreground rushing by | 24-35 mm |
| Intimacy, eyes | nearly still, shallow focus | 75-100 mm |
| Isolation | wide and locked, small subject | 21-28 mm or 85 mm+ from far away |
| Power, scale | low camera, slight tilt up, person or bird for scale | 24-35 mm |

## Rules
- Frame 16:9. Fill the full frame; never add black bars. Compose for thirds, leave space ahead of a moving subject, and keep something in the foreground, middle and back.
- One main move per shot. Do not combine pan, tilt, crane and zoom.
- Real cameras have weight: start and stop gently (`ease: both`). In a cut during movement, use `none` or `in`/`out` so motion carries through.
- Keep the camera where a crane, car, drone or person could be. Eye height is about 1.6 m, low is 0.3-0.6 m.
- Slow pans at 24 fps stutter. Let an object take at least 4 s to cross the frame, unless it is whipping past on purpose.
- Handheld is small: 0.1-0.3 degrees. None on wides, cranes and drones.
- Focus on the eyes or the point of action. f/2.8-4 for close work, f/5.6-8 for wides.
- Shutter is 180 degrees at every frame rate, so motion blur stays natural.
- Cut on action. Change size or angle by at least 30 degrees between shots of the same subject, keep movement in the same screen direction, and stay on one side of the line between two characters.
- Vary shot sizes: wide, medium, close, detail. Hold the most important image longest.

## Making it exact
Cameras live in `film.json`, or as Blender cameras named `CAM_S01` when a path needs hand shaping. `blender_cameras.py` bakes them frame by frame and stops on a camera that goes through geometry, passes too close to it, jolts or whips. Watch its first, middle and last pictures in a row as a storyboard before building detail.

`ue_import_cameras.py` then makes the Unreal sequences with the same positions, rotation, lens and focus, and compares every key. Never adjust cameras in Unreal; change the source and transfer again. In a sequence that already has animation, only the camera is replaced.

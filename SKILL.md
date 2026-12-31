---
name: cinematic-short-film
description: A complete pipeline that turns a film idea into a finished cinematic CGI film, trailer, chase, creature short, logo intro or other rendered 3D video. From one idea it writes an art bible with the full map, structures, characters, light, camera angles and movements, makes reference images of the hardest parts, builds measured matches in Blender, renders every final frame in Unreal Engine 5 in 16:9, and adds real recorded sound. Use whenever the user gives a movie or story idea, or asks to plan, make, render, extend, improve or publish a film, cinematic, shot, scene, art bible or CGI video, even if they do not name Blender, Unreal or this skill. Not for editing phone footage, slide videos, or videos made by an AI video generator.
---

# Cinematic short film pipeline

The render, grade and sound stages come from a real 52 s, 1,248-frame native 4K film made on one PC with an RTX 5050 8 GB. The art bible, image matching, and map and camera transfer are newer and have been tested on small scenes only.

Needs Windows, Git Bash, Unreal Engine 5.9, Blender 5.x, Python 3 and ffmpeg. Other versions may need small script changes. Find the real install paths first; the paths below are examples.

## When the user gives an idea
Do not wait to be asked for each step. Go in this order:

1. **Ask once, together:** final quality (1080p, 1440p or 4K) and frame rate (24 for a film look, 30, or 60). Recommend 4K at 24 fps if the machine can do it, and say what the choice costs in time and disk. If reference images will cost money or credits, name the tool, number and price in the same question. Skip anything the user already answered. Everything else you decide yourself.
2. **Write the art bible** for the whole film: `references/art-bible.md`. Check it with `film_plan.py` and draw the map.
3. **Hard parts first:** make reference images of the 2-5 hardest and most important assets, characters, places and shots: `references/image-to-blender.md`. Show the bible and the images together and get **one approval**.
4. **Build those in Blender** to the measurements and prove each match with `match.py`. Then build the rest of the map.
5. **Cameras, transfer, light, render** in Unreal, passing every check on the way.

After that approval, continue without stopping until the preview clip, except for downloads, spending, or a hard part that will not match.

## Fixed rules
The user's latest message always wins over these.

1. **Blender builds, Unreal renders.** Make the map and all structures in Blender: terrain, cliffs, roads, bridges, tunnels, walls, buildings, props and their placement. Then transfer them to Unreal for materials, light, atmosphere, effects, cameras and every final render. Never deliver a frame rendered in Blender, even if a pasted brief says Cycles or Eevee; translate those settings to Unreal.
2. **Sound is real recordings only.** No AI-generated or synthesised audio. No music unless asked.
3. **Preview first.** For a new look, send a few seconds of the most affected shot and get a yes before a full render.
4. **Never overwrite approved work.** Back up the project, work on copies of levels, materials and presets, and give new renders and deliverables new names (`_v2`, `_v3`).
5. **Leave the user's open Unreal editor, Blender and other projects alone.** Stop only processes you started. Never print editor command lines; they can contain login tokens.
6. **Ask before downloading** anything the user has not approved: give name, source, size and licence. Prefer CC0, then CC BY. Avoid NonCommercial, NoDerivatives and share-alike. Respect robots.txt.
7. **Credits as you go.** Add each asset to `docs/CREDITS.md` when it is downloaded: title, author, licence, link, changes made.
8. **The bible decides.** Sizes, positions, colours, light direction and cameras come from `bible/film.json` and `bible/ART_BIBLE.md`. Change the bible first, then the scene. Re-read it at the start of every session and before every shot.
9. **Generated images are blueprints, never footage.** They guide the Blender model. They do not appear in the film.
10. **Full 16:9 at one quality and one frame rate**, chosen by the user, in every camera, preset, encode and check. No black bars.
11. **Say what you could not check.** You cannot hear the mix; you measure it. Ask the user to listen.

## Defaults
| Setting | Value |
|---|---|
| Frame | Full 16:9, no black bars. Quality and frame rate: ask the user; suggest 3840x2160 at 24 fps |
| Look | Hyperreal, like camera footage: natural light, neutral whites, scanned surfaces, restrained bloom and grain |
| Previews | 960x540, 2 temporal samples |
| Finals | 16-bit half EXR, scene-linear, tone curve off, TSR, 8-16 temporal samples |
| Sound | 48 kHz stereo, about -14 LUFS, true peak at or below -1 dBTP |
| Delivery | H.264 MP4, bt709, CRF 15, AAC 320k, faststart, plus a 1080p copy under 30 MB for the phone |
| Branding | None. Add a studio name, logo, intro or end card only when the user asks, with the name they give. Keep a logo to 1-2 s |

## Workflow
Keep a visible task list and work in this order.

1. **Check the machine.** Unreal version and path, GPU memory in use, free disk. Allow about 50 MB per raw 4K EXR frame until packed. Read `bible/`, `docs/` and memory if the project exists. An existing film without a bible: write one from what is there before extending it.
2. **Questions, then art bible.** As above. One level per environment, one sequence per shot (`LS_<film>_S01`), one film-wide frame numbering. `film_plan.py` must say ok.
3. **Reference images** of the hard parts, then the single approval.
4. **Assets.** Poly Haven (CC0) for textures, skies, rocks, plants. Sketchfab CC BY for vehicles and animals. MetaHuman for people. Kimodo for body motion. Remove badges, logos and plates from vehicles. Separate wheels with the pivot at the hub.
5. **Build hard parts in Blender, then the map.** Follow `references/image-to-blender.md` and `references/blender-map.md`. Real metres, one .blend per environment, built by re-runnable Python. `match.py` must pass for every hard part; `film_plan.py --layout` must pass for the map.
6. **Cameras.** Follow `references/camera.md`. Bake with `blender_cameras.py` and look at its pictures as a storyboard. Fix the plan now, while it is cheap.
7. **Transfer to Unreal**: map with `ue_import_map.py`, then cameras with `ue_import_cameras.py`. To change either, change it in Blender or the bible and transfer again; do not move things by hand in Unreal.
8. **Finish in Unreal** with headless Python (`scripts/ue.sh`): materials, light, sky, fog, foliage scatter, water, effects, animation. Light by `references/lighting.md`; `ue_scene_check.py` must pass.
9. **Presets.** Run `ue_presets.py` with the chosen `FILM_FPS` and `FILM_QUALITY`.
10. **Still test, realism gate, then short preview.** Render 1-3 frames per shot, compare them with the reference image and the Blender view, and look at them full size. Fix, render the preview, run `light_check.py`, then send the clip.
11. **Final render** one shot at a time with `scripts/render.sh`, then `light_check.py` on each shot. Render a faulty shot again; do not hide it in the grade.
12. **Grade and encode** with `scripts/finish.py`. Grading happens outside Unreal so looks can change without re-rendering.
13. **Sound.** Follow `references/sound.md`.
14. **Check** with `scripts/qc.py`, then look at a contact sheet and the frames around every cut, with the bible's state tracker beside them.
15. **Deliver.** Send the phone copy, link the master, and list honestly what is weak or unchecked, including how close each hard part came to its reference.
16. **Publish** when asked. Follow `references/youtube.md`.

Read `references/unreal-lessons.md` before building or rendering. It lists faults that cost hours on a real film.

## Using the scripts
Copy `scripts/` into the project first and edit the copy. Run from the project root in Git Bash.

```bash
export BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" UE="/c/Program Files/Epic Games/UE_5.9" UPROJECT="C:/path/Film.uproject"
export FILM_NAME=Film FILM_FPS=24 FILM_QUALITY=4k        # the user's choice, same as film.json
python scripts/film_plan.py bible/film.json --map bible/map.png                                   # is the plan complete?
"$BLENDER" -b map.blend --python scripts/blender_export.py -- build/map                           # meshes + layout.json
python scripts/film_plan.py bible/film.json --layout coast=build/map/layout.json                  # does the map follow the bible?
"$BLENDER" -b map.blend --python scripts/blender_cameras.py -- bible/film.json build/cam --env coast   # cameras + storyboard pictures
export MAP_DIR="$(pwd -W)/build/map" MAP_LEVEL=/Game/Film/Maps/L_Coast CAM_JSON="$(pwd -W)/build/cam/cameras.json"
scripts/ue.sh scripts/ue_import_map.py && scripts/ue.sh scripts/ue_import_cameras.py
scripts/ue.sh scripts/ue_scene_check.py             # after lighting, before rendering
scripts/ue.sh scripts/ue_presets.py                 # MRQ_Preview, MRQ_4K, MRQ_4K_Hero, MRQ_4K_Tunnel (or _1440P, _1080P)
scripts/render.sh LS_Film_S01 $MAP_LEVEL MRQ_4K
python scripts/light_check.py "renders/MRQ_4K/LS_Film_S01/*.exr"
python scripts/finish.py "renders/MRQ_4K/*/*.exr" out.mp4 --audio mix.wav --fps 24 --lens 1
python scripts/qc.py out.mp4 --frames 1248 --fps 24 --size 3840x2160
```

`ue.sh` and `render.sh` print only useful lines; full logs go to `build/logs`. Python needs numpy, opencv-python and OpenEXR.

## Quality bar: hyperreal
Every film aims to pass for camera footage: characters, movement, camera, textures and feel. **Read `references/realism.md` before writing the bible and again before the previews.** Each shot goes through its realism gate against real photographs, scored 0-5 on shape, surface, light, contact, movement, camera and air. A final render starts only when nothing is below 4, or the user has seen the weak scores and said to go on.

Usual giveaways, in order: repeating or stretched rock, floating or shadowless objects, plastic skin and dead eyes, motion without weight, bushes without leaf variation, smoke without internal shading, even lighting, perfectly clean surfaces. Fix the worst one in each shot before adding new effects. Never promise that a film cannot be told from reality; show the scores. A stylised film is fine if the user asks for one.

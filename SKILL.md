---
name: cinematic-short-film
description: A complete pipeline for making cinematic CGI films, trailers, car chases, logo intros and any other rendered 3D video. Blender builds the map, terrain, roads, structures and models, Unreal Engine 5 renders every final frame, sound is real recordings, and the result is native 4K at 24 fps ready for YouTube. Use whenever the user asks to make, render, extend, re-render, improve or publish a film, cinematic, shot, scene, sequel, intro or CGI video, even if they do not name Unreal or this skill. Not for editing phone footage, slide videos, or AI-generated video.
---

# Cinematic short film pipeline

The render, grade and sound stages come from a real 52 s, 1,248-frame native 4K film made on one PC with an RTX 5050 8 GB. The Blender-to-Unreal map transfer is newer and has been tested on small maps only.

Needs Windows, Git Bash, Unreal Engine 5.9, Blender 5.x, Python 3 and ffmpeg. Other versions may need small script changes. Find the real install paths first; the paths below are examples.

## Fixed rules
The user's latest message always wins over these.

1. **Blender builds, Unreal renders.** Make the map and all structures in Blender: terrain, cliffs, roads, bridges, tunnels, walls, buildings, props and their placement. Then transfer them to Unreal for materials, light, atmosphere, effects, cameras and every final render. Never deliver a frame rendered in Blender, even if a pasted brief says Cycles or Eevee; translate those settings to Unreal.
2. **Sound is real recordings only.** No AI-generated or synthesised audio. No music unless asked.
3. **Preview first.** For a new look, send a few seconds of the most affected shot and get a yes before a full render.
4. **Never overwrite approved work.** Back up the project, work on copies of levels, materials and presets, and give new renders and deliverables new names (`_v2`, `_v3`).
5. **Leave the user's open Unreal editor, Blender and other projects alone.** Stop only processes you started. Never print editor command lines; they can contain login tokens.
6. **Ask before downloading** anything the user has not approved: give name, source, size and licence. Prefer CC0, then CC BY. Avoid NonCommercial, NoDerivatives and share-alike. Respect robots.txt.
7. **Credits as you go.** Add each asset to `docs/CREDITS.md` when it is downloaded: title, author, licence, link, changes made.
8. **Say what you could not check.** You cannot hear the mix; you measure it. Ask the user to listen.

## Defaults
| Setting | Value |
|---|---|
| Frame | 3840x2160, full 16:9, no black bars, 24 fps |
| Look | Natural daylight, neutral whites, photoreal PBR; restrained bloom and grain |
| Previews | 960x540, 2 temporal samples |
| Finals | 16-bit half EXR, scene-linear, tone curve off, TSR, 8-16 temporal samples |
| Sound | 48 kHz stereo, about -14 LUFS, true peak at or below -1 dBTP |
| Delivery | H.264 MP4, bt709, CRF 15, AAC 320k, faststart, plus a 1080p copy under 30 MB for the phone |
| Branding | None. Add a studio name, logo, intro or end card only when the user asks, with the name they give. Keep a logo to 1-2 s |

## Workflow
Keep a visible task list and work in this order.

1. **Check the machine.** Unreal version and path, GPU memory in use, free disk. Allow about 50 MB per raw 4K EXR frame until packed. Read `docs/` and memory if the project exists.
2. **Plan.** Shot table: number, frame range, lens, camera move, action, sound. Put something exciting in the first 2 seconds, and make it clear who wants what. One level per environment, one sequence per shot (`LS_<film>_S01`), and one film-wide frame numbering.
3. **Assets.** Poly Haven (CC0) for textures, skies, rocks, plants. Sketchfab CC BY for vehicles. MetaHuman for people. Kimodo for body motion. Remove badges, logos and plates from vehicles. Separate wheels with the pivot at the hub.
4. **Build the map in Blender.** Follow `references/blender-map.md`. Real-world metres, one .blend per environment, built by re-runnable Python. Check the layout from the planned camera positions before exporting.
5. **Transfer to Unreal** with `scripts/blender_export.py` and `scripts/ue_import_map.py`. To change the map, change it in Blender and transfer again; do not move structures by hand in Unreal.
6. **Finish in Unreal** with headless Python (`scripts/ue.sh`): materials, light, sky, fog, foliage scatter, water, effects, cameras, animation.
7. **Presets.** Run `scripts/ue_presets.py` once per project.
8. **Still test, then short preview.** Render 1-3 frames per shot, look at them full size, fix, then send the preview clip.
9. **Final render** one shot at a time with `scripts/render.sh`.
10. **Grade and encode** with `scripts/finish.py`. Grading happens outside Unreal so looks can change without re-rendering.
11. **Sound.** Follow `references/sound.md`.
12. **Check** with `scripts/qc.py`, then look at a contact sheet and the frames around every cut.
13. **Deliver.** Send the phone copy, link the 4K master, and list honestly what is weak or unchecked.
14. **Publish** when asked. Follow `references/youtube.md`.

Read `references/unreal-lessons.md` before building or rendering. It lists faults that cost hours on a real film.

## Using the scripts
Copy `scripts/` into the project first and edit the copy. Run from the project root in Git Bash.

```bash
export BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" UE="/c/Program Files/Epic Games/UE_5.9" UPROJECT="C:/path/Film.uproject"
"$BLENDER" -b map.blend --python scripts/blender_export.py -- build/map   # meshes + layout.json
MAP_DIR="$(pwd -W)/build/map" MAP_LEVEL=/Game/Film/Maps/L_Coast scripts/ue.sh scripts/ue_import_map.py
scripts/ue.sh scripts/ue_presets.py                 # makes MRQ_Preview, MRQ_4K, MRQ_4K_Hero in /Game/Film/Cinematics
scripts/render.sh LS_Film_S01 /Game/Film/Maps/L_Coast MRQ_4K
python scripts/finish.py "renders/MRQ_4K/*/*.exr" out.mp4 --audio mix.wav --ev 0
python scripts/qc.py out.mp4 --frames 1248
```

`ue.sh` and `render.sh` print only useful lines; full logs go to `build/logs`. Python needs numpy, opencv-python and OpenEXR.

## Quality bar
Compare frames side by side with the user's reference images. Usual giveaways of CGI, in order: repeating or stretched rock, floating or shadowless objects, plastic skin and dead eyes, bushes without leaf variation, smoke without internal shading, even lighting, perfectly clean surfaces, and motion without weight. Fix the worst one in each shot before adding new effects.

# Cinematic short film: a skill for Claude Code

By [JayaweeraPAM](https://github.com/JayaweeraPAM)

Teaches Claude a full workflow for making CGI short films. Give it a film idea and it:

1. asks for quality (1080p, 1440p, 4K) and frame rate;
2. writes an art bible: story, look, map, structures, characters, light, shots and camera moves;
3. makes reference images of the hardest parts, if you have an image tool;
4. builds them and the full map in Blender, and measures how closely they match;
5. moves the map and cameras to Unreal Engine 5, checks the lighting and renders in 16:9;
6. grades, mixes real recorded sound, checks the result and prepares it for YouTube.

## Install
In Git Bash:

```bash
git clone https://github.com/JayaweeraPAM/cinematic-short-film-skill.git ~/.claude/skills/cinematic-short-film
```

Or download the ZIP and put its contents in `C:\Users\<you>\.claude\skills\cinematic-short-film`, so that `SKILL.md` sits directly in that folder.

Start a new Claude Code session, then ask for a film or type `/cinematic-short-film`.

## You need
Windows, Git Bash, Unreal Engine 5.9, Blender 5.x, ffmpeg, an NVIDIA GPU (8 GB worked for 4K), and Python 3 with `pip install numpy opencv-python OpenEXR`. Set `UE`, `BLENDER` and `UPROJECT` to your own paths.

## Good to know
- It plans from one idea, but a good film still needs your approval, feedback and time. Animation, animals and faces are the hardest parts.
- Reference images need an image generator you have connected or set up. Some cost money; Claude asks first. The images are blueprints and never appear in the film.
- "Match" means measured from the reference views. Sides an image does not show are designed, not copied.
- The lighting checks catch common faults. They cannot promise a perfect picture.
- The imports replace only actors tagged `BlenderMap` or `BlenderCamera`. Work on a copy of your project anyway.
- It contains no models, textures or sounds. Check the licence of everything you add.
- Unofficial. Not affiliated with Anthropic, Epic Games, the Blender Foundation or YouTube.

## Thanks
The visual bible and reference-first idea was adapted from the MIT-licensed story illustrator skill by Hasan Aboul Hasan.

## Licence
MIT, copyright (c) 2026 Methvan Jayaweera (JayaweeraPAM). See `LICENSE`.

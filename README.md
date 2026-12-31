# Cinematic short film: a skill for Claude Code

By [JayaweeraPAM](https://github.com/JayaweeraPAM)

Teaches Claude a full workflow for making CGI short films: build the map in Blender, render in Unreal Engine 5, grade, mix real recorded sound, check the result and prepare it for YouTube.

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
- It guides Claude; it does not make a film from one sentence. Story, scenes, animation and feedback are still yours.
- The map import replaces only actors tagged `BlenderMap`. Work on a copy of your project anyway.
- It contains no models, textures or sounds. Check the licence of everything you add.
- Unofficial. Not affiliated with Anthropic, Epic Games, the Blender Foundation or YouTube.

## Licence
MIT, copyright (c) 2026 Methvan Jayaweera (JayaweeraPAM). See `LICENSE`.

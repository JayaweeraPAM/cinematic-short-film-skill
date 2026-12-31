# Lighting without errors

No setup can promise zero lighting faults. These rules prevent the common ones, and the two checks catch most of the rest. Always look at the frames as well.

## Set up
- One sun per outdoor level. Its direction comes from the bible and stays the same in every shot of that scene, unless the story moves time.
- Outdoor base: movable directional light, sky atmosphere, one real-time sky light, height fog, clouds or an HDRI sky, all agreeing with each other. An HDRI with its own visible sun must have that sun where the directional light is.
- Exposure manual, from one unbound post process volume. Set it on a grey ball and a white ball: the white ball bright but not clipped. Change it per shot only for story reasons.
- Lumen for light and reflections, all lights Movable. Never rely on baked light in a film level.
- Shape light: key, softer fill, edge light, and let some of the frame go dark. Even light looks fake. Extra lights need a source the audience could believe: window, lamp, fire, bounce.
- Night: moon as a dim, cool sun, plus practical lights. Keep detail in the shadows.
- Close doors and holes in rooms, and give walls real thickness (20 cm or more), or light leaks through.
- Keep base colours between about 0.03 and 0.8. Pure black or white surfaces break bounce light. Metals fully metallic, everything else not.

## Check
```bash
MAP_LEVEL=/Game/Film/Maps/L_River scripts/ue.sh scripts/ue_scene_check.py     # setup, before any render; SCENE_SUNS=0 for interiors
python scripts/light_check.py "renders/MRQ_Preview/LS_Film_S01/*.exr" "renders/MRQ_Preview/LS_Film_S02/*.exr"   # frames, shots of the same scene together
```
Run the second on every preview and again on every final shot. Test real length: flicker does not show in a still.

| Seen | Usual cause |
|---|---|
| Flicker or crawling | auto exposure, too few warm-up frames, two surfaces in the same place, Lumen on tiny bright emitters |
| Light under objects or in tunnels | thin or missing geometry, or shadow pages ran out at 4K (use the `_Tunnel` preset) |
| Objects seem to float | no contact shadow, or a gap under them: sink them slightly |
| Black areas | no sky light, faces pointing inward, material without bounce |
| White sparkles | small bright emitters, very low roughness; raise samples |
| Black or broken pixels | bad normals or a division by zero in a material |
| Two shadows from one object | second directional light |
| Shot brighter than its neighbour | exposure or sun changed between levels |

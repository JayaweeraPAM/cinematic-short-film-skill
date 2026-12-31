# Building the map in Blender

Blender owns shape and placement. Unreal owns surface, light, effects, cameras and the final image.

## Rules
- Units in metres, Z up. Keep the action near the origin. Apply modifiers and scale through the export script, not by hand.
- Build in the background (`blender -b --python`) or in a new file. Never change a scene the user has open without asking.
- Draw the road first as a curve at real width (about 3.5 m per lane, plus verge), then fit terrain, walls, rails, bridges and tunnels to it. The same curve drives the cars, so save its points to JSON.
- Use real elevation data or sculpted, displaced relief for terrain. Split large terrain into tiles.
- Cliffs near the camera need real geometry or scans. Hide repetition by rotating, scaling and mixing pieces.
- Reuse mesh data (Alt+D linked copies) for rocks, posts and arches. The exporter writes each mesh once and places every copy.
- Leave a gap of zero between road and wall, and sink objects slightly into the ground, so nothing floats.
- Keep faces pointing outward, including tunnel linings, where outward means towards the road.
- Name objects after their asset id in the bible, and name material slots by surface (`Rock`, `Asphalt`, `Stone`), because Unreal materials are assigned by slot name.
- Unwrap close surfaces. Large rock can use triplanar materials in Unreal instead.
- Collections named `_something` are not exported. Use them for guides and camera helpers.

## Check before export
View the blockout from every planned camera position (a quick viewport image is fine as a check, never as a final frame). Check scale beside a 4.7 m car and a 1.8 m person.

## After import
`ue_import_map.py` compares every placed object's size and position with Blender and fails on a mismatch. Then render one still per camera.

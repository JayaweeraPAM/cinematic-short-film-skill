# The art bible

One idea in, one complete plan out. The bible is the single source of truth: every image prompt, Blender object, camera and light is read from it, never from memory. If something must change, change the bible first, then what depends on it.

Write two files in `bible/`:
- `ART_BIBLE.md` for people: everything below, readable in five minutes.
- `film.json` for the scripts: exact numbers. Example at the end.

Fill every gap in the idea yourself with specific, distinctive choices. "A ruined stone watchtower, 14 m, roof gone on the north side, ivy to the second window" stays consistent; "an old tower" does not. Mark invented facts `(assumed)` so the user can spot them.

## What ART_BIBLE.md contains
1. **Story.** Logline, who wants what, what stops them, the turn, the last image. For 15-20 s: one place, 3-5 shots, one big moment, something gripping in the first 2 s.
2. **Look.** Three words, reference films or photos the user gave, palette of 5-6 hex colours with a use for each, contrast, time of day, weather. One style sentence, reused word for word in every image prompt.
3. **World.** Each environment: real size in metres, landmarks, ground, plants, what lies beyond the edge of the map. Compass directions. Where the sun is, in degrees, for each time of day.
4. **Map.** Coordinates in Blender metres, origin near the action, Z up. A top view from `film_plan.py --map`, showing structures, paths and every camera.
5. **Structures and props.** For each: size in metres, materials, age and damage, count, positions, whether it moves, source (built, scanned, bought, downloaded) and licence.
6. **Characters and creatures.** Height, build, face, hair, clothing with exact colours, 3-5 distinguishing features, how they move, what they touch in each shot. For creatures: legs, joints, gait and how each foot meets the ground.
7. **State tracker.** Anything that changes: damage, wetness, open or closed, what is held in which hand. One row per shot. Continuity errors come from here.
8. **Shot list.** Realism difficulty (easy, hard, very hard; see `realism.md`), number, frames, lens, camera start and end, move and the reason for it, action, light, sound, who is visible, continuity from the last shot (same place, new place, or changed state).
9. **Light plan.** Follow `lighting.md`.
10. **Sound list.** Each sound, and where a real recording can come from.
11. **Hard parts.** See below.
12. **Budget.** Shots, frames, disk, render time measured from a test frame, image credits, downloads.

Read the idea twice: once to extract, once with the bible in hand to find what was missed. Then run `python scripts/film_plan.py bible/film.json --map bible/map.png` and look at the map.

## Choosing the hard parts
Mark an asset or shot `hard` when any of these is true: it is the thing the audience came for; it fills more than a third of the frame; it is a face, hand, animal or creature; it bends, breaks, burns or splashes; its shape cannot be built from simple measurements; or no licensed model exists. Usually 2-5 per film. Everything else needs no generated image.

Hard parts are made **first**, before the easy map, because they decide whether the film works. If one fails after three honest tries, change the shot (distance, darkness, silhouette, angle) and update the bible, instead of polishing it for days.

## film.json
Frames are film-wide and inclusive. `cam` rows are `[frame, x, y, z, aim x, aim y, aim z]`, plus the lens in mm as an eighth value to zoom. `at_m` is the centre of the object's footprint and its lowest point. Name Blender objects after the asset id: `tower`, copies `tower.001`, parts `tower__roof`. `turned: true` skips the size check for rotated objects.

```json
{"title":"Still Water","aspect":"16:9","fps":24,"quality":"4k",
 "environments":[{"id":"river","level":"/Game/Film/Maps/L_River","sun":{"azimuth":110,"elevation":8},"key_light":"low warm sun behind the reeds, camera left"}],
 "assets":[
  {"id":"crocodile","env":"river","size_m":[0.9,4.2,0.6],"at_m":[[0,6,-0.35]],"source":"licensed model, see CREDITS","hard":true,"refs":["refs/croc_sheet.png"],"match":false},
  {"id":"jetty","env":"river","size_m":[2,7,1.4],"at_m":[[-5,4,-0.6]],"source":"Blender"}],
 "shots":[
  {"id":"S01","start":0,"end":95,"env":"river","lens_mm":35,"move":"slow push in, low over the water","why":"lets the calm settle before the reveal","ease":"both","handheld":0,
   "cam":[[0,3,-9,0.5,0,6,0.3],[95,2,-5,0.4,0,6,0.2]],"assets":["crocodile","jetty"],"action":"a bird lands on a floating log","light":"river key light, mist","sound":"water, distant birds, wings"}]}
```
`ease` is both, in, out or none. Optional per shot: `fstop`, `focus_m`, `handheld` (degrees, 0.1-0.5), `max_turn`, `clearance_m`. Set `match` to true only after `match.py` says ok.

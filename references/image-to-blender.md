# From reference image to matching Blender model

Generated images are **blueprints only**. They never appear in the film, not as frames, backdrops or textures. Every final pixel is rendered in Unreal from real geometry.

## 1. Make the images
Use whatever image tool the session has: a connected image generator, a script and key the user set up, or pictures the user makes elsewhere from your prompts. A drawing made with code is not enough for a hard part. If there is no image tool, give the user the finished prompts and say where to save the results.

Many tools cost money. Before the first image, say which tool, how many images and the price or credits, and get one yes for the whole batch. Never ask for or type an API key; the user sets it. Send only the prompt and reference images from this film.

Make these, 16:9 except single-object sheets, in this order:
| Image | For | Prompt must say |
|---|---|---|
| **Object sheet** | each hard asset, one image per view: front, side, back, three-quarter | one object, plain light grey background, even light, orthographic or very long lens, whole object in frame, no text |
| **Character sheet** | each hard character, one image per view: front, side, back, face | neutral pose, arms slightly out, neutral face, same clothes, plain background |
| **Place plate** | each hard environment | wide, no people, every landmark from the bible, the camera height |
| **Key frame** | each hard shot | the exact lens, camera height, light direction and action from the shot list |

Prompt = the bible's style sentence word for word + subject with its exact measurements, materials and marks + framing + light + "no text, no borders". Attach the approved sheets as references to every later image, so the design stays the same. Reject an image that contradicts the bible, shows different proportions between views, or has impossible geometry. Do not use names of living artists, real people, brands or film characters.

Show the user the hard-part images together and ask for one approval. Then save them in `bible/refs/` and list them in `film.json`.

## 2. Take the measurements
An image has no scale and hides the back, so decide: the bible gives one true dimension per object (height or length), and the sheets give proportions. Measure the sheets in pixels, convert to metres, and write a table in the bible: overall size, each main part, spacing, angles, radii. Where the views disagree, choose one and note it. Do not claim that hidden sides are copied; they are designed.

For a place or key frame, mark 8 or more clear points (roof corners, wall ends, door sills, horizon rocks) at different depths and heights. Save their pixels and their metres in `points.json`, then recover the camera:
```bash
python scripts/match.py solve bible/refs/hero_points.json build/hero.cam.json
```
More than 1 % error means the picture's perspective or your sizes are wrong. Correct the sizes, or make a cleaner picture. Never bend the model to follow impossible perspective.

## 3. Build it in Blender
1. Block out at true size from the measurement table. Compare before adding any detail.
2. Then main shapes, secondary shapes, edges and damage, and only then textures.
3. Put an empty named `LM_<point>` on every marked point, using the same names.
4. People: MetaHuman, shaped towards the sheet. Animals and creatures: a licensed, rigged model where possible, reshaped to the sheet; sculpting one from nothing takes far longer and usually looks worse. Say plainly how close it can get.
5. Follow `blender-map.md` for everything else.

An image-to-3D tool may give a rough starting shape if the user agrees to its cost and licence. Its output needs retopology, clean UVs and real scale before use.

## 4. Prove the match
```bash
"$BLENDER" -b map.blend --python scripts/blender_cameras.py -- bible/film.json build/cam --ref build/hero.cam.json
python scripts/match.py compare bible/refs/hero.png build/cam/REF_hero.png build/match_hero.png --points bible/refs/hero_points.json --landmarks build/cam/landmarks.json --view REF_hero
python scripts/match.py compare bible/refs/croc_side.png croc_side_view.png build/match_croc.png --silhouette
```
| Test | Pass |
|---|---|
| Landmarks | average error at most 1 % of frame width, worst at most 2.5 % |
| Silhouette, single object on plain background | overlap at least 0.92 |
| By eye | open the sheet and compare part counts, spacing, materials and damage |

Use landmarks for scenes: a silhouette with ground in it passes too easily. Fix and repeat until it passes, then set `"match": true`. If a part cannot reach it, tell the user the number reached and what differs. "1:1" means these numbers, from these views.

After transfer, the same camera in Unreal must agree with Blender:
```bash
python scripts/match.py compare unreal_still.png build/cam/S01_first.png build/match_ue.png --edges
```

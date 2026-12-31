# Hyperrealism standard

The goal for every shot: a viewer who is not told would take it for camera footage. No pipeline can guarantee that, so treat it as a test each shot has to pass, not a claim. Report honestly which shots pass.

## Choose what can look real
Realism is won in planning. Near-certain: landscapes, water at a distance, vehicles, buildings, rain, night, mist, hard-shelled or scaly animals. Difficult: fur close up, running animals, crowds, cloth close up. Hardest: a talking face in daylight. Write shots that show the strong things in full and the hard things briefly, partly, moving, backlit or from behind. State a difficulty for each shot in the bible and warn the user before building a hard one.

## Real reference first
For every hard asset, action and place, find real photographs or footage and study them: what the surface does at grazing light, how the weight shifts, how long the movement takes. The user's own photos and phone clips are ideal; otherwise view licensed or public sources and copy nothing from them. Generated images decide **design**; real footage decides **how it behaves**. Where they disagree about light, skin or motion, real footage wins.

## Surfaces
- Scanned or photographed PBR sets: base colour, normal, roughness, height, plus cavity. At least 1 texture pixel per screen pixel at the closest point: about 4K per 2 m for close objects, 8K or tiled detail for the hero.
- **Roughness sells it.** Vary it everywhere: fingerprints, polish on edges, dust on top, damp low down. One flat value looks plastic.
- Three scales of detail on everything near the camera: big shape, medium dents and bends, fine grain. Real displacement on ground, rock and bark near the camera.
- Nothing is new, straight or clean. Bevel every edge (1-3 mm on small objects). Add wear where hands, feet, water and sun reach. Break repetition by mixing 2-3 materials with world-space masks.
- Base colour has no painted light or shadow. Check it against measured values: charcoal 0.04, grass 0.1-0.2, concrete 0.3-0.5, snow 0.8.
- Thin things let light through: leaves, ears, paper, cloth, wax.
- Things touch: contact shadow, dirt line, pressed grass, wet edge, dust. An object without a mark where it meets the ground looks pasted.

## People
- MetaHuman with subsurface skin, pore normals, uneven colour (redder nose, ears, knuckles), oil variation, fine face hair, and a real wrinkle response.
- Eyes: wet line, separate cornea bulge, a catch light from a real source, small darts every 1-3 s, blinks of 0.1-0.4 s at natural moments, and lids that follow the gaze.
- Hair as strands in close shots, with stray hairs and lift from wind. Clothes simulated, with weight, wrinkles at joints, and seams.
- Asymmetry in face, stance and timing. People breathe, shift weight and never hold perfectly still.
- Hands: solve every contact, press the skin, no overlap. Check at full size, frame by frame.

## Animals and creatures
- Correct skeleton and gait for the species and speed, from reference footage, counted in frames per step. Shoulder blades slide, skin moves over muscle, belly and tail follow late.
- Groomed fur with undercoat, clumps, length changes, dirt and wet areas; scales with worn edges and mud in the gaps.
- Ears, nostrils, eyes and breath are never still. Feet spread and sink; claws mark the ground.

## Movement
- Motion capture or careful reference for people and animals. Never raw interpolation between poses.
- **Weight:** anticipation before, overshoot and settle after. Heavy things start slowly and stop slowly. Things fall at 9.81 m/s²: 1 m takes 0.45 s, 5 m takes 1.0 s.
- Feet lock to the ground: no slide above 1 cm. Pelvis moves with each step.
- Everything answers: suspension dips, grass bends, water spreads, dust lags, branches spring back, cloth trails.
- Break sameness: offset repeated plants, waves, birds and people in time, speed and size.
- Slow motion must have true sub-frames, not stretched frames.

## Camera and photography
- Follow `camera.md`. The camera is a heavy object held by someone: it reacts slightly late to the subject, corrects its framing, and has small natural vibration on vehicles.
- Real focal lengths and apertures, focus pulled by a person: it arrives a few frames late and may breathe.
- 180 degree shutter. Expose for the subject; let a bright window or sky go bright, but with a soft shoulder and detail.
- `finish.py --lens 1` adds the restrained traces of a real lens and sensor: corner falloff, very slight barrel shape and colour fringe at the edges, softer corners, and grain that is strongest in the midtones. If a viewer can name an effect, it is too strong.
- Neutral, natural colour. Avoid the game look: strong bloom, teal and orange, heavy vignette, over-sharpening, saturated grass, fog in every shot.

## Air and light
- Air has depth: haze by distance, dust, insects, drifting pollen, spray, breath in cold. Keep it subtle.
- Light is uneven and has a source. Sun near the horizon is warm while shadows stay cool from the sky. Follow `lighting.md`.

## Feel
- Life outside the story: a bird leaving, a drip, a moving curtain. One or two small unplanned-looking things per shot.
- Sound makes pictures believable: room tone, footsteps on the right surface, cloth, distance and delay. Follow `sound.md`.
- Performances have thought before action. Hold a beat.

## The realism gate
Every shot passes this at preview and again at final quality. Save the result as a table in `docs/realism.md`.

1. **Side by side.** Put the frame next to 2-3 real photographs of the same subject, light and lens, same size, no labels. Which looks artificial, and what gives it away?
2. **Full size.** Look at the frame at 100 %, in quarters: edges, contacts, textures, hands, eyes.
3. **Grey and flipped.** View it in greyscale, then mirrored. Wrong light and shape stand out.
4. **In motion.** Look at every frame of the key action, then the whole shot. Check foot slide, weight, pops, stuck cloth, repeating patterns.
5. **Score 0-5** each: shape, surface, light, contact, movement, camera, air. 5 = no difference from the photograph found, 3 = good CGI, below 3 = clearly fake.

**Pass: nothing below 4.** Otherwise fix the lowest score first, render again and score again. After three rounds without improvement, change the shot: distance, angle, light, length, or what it shows. Do not score from memory, do not raise a score without a visible change, and give the user the scores that remain below 4. The user's eye decides in the end: ask "what looks fake?", not "is it good?".

## Honesty with viewers
Realistic is a style, not a deception. Do not present a film as real footage or show real people doing things they did not do. YouTube asks creators to mark realistic altered or synthetic scenes; check its current rule when publishing.

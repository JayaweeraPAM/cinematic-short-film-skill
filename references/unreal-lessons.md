# Unreal lessons (UE 5.9, RTX 5050 8 GB)

## Rendering
- One GPU render at a time. 4K uses about 7.8 of 8 GB, so close other GPU programs with the user's agreement.
- A random "D3D device removed" at start-up happens now and then. Retry once before investigating.
- Launch each shot in its own `-game` process with Movie Render Queue arguments. In Git Bash set `MSYS_NO_PATHCONV=1`, or `/Game/...` paths get rewritten.
- Pack or delete raw 4K EXRs shot by shot. The disk fell to 2 GB once.
- Render whole shots, with warm-up frames, so TSR, fog and motion blur settle before the first used frame.
- Use the same temporal sample count for every version, or motion blur changes.
- Always look at 4K test frames. A look that is right in HD can break in 4K.

## Shadows and light
- Sunlight leaking onto the ground in tunnels or under bridges at 4K means virtual shadow map pages ran out. For that shot only, use a preset with `r.Shadow.Virtual.ResolutionLodBiasDirectional=1.5` and `r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving=1.5`.
- Turn off auto exposure. Set exposure per shot.

## Meshes and materials
- Check that car doors and tunnel linings face outward; inverted faces are invisible.
- Re-importing a mesh can make Unreal recompute normals and ruin bevels. Set normals to import and check.
- Import normal, roughness and mask textures as linear, not sRGB.
- Rock needs real displaced geometry or scans plus triplanar detail. A flat cliff with a texture always looks fake.

## Effects
- Explosions looked best as an own particle or volume simulation, rendered with the shot's camera and depth and composited over a clean Unreal plate.
- Re-running a random, multithreaded simulation changes the smoke shape. Fix the seed, or accept a small difference and say so.
- Order for a blast: flash, shock ring, fireball, dark smoke, debris with trails, water columns, falling spray. Sound arrives late by distance / 343 m/s.

## People
- Epic's optional MetaHuman hair, skin and clothing need the user's own Epic sign-in. Ask early.
- Hands on props: solve finger contact, then check for overlap in close-up. Eyes need moisture, a catch light and small movements.

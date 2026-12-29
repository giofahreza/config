# Style: 3d-roblox (blocky 3D)

Toy-like worlds of rounded blocks, rendered with `@remotion/three`. Original figures and objects; no Roblox assets, names or logos. Colours, narrator and lettering are in `../identity.md`.

## Drawing
- Everything is built from boxes, cylinders and spheres with soft bevels and matte colour.
- Sets have walls, windows with a view, floor pattern (tiles, planks, rug) and furniture built from several blocks each: a desk has a monitor, keyboard, mug and papers on it.
- One key light with soft shadows, plus lamps or screens that glow. Ground every figure and object with a shadow.

## Characters
- Blocky head, torso and limbs that rotate at shoulders, hips and neck; faces drawn on a canvas with several moods.
- Identity comes from skin, hair, clothes and accessory. Poses include sitting, walking, typing and pointing, not only standing and facing the camera.

- Professor IO is a blocky owl with every fixed feature from `../identity.md`: ear tufts, glasses, amber beak and feet, bow tie, waistcoat.

## Depth and camera
A real 3D camera: change height and angle between shots (eye level, high, over the shoulder, top-down). Put a near object or figure in the foreground.

## Technique
`@remotion/three` with GL `angle-egl`. Reuse the latest blocky kit under `explainer/` (`guy.tsx`, `engine.ts`, `props.tsx`) and add sets to it, recoloured from `kit/palette.ts`. Reuse the latest blocky Professor IO unchanged if there is one.

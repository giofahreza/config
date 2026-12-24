# Explainer style guide

Flat, warm, rounded 2D vector animation that tells a factual journey with a narrator.

## Format
- 16:9, 1920 × 1080, 30 fps. Keep text and faces 96 px from the edges.
- One narrator, no character dialogue, no lip sync.
- No burned-in captions; ship `subtitles.srt`. On-screen text is reserved for labels, numbers and key words. (For a 9:16 short, burn captions and keep the lower 20% clear.)

## Characters
- About 2.5 heads tall. Head: a wide rounded rectangle. Eyes: two small solid dots. Usually no nose or mouth.
- Body: a soft tapered shape. Arms and legs: thick rounded strokes of one width, bent with curves, so they never break at a joint. Hands and feet are simple blobs.
- One puppet component. Identity comes from props: hair shape, facial hair, skin tone, clothes, headgear, accessory.
- Emotion comes from body language: head tilt, arm pose, eyes (dots, closed arcs, "> <"), a sweat drop or thought bubble.
- Crowds and unnamed people are single-colour silhouettes of the same shape.
- Idle: slow breathing, an occasional blink, never frozen.

## Colour and shape
- Flat fills, no outlines. Depth comes from two or three tones of one hue and a soft ground shadow.
- A palette per chapter so place and era read instantly: warm sand for desert and timelines, olive and moss for wilderness, navy for night, brick and ochre for old cities, cool grey for labs and modern rooms, muted grey-brown for disaster. One saturated accent (red) for labels.
- A very light vignette.

## Layers and camera
- Three layers or more: far sky and shapes, mid ground with the action, near foliage or objects.
- Blur the near layer (4–12 px) and sometimes the far one, to focus the eye.
- The camera always moves a little: slow push-in, drift or pan; layers move at different speeds. A fast zoom or whip pan marks a big jump.

## Motion
- Ease in and out; small overshoot on things that pop in. Stagger groups by a few frames.
- Something changes every 2–4 s; a new composition about every 8 s.
- Objects enter and leave by sliding, growing or being carried, not by appearing.

## Visual devices
| Idea | Show it as |
|---|---|
| A huge quantity | Rows of tiny identical figures, camera pulling out until they become texture, a magnifier picking out a few |
| Deep time | A clock face squeezing the whole period into 12 hours, or a horizontal timeline with people standing on it |
| A date | A very large year behind the characters |
| A person, species, event | A small flat tag with a short leader line; a subtitle under it for detail |
| A term | Text typed on with a cursor, or giant letters standing inside the landscape |
| Spread or location | A flat world map with glowing dots and paths |
| Invisible things | Particles, a DNA ribbon, glowing orbits |
| Several parallel cases | Vertical split panels sliding in |
| Travel between eras | A portal or floating bubbles with the next scene inside, the guide drifting through |
| Catastrophe | Implied: a silhouette, a flash, a white or black hold, drifting debris. No gore. |

Above 500 repeated figures, draw them on a canvas.

## Transitions
Prefer a camera move that carries into the next shot, then a match on shape or a portal. Fade through black marks a chapter or a serious turn. A plain cut is fine inside a scene.

## Text
One rounded or clean bold sans from `@remotion/google-fonts`. White with a soft shadow, or white on a flat accent tag. At most about six words at once.

## Opening and closing
- Start inside a picture with the hook already speaking; no logo first.
- A 3–5 s title sting after the hook, on a solid accent colour.
- Return to the opening room or character near the end.
- End card with title, sources and credits, about 8 s (3 s for videos under 2 minutes).

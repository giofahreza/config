---
name: vid-instrumental-video
description: Build an animated 2D video (Remotion) for an instrumental piece, with scenes that show the theme of the music and move with its notes. Manual only.
argument-hint: <song folder, e.g. instrumental/7/1> [scene ideas, notes]
disable-model-invocation: true
---

# Video for an instrumental piece

**English only**, whatever language the request is in: the title on screen, `summary.md`, names in the code and the report.

The music is final: never change it here. Result: `<song>/<name>.mp4`, 1920x1080, 30 fps. Run straight through to the finished video.

`<song>` is one song of an album, `instrumental/<n>/<k>`, or an older single piece, `instrumental/5` or `6`. One video per song: an album folder given means its first song in `album.json` that has an MP3 and no MP4; say which.

The song folder needs `music.json` and an MP3 from `vid-instrumental-music`. No folder given: use the newest one that has both and no MP4, and say which. `instrumental/1` to `4` have no `music.json`: **stop** and say that it has to be composed anew with `/vid-instrumental-music`.

`V=~/.claude/skills/vid-instrumental-video/scripts/video.py`, run from the project root with `uv run -q $V ...`.

## 1. Start

`uv run -q $V start <song>` puts the starter in `video/`, with the newest MP3 and its data, and lists the sections with time and picture idea. Run it again after a new version of the music, then check every section name in `SCENES`.

## 2. Plan

Read the song's `summary.md` and, in an album, the album's too: the videos of one album share a look and a world, each with its own story. Write under `## Video` in the song's `summary.md`, in English, a table: section, place and light, what lives and happens there, what follows which instrument. The user's ideas win; otherwise choose, without asking.

- **One world, one small story.** The same place or journey through the whole video, changing with the music: time of day, weather, season, a boat that travels. Someone or something the viewer can follow (a cat at a window, a boat, a lantern) is in most scenes.
- **A new view for every section**, starting on its first beat: other distance, height or place, not the same picture in another colour. A section over 30 s gets a clear change inside it.
- **One colour mood per scene**: 5-7 colours, chosen together, dark against light so that the main thing stands out at the size of a phone.
- **The music is seen** in two or three things per scene, no more: lights or ripples on the notes of the lead (`recent`, `hit`), leaning and rocking in time (`sway`), glow, wind or crowd growing with `energy`. Calm music moves softly: no flashing, shaking or pulsing of the whole picture. No equaliser bars unless asked for.

## 3. Build

Edit only `<song>/video/src/`. `camera.tsx` has the camera and its layers, `Video.tsx` the scene changes, title and fades: replace the starter scene `Lake` and list the scenes in `SCENES`. `music.ts` has everything about time; `nature.tsx` has sky, clouds, hills, trees, houses, grass, water, rain, snow, leaves, fireflies, mist and light. Draw what else the theme needs in files of its own, in the same soft look without outlines; one file per scene when there are more than three.

- At least five depths per scene (`Layer`): sky, far, middle, main, close to the lens. The camera moves slowly all the time.
- The main thing is drawn with care: its real parts and proportions, light side and dark side, a shadow or reflection where it stands. Large plain shapes get texture, light or detail.
- What stands on a hill gets its height from `hillY`. What stands or hangs is in the same `<g>` as what carries it.
- People and animals: read `~/.claude/skills/vid-explainer-do/references/living-things.md` first; small, from behind or resting is easiest to do well. Its `kit/gait.ts` (walking) is in `templates/kit/`; copy it into `src/`. The cast of `templates/` only when the user asks for it.
- Every movement comes from `t`; chance only from `rnd`. No `Math.random`, no CSS animation, no blur over the whole page.
- No words besides the title. It stands around y 250 for the first 6-9 seconds: keep clouds and peaks of the first scene away from there.
- The watermark (the artist's logo, top right, about x 1670-1865, y 45-105) is put on every video by `Root.tsx`; do not edit or cover it, and keep faces, lamps and other main things away from there.
- `Film` darkens the corners: `dark={0.1}` in daylight.

## 4. Check, then render

1. `uv run -q $V sheet <song> <scratch folder>`: pictures early, in the middle and late in every section. Look at the sheets, then at full-size frames of every scene. Fix: hard edges of layers inside the picture, floating or cut-off things, wrong sizes to one another, empty halves, a main thing that does not stand out, two sections that look the same.
2. Moving things: render about 12 consecutive frames of each (`npx remotion render src/index.ts video <scratch>/x.mp4 --frames=A-B`), as a strip.
3. Give full-size frames of every scene to a new subagent without history. Ask what each shows, what mood it has, and what looks wrong, empty or ugly. Fix real faults.
4. `uv run -q $V render <song>` in the background: a three-minute video takes several minutes. It never overwrites an MP4 and ends with measurements; look into every `CHECK`.
5. Do not skip, the measurements do not see such faults: from the MP4, a frame in each scene and several just after notes that something reacts to. Is every ripple on water, every light at its lamp, the watermark readable in every scene? Fix and render again.

## 5. Report

In simple English: the path of the MP4, scenes with their times, what follows which instrument, weak spots, and that you cannot hear it: ask whether the picture suits the music. Upload only when asked.

---
name: vid-explainer-do
description: Build a complete narrated animated explainer video (2D or blocky 3D), with music and sound effects, in Remotion from an explainer folder. Manual only.
argument-hint: <explainer-folder, e.g. ./explainer/1> [extra notes]
disable-model-invocation: true
---

Create the video for the explainer folder in $ARGUMENTS. Its markdown is the spec.

**Done means a finished `<folder>/out/final.mp4`:** every chapter, title sting and end card, with narration, music and sound effects, plus `subtitles.srt`. Run straight through: do not stop for approval of the voice, narration, look or a sample. The user reviews the final video. A silent, partial or music-less render is not a result. Stop only for a failure, a missing summary, or a change the markdown does not allow.

**`Format: short` in the summary:** read `references/short-loop.md` with the Read tool; it overrides this file, `references/scene.md` and the style file (no title sting or end card, portrait, loop, its own mastering and seam check).

No folder given: use the only folder under `explainer/`; if there are several, ask which.

## 1. Read everything first

Read in full every `*.md` in the folder, `explainer/defaults.md` if it exists, and from this skill `references/identity.md` (with its two pictures), `references/scene.md` and `references/styles/<style>.md`. `<style>` is the summary's `Style:` line; without one, the style of the folder's existing project, else `2d`. A style with no file there: stop, list the files, and ask. Precedence: folder, then project defaults, then these guides. A summary approved with another guide than Professor IO keeps that guide and its palette; say so in the checklist. Before any other action, reply with a short checklist: style, size, fps, length, chapters, sets, characters, visual devices, audio, and forbidden items.

No `summary.md`: stop and point to `vid-explainer-draft`. A `summary.md` that says only `onprogress` is a draft still being written: treat it as missing and stop.

## 2. Audio and timing before art

Invoke the child skills with the Skill tool, passing the folder. Resume from what exists, and continue as soon as each returns.

1. **No clips:** `vid-explainer-child-audio` picks the voice if none is recorded, then generates and word-checks the clips.
2. **Clips, no `production.md`:** `vid-explainer-child-breakdown` writes the storyboard and `tts/work/timing.json`, and builds `narration.mp3`.
3. **`production.md` exists:** `vid-explainer-child-audio` makes only missing clips and rebuilds the stem. If any clip changed, run `vid-explainer-child-breakdown` again.

A child that reports failure stops the whole task: no build, render or upload.

## 3. Build the project

Invoke `remotion-create` with `<folder>/remotion` as the location (skip if the project exists), then follow `remotion-markup`. Keep Studio open. Put the narration in `public/audio/`.

Structure:
- **Style `2d`:** the project's `templates/` holds the kit and the characters; read `templates/README.md` in full. Copy `templates/kit/`, `templates/rig/` and `templates/props/` into `src/`, and each character the video uses into `src/characters/` (`.tsx` and `.json` only). Do not redraw or edit them in the project: new props, sets and effects go in files of their own. A fault in them is reported, not patched. No `templates/`: stop and say so.
- **Other styles:** `kit/` holds `palette.ts` copied from `references/identity/`, Professor IO, puppet, props, labels, camera and transition components. Copy and extend the kit of an earlier explainer in `explainer/` **of the same style**; the style file says which.
- `audit.mjs`, in style `2d`: from `templates/`, with an `Audit` composition as `templates/README.md` shows.
- `kit/mouth.ts`: made by `python3 <skill dir>/scripts/mouth.py <folder>`, again after any change of the narration. It drives Professor IO's beak (`loud`).
- `sets/`: one component per set in `production.md`, as `scene.md` defines it.
- `scenes/S01.tsx`, one per chapter, placed by the frames in `production.md`.
- `timing.ts`: cue frames generated from the audio config. Animations key off cue IDs, not hand-typed seconds.

Before drawing any body, hand, paw or animal, or anything held or worn, read `references/living-things.md`.

All art is original, built in code the way the style file says. An image, model or font from outside needs a licence checked on its source page. No real logos, and no copy of any existing channel's characters or branding.

## 4. Build every chapter

Build the kit, then every set, then the chapters one at a time, then the end card. Look at a still of each set before animating in it. Check stills of each chapter and fix what is wrong before starting the next. Register one composition, `Video`, covering the whole `durationInFrames` and playing `narration.mp3`, `music.mp3` and `sfx.mp3` from frame 0 with `<Audio>` from `@remotion/media`.

## 5. Music and effects

Required, not optional. Write `<folder>/sound.json`: one mood per chapter from the Music section of `production.md`, and one entry for every effect in its shot table, at the frame where the action is seen (take it from the scene code, not the shot start). Then:

```
uv run --with numpy python <skill dir>/scripts/make_sound.py \
  --timing <folder>/tts/work/timing.json --spec <folder>/sound.json \
  --narration <folder>/tts/out/narration.mp3 --out <folder>/remotion/public/audio
```

The script's header gives both file formats and its errors name the known effects. An action that needs a missing effect gets a new function in the script's `SFX` table. It sets the music level under the voice; do not add volume changes in Remotion.

## 6. Render and master

```
npx remotion render Video ../out/render.mp4                       # in <folder>/remotion
ffmpeg -i out/render.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k out/final.mp4   # in <folder>
```

## 7. Verify before reporting

- A still of **every shot**, checked against its row in the shot table and the contents table in `scene.md`: count the set objects, characters and layers. A shot that falls short is fixed, not reported as done. A bare wall or floor filling half the frame fails.
- **Anatomy and contact.** Small contact sheets hide these faults, and you do not see your own. In `2d`:
  1. `node audit.mjs <scratch dir>` exits 0. A fault it reports is real until a close-up proves otherwise. It sees only marked parts: every creature, attached part, held thing and foot drawn new carries its mark.
  2. Give its close-up sheets to a **new subagent** that gets no scripts, no history and no hint of what you fixed. Ask it to count and trace what is drawn, not to assume it is normal, and to list every part that is misplaced, missing, doubled, detached or in the wrong order, joints that bend the wrong way, hands at impossible angles, things not held, feet that float or sink.
  3. Look at each finding enlarged, fix the real ones, and run both again on those shots. Report what remains.

  Other styles: skip 1 and render the close-ups yourself, each figure at least 500 px high.
- No text cut off or overlapping.
- Consecutive frames of walks, arm moves, camera moves and transitions. A good still does not prove good motion.
- No shot holds completely still for over 2 s.
- On-screen numbers and names match the claim table.
- Identity: `kit/palette.ts` is identical to `references/identity/palette.ts`, and `grep -rnE "#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(" src --include="*.ts" --include="*.tsx" | grep -vE "kit/palette.ts|src/(rig|characters)/"` finds no colour. In `2d`, `diff -r` of `src/kit`, `src/rig`, `src/props` and `src/characters` against `templates/` shows only files that are missing on one side, never a changed one. Professor IO's beak is driven by `loud` in every shot where he faces the viewer while a line is spoken: compare stills on a loud and a silent frame. Professor IO looks the same in every shot as in his picture, is in a quarter to a third of the shots, and stands out from the background in each.
- Lint and typecheck.
- `out/final.mp4`: `ffprobe` shows video and audio and the expected duration; `ffmpeg -i out/final.mp4 -vn -af ebur128=peak=true -f null -` reads -14 ±1 LUFS. `music.mp3` and `sfx.mp3` are not silent (`volumedetect`).
- Export `subtitles.srt` from the captions and cue times.

Report the path to `final.mp4`, each checklist item as done or not done, every deviation from the markdown, the choices made for the user (voice, look), and what you could not verify (you cannot hear the audio).

Stay inside the explainer folder. If the markdown cannot be followed, do the closest thing and list it as a deviation; ask first only if it would change a narrated claim or wording.

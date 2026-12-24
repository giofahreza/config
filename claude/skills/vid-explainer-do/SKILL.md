---
name: vid-explainer-do
description: Build a complete narrated 2D animated explainer video, with music and sound effects, in Remotion from an explainer folder. Manual only.
argument-hint: <explainer-folder, e.g. ./explainer/1> [extra notes]
disable-model-invocation: true
---

Create the video for the explainer folder in $ARGUMENTS. Its markdown is the spec.

**Done means a finished `<folder>/out/final.mp4`:** every chapter, title sting and end card, with narration, music and sound effects, plus `subtitles.srt`. Run straight through: do not stop for approval of the voice, narration, look or a sample. The user reviews the final video. A silent, partial or music-less render is not a result. Stop only for a failure, a missing summary, or a change the markdown does not allow.

**`Format: short` in the summary:** read `references/short-loop.md` with the Read tool; it overrides this file and `references/style.md` (no title sting or end card, portrait, loop, its own mastering and seam check).

No folder given: use the only folder under `explainer/`; if there are several, ask which.

## 1. Read everything first

Read in full every `*.md` in the folder, `explainer/defaults.md` if it exists, and `references/style.md` from this skill. Precedence: folder, then project defaults, then the style guide. Before any other action, reply with a short checklist: size, fps, length, chapters, characters, visual devices, audio, and forbidden items.

No `summary.md`: stop and point to `vid-explainer-draft`.

## 2. Audio and timing before art

Invoke the child skills with the Skill tool, passing the folder. Resume from what exists, and continue as soon as each returns.

1. **No clips:** `vid-explainer-child-audio` picks the voice if none is recorded, then generates and word-checks the clips.
2. **Clips, no `production.md`:** `vid-explainer-child-breakdown` writes the storyboard and `tts/work/timing.json`, and builds `narration.mp3`.
3. **`production.md` exists:** `vid-explainer-child-audio` makes only missing clips and rebuilds the stem. If any clip changed, run `vid-explainer-child-breakdown` again.

A child that reports failure stops the whole task: no build, render or upload.

## 3. Build the project

Invoke `remotion-create` with `<folder>/remotion` as the location (skip if the project exists), then follow `remotion-markup`. Keep Studio open. Put the narration in `public/audio/`.

Structure:
- `kit/`: puppet, props, backgrounds, labels, camera and transition components. If an earlier explainer in `explainer/` has a kit, copy and extend it so the videos look like one series.
- `scenes/S01.tsx`, one per chapter, placed by the frames in `production.md`.
- `timing.ts`: cue frames generated from the audio config. Animations key off cue IDs, not hand-typed seconds.

All art is original SVG drawn in code. An image or font from outside needs a licence checked on its source page. No real logos, and no copy of any existing channel's characters or branding.

## 4. Build every chapter

Build the kit, then the chapters one at a time, then the end card. Check stills of each chapter and fix what is wrong before starting the next. Register one composition, `Video`, covering the whole `durationInFrames` and playing `narration.mp3`, `music.mp3` and `sfx.mp3` from frame 0 with `<Audio>` from `@remotion/media`.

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

- Stills at every chapter boundary and visual device; no text cut off or overlapping, no empty or half-empty screen.
- Consecutive frames of walks, arm moves, camera moves and transitions. A good still does not prove good motion.
- No shot holds completely still for over 2 s.
- On-screen numbers and names match the claim table.
- Lint and typecheck.
- `out/final.mp4`: `ffprobe` shows video and audio and the expected duration; `ffmpeg -i out/final.mp4 -vn -af ebur128=peak=true -f null -` reads -14 ±1 LUFS. `music.mp3` and `sfx.mp3` are not silent (`volumedetect`).
- Export `subtitles.srt` from the captions and cue times.

Report the path to `final.mp4`, each checklist item as done or not done, every deviation from the markdown, the choices made for the user (voice, look), and what you could not verify (you cannot hear the audio).

Stay inside the explainer folder. If the markdown cannot be followed, do the closest thing and list it as a deviation; ask first only if it would change a narrated claim or wording.

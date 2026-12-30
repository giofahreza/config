# Short format: portrait, seamless loop

Applies when `summary.md` says `Format: short`. Every short loops; there is no short without a loop. These rules override the other `vid-explainer-*` files, `scene.md` and the style files where they differ.

A loop is seamless when a viewer cannot tell where the video restarted, in words, voice, picture, music and effects.

## Format

9:16, 1080 × 1920, 30 fps. Propose 45 s (offer 30, 45, 60; at most 180). Captions burned in from the line captions, at most two rows, above the lower 20%. Keep the top 10% and right edge clear of anything important.

## Script (draft)

- Shape: hook, two to four short beats, answer, bridge (the structure and opening still vary, from `variety.py`; ending is `loop-bridge`, sign-off `none`). No greeting, chapter callback, open ending, thanks, title sting or end card.
- The last line is the **bridge**: an unfinished phrase ending in a comma, whose next words are `n001`. The answer comes just before it.
- `n001` must work twice: as a cold opening, and as the end of the bridge sentence.
- Vary the bridge between videos ("Makanya,", "Itu sebabnya,", "Dan semua itu dimulai karena", a question's lead-in). Do not reuse the previous short's.
- Word count, replacing the formula in `SKILL.md`: `(seconds − 0.6 × sentences) × 2`, within 10%. The bridge and `n001` are one sentence.
- One chapter is enough; `S01`, `S02`… mark music moods only.
- Read the script twice in a row, aloud in your head, before showing it. Give the fresh-reader subagent the script twice in a row and ask whether it noticed where it restarted.
- A topic that cannot loop naturally: say so and propose another opening or ending. Never drop the loop.
- In the approval message show the seam as one sentence: bridge + `n001`.

## Seam voice (audio)

The bridge and `n001` are cut from one take, so the bridge sounds unfinished and `n001` sounds like its continuation.

1. Run `generate` for all lines as usual.
2. Write `<folder>/tts/seam/config.json`: the narrator speaker and one line, id `seam`, `text` = bridge + space + `n001` text, with `n001`'s delivery note. Run `qwen_tts.py generate --config` it `--work <folder>/tts/seam`.
3. `python3 "${CLAUDE_SKILL_DIR}/../vid-explainer-child-audio/scripts/split_seam.py" <folder>/tts/seam/raw/seam.wav --bridge "<bridge>" --first "<n001 text>" --head <folder>/tts/work/raw/n001.wav --tail <folder>/tts/work/raw/<bridge id>.wav`
4. Run `preview`.

Any later `generate` of `n001` or the bridge overwrites the cut: repeat steps 2–4.

## Timing (breakdown)

- `n001` starts at `0`. `duration_s` is the bridge's `window_end`, rounded up to a whole frame. Nothing follows: no sting, hold or end card.
- The last shot leads into the first shot's composition.
- Set `"loop": true` in `timing.json`.

## Picture (build)

- Lay scenes out for portrait; reuse puppets and props from earlier kits of the same style, not their 16:9 layouts.
- The last frame is the frame just before frame 0: same composition, pose, palette and camera, with idle motion, camera drift and particles continuing without a jump. Drive anything periodic with a whole number of cycles over `durationInFrames`.
- No fade in or out, no black or white frame at either end.
- Leave the summary's title sting and end card lines as `none`. Sources and credits go in `<folder>/out/description.txt` for the upload, not on screen.

## Sound and master

- `make_sound.py` reads `"loop": true`: music and effects that run past the end continue at the start.
- The last chapter's mood uses the first chapter's `root`, `bpm` and `minor`.
- Master with one constant gain, never one-pass `loudnorm` (it rides the level at both ends). Measure integrated loudness of `out/render.mp4` with `ebur128`, then:
  `ffmpeg -i out/render.mp4 -c:v copy -af "volume=<-14 minus measured>dB,alimiter=limit=0.84:level=disabled" -ar 48000 -c:a aac -b:a 192k out/final.mp4`

## Seam check (required before reporting)

- `ffmpeg -stream_loop 1 -i out/final.mp4 -c copy out/loop-check.mp4`. Extract the frames from 1 s before to 1 s after the restart and look: no jump, flash or change of pose.
- Compare the narration's level in the bridge and in `n001` (`volumedetect` on each span of the stem); over 3 dB apart, fix with that line's `af`.
- Report the two files and ask the user to listen across the restart; you cannot hear it.

---
name: vid-story-child-breakdown
description: Child of vid-story-do. After the audio clips exist, writes the story's production.md (cue times from real clip lengths, shot timeline, new assets). Called by vid-story-do; run directly only to redo the timing.
argument-hint: <story folder or summary.md path>
---

# Story breakdown

Write one file, `<story-folder>/production.md`, and add the cue times to the audio config. Do not generate audio, download assets, build a project or render.

## Inputs

Read in full: `summary.md`, `story/defaults.md`, an existing `production.md`, and `<story-folder>/tts/work/durations.json` with `tts/qwen-tts.config.json`.

- No `durations.json`, or its line IDs do not match the summary, or each line's `caption` (else `text`) does not match the summary's words: stop and ask the user to run `vid-story-child-audio` first. Never estimate clip lengths. A story with no spoken lines needs no audio.
- Ask whether the listening test was done. Record the answer; if a listener misread the story, stop and fix the dialogue with `vid-story-draft` first.

## Timing

- `start` is the cue second. `window_end = start + clip length + 0.3`. The next `start` is at or after that `window_end`.
- Inside an exchange leave 0.2–0.8 s. A longer gap is a named beat from the summary (reveal, held look, action). Open each scene on its first line within about 1 s and end about 2 s after the last line.
- The runtime is what the lines and beats need. More than 5% away from the target: report it and ask. Never cut or reword a line, speed a clip, or pad a gap to hit a number.
- Write `duration_s`, `start` and `window_end` into the config. Change nothing else in it.

## production.md

Do not repeat line text or anything already in `summary.md` or `story/defaults.md`; refer to it by ID.

1. **Header:** `duration_s`, frame count, spoken share, longest silence, listening-test result.
2. **Cues:** `id | start | window_end | shot`.
3. **Shots:** `shot | start frame | end frame (exclusive) | framing and camera | action and prop state | cues / screen text`. Contiguous from 0 to `duration_s × fps`. Describe entrances, gestures, light changes and sound effects where they happen. Put only what the summary or asset table names into a shot.
4. **Assets:** only what `story/defaults.md` does not cover: `name | shots | brief, or source URL | licence | status`. Verify an external source and licence on the official page; otherwise mark it `BLOCKED — verification/source needed`. Never call something licensed or available without evidence.

## Check and report

Run `python3 "${CLAUDE_SKILL_DIR}/../vid-story-child-audio/scripts/qwen_tts.py" build --config <story-folder>/tts/qwen-tts.config.json --work <story-folder>/tts/work --out <story-folder>/tts/out`; it must pass with no line sped up. Check by script that shot frames are contiguous and each cue starts inside its shot.

Report the path, runtime, spoken share, longest silence, blocked assets, and that the build in `vid-story-do` is next.

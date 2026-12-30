---
name: vid-explainer-child-breakdown
description: Child of vid-explainer-do. After narration clips exist, writes an explainer's production.md (cue times from real clip lengths, chapter and shot storyboard, asset list). Run directly only to redo the timing.
argument-hint: <explainer folder or summary.md path>
---

# Explainer breakdown

Write `<folder>/production.md`, add cue times to the audio config, and build the narration stem. No art, project or render.

## Inputs

Read `summary.md`, `explainer/defaults.md` if present, `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/scene.md` and `identity.md` beside it, `tts/qwen-tts.config.json` and `tts/work/durations.json`. If durations are missing, or the line IDs or each line's `caption` (else `text`) do not match the summary, stop and ask for `vid-explainer-child-audio`. Never estimate clip lengths.

## Timing

Summary says `Format: short`: read `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/short-loop.md`; its **Timing** section overrides the rules below.

Compute with a script, not by hand.

- `window_end = start + clip length + 0.3`; the next `start` is at or after it.
- Gap between sentences inside a chapter: 0–0.5 s after `window_end`. Between chapters: 0.8–1.5 s. A held visual beat or the title sting is a named gap of 2–5 s, placed where the summary puts it.
- First line starts within 1 s. Allow the summary's end card after the last line.
- Runtime follows the clips. More than 10% from the target: report it and continue; ask only if this skill was run directly. Never cut words or speed clips.
- Write `duration_s`, `start` and `window_end` into the config and change nothing else.

## production.md

Refer to lines by ID; do not repeat their text.

1. **Header:** `duration_s`, frame count, spoken share, chapter start times.
2. **Cues:** `id | start | window_end | shot`.
3. **Sets:** `set | place | foreground | middle | background and view | objects (8 or more, named) | light | shots`.
4. **Shots:** `shot | start frame | end frame (exclusive) | type | set | characters and what each does | camera | visual device and on-screen text | transition out | sfx`. `type` is Place, Crowd place, Close-up or Insert from `scene.md`, and the row meets that type's contents. Name Professor IO in every shot he is in, with his action; he is in a quarter to a third of them. Contiguous from 0. Most shots last 3–6 s; a longer one needs a named reframing or change inside it every 2–4 s.
5. **Kit:** every character (with outfit or clothes), prop and effect, with the shots that use it. Reuse across chapters. In style `2d`, characters and their actions come from `templates/README.md`; an action it does not list is marked as new work.
6. **Music:** mood and tempo per chapter.

Also write `<folder>/tts/work/timing.json`: `{"fps": 30, "durationInFrames": n, "chapters": {"S01": startFrame}, "shots": {id: [start, end]}, "cues": {"n001": frame}}`. The scenes and the sound script read it.

## Check and report

Run `python3 "${CLAUDE_SKILL_DIR}/../vid-story-child-audio/scripts/qwen_tts.py" build --config <folder>/tts/qwen-tts.config.json --work <folder>/tts/work --out <folder>/tts/out`; it must pass, and its output must show no `sped up` note. Check by script that shot frames are contiguous and each cue starts inside its shot.

Report the path, runtime, spoken share, shot count and kit size.

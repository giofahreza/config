---
name: vid-story-child-audio
description: Child of vid-story-do. Generates a story's narration and character dialogue with Qwen Audio through the IO Gateway and builds the audio stems. Called by vid-story-do; run directly only to redo voices or diagnose a failed gateway key, voice, cue timing or clip.
argument-hint: <story-folder, e.g. ./story/1>
---

# Story audio (Qwen Audio through IO Gateway)

Voices the story's spoken lines before anything is timed, then (once cue times exist) builds `narration.mp3` and `dialogue.mp3`, each exactly as long as the video. The story's markdown is the spec: this skill voices it and never rewrites it.

**If any step fails, STOP the whole task.** Violating the letter of this rule is violating its spirit.

## Stop rule

A step fails when a command exits non-zero (the script prints `AUDIO FAILED: <reason>`), when `IOGW_BASE_URL` or `IOGW_API_KEY` is missing, or when a needed line, voice, or (for `build`) cue time is missing. Then:

1. Do no further work: no asset download, no Remotion build, no render, no upload.
2. Report the failing command, its `AUDIO FAILED` line, and what files already exist.
3. Ask the user how to proceed, and wait.

| Rationalization | Reality |
|---|---|
| "Use Edge, gTTS, VoxCPM2 or espeak so the video still has voices" | The user chose Qwen. Another engine is a deviation they must approve. |
| "Render without audio now, add it later" | A silent video is not the deliverable. Stop. |
| "Reuse the stems from an earlier run or another story" | They do not match this script. |
| "Shorten or reword the line so it fits" | The md is the spec. Ask first. |
| "Try another model or voice until one works" | The script already retries transient errors. A different model or voice is the user's decision. |
| "Only one of the lines failed" | Missing or broken lines make a broken video. |
| "Skip or edit the failing line in the config" | Same as above. |

## Steps

1. **Gateway settings.** `IOGW_BASE_URL` and `IOGW_API_KEY` must be in the environment of this session. If either is missing, stop and ask the user to make it available in the shell that launched Claude Code. If they are empty here, they may be set only in interactive zsh: check lengths with `zsh -ic 'echo ${#IOGW_API_KEY} ${#IOGW_BASE_URL}'` and run the script inside `zsh -ic`. Never ask for the key in chat, print it, or write it to any file. The base URL selects the gateway; the gateway uses its configured Qwen Token Plan account and provider credential.
2. **Config.** Read `references/qwen-cloud.md`, then write `<story-folder>/tts/qwen-tts.config.json` in the shape of `references/config-example.json`: one entry per spoken line (same `id`, verbatim text) and a speaker per role. Text comes from `summary.md`; follow **Voices and delivery** below. Leave out `duration_s`, `start` and `window_end` until they exist (`production.md`, or `av-script.md` in older stories). If the md lacks a line's text, stop and ask.
3. **Generate.** `python3 ~/.claude/skills/vid-story-child-audio/scripts/qwen_tts.py generate --config <story-folder>/tts/qwen-tts.config.json --work <story-folder>/tts/work`. If a speaker uses the `realtime` engine, run it with `~/.local/share/qwen-tts/venv/bin/python` instead of `python3`; that Python has `websockets`. Skip lines whose clip already exists and whose text and voice are unchanged (`--only` picks the rest).
4. **No cue times yet: preview.** Same command with `preview` instead of `generate`. It writes `tts/work/preview.mp3` and `durations.json`. Ask the user to play the preview once to someone who does not know the story and report the retelling (the questions are in `summary.md`). Stop there; `vid-story-child-breakdown` sets the times after the listening test.
5. **Cue times present: build.** Same command with `build --out <story-folder>/tts/out`. It exits non-zero if any line overruns its window, and leaves `--out` untouched unless every line fits.
6. **Report.** Give the preview or stem paths and the per-line table. Say whether you checked the spoken words by ear or with speech recognition, and which voices are shared between characters.

The caller copies `narration.mp3` and `dialogue.mp3` into the Remotion project's `public/audio/`. The config is a durable story file. Keep `tts/work/raw/`: the cue times are measured from those clips, and regenerating can change their lengths.

## Voices and delivery

A generic instruction on a voice picked only by age sounds flat.

- **Voice:** match age *and* listed mood to the character, using the project's `qwen-voices.md` when there is one (a cheerful child is not a "melancholic" voice; an everyday teenager is not a "horror" voice).
- **Speaker `instruction`:** ask for a native speaker's accent and intonation in the dialogue language, everyday speech, verbatim, plus who the speaker is.
- **Every line gets `instruction_extra`** from the summary's delivery table: the situation, emotion, pace and the word to stress. If the summary has no table, write one into it first.
- **Level:** every clip is loudness-normalised to the same level. Give whispers, shouts and muffled or distant lines an `af` (`volume=-6dB`, `volume=1dB`, `,lowpass=f=1800`).
- **Odd lengths:** compare each clip with `words ÷ 2.4` seconds. Much longer usually means long silences (check with ffmpeg `silencedetect`; "..." and requests for "clear pauses" cause them); shorten them in the raw clip, keeping the original, and report it. A clip under 0.7 s may be cut off; report it.
- **Mood of the voice beats the direction.** Directions alone barely change the emotion. A strongly emotional line (terror, crying, screaming) gets its own speaker entry for that character (`bimo_lemari`) with a voice whose listed mood is that emotion; check it still sounds like the same person.
- **Audition those lines first.** Before the full run, generate two or three variants of each strong-emotion line into `tts/test/<letter>/`, with `preview`, and let the user pick by ear. Change one thing per variant. Never claim how a clip sounds; you cannot hear it.
- **Sounds in the text:** sobs and stammers ("M-Mbak… hiks…") carried fear better than directions. Put them in `text`, keep the approved words in `caption`, and ask the user before using them, since the spoken words change. Stretched letters ("kakakkk") and lowering pitch with filters sounded worse when tried.
- **Fear is not high-pitched.** Only a scream is; direct fear as low, breathy and slow.
- **After regenerating any clip, run `preview` again** before timing or building, or the old lengths are used.
- **Redoing voices after a video exists:** first keep the old `tts/` and MP4 under new names so the user can compare.

## Common mistakes

- Putting the gateway URL or key in the story config; putting the key in a shell history line.
- Re-running only `build` after a `generate` failure. Fix the cause and run `generate` again (`--only n1,s2` redoes those lines).
- Treating exit code 0 as proof the speech is right. The script checks length and timing, not words.

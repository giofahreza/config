---
name: story-audio
description: Use when a story video needs its narration and character dialogue generated with Qwen Audio through the IO Gateway, including when story-video reaches its audio step or when a gateway key, voice, cue timing or generated clip fails.
argument-hint: <story-folder, e.g. ./story/1>
---

# Story audio (Qwen Audio through IO Gateway)

Voices the story's spoken lines at their cue times and produces `narration.mp3` and `dialogue.mp3`, each exactly as long as the video. The story's markdown is the spec: this skill voices it and never rewrites it.

**If any step fails, STOP the whole task.** Violating the letter of this rule is violating its spirit.

## Stop rule

A step fails when a command exits non-zero (the script prints `AUDIO FAILED: <reason>`), when `IOGW_BASE_URL` or `IOGW_API_KEY` is missing, or when a needed script, voice or cue is missing from the md. Then:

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

1. **Gateway settings.** `IOGW_BASE_URL` and `IOGW_API_KEY` must be in the environment of this session. If either is missing, stop and ask the user to make it available in the shell that launched Claude Code. Never ask for the key in chat, print it, or write it to any file. The base URL selects the gateway; the gateway uses its configured Qwen Token Plan account and provider credential.
2. **Config.** Read `references/qwen-cloud.md`, then write `<story-folder>/tts/qwen-tts.config.json` from `references/config-example.json`: one entry per spoken line (verbatim text, `start` cue, `window_end`), a speaker per role, `duration_s` = video length. If the md lacks a line's text or cue time, stop and ask.
3. **Generate.** `python3 ~/.claude/skills/story-audio/scripts/qwen_tts.py generate --config <story-folder>/tts/qwen-tts.config.json --work <story-folder>/tts/work`. If a speaker uses the `realtime` engine, run it with `~/.local/share/qwen-tts/venv/bin/python` instead of `python3`; that Python has `websockets`.
4. **Build.** Same command with `build --out <story-folder>/tts/out` instead of `generate`. It exits non-zero if any line overruns its window, and leaves `--out` untouched unless every line fits.
5. **Report.** Give the stems' paths and the per-line table from the build output. Say whether you checked the spoken words by ear or with speech recognition, and which voices are shared between characters.

The caller copies `narration.mp3` and `dialogue.mp3` into the Remotion project's `public/audio/`. The config is a durable story file; `tts/work/` holds disposable clips.

## Common mistakes

- Putting the gateway URL or key in the story config; putting the key in a shell history line.
- Re-running only `build` after a `generate` failure. Fix the cause and run `generate` again (`--only n1,s2` redoes those lines).
- Treating exit code 0 as proof the speech is right. The script checks length and timing, not words.

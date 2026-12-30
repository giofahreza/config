---
name: vid-explainer-child-audio
description: Child of vid-explainer-do. Generates an explainer's narration with Qwen Audio through the IO Gateway and builds the narration stem. Run directly only to redo voice lines or diagnose an audio failure.
argument-hint: <explainer-folder, e.g. ./explainer/1>
---

# Explainer narration

Voices `summary.md` without rewriting it.

**Shared engine.** Read `${CLAUDE_SKILL_DIR}/../vid-story-child-audio/SKILL.md` and its `references/qwen-cloud.md` with the Read tool. Its stop rule, gateway settings and script apply here unchanged. Its story-specific voice casting, emotion variants, listening-test retelling and next-skill names do not.

## Config

Write `<folder>/tts/qwen-tts.config.json` in the shape of `references/config-example.json`: one speaker named `narrator` (the script then writes `narration.mp3`), one entry per `nNNN` line. `text` is the spoken form; add `caption` when the summary gives one. Leave out `duration_s`, `start` and `window_end` until `production.md` exists. Put each delivery note in `instruction_extra`.

## Choose the voice once

Use the `tts` engine: it reads verbatim and gives the same result for the same input. Before the full run, make the hook with two or three fitting voices (from the project's `qwen-voices.md` if present; warm, curious, energetic adult), one folder each: write `tts/test/<letter>/config.json` containing only the hook lines with that voice, run `generate` and `preview` with `--config` that file and `--work` that folder, and let the user pick by ear. Reuse the voice of an earlier explainer if there is one.

**Called by `vid-explainer-do`:** do not audition or wait. Use the voice in the summary; else the earlier explainer's; else `longanlufeng`. Record it in the summary's Voice line, check the words, and return. Run the audition above only when the user runs this skill directly to choose a voice.

## Short format

Summary says `Format: short`: follow **Seam voice** in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/short-loop.md` after `generate`.

## Generate, check, build

```
S="${CLAUDE_SKILL_DIR}/../vid-story-child-audio/scripts/qwen_tts.py"
python3 $S generate --config <folder>/tts/qwen-tts.config.json --work <folder>/tts/work
python3 $S preview  --config <folder>/tts/qwen-tts.config.json --work <folder>/tts/work
python3 $S build    --config <folder>/tts/qwen-tts.config.json --work <folder>/tts/work --out <folder>/tts/out   # after cue times
```

`generate` re-renders every line it is given and clip lengths can change. If clips already exist, pass only the missing or changed ones (`generate --only n004,n017`); with none, skip `generate`. After regenerating any clip, run `preview` again, and if `production.md` exists, rerun `vid-explainer-child-breakdown` before `build`.

`build` speeds up an overlong line and still exits 0. A `sped up` note in its output means the timing is stale: rerun the breakdown.

After generating, check for wrong words, especially names, numbers, foreign terms and switches of language: use speech recognition if available, otherwise list the risky lines for the user to hear. Fix a misreading by respelling in `text` and keeping the correct form in `caption`. Changing the wording itself needs approval and an updated `summary.md`.

Report the file paths, total spoken time, and how the words were checked.

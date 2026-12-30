---
name: vid-tutorial-child-audio
description: Child of vid-tutorial-do. Generates a tutorial's narration with Qwen Audio through the IO Gateway and checks the words. Run directly only to redo voice lines or diagnose an audio failure.
argument-hint: <tutorial-folder, e.g. ./tutorial/1>
---

# Tutorial narration

Voices `summary.md` without rewriting it.

**Shared engine.** Read `${CLAUDE_SKILL_DIR}/../vid-story-child-audio/SKILL.md` and its `references/qwen-cloud.md` with the Read tool. Its stop rule and gateway settings apply here unchanged; the commands below replace its commands. Its story-specific casting, variants and next-skill names do not apply.

## Lines

No `<folder>/tutorial.json`: run `bash "${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/new.sh" <folder>` first. Copy every line of the summary into its `lines`: `id`, `shot` (lower-case short name, the same for consecutive lines of one shot), `gap`, `say` (the spoken form), `caption` when the summary has one, `note` (the tone). Remove the example's lines. Leave `edit`, `music` and `sfx` for the breakdown. Voice: the summary's; else keep `longanlufeng` and its note, the channel's voice.

## Generate and check

```
"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" voice <folder>
```

It makes only lines that are new or changed, and prints for each what was written and what speech recognition heard. Compare them: names, numbers, foreign words, invented or missing words. Recognition spells some words its own way ("SAM" for SUM), so judge by sound. Fix a misreading by respelling `say` and keeping the correct form in `caption`, then run it again. Changing the wording itself needs approval and an updated `summary.md`.

If clips changed and `production.md` exists, `vid-tutorial-child-breakdown` must run again.

Report the total spoken time, how the words were checked, and lines the user should listen to.

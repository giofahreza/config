---
name: vid-explainer-draft
description: Use when turning a topic, question, article or fun fact into the researched narration script (explainer/[id]/summary.md) for a narrated animated explainer video (2D or blocky 3D), or when revising that script.
argument-hint: <topic, question, source, or explainer folder>
---

# Explainer draft

Create or revise `summary.md`, the only source for the video: `vid-explainer-child-audio` voices its lines and `vid-explainer-child-breakdown` times them. Not for dialogue stories; those use `vid-story-draft`.

**Priority** when rules collide: (1) true, (2) understood on one hearing, (3) curiosity, (4) natural speech, (5) target length. Report the collision; never pad or invent to reach a number.

## Reserve the folder first

When no folder was given, do this from the project root before any question, research or writing, so that drafts running at the same time get different numbers:

```
mkdir -p explainer && n=$(ls explainer | grep -xE '[0-9]+' | sort -n | tail -1); n=$((${n:-0}+1))
until mkdir explainer/$n 2>/dev/null; do [ -d explainer/$n ] || break; n=$((n+1)); done
echo onprogress > explainer/$n/summary.md && echo explainer/$n
```

That folder is yours: the finished `summary.md` replaces the placeholder. A `summary.md` that says only `onprogress` belongs to another run; write to it only when the user names that folder. If you stop before finishing, tell the user which folder is left.

## Interview

Use the request and supplied sources first. Ask only what is missing, one `AskUserQuestion` at a time, in the user's language:

- **Topic:** what question should the video answer?
- **Format:** `short` (portrait, always a seamless loop) or `landscape`. Short, portrait, vertical, Shorts, Reels or TikTok mean `short`. For `short`, read `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/short-loop.md` first; it overrides this file and `references/script.md`.
- **Length:** landscape 3, 6 or 12 minutes, or custom; propose 3 minutes. Short lengths are in `short-loop.md`.

- **Style:** the animation look. The choices are the files in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/styles/` (now `2d` and `3d-roblox`); recommend `2d`, the channel's look. "roblox" means `3d-roblox`. A requested style with no file there: say it is not available yet and offer these.

- **Your take (optional):** one question, "Punya pendapat atau contoh sendiri soal ini?" (in the user's language), with a skip option. Use what the user gives, marked as their view or experience, not as fact. Skipped or empty: continue without one; never invent an opinion or anecdote for them.

Choose the angle yourself. The narrator is always Professor IO: read `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/identity.md` before writing, and write in his voice. The narration defaults to everyday Indonesian; format and scene rules are in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/scene.md`. Write scene notes that fit any style: what is there and what happens, not how it is drawn.

## Choose the shape

Before choosing an angle, hook, place or visual device, run from the project root:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/variety.py" explainer
```

(add `--skip <n>` when revising video `<n>`). Pick `structure`, `opening`, `ending`, `opening place`, `main visual device` and `sign-off` from the choices marked `ok`, and `sets` not listed as off. Pick what suits the topic. A choice the user asks for wins over the list; say that it repeats.

This script is the only thing to learn from earlier videos: do not open their `summary.md` files. It warns about finished videos without a fingerprint; report that.

Shorts keep their loop shape (`short-loop.md`): ending `loop-bridge`, sign-off `none`; the other fields are chosen the same way.

## Research before writing

Read `references/script.md`. Search the web and open the pages; memory is not a source. Every number, date, name, "first/biggest/only" and cause-and-effect claim needs a row in the claim table with a source you opened. Use two independent sources for the hook and for any surprising number. Where sources disagree or the science is uncertain, the narration says so ("diperkirakan", "salah satu teori"). Cut what you cannot support.

## One approval

Show one message, then wait:

1. The big question, the hook (first two sentences), and the answer the viewer leaves with.
2. The chosen structure, opening, ending, opening place, visual device and sign-off, in one line.
3. The chapter list: title, one-sentence point, approximate seconds, places and what happens there, main visual device.
4. The complete narration.
5. Claims that are uncertain or rest on one source.

Revise until approved, then write the summary with exactly those lines.

## Check before showing

- Give a new subagent only the narration and the visual notes. Ask what question the video answers, what the answer is, and where they got bored or lost. Fix once and report what remains.
- Word count is within 10% of `(seconds − title sting − end card − gaps) × 2`. Allow about 0.6 s of gap per sentence; the end card is 8 s, or 3 s for videos under 2 minutes.
- **Variety check.** Give another new subagent only the narration, the screen notes (no chapter titles about structure, no fingerprint, no earlier videos) and the output of `variety.py --menu`. It returns seven lines, `- <field>: <value>`, for `structure`, `opening`, `ending`, `opening place`, `main visual device`, `sets`, `sign-off`, judging what is actually written. Save them to a scratch file and run `variety.py explainer --check <file>`. On a repeat, rewrite the repeated parts once, label again with a new subagent, then report what still repeats. These labels, not your intentions, become the summary's Fingerprint. No subagent available: say the check was not done.
- Every sentence has something to show, in a named place with someone or something acting. A screen note that is only a label, diagram or lone figure is rewritten as a situation.

## Write

- Read `references/summary-template.md` and fill it. IDs: chapters `S01`, lines `n001`, claims `F01`. One line is one sentence.
- No folder given: use the folder reserved above. Never overwrite another video's summary.
- Write only `<folder>/summary.md`. No audio, images or video.

Report the path, word count, estimated runtime, weak claims, and that `/vid-explainer-do <folder>` is next.

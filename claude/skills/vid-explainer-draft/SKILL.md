---
name: vid-explainer-draft
description: Use when turning a topic, question, article or fun fact into the researched narration script (explainer/<id>/summary.md) for a narrated 2D animated explainer video, or when revising that script.
argument-hint: <topic, question, source, or explainer folder>
---

# Explainer draft

Create or revise `summary.md`, the only source for the video: `vid-explainer-child-audio` voices its lines and `vid-explainer-child-breakdown` times them. Not for dialogue stories; those use `vid-story-draft`.

**Priority** when rules collide: (1) true, (2) understood on one hearing, (3) curiosity, (4) natural speech, (5) target length. Report the collision; never pad or invent to reach a number.

## Interview

Use the request and supplied sources first. Ask only what is missing, one `AskUserQuestion` at a time, in the user's language:

- **Topic:** what question should the video answer?
- **Format:** `short` (portrait, always a seamless loop) or `landscape`. Short, portrait, vertical, Shorts, Reels or TikTok mean `short`. For `short`, read `~/.claude/skills/vid-explainer-do/references/short-loop.md` first; it overrides this file and `references/script.md`.
- **Length:** landscape 3, 6 or 12 minutes, or custom; propose 3 minutes. Short lengths are in `short-loop.md`.

Choose the angle, narrator tone and look yourself. The narration defaults to everyday Indonesian; format and look are in `~/.claude/skills/vid-explainer-do/references/style.md`.

## Research before writing

Read `references/script.md`. Search the web and open the pages; memory is not a source. Every number, date, name, "first/biggest/only" and cause-and-effect claim needs a row in the claim table with a source you opened. Use two independent sources for the hook and for any surprising number. Where sources disagree or the science is uncertain, the narration says so ("diperkirakan", "salah satu teori"). Cut what you cannot support.

## One approval

Show one message, then wait:

1. The big question, the hook (first two sentences), and the answer the viewer leaves with.
2. The chapter list: title, one-sentence point, approximate seconds, main visual device.
3. The complete narration.
4. Claims that are uncertain or rest on one source.

Revise until approved, then write the summary with exactly those lines.

## Check before showing

- Give a new subagent only the narration and the visual notes. Ask what question the video answers, what the answer is, and where they got bored or lost. Fix once and report what remains.
- Word count is within 10% of `(seconds − title sting − end card − gaps) × 2`. Allow about 0.6 s of gap per sentence; the end card is 8 s, or 3 s for videos under 2 minutes.
- Every sentence has something to show.

## Write

- Read `references/summary-template.md` and fill it. IDs: chapters `S01`, lines `n001`, claims `F01`. One line is one sentence.
- No folder given: use the next unused number under `explainer/`. Never overwrite another video's summary.
- Write only `<folder>/summary.md`. No audio, images or video.

Report the path, word count, estimated runtime, weak claims, and that `/vid-explainer-do <folder>` is next.

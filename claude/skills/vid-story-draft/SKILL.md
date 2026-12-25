---
name: vid-story-draft
description: Turn a story idea, brief, or source into a complete story summary for this project's story workflow. Use when drafting or revising story/<id>/summary.md before creating production breakdown documents.
argument-hint: <story idea, source, or story folder> [output folder]
---

# Story draft

Create or revise the story's `summary.md`. It is the story's only source: `vid-story-child-audio` voices its lines and `vid-story-child-breakdown` times them.

**Priority.** A first-time viewer follows the story on one hearing and wants to know what happens next. When rules collide: (1) understanding, (2) curiosity, (3) natural speech, (4) speech share and timing. Report the collision; never pad to meet a number.

## Reserve the folder first

When no folder was given, do this from the project root before any question, research or writing, so that drafts running at the same time get different numbers:

```
mkdir -p story && n=$(ls story | grep -xE '[0-9]+' | sort -n | tail -1); n=$((${n:-0}+1))
until mkdir story/$n 2>/dev/null; do [ -d story/$n ] || break; n=$((n+1)); done
echo onprogress > story/$n/summary.md && echo story/$n
```

That folder is yours: the finished `summary.md` replaces the placeholder. A `summary.md` that says only `onprogress` belongs to another run; write to it only when the user names that folder. If you stop before finishing, tell the user which folder is left.

## Guided interview

Keep the user's effort low. Never ask them to fill out the template or send a questionnaire.

1. Use the request, earlier answers, and any supplied source first.
2. Ask only what is still missing, one `AskUserQuestion` at a time, in the user's language:
   - **Story premise:** “What should the story be about? A sentence or rough idea is enough.”
   - **Video length:** “How long should the video be? You can choose 60, 90, or 120 seconds, or give me a custom length. If you have no preference, I can use 90 seconds as a proposal.”
3. Design the characters and look yourself unless the user brought preferences. Ask a further question only when a consequential choice cannot be inferred (an adaptation's must-keep facts, an ambiguous language).

## One approval

Write the dialogue first (`references/dialogue.md`), check it, then show one message and wait:

1. The plan, at most five lines: who is who; what the main character wants and can lose; the picture and line in the first 3 seconds; the surprise; the ending.
2. The story in about four numbered plain sentences. Each, above all the surprise, is said by a character or impossible to miss on screen.
3. The complete conversation with short action notes.

**Checks before showing it:**

- A hidden condition the story turns on (an illness, a debt, a death) is named with its everyday word (“sakit pikun”), not only hinted at (“kamu lupa lagi”).
- No line or picture suggests a death or a goodbye the story does not mean (“Aku pamit” from someone only going back to work).
- Every fact the ending depends on reaches the viewer before it matters. A prop nobody looks at or mentions does not count.
- **Fresh reader.** Give a new subagent only the lines, screen text and unmissable actions, with labels like “Woman” and “Man”. Ask who is who, what each wants, what changed in each scene and why it ends this way. Fix wrong or “probably” answers once. Tell the user what is left, or that the screen was not done. It is not proof a person will understand.

Revise until the user says it is clear, then write the summary with exactly those lines.

## Scope

- Write only `<story-folder>/summary.md`. Do not generate audio, images, models or video.
- Read the project's `story/defaults.md`. Do not repeat its values in the summary; write only what this story does differently. If the file is missing, put format and constraints in the summary.

## Choose the story folder

1. Resolve the project root from the current workspace and locate its `story/` directory. Read this skill's internal scaffold, `references/summary-template.md`, in full before drafting. The scaffold lives in the Claude skill and is not stored inside the project.
2. If the user gives a story folder or a `summary.md` path, use that target. Read any existing summary fully before revising it. Preserve its confirmed decisions and only make the changes requested.
3. If the user gives an idea but no destination, use the folder reserved above and write its `summary.md`. Never reuse a numbered folder or overwrite a summary from a different story.
4. Create only the needed folder and summary file. Leave other story folders and generated materials untouched.

## Drafting process

1. Read the brief and every source the user names. For an adaptation, preserve source facts and boundaries; do not present invented events as source facts.
2. Turn the premise into a causally clear story with one problem, one main surprise, and only the characters it needs. If the ending needs a second new rule, cut a thread or ask.
3. Tell it through visible action and dialogue. No narration unless the user asked, except one opening line when the premise cannot be said naturally. Give every scene at least one visible beat that carries its story fact. Budget about 1.6 words per second of runtime; if too few words remain, shorten the video or add a beat that changes the story.
4. Fill `references/summary-template.md`. Give characters, scenes and lines stable IDs (`C01`, `S01`, `d01`; `n01` for narration). Do not set scene durations or cue times: `vid-story-child-breakdown` takes them from the real audio. Give every line a delivery direction in section 5: what just happened, the emotion, the pace and the stressed word; note whispered, shouted or muffled lines. Delete unused parts; never invent sources or licences.
5. Re-read against the user's answers and resolve contradictions. Check every line against the checks at the end of `references/dialogue.md`.

## Writing rules

- User-provided facts and instructions are authoritative. Do not silently change names, relationships, chronology, ending or required dialogue.
- Say once in the status line what the user approved; everything else is a proposal.
- Describe what can be seen or heard, not only what a character thinks.

## Completion report

Report the path to `summary.md` and any material assumption or unresolved rights question. Do not start the next stage; tell the user to run `/vid-story-do <story-folder>`, which makes the audio, pauses for a listening test, times the shots and builds the video.

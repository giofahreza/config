---
name: vid-tutorial-draft
description: Use when turning an idea into the script (tutorial/[id]/summary.md) for a short how-to video made from a real screen recording of a desktop app, website, terminal or Android app, such as an Excel or spreadsheet tutorial, a demo or walkthrough of the user's own app, or anything asked for with a "real record", or when revising that script. Not for drawn explainers without a recording; those use vid-explainer-draft.
argument-hint: <what to teach and in which app, or tutorial folder>
---

# Tutorial draft

Create or revise `summary.md`, the only source for the video: `vid-tutorial-child-audio` voices its lines, `vid-tutorial-child-record` performs its actions in the real app, `vid-tutorial-child-breakdown` fits the two together.

**Priority** when rules collide: (1) true on screen, (2) the viewer can repeat it, (3) understood on one hearing, (4) curiosity, (5) target length. Report the collision.

## Reserve the folder first

When no folder was given, do this from the project root (the folder with `templates/`) before any question or writing, so that drafts running at the same time get different numbers:

```
mkdir -p tutorial && n=$(ls tutorial | grep -xE '[0-9]+' | sort -n | tail -1); n=$((${n:-0}+1))
until mkdir tutorial/$n 2>/dev/null; do [ -d tutorial/$n ] || break; n=$((n+1)); done
echo onprogress > tutorial/$n/summary.md && echo tutorial/$n
```

That folder is yours: the finished `summary.md` replaces the placeholder. A `summary.md` that says only `onprogress` belongs to another run; write to it only when the user names that folder. If you stop before finishing, tell the user which folder is left.

## Interview

Use the request first. Ask only what is missing, one `AskUserQuestion` at a time, in the user's language:

- **Task:** what should the viewer be able to do afterwards? One problem, one result.
- **App:** which app shows it? If it cannot be recorded here (Excel on Linux, Google Sheets without a sign-in, a paid app), propose the closest one that can and say so.
- **Length:** 45, 60 or 90 seconds; propose 60, or 75 to 90 when the starting data needs explaining. Context is not what gets cut to save time.
- **Your take (optional):** one question, "Punya pengalaman atau contoh sendiri soal ini?" (in the user's language), with a skip option. Skipped: never invent an anecdote for them.

The host is always Professor IO: read `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/identity.md` for his character and voice. The narration defaults to everyday Indonesian.

## Try it in the real app first

Before writing a line, do the whole task once by hand: the app decides which buttons exist, what they are called and how the result reads. Read `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/references/desktop.md` or `android.md` (`T` is `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts`), start the app the way it says with invented data, and walk through with `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/drive.py`, looking at a screenshot after each step. For a small change to an existing summary this is needed only for the changed steps.

- Nothing private: hidden screen, new home folder, demo account, invented data. Leave the user's running apps, servers and emulators alone.
- Write down for each step what to press, where, and the exact result.
- When the app that teaches does not show the starting data (a file uploaded to a chat, a table behind an API), open that same data in an app that does, and plan it as a second recording.
- Route around ugly or broken screens. Faults in the user's own app are reported, not fixed.
- Put sample data and setup commands in `<folder>/record/`; keep apps, homes and emulators in the scratchpad. Stop what you started.

It does not work as planned: change the task, not the truth.

## Write the script

Read `references/script.md`.

## One approval

Show one message, then wait:

1. Whose problem it is, the starting data, the question, and the result the viewer ends with.
2. The app that will be recorded, and what in it is invented.
3. The steps: title, what is pressed, what appears, approximate seconds.
4. The complete narration.
5. Anything that did not work or that you could not check.

Add one or two screenshots from the rehearsal when you can show files. Revise until approved, then write the summary with exactly those lines.

## Check before showing

- **Cold viewer.** Give a new subagent the narration up to just before the answer, and beside each line what is on screen, literally. Say nothing else: not who the viewer is, not the topic, not that it is a tutorial. Ask: Whose problem is this? What is in their data, and what does one row mean? What do they want to know? What is the app? What is pressed, in order? What did you have to guess? Anything guessed or missing is a fault of the script: fix the script, not with a label, and ask a new subagent. After two rounds report what remains.
- Estimated runtime: words ÷ 2.3 + the gaps. Within 15% of the target.
- Every action spoken was done in the rehearsal, and every number spoken was read from the screen.

## Write

Fill `references/summary-template.md`. IDs: shots `S01`, lines `n001`. Write only `<folder>/summary.md` and `<folder>/record/`. No audio or video. Never overwrite another video's summary.

Report the path, estimated runtime, what is invented, and that `/vid-tutorial-do <folder>` is next.

---
name: vid-explainer-fix
description: Use when the user points out problems in a finished explainer video (explainer/[id]/out/final.mp4), such as wrong drawing, unnatural movement, misplaced parts, timing or sound, often with screenshots. Manual only.
argument-hint: "[video number] <one problem per line, with screenshots or times>"
disable-model-invocation: true
---

# Explainer fix

The user's words and screenshots: $ARGUMENTS

Every line asks for a fix, also when it is worded as "why…?". Its cause gets fixed, and a check is left behind that catches that type of fault next time. The checks that ran before passed this video, so their "pass" proves nothing about these faults.

## 1. Which video

A number or folder in the message; else the explainer video made or fixed last in this conversation; else ask. Never take the newest folder: another session may own it.

Find each screenshot in that video's `out/final.mp4` (the newest `final-v<n>.mp4` if there is one): pick likely shots from `production.md`, then compare stills. If a screenshot is not from it, stop and ask, naming the video it does match, and do nothing more. Otherwise open the reply with "Fixing video <n>: <title>".

## 2. Collect

Write `<folder>/feedback.md`, one block per complaint; a new round is added below the old one:

```
## 1. "<the user's words>"
- Where: <shot, seconds; every other shot with the same part>
- Wrong: <exactly what>
- Type of fault: <general form>
- Cause: <file:line>, proved by <what was changed and seen>
- Fix: <what, in which file>
- Prevention: <impossible / caught / rule: how>
- Result: <filled in at the end>
```

- Look at crops from the video at full size or larger, about 600 px or more for the part itself. Never judge a fault on a contact sheet.
- Movement: a strip of consecutive frames cropped to the mover, plus numbers (where the foot, hand or root is on each frame).
- "What is wrong" is something another person could check: "the paws lift while moving back", not "unnatural".
- "Sometimes": find every shot that has that part, by running all frames through a measuring script where it can be measured (joint angles, distances), else by looking at each shot.
- **Type of fault** is the general form: "part drawn at a fixed page position instead of on its parent", not "tongue in the wrong place".

## 3. Cause

Read the code until the line that makes the wrong picture is known, and prove it: change that line in a copy of `remotion/src` in the scratchpad (with the project's `package.json` and a link to its `node_modules`) and see the picture change. Search the web only when the cause, or what is right (how an animal walks), is not in the project.

| Fault in | Fix in |
|---|---|
| one video's drawing or movement | its `remotion/src` |
| `kit/`, `rig/`, `props/`, `characters/` | `templates/`, then copy the changed files into the video |
| a wrong word, claim or voice line | `summary.md`, then `vid-explainer-child-audio` and `vid-explainer-child-breakdown` |
| music, effects | `sound.json` |

This table wins over "never patch" in `vid-explainer-do`. Something drawn for one video moves to `templates/` only when that is what prevents the fault.

A complaint about a character's body, age or clothes is a design choice. Settle the age first, from `summary.md`, `templates/README.md` and "Extras" in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/living-things.md`, not from how the picture came out. A child or teen keeps a child's or teen's body. An adult role played by a young character gets a grown face, build and clothes of its own; the young character is not reshaped, because a change in `templates/` shows in every role it plays. Propose one design.

## 4. One stop

Send the user, in the language of their message and simple words, then wait:

1. Each complaint: what is wrong, why, and the fix.
2. The same types of fault found elsewhere in this video.
3. For each type, how it is prevented (section 6).
4. What else changes: every template or skill edit, and which characters it touches. Characters borrow clothes and parts from each other; search for who else uses the part.

Add before and after pictures where a trial fix exists.

Before the user's OK, only `feedback.md` and files in the scratchpad are written. The OK covers only what the message lists; ask again for anything outside it.

## 5. Fix

1. Another session may be working in the same place: `find templates <folder> -name node_modules -prune -o -type f -mmin -15 -print`. Files there that you did not change: stop and tell the user. Then copy `templates/` (without `node_modules`), `<folder>/remotion/src` and any skill you will edit to the scratchpad.
2. **Check first.** Before fixing, write the check and run it on the unfixed video. It must fail there. Use the checks already in `templates/` first (`audit.mjs`, `check.mjs`; the README says how), and extend one before adding another. When it needs marks in the source, add only the marks to a copy of the unfixed source and run it there. A fault that cannot be measured gets a yes/no question about a named crop ("is each claw painted over its finger?").
3. Fix the cause. When templates are newer than the video's copy, compare the two: copying brings other changes along, so look again at every shot with those characters.
4. Run the check on the whole video, and fix every hit of the same type.
5. **Fresh eyes, before any video is rendered.** Give a new subagent only stills and strips, before and after, full size, each showing the whole part and what it touches or holds, plus the user's words; not the cause, the fix or your opinion. It first says what looks wrong in the after pictures, then whether each complaint is gone. After fixing what it found, ask another new subagent about those shots. No subagent available: say this was not done.

An attempt is a fix that a reviewer or the user has seen. A complaint still open after two attempts, counting a "still the same" from the user: stop tuning, say what the attempts had in common, and propose a different way to draw or move it.

## 6. Prevent

For each type of fault use the first that works:

1. **Impossible:** the shared part does it right by itself (the template places the moustache; a walk helper keeps feet still).
2. **Caught:** the check from section 5 lives in `templates/` and `templates/README.md` says how to run it, so `vid-explainer-do` can run it on the next video.
3. **Rule:** one line in the skill that made the fault (drawing: `living-things.md`), only when 1 and 2 cannot work. Sharpen or replace a line that is already there before adding one.

Never promise that something cannot happen again; say what is now impossible and what is only caught.

## 7. Render and report

Render and master as in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/SKILL.md` section 6, to `out/render-v<n>.mp4` and `out/final-v<n>.mp4`, starting at 2; earlier versions stay. If the timing changed, export `subtitles.srt` again. Then run section 7 of that skill, and look at the crops and strips of every complaint again, taken from the new file. Changed templates also need their own lint, check and render.

Report, in the user's language:

- the new file;
- every complaint by number: **fixed**, **partly** or **not fixed**, with a before and after picture;
- other faults of the same type that were fixed;
- what prevents each type: impossible, caught or a rule;
- files changed outside the video's folder;
- what still looks weak, and what was not checked.

Fill in `result` in `feedback.md`. Upload or commit only when asked.

---
name: vid-tutorial-fix
description: Use when the user points out problems in a finished tutorial video (tutorial/[id]/out/final.mp4), such as a wrong or unreadable zoom, a mark in the wrong place, bad timing, a covered result, voice or sound, often with screenshots. Manual only.
argument-hint: "[video number] <one problem per line, with screenshots or times>"
disable-model-invocation: true
---

# Tutorial fix

The user's words and screenshots: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../vid-explainer-fix/SKILL.md` with the Read tool and follow it, with these differences.

**Which video.** Folders are `tutorial/<n>`; tutorials made before this skill are in `explainer/18` and `explainer/19` and have no `tutorial.json`: work in their own scripts. "The same type of fault elsewhere" means every shot of this video.

**Where a fault is fixed:**

| Fault in | Fix in |
|---|---|
| camera, marks, captions, notes, Professor IO's acting | `remotion/src/Overlay.tsx` |
| the action comes too early, too late or too fast | `edit` in `tutorial.json`, then `tut.py edit`, `sound` |
| a pause between lines | `gap` in `tutorial.json`, then `tut.py timing`, `edit`, `sound` |
| a wrong word or voice line | `summary.md`, then `vid-tutorial-child-audio` and `vid-tutorial-child-breakdown` |
| what happens in the app, private or wrong data on screen | `vid-tutorial-child-record`, a complete new take, then `vid-tutorial-child-breakdown` |
| effects, music | `sfx`, `music` in `tutorial.json`, then `tut.py sound` |
| the shared stage, look or scripts | `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/`, then copy the changed file into the video |
| Professor IO himself, `kit/`, `rig/` | `templates/`, then copy |

A result that is wrong because the app computed it so is never painted over.

**Prevention:** a fault any tutorial could have is fixed in `Stage.tsx`, `look.tsx` or `tut.py` first, so that it becomes impossible or is reported; a rule in a `vid-tutorial-*` skill is the last choice.

**Render:** `"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" render <folder> v<n>` writes `out/final-v<n>.mp4`, starting at 2; earlier versions stay.

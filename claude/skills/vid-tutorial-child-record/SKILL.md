---
name: vid-tutorial-child-record
description: Child of vid-tutorial-do. Performs a tutorial's actions in the real desktop or Android app on a hidden screen and records them, with a log of every tap. Run directly only to redo the recording.
argument-hint: <tutorial-folder, e.g. ./tutorial/1>
---

# Tutorial recording

One real run of the app that does everything `summary.md` lists. The result on screen is real: do not mock a screen, edit a result into the picture, or patch two halves of a failed run together.

**A second recording** is for something the first app cannot show, usually the starting data in a spreadsheet, editor or viewer. It is the same data as in the main take. Make it with its own script and `Desk(state, <folder>/record/<name>)`, at the same screen size; `sync` and `edit` find it there. Zoom the app itself so that the text is large.

Read `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/references/desktop.md` or `android.md`, whichever the summary's **Kind** names.

**Nothing private.** Hidden screen, new home folder, demo account, invented data. Never the user's desktop, projects, sessions, browser profile or accounts. Leave their running apps, servers and emulators alone.

## Steps

1. `df -h`: allow 5 GB. Apps, homes and emulators go in the scratchpad; what a retake needs (sample data, setup and reset commands) goes in `<folder>/record/`.
2. Start the app and rehearse with `drive.py <state> ...` until every action works and its coordinates are known. The screen differs from the summary (another button, another number): stop and report it, because the narration would be wrong.
3. Write `<folder>/record/take.py` with `drive.py` (its header shows how). Every action gets a name that says what it does; the breakdown refers to it. Waits are generous: the edit removes them, but a click before the screen is ready ruins the take.
4. Reset the app and data to the start state, then run `PYTHONPATH="${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts" python3 <folder>/record/take.py`. A take that stops halfway is repeated from the reset.
5. `"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" sync <folder>` stores the delay between action and picture. The middle half of the values should lie within about 0.1 s; if not, look at single frames around two actions.
6. Check outside the picture that the result is real: read the saved file, the git log, the cell value.
7. Look at frames of the recording, one per action, for the right screen and for names, emails, paths or addresses that should not be there.
8. Stop the app, screen, server or emulator you started, and nothing else.

Report the app and version, the length of the take, the list of action names with their times, how the result was confirmed, and faults noticed in the user's own app.

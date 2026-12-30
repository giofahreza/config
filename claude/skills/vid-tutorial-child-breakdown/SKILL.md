---
name: vid-tutorial-child-breakdown
description: Child of vid-tutorial-do. After the narration clips and the recording exist, times the lines, cuts the recording to the words and writes the tutorial's production.md (storyboard of camera, marks, captions and host). Run directly only to redo the timing or the cut.
argument-hint: <tutorial-folder, e.g. ./tutorial/1>
---

# Tutorial breakdown

Fits the recording to the voice and plans what is drawn over it. No drawing and no render.

Inputs: `summary.md`, `tutorial.json`, `tts/work/durations.json` and `words.json`, `record/events.json`. Clips missing: `vid-tutorial-child-audio`. Take missing: `vid-tutorial-child-record`. Never estimate either. The header of `${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py` says how frames and moments are written.

## 1. Timing

`"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" timing <folder>` prints the frame of every spoken word, numbered as in `n003:2`, builds the narration and writes the subtitles. More than 15% from the target length: report it and continue. Never cut words or speed clips. A `sped up` warning means a clip and its config disagree: run the audio child again.

## 2. The cut

Fill `edit` in `tutorial.json` with pairs of [frame, moment]. Between pairs time runs evenly; `null` starts a new cut.

- Put each action on the word that names it: `["n003:1", "cell"]`.
- Give its reaction normal speed: `["n003:1+14", "cell+0.5"]`. After that, let the waiting shrink.
- Before a tap the viewer needs about half a second to see the screen it happens on. After a jump, start the cut 0.8 s before the action.
- Typing takes 0.5 to 1.3 s whatever its real length. The finished text then stands still long enough to be read: 2 s for a question or sentence. `edit` prints `READING` when it does not.
- New information stays for its reading time too: a table 3 s, a message 0.3 s per word that matters. Raise the next `gap` when the voice is faster.
- A second recording is written with its folder: `["n001", "sheet/1.5"]`. Changing to it needs a `null`.
- To hold a picture, use two pairs with nearly the same moment. A later moment of the take may be shown early only if the summary has a before-and-after opening.
- Every cut needs its first and last frame; the last pair is `end`.
- Use words and shots, not bare numbers, so that a new voice line moves the cut along.

`"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" edit <folder>` makes `public/record.mp4` and says where time runs faster than 3x: fine for waiting and typing, wrong for a movement the viewer must follow.

## 3. Sound

Taps click by themselves. `sfx` in `tutorial.json` adds the rest: `stamp` on a shock, `ding` or `chime` on success, `whoosh` into the ending. `music`: two or three moods, the first at 0. Then `"${CLAUDE_SKILL_DIR}/../vid-tutorial-do/scripts/tut.py" sound <folder>`.

## 4. production.md

Refer to lines by ID; do not repeat their text. Frames as in `tutorial.json`.

1. **Header:** length, frame count, spoken share, app and version recorded.
2. **Shots:** `shot | frames | what the recording shows | camera (point, zoom) | marks and on which word | big text, note, code caption | Professor IO's acts | sfx`. A new act for him every 1.5 to 3 s; something changes at least every 3 s.
3. **Steps list:** `title | on | done`. A step is done when its result is visible, not when it is pressed.
4. **Coordinates:** every mark's target in recording pixels, read from a full-size frame.

Check by looking at the frame of `record.mp4` for every action: the right screen, before and after the tap. Report the path, runtime, spoken share, number of cuts, and places above 3x.

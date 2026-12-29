---
name: vid-tutorial-do
description: Build a complete tutorial video from a tutorial folder - a real screen recording of a desktop or Android app with narration, zooms, tap marks, music and Professor IO as host, in Remotion. Manual only.
argument-hint: <tutorial-folder, e.g. ./tutorial/1> [extra notes]
disable-model-invocation: true
---

Create the video for the tutorial folder in $ARGUMENTS. Its `summary.md` is the spec.

**Done means a finished `<folder>/out/final.mp4`** with recording, narration, music and effects, plus `subtitles.srt`. Run straight through: do not stop for approval of the voice, the recording or the look. The user reviews the final video. Stop only for a failure, a missing summary, or an app that behaves differently from what the narration says.

**The result on screen is real.** The app computes it; the test really fails and then passes. Never mock a screen or paint over a result. **Nothing private is on screen.**

No folder given: use the only folder under `tutorial/`; if there are several, ask which. Run from the project root, the folder with `templates/`.

## 1. Read everything first

Read in full every `*.md` in the folder, `tutorial/defaults.md` if it exists, and `~/.claude/skills/vid-explainer-do/references/identity.md`. Professor IO's look and character come from there; colours and lettering of a tutorial come from `look.tsx` in the starter instead of the palette. Precedence: folder, then project defaults, then these guides. Before any other action, reply with a short checklist: app and kind of recording, length, steps, what is invented and its label, notes for the viewer, forbidden items.

No `summary.md`: stop and point to `vid-tutorial-draft`. A `summary.md` that says only `onprogress` is a draft still being written: treat it as missing and stop.

## 2. Voice, recording and cut before drawing

```
bash ~/.claude/skills/vid-tutorial-do/scripts/new.sh <folder>      # puts the starter in; skip if <folder>/remotion exists
```

Invoke the child skills with the Skill tool, passing the folder. Resume from what exists, and continue as soon as each returns.

1. **No clips, or lines changed:** `vid-tutorial-child-audio`.
2. **No `record/events.json`:** `vid-tutorial-child-record`.
3. **No `production.md`, or clips or take are newer:** `vid-tutorial-child-breakdown`.

A child that reports failure stops the whole task.

## 3. Draw over the recording

Follow the shot table of `production.md` in `remotion/src/Overlay.tsx`; the copied file is a starter for the example and its content is replaced. `Stage.tsx` has the shared parts (camera, taps, steps, code caption, host) and `look.tsx` the lettering and marks. Leave `kit/`, `rig/`, `props/` and `characters/` as copied. Frames come from words (`w("n002", 3)`) and shots (`S.ask[0]`), not typed numbers.

- **Camera.** Whole screen for orientation, close for reading. Text the viewer must read is at least 24 px high on the page: a phone near zoom 1, a 2880 px desktop near 1.3. Move just before the action, never during typing, and keep the tapped spot in view with its surroundings.
- **Covered places.** Desktop: the host takes the right from about x 1400 below y 520, the steps the strip below y 980, the code caption the left between y 860 and 960. Bring what matters into the rest. Phone: the recording ends at about x 1300; steps, code caption and notes stand to the right of it, above the host.
- **Marks** (`Circle`, `Draw`, `Spot`) only on what the voice is saying, starting on that word. Coordinates are recording pixels.
- **Words:** at most one big claim (`Big`), one handwritten hint (`Note`) and one code caption at a time. Spoken lines are not written on the picture; they are in `subtitles.srt`. `Note` does not wrap: about 20 characters at size 44 fit beside a phone. Red for wrong, green for solved, yellow for look here.
- **Labels.** The invented data or address carries the label from the summary while it is visible.
- **Host.** `explain` when talking, `point` at the screen, `shocked` or `cheer` at results, `think` at a question, `nod`, `wave`; all actions are in `rig/pose.ts`. He never covers what is being read.

```
T=~/.claude/skills/vid-tutorial-do/scripts
$T/tut.py stills <folder> <scratch>/sheet.png [frames]
```

Look at the sheet, with tap frames included, fix and repeat. The usual faults: text running off the right edge, a caption over the thing it explains, a circle beside its target, the host over a result, a tap mark on an empty area because the camera is elsewhere.

## 4. Render and verify

```
$T/tut.py render <folder>        # lint, pose audit, render, master to -14 LUFS, measurements
```

- The audit is clean, the frame count is the expected one, loudness is −14 ±1 LUFS.
- **Watch it cold.** From frames of the first 20 s alone it is clear whose problem it is, what the data looks like and what is being asked, and no answer shows before the question.
- 12 or more frames of `out/final.mp4` itself, every tap included, against the shot table. Look at them large enough to read.
- Every number and name spoken is what the screen shows at that moment.
- No name, email, path or address of the user in any corner of any frame.
- No text cut off or overlapping. Nothing stands completely still for over 3 s.
- Nothing you started is still running, and nothing else was stopped.

Report the path to `final.mp4`, the length, a small table of the steps, which app was really recorded if it is not the one the user named, what is invented, every deviation from the summary, faults noticed in the user's own app, and that you cannot hear the sound, so they should listen to the voice. Problems the user finds go to `/vid-tutorial-fix`. Upload only when asked.

Stay inside the tutorial folder and the scratchpad.

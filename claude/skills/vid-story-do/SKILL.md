---
name: vid-story-do
description: Build a Remotion video from a story folder, reading every markdown file first. Manual only.
argument-hint: <story-folder, e.g. ./story/1> [extra notes]
disable-model-invocation: true
---

Create the Remotion video for the story folder in $ARGUMENTS. The markdown files are the spec. Do not start building until step 1 is done.

## 1. Read everything first

- List every `*.md` in the folder, recursively. The set differs per story (briefs, timelines, scripts, asset manifest, choreography, review reports, workflow state), so never rely on a fixed list.
- Also read `story/defaults.md` (one level above the story folder). The story's own files win over it.
- Read each file in full with the Read tool. No skimming, `head` or grep.
- Before any other action, write a short checklist in your reply: format (size, fps, duration), scenes with timings, characters, assets with their source URLs, audio and captions, style rules, and anything the files say not to do. If files conflict, say which one you follow and why.

A `summary.md` that says only `onprogress` is a draft still being written: treat it as missing and stop.

## 2. Make the audio and timing first

Invoke the child skills with the Skill tool, passing the story folder. Do this before the assets and the build, so a broken audio path costs nothing. Resume from what already exists; never regenerate clips that still match their lines and voices.

1. **Cue times exist** (`production.md`, or an older story's `av-script.md` / shot timeline): invoke `vid-story-child-audio`; it makes any missing clips and builds the stems at those times. Go to step 3.
2. **No clips yet** (only `summary.md`): invoke `vid-story-child-audio` to generate the clips and `tts/work/preview.mp3`. Then **stop**: ask the user to play the preview once to someone who does not know the story and report the retelling. Do not continue until the user answers or says to skip the test.
3. **Clips exist, no cue times:** once the listening test is answered or skipped, invoke `vid-story-child-breakdown`; it writes `production.md` and builds the stems. If a listener misread the story, stop and send the user to `vid-story-draft`. Then read `production.md` and complete the step 1 checklist.

- If a child stops or reports any failure, stop the whole task here: no asset download, build, render or upload. Report its failure and wait for the user. No other TTS engine, no silent video, no stems from earlier runs.
- If an md names a different TTS engine or voice, still use `vid-story-child-audio`; the user chose Qwen Cloud for this skill, so that is approved. The md's lines, cue times and speaker roles stay the spec. List the engine difference as a deviation in step 5.
- If the story has no spoken lines, skip the audio; `vid-story-child-breakdown` still writes `production.md`.

## 3. Get the assets from their sources

- Treat each source the md names (URL, pack, license) as something to fetch. Download it yourself into a fresh empty folder outside the project, then check the license text and the contents (formats, animation clip names) against the md.
- Never reuse files from previous runs, the Trash or old project folders, and never assume a file the md calls "existing" is on disk.
- If a download page is rendered by JavaScript, use the Playwright browser tools.
- If an asset cannot be obtained, stop and ask. Do not substitute another style or technique (for example flat vector art for 3D characters the md specifies).

## 4. Build

- Invoke the `remotion-create` skill with the Skill tool, passing `<story-folder>/remotion` as the project location. Follow it and the skills it points to. Keep Studio open.
- Once the project exists, copy only the needed assets into its `public/`, and `<story-folder>/tts/out/narration.mp3` and `dialogue.mp3` (from step 2, whichever exist) into `public/audio/`.
- Use the technique, characters, timings, audio and captions the md specifies.
- A line in `tts/qwen-tts.config.json` with a `caption` key shows that as its caption; `text` is only what the voice reads. The composition length comes from `duration_s`, not a fixed number.

## 5. Verify before reporting

- Render stills at every scene boundary and at each key beat.
- For character animation, render consecutive frames and judge the motion itself (walks, turns, gestures). A good still does not prove good animation.
- **Anatomy and contact.** Render close-ups of every figure (at least 500 px high) and give them to a new subagent without history; ask for every part that is misplaced, detached, doubled or in the wrong order, joints bending the wrong way, things not really held, feet that slide, float or sink. Fix and look again. The rules are in `${CLAUDE_SKILL_DIR}/../vid-explainer-do/references/living-things.md`; read it before making a body, animal or held prop.
- Run the project's lint and typecheck.
- Check the final MP4 has an audio stream with real sound: `ffprobe` shows it, and `ffmpeg -i <mp4> -af volumedetect -f null -` reports a max volume above -40 dB (a silent file reads about -91 dB). A missing or silent audio track is an audio failure: stop and report, as in step 2.
- Report each checklist item as done or not done, name every deviation from the md, and say what you could not verify.

Any deviation from the md needs the user's approval first. Stay inside the story folder unless the user says otherwise.

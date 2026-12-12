---
name: story-video
description: Build a Remotion video from a story folder, reading every markdown file first. Manual only.
argument-hint: <story-folder, e.g. ./story/1> [extra notes]
disable-model-invocation: true
---

Create the Remotion video for the story folder in $ARGUMENTS. The markdown files are the spec. Do not start building until step 1 is done.

## 1. Read everything first

- List every `*.md` in the folder, recursively. The set differs per story (briefs, timelines, scripts, asset manifest, choreography, review reports, workflow state), so never rely on a fixed list.
- Read each file in full with the Read tool. No skimming, `head` or grep.
- Before any other action, write a short checklist in your reply: format (size, fps, duration), scenes with timings, characters, assets with their source URLs, audio and captions, style rules, and anything the files say not to do. If files conflict, say which one you follow and why.

## 2. Make the audio first

- If the md has spoken lines (narration or dialogue), invoke the `story-audio` skill with the Skill tool, passing the story folder. Do this before the assets and the build, so a broken audio path costs nothing.
- If `story-audio` stops or reports any failure, stop the whole task here: no asset download, build, render or upload. Report its failure and wait for the user. No other TTS engine, no silent video, no stems from earlier runs.
- If an md names a different TTS engine or voice, still use `story-audio`; the user chose Qwen Cloud for this skill, so that is approved. The md's lines, cue times and speaker roles stay the spec. List the engine difference as a deviation in step 5.
- If the md has no spoken lines, skip this step and say so.

## 3. Get the assets from their sources

- Treat each source the md names (URL, pack, license) as something to fetch. Download it yourself into a fresh empty folder outside the project, then check the license text and the contents (formats, animation clip names) against the md.
- Never reuse files from previous runs, the Trash or old project folders, and never assume a file the md calls "existing" is on disk.
- If a download page is rendered by JavaScript, use the Playwright browser tools.
- If an asset cannot be obtained, stop and ask. Do not substitute another style or technique (for example flat vector art for 3D characters the md specifies).

## 4. Build

- Invoke the `remotion-create` skill with the Skill tool, passing `<story-folder>/remotion` as the project location. Follow it and the skills it points to. Keep Studio open.
- Once the project exists, copy only the needed assets into its `public/`, and `<story-folder>/tts/out/narration.mp3` and `dialogue.mp3` (from step 2) into `public/audio/`.
- Use the technique, characters, timings, audio and captions the md specifies.

## 5. Verify before reporting

- Render stills at every scene boundary and at each key beat.
- For character animation, render consecutive frames and judge the motion itself (walks, turns, gestures). A good still does not prove good animation.
- Run the project's lint and typecheck.
- Check the final MP4 has an audio stream with real sound: `ffprobe` shows it, and `ffmpeg -i <mp4> -af volumedetect -f null -` reports a max volume above -40 dB (a silent file reads about -91 dB). A missing or silent audio track is an audio failure: stop and report, as in step 2.
- Report each checklist item as done or not done, name every deviation from the md, and say what you could not verify.

Any deviation from the md needs the user's approval first. Stay inside the story folder unless the user says otherwise.

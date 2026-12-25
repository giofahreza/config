---
name: vid-children-song-do
description: Build a children's sing-along video (cute flat 2D cut-out, Remotion) with its own song from a song folder. Manual only.
argument-hint: <song folder, e.g. ./song/1> [extra notes]
disable-model-invocation: true
---

# Build a children's song video

For the song folder in $ARGUMENTS. Result: `video/out/<name>.mp4`, 1920x1080, 30 fps, plus `out/<name>.mp3`.

Without `song.json`, invoke `vid-children-song-draft` first. Read `summary.md`, `song.json` and `song.strudel` in full. Resume from what exists. A `summary.md` that says only `onprogress` is a draft still being written: treat it as missing and stop.

## Steps

1. **Lyrics approved?** If the user has not approved them, show them and stop.
2. **Video project.** If `video/` is missing, copy `assets/video/` from this skill folder to `song/<id>/video/`, then there: `npm install && npx remotion browser ensure`.
3. **Audio.** Invoke `vid-children-song-child-audio`. Stop on anything it says to stop on. When the MP3 is ready, give it to the user and **stop until they have listened**.
4. **Timing.** Invoke `vid-children-song-child-breakdown`.
5. **Art and shots.** `assets/video/` is a starting point (a garden with a cat, dog, cow and goat), not a limit. In the song's `video/`, draw every `art`, setting and prop that `summary.md` describes, and rewrite the scenery and shot actions in `Video.tsx` to fit the theme. Keep the timing code and `Lyrics`. Same style for new drawings: thick warm outline, big two-highlight eyes, cheeks, soft `shine` shading, all original. The leads stay Kakak (`<Toddler girl>`, the taller one) and Adik (`<Toddler>`, the smaller one). Run `npm run lint`.
6. **Preview.** In `song/<id>/video/` (`<name>` is `name` in `song.json`; frame = seconds x 30), render one still and 10 s of the first verse (`npx remotion still src/index.ts song out/still.png --frame=N`, `npx remotion render src/index.ts song out/preview-10s.mp4 --frames=A-B`; times are in `production.md`). Show them and **stop for approval**.
7. **Render.** `npx remotion render src/index.ts song out/<name>.mp4 --concurrency=8` (about 1-2 minutes).
8. **Verify.** Render a still in each shot type of every verse and look at them: nothing cut off, raised arms in front of heads, lyrics not covering faces. Check sound with `ffmpeg -i <mp4> -af volumedetect -f null -` (max above -40 dB).
9. **Report** what was made, deviations, what you could not verify (you cannot hear the audio or judge motion from stills), and the credit line **Vocal: CHiAKi (DiffSinger)**, which must go with any publication.

## Style (approved by the user)

Flat 2D cut-out, very cute and lively: bright colourful scenery that fits the theme, friendly faces on things like sun, moon and clouds, squash-and-stretch hops on the beat, a camera move in every shot, pop-out sound words, hearts, confetti on the cheer, lyrics highlighted word by word, title card and goodbye. Keep `art.tsx` and `Video.tsx` changes inside the song's own `video/` folder.

Upload only when the user asks. New versions get new file names (`-v2`), never overwrite a delivered file.

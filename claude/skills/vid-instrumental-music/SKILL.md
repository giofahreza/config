---
name: vid-instrumental-music
description: Use when the user wants original instrumental music without singing for this project (instrumental/<album>/<song>/), an album or a single song, such as calm, lofi, cinematic, sleep, study, nature or happy background music from a theme or mood, or wants such a track changed. Not for sung children's songs, remixes of existing songs, or the background music of an explainer.
argument-hint: <theme or mood, or album or song folder to continue or change> [number of songs, length, instruments, notes]
---

# Instrumental music from a theme

Compose original pieces in LMMS with sampled instruments. One folder in `instrumental/` is one album; a single song is an album with one song:

```
instrumental/<n>/       album.json (title, artist, genre, year, upc, songs in playing order, each with isrc), summary.md, cover.tsx, cover.jpg
instrumental/<n>/<k>/   one song: song.py, summary.md, <name>.mp3 with the album's cover and info inside, <name>.zip (LMMS project), music.json
```

`/vid-instrumental-video instrumental/<n>/<k>` uses `music.json` to make the picture move with the music. Folders 1-6 are single pieces from before there were albums: leave them where they are.

**English only**, whatever language the request is in: title, file name, section and instrument names, picture ideas, `summary.md` and the report. Translate an Indonesian theme ("pagi di sawah" becomes "Morning in the Rice Fields").

Never copy a melody. A song or artist named as reference gives only mood, tempo and kind of instruments. You cannot hear: measuring finds faults, never beauty. The user's ears decide; say so in the report.

`S=~/.claude/skills/vid-instrumental-music/scripts/studio.py`, run from the project root with `uv run -q $S ...`.

## 1. Plan

No theme given: ask for it, with three concrete ideas. Everything else is your choice unless the user said it; do not interview and do not wait for approval of a plan.

- **New album** (the default): 8 songs unless the user gives a number; 1 when they ask for one song (the album then has the title of the song). Choose the titles, then `uv run -q $S new "<album>" "<song 1>" "<song 2>" ...` reserves the folders and lists earlier songs with key, tempo and instruments, so that the plan differs from them. Change `genre` in `album.json` when another one fits better than "Instrumental". Leave `upc` and `isrc` empty: the distributor gives them, never invent one.
- **The plan** goes into the album's `summary.md`: `# Album <n>: <Title>`, theme, the sound that holds it together (two or three instruments and one kind of room in every song), and a table in playing order: folder, title, story in one line, BPM, key, lead, length. Neighbours differ in key, tempo and lead, and no song is another one with new notes. Strongest song first, quietest last. After a change of order, correct the table and tell the user when two similar songs now stand side by side.
- **Stop after song 1** (an album of one song is then finished). Make song 1 and the album cover (sections 2-5), report, and wait until the user has listened. What they say goes into the plan. After their OK make the next two or three songs, stop again, and so on. Only when the user asks for everything at once, go on without stopping.
- **Continue an album:** its folder given, or "next" after a report: read `album.json`, the album's `summary.md` and every `song.py` made so far, then make the next songs. One more song: `uv run -q $S add instrumental/<n> "<song>"`.
- **Change of a song:** edit its `song.py`, changing only what was asked for. Folders 1-4 have no `song.py` because they were made another way: say so and ask whether to compose anew. Folders 5 and 6 are packed with a cover of their own: `cover.tsx` in that folder, then `cover instrumental/5`. A new song title is changed in `song.py` and `album.json`, then build and pack.

For each song, choose from the theme: length (default 3 minutes), tempo, key, one lead instrument and at most one that answers it, two to four that accompany, and four to eight sections of 8-16 bars (under two minutes: 4-8 bars) that tell the theme as a small story in pictures.

| Mood | BPM | Suits |
|---|---|---|
| sleep, rain, night | 55-70 | piano, epiano, warm-pad, cello; no drums |
| calm, nature, morning | 70-85 | nylon, flute, kalimba, harp, strings; shaker or brushes |
| lofi, study, cafe | 72-88, swing .5-.7 | epiano, vibes, nylon, acoustic-bass, room-kit soft; 7th and 9th chords |
| happy, travel, play | 100-120 | steel, marimba, ocarina, pizzicato, tambourine, clap |
| cinematic, longing, hope | 65-90 | piano, strings, horn, cello, choir; grows to one peak |

`uv run -q $S sounds` lists all sounds with their range. There is no gamelan, angklung, suling or kendang: for an Indonesian theme use kalimba, marimba, panflute or nylon with a five-note melody, and say that these are stand-ins.

## 2. Compose `song.py`

```python
song = Song("Rain on the Village", bpm=76, key="D major", swing=.3)   # beats=3 for a waltz
song.inst("Piano", "piano", 0, pan=-5)            # name, sound, dB against the lead
song.inst("Guitar", "nylon", -7, pan=-25)
song.inst("Bass", "acoustic-bass", -5, room=False) # room=False: no reverb (bass, kick)
song.inst("Drums", "brush-kit", -9)
song.ambience("rain", -24)                        # rain wind waves crickets fire, through the whole piece; only when the theme has it

s = song.section("Theme", "Dadd9 | Bm7 | Gmaj7 | A7sus4 A", "Rain on the roof, a lamp goes on")   # name, chords per bar, picture
s.melody("Piano", "a4:1 d5:1 f#5:2 | e5:1.5 d5:.5 b4:2 | d5:4~ | d5:2 -:2")   # note:beats, - rest, ~ held over the bar
s.arp("Guitar", "0 2 3 4 5 4 3 2", step=.5, low="d3", vel=(48, 60))           # vel=(from, to) grows through the section
s.comp("Strings", "0:4", low="g3", n=3)           # chords, beat:length; strum=.03 for guitar
s.bass("Bass", "0:3:1 3:1:5")                     # beat:length:chord step
s.drums("Drums", kick="x.......x.......", hat="..o...o...o...o.")             # one bar; bars=[7] for a fill
s.notes("Harp", [(14, 2, "d5"), (14.5, 1.5, "f#5")])                          # anything else, beats in the section
```

It is Python: keep chords, melodies and patterns in variables and vary them. What makes it music:

- **One theme people can hum.** Two bars with a clear rhythm and one characteristic jump; then answer it, repeat it with another ending, and breathe: a rest or long note at the end of each phrase. Mostly steps and small jumps, within an octave and a half, the highest note once per phrase. Long notes on beats 1 and 3 belong to the chord.
- **It comes back changed.** The theme is heard at least three times: alone, with an answer from the second instrument in its rests, then fuller, higher or with other chords. A contrasting section in between has another rhythm and another chord to start on.
- **Something changes every 4-8 bars**: an instrument enters or leaves, the pattern of the accompaniment, a fill, a bar of rest. Never every instrument all the time.
- **Room for each.** Bass below d3, accompaniment around g2-g4, melody above it. When the melody plays, the others are simple; in its rests they move.
- **Chords lead somewhere.** Not one four-chord loop for the whole piece. Use slash chords for a walking bass, a sus4 that resolves, one surprising chord in the middle part.
- **Arc.** Sparse beginning, highest point at about two thirds, quiet end on the home chord; last note long.

## 3. Build and correct

`uv run -q $S build instrumental/<n>/<k>` (about a minute for 3 minutes of music) plays it in LMMS, sets the levels you asked for, masters the MP3 to -14 LUFS and prints a table and faults.

| It says | Do |
|---|---|
| `SONG ERROR` | Correct that place in `song.py`. |
| `CLASH`, `MELODY` | Another note, unless it is a short dissonance that resolves on purpose. |
| `RANGE`, `LEAP` | Move the line to a fitting octave or instrument. |
| `BURIED`, `BARE` | Thin out or move what plays in the range of the melody first, change levels second. |
| `REPEAT`, `LONG`, `FLAT`, `THEME` | Change the arrangement. |
| `LEVEL` | Raise the `vel` of that part first. |
| `SILENCE`, `CLIPPED`, `SYNC`, `LOUDNESS`, `PEAK` | A technical fault: find the cause. |

Then read the whole `song.py` once as a listener, section by section: what is new now, where is the theme, is it hummable, when would someone skip? Rewrite the weakest section and build again. Do this at least once even when nothing was reported.

## 4. Cover

One cover for the whole album, made with song 1, showing the theme of the album. Write `instrumental/<n>/cover.tsx`, which draws only the picture:

```tsx
import { Glow, Hills, Sky, Stars } from "./nature";
export const Cover = () => (
  <g>{/* square, 0 0 1000 1000, filled to all edges */}
    <Sky c={["#1b2550", "#5a5a94", "#e8a08a"]} /> ...
  </g>
);
```

- `./nature` has sky, clouds, hills, trees, houses, grass, water, rain, snow, leaves, mist and light: read `~/.claude/skills/vid-instrumental-video/assets/video/src/nature.tsx`. It is drawn for 1920x1080: wrap it in `<g transform="translate(-390 0) scale(0.927)">`, which shows its middle. `./music` gives `rnd`. Draw everything else yourself, soft and without outlines. Nothing moves; use `t={5}` where a time is needed.
- **One main thing** from the album's theme, large in the middle (about y 280-840), light against dark or dark against light; it must be clear at the size of a stamp.
- No text and no logo in it: the script puts the album title at the top (y 70-190) and the artist's watermark at the bottom (y 885-960). Keep both places calm and not too light, without reflections or grass running through the letters.

`uv run -q $S cover instrumental/<n>` makes `cover.jpg`, 3000x3000. Look at it, correct, and make it again: is the main thing well drawn, are title and watermark easy to read, is there no empty edge? Make it again when the album title changes.

When the user wants to release a song alone before the album, it needs a cover of its own: `cover.tsx` in the song's folder, then `cover instrumental/<n>/<k>`. It is a separate picture for the distributor; the MP3 keeps the album's cover, name and track number, so tell the user to check title, cover and release name in the distributor's form.

## 5. Finish

1. `uv run -q $S pack instrumental/<n>/<k>` writes the MP3 (with cover, title, artist, album, track number, genre and year) and the ZIP, opens the ZIP in another place to prove it works, and never overwrites a version the user has.
2. The song's `summary.md`, in English, replaces `onprogress`: `# Song <k>: <Title>` (`<k>` is the folder), theme, mood, BPM, key, instruments, and a table of time, section, music and picture.
3. `uv run -q $S tags instrumental/<n>` after any change of `album.json` or the cover (order, a song added or taken out of `songs`, year, codes): it writes the info into the newest MP3 of every song without touching the sound, and lists what is still missing. The order of `songs` is the playing order; folders keep their numbers. Distributor codes the user gives go into `album.json`. Changed files that were uploaded before must be uploaded again: say so.
4. Report in simple English, short: the paths of MP3, ZIP and cover, the sections with their times, what you could not judge, and that `/vid-instrumental-video instrumental/<n>/<k>` makes the video, and which songs are still to come. Ask for three things: is the melody pleasant, does any instrument sound fake or too loud, where is it boring. First time only: `README.txt` in the ZIP explains the one instrument file that must be copied into LMMS once.

Upload only when asked. The instruments are GeneralUser GS; its licence allows commercial music.

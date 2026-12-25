---
name: vid-children-song-draft
description: Use when turning an idea into a new children's sing-along song for this project (song/<id>/ - lyrics, melody, backing), or when revising one. Not for stories or narrated explainers.
argument-hint: <song idea, or song folder to revise> [notes]
---

# Draft a children's sing-along song

Write an **original** song into `song/<id>/` (the reserved folder, or the one given). Never copy another channel's melody, lyrics or characters; take only the pacing and the formula from a reference.

## Reserve the folder first

When no folder was given, do this from the project root before any question, research or writing, so that drafts running at the same time get different numbers:

```
mkdir -p song && n=$(ls song | grep -xE '[0-9]+' | sort -n | tail -1); n=$((${n:-0}+1))
until mkdir song/$n 2>/dev/null; do [ -d song/$n ] || break; n=$((n+1)); done
echo onprogress > song/$n/summary.md && echo song/$n
```

That folder is yours: the finished `summary.md` replaces the placeholder. A `summary.md` that says only `onprogress` belongs to another run; write to it only when the user names that folder. If you stop before finishing, tell the user which folder is left.

## Formula (ages 1-3)

- One verse repeated per subject; only that word and its sound change. 4 verses is the usual length.
- A verse is exactly 4 lines of 8 beats each, then a 2-bar cheer. Line 2 is the sound words (it drives the close-up with pop-out words). Lines 1 and 3 are normally the same.
- Short everyday Indonesian. Happy and energetic by default: 108-120 BPM, major key, stepwise melody.
## Theme and characters

- **Main characters, in every song:** an older sister (*Kakak*) and her younger brother (*Adik*). Do not replace them or add other leads.
- **Everything else is free:** theme, places, time of day, animals, vehicles, objects, side characters. Never steer the idea toward what the template video already draws; `vid-children-song-do` draws what the song needs.
- In `summary.md`, describe per verse the setting, what appears, what Kakak and Adik do, and any new drawing needed.

## Write words the singer can say

The singing voice (CHiAKi) was never trained on Indonesian. From real runs:

| Came out clearly | Kept failing |
|---|---|
| meong; di kebun yang hijau; ada sapi di sana (in their best takes; a few takes can still miss) | ada kucing/anjing/kambing di sana; guk; kucing kecil bilang meong |

Prefer open syllables (vowel at the end), one syllable per beat, and few consonant clusters. Every new line is a risk until its take is heard.

## Files

| File | Content |
|---|---|
| `summary.md` | Indonesian: theme, age, mood, full lyrics, art per verse, credit line **Vocal: CHiAKi (DiffSinger)** |
| `song.json` | Everything the voice and video are made from. Shape: `references/song-example.json` |
| `song.strudel` | Backing. Start from `references/backing.strudel`; keep it original to the new song |

`song.json` (the example is song 1: copy its shape, not its words or tune; the same goes for `backing.strudel`):
- `name` (file name of the MP3 and MP4), `title` (title card), `goodbye` (end card), `bpm`, `transpose` (semitones), `intro_bars`, `outro_bars` (2 and 2; more for long songs). Optional `cheer_style`: a Qwen instruction replacing the default excited cheer, e.g. soft spoken narration for a lullaby.
- `verses[]`: `id` (also names the cheer clip), `art` (name of the drawing this verse needs, any new name is fine), `lines` (4 line names), `reply` (the text Qwen cheers).
- `lines.<name>.words`: `[[word, number of syllables], ...]` - also the on-screen lyrics.
- `lines.<name>.syllables`: `[onset sounds, vowel, coda sounds, MIDI note, beats]`. Sounds are space separated: `a ax b ch d dj e f g h i j k l m n ng ny o p r s t u w z`, plus `u_ i_`, which go in the coda slot ("hai" = `["h","a","i_",…]`). Note: `ax` is the "e" in *ke*, `dj` is Indonesian "j", `j` is Indonesian "y", `ch` is "c".
- Beats per line add up to 7.5 at most (the rest is a breath).
- `transpose` shifts the sung notes; apply the same `.transpose()` to every pitched part in `song.strudel` (`check` cannot catch a missed one).

In `song.strudel`: `setcpm(<bpm>/4)`, 1 cycle = 1 bar, and `arrange` = intro_bars, then per verse 8 + 2 bars, then outro_bars. The `tune` doubles the sung notes (written notes, before transpose) and `chords` follows them.

## Finish

Run `~/.local/share/chiaki/venv/bin/python ~/.claude/skills/vid-children-song-child-audio/scripts/make_song.py song/<id> check` (if the venv is missing, first `bash ~/.claude/skills/vid-children-song-child-audio/scripts/setup.sh`) and fix what it reports.

Then show the user the lyrics and **stop for their approval**. Do not render anything before it. After approval, the user starts the build with `/vid-children-song-do song/<id>`.

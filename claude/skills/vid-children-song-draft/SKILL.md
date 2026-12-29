---
name: vid-children-song-draft
description: Use when turning an idea into a new children's sing-along song for this project (song/<id>/), when the user wants a Google Flow Music or Suno prompt for a children's song, or when revising such lyrics or prompts. Not for stories or narrated explainers.
argument-hint: <song idea, or song folder to revise> [notes]
---

# Draft a children's sing-along song

Interview, write original lyrics, then give the user two prompts ready to paste: Google Flow Music and Suno. The user makes the song there; `/vid-children-song-do` turns the finished song into the video. No audio or video is made here.

Never copy another song's melody, lyrics or characters; take only the pacing from a reference.

## 1. Reserve the folder

When no folder was given, do this from the project root before any question, so that drafts running at the same time get different numbers:

```
mkdir -p song && n=$(ls song | grep -xE '[0-9]+' | sort -n | tail -1); n=$((${n:-0}+1))
until mkdir song/$n 2>/dev/null; do [ -d song/$n ] || break; n=$((n+1)); done
echo onprogress > song/$n/summary.md && echo song/$n; head -qn1 song/*/summary.md
```

The last command lists the titles of earlier songs: choose another theme and hook. A `summary.md` that says only `onprogress` belongs to another run unless the user names that folder. If you stop early, tell the user which folder is left.

A folder given that holds `song.json` and `song.strudel` is an old draft: keep its approved lyrics, and write the files of step 4 beside the old ones.

## 2. Interview

`AskUserQuestion`, in the user's language, all missing answers in one call. Leave out every question the user already answered, theme included. Put your recommendation first.

| Ask | Options to offer |
|---|---|
| **Theme** | three concrete ideas that fit the request, not used in earlier songs |
| **Condition**: when is it sung, in what mood | play and dance; daily routine (bath, meals, tidying); learning (numbers, colours); bedtime |
| **Tempo** | slow 70-85 BPM, medium 95-110, fast 115-130 |
| **Length** | 60 s, 90 s, 2 minutes, 3 minutes |

Then one second call for what is still open: language (Indonesian is the default), singer (one warm adult woman is the default; man; duet of an adult woman and man), and words, moves or things that must or must not be in it.

If the user asks for children's voices: say that Google's checks cover "minor voices" and that such voices often sound unnatural, and recommend bright adult voices. If they still want them, write it that way in both prompts and take `child vocals` out of the Exclude box.

If the condition and the tempo clash (bedtime, fast), say so and propose one.

## 3. Lyrics

- For ages 1-3 unless told otherwise: short everyday words, at most 45 characters a line, one idea a line, a chorus that returns with the same words.
- **Length:** one line lasts about 2 bars = `480 / BPM` seconds. Lines = (length − 10 s for intro, breaks and ending) ÷ that. At 105 BPM, 60 s is about 11 lines. Count every repeat; one line more or less is fine.
- Every line shows something: a thing, a sound or a move that can appear on its word. Counting goes one by one.
- The leads of the video are always Kakak (older sister) and Adik (younger brother). Everything else is free. Their names are in the lyrics only where they should be sung.
- Choose key, exact BPM and two or three lead instruments to suit the condition.
- One join-in moment: a short question or sound that the backing singers answer, in round brackets: `Sudah bersih? (Sudah!)`.

Show the lyrics with the title, BPM, key, estimated length and a one-line scene idea per section, and **wait for approval**. Revise until approved.

## 4. Files

- `lyrics.txt`: the approved lyrics exactly as sung, every repeat written out. Tags on their own row, only these: `[Intro]`, `[Verse]`, `[Chorus]`, `[Bridge]`, `[Instrumental]`, `[Outro]`.
- `prompt.md`: the two prompts in the form below. The lyrics in both are those of `lyrics.txt`, unchanged.
- `summary.md`, in Indonesian, replaces `onprogress`:

```
# Lagu <id>: <Title>

Status: menunggu lagu
Umur 1-3 · <language> · <BPM> BPM · <key> · target <length> · <condition and mood>
Tokoh: Kakak, Adik, <others>

| Bagian | Lirik | Tempat dan adegan |
|---|---|---|
```

One row per section: its own place, what appears on which word, what Kakak and Adik do. At least three places a minute.

### prompt.md

Fill this in; the example shows the form, not the instruments or mood to reuse. Style text is English and says what **is** heard. What must stay out goes only in Suno's Exclude box, because Flow Music has no such box.

~~~
## Google Flow Music (satu kotak prompt)

```
Create an original children's sing-along called "Cuci Tangan", about 60 seconds long, 105 BPM, C major, 4/4.
Playful and warm bath-time mood. Ukulele, hand claps, light percussion and soft bass, with a short two-bar intro and a clean ending.
One warm, bright adult female lead sings in clear Indonesian. A small group of cheerful adult backing singers sings the words in round brackets.
Simple stepwise melody, the same tune for every chorus, one note per syllable, vocal close and easy to understand, uncluttered mix.
Sing exactly these lyrics, in this order.

Lyrics:
[Verse]
...
```

## Suno (mode Custom)

**Title**
```
Cuci Tangan
```
**Style of Music**
```
children's sing-along, 105 BPM, C major, playful, warm, bath-time mood, ukulele, hand claps, light percussion, soft bass, warm bright adult female lead, clear Indonesian, cheerful adult group answers, simple stepwise melody, short intro, clean ending, vocal close
```
**Exclude Styles**
```
child vocals, distorted guitar, heavy bass, trap hi-hats, autotune, dark mood, long intro, vocal runs, whispering
```
**Lyrics**
```
[Verse]
...

[End]
```
~~~

- `[End]` in Suno is the only addition to the lyrics.
- Who sings what is said in the style text (duet: "the woman sings the first verse, the man the second, both sing every chorus"). Tags carry no names, roles or instruments, and no sung line starts with a label such as `Kakak:`; the tool may sing them.
- No artist, band or existing song is named.
- Suno limits (from guides, not from Suno): style 1000 characters, lyrics 5000.

## 5. Hand over

Show both prompts in full in the reply, in code blocks, not only the path. Name any wish that was not followed. Then:

1. Make a few takes; keep the one that sings every word clearly. In Flow Music, tempo and length can also be set in the Style panel (`/style`). Neither tool promises the exact length or tempo; the video follows the song.
2. Give the song to the video step, either way:
   - download it (WAV or MP3) into `song/<id>/`, then `/vid-children-song-do song/<id>`
   - Flow Music share link or public Drive link: `/vid-children-song-do song/<id> <link>`. A Suno link does not work: download the file.
3. If the singer changed words and the user likes the take, they should say which words: a changed word is not always noticed later, and the video would show the old one.

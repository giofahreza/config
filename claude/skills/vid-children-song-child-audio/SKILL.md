---
name: vid-children-song-child-audio
description: Use when vid-children-song-do needs a song's audio, or to re-sing lines, add the user's own recording, or diagnose a failed or unclear vocal, cheer or backing render.
argument-hint: <song folder, e.g. ./song/1>
---

# Children's song audio

Strudel backing, CHiAKi verses, Qwen cheers, one MP3. `song.json` and `song.strudel` are the spec: do not change words, notes or tempo without the user's approval.

`PY=~/.local/share/chiaki/venv/bin/python`, `S=~/.claude/skills/vid-children-song-child-audio/scripts`

| Step | Command |
|---|---|
| 0. Machine setup (safe to repeat; first time downloads ~1 GB) | `bash $S/setup.sh` |
| 1. Validate | `$PY $S/make_song.py song/<id> check` |
| 2. Backing (needs the video project from `vid-children-song-do` step 2 for its Chrome) | `node $S/render_backing.js song/<id>` |
| 3. Verses | `$PY $S/make_song.py song/<id> vocals` |
| 4. Cheers (skip only if `out/qwen/raw/<verse id>.wav` all exist and `out/qwen/config.json` has the same texts as the `reply` values) | `zsh -ic "$PY $S/make_song.py song/<id> replies"` |
| 5. Mix | `$PY $S/make_song.py song/<id> mix` |

`IOGW_BASE_URL` / `IOGW_API_KEY` are only in interactive zsh. Never print them or write them to a file.

## Vocals take a long time and a lot of memory

Roughly 15 s per take, up to 10 takes per line, several GB of RAM. Check `free -h` first, and run it in the background. It saves each best take as it goes and skips finished lines, so if it is killed, run the same command again.

## Unclear lines: stop and ask

Exit code 2 and `UNCLEAR LINES` means speech recognition could not make out those lines in any take (`out/vocals.json` has what it heard). Stop, show the user each line with what was heard and where its clip is (`out/vocals/<line>.wav`), and let them choose:

- **change the words** (edit `song.json`, rerun `vocals`),
- **record it themselves**: save `song/<id>/recordings/<line>.wav`,
- **accept it**: after they have listened, `make_song.py song/<id> accept <line>`,
- **more takes** once: `vocals --lines <line> --takes 30`.

While waiting you may still run the cheers (step 4); do not mix.

After their choice:
- **New words:** update `words` and `syllables` in `song.json` and the lyrics in `summary.md`, have the user approve them, run `check`, then `vocals`.
- **Recording:** `wav`, `m4a` or `mp3` of that line only, sung to the backing's tempo, at most 2 bars (480 / bpm seconds); leading and trailing silence is trimmed. Then run `mix`.
- **Accepted:** run `mix`.

| Tempting | Why not |
|---|---|
| Keep re-rendering or swapping sounds until it passes | Tried at length on song 1: one "ada" line stayed wrong in 40+ takes. Ask. |
| Accept it yourself, "it's close" | Toddlers copy what they hear. Only the user can accept. |
| Change a word quietly so it passes | The lyrics are approved by the user. |

A recognised line can still sound wrong: tell the user you cannot hear, and give them the MP3 to check.

## Other failures

Any other non-zero exit (`CHECK FAILED`, `AUDIO FAILED`, `MIX FAILED`, backing error): stop and report it. No other TTS engine or singer, no silent backing.

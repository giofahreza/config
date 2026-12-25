---
name: vid-children-song-child-breakdown
description: Use when a children's song has its mixed MP3 and needs lyric and shot timing written to production.md and synced into its video project, or when timing changed (words, tempo, verses).
argument-hint: <song folder, e.g. ./song/1>
---

# Children's song timing

Run `python3 ~/.claude/skills/vid-children-song-child-breakdown/scripts/breakdown.py song/<id>`.

It writes `song/<id>/production.md` (start and end of every shot and lyric line) and copies `song.json` and the MP3 into `song/<id>/video/`. The video reads its timing from that `song.json`, so **rerun this after any change to `song.json` or the mix**, before rendering. Never edit times by hand.

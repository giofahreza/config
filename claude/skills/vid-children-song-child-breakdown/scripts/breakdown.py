#!/usr/bin/env python3
"""Writes <song>/production.md (lyric and shot times) and puts song.json + the mix into the video project.

  breakdown.py <song-folder>      (after make_song.py mix)
"""
import json, shutil, sys
from pathlib import Path

here = Path(sys.argv[1]).resolve()
song = json.loads((here / "song.json").read_text())
mp3 = here / f"out/{song['name']}.mp3"
if not mp3.exists() or not (here / "video/src").is_dir():
    sys.exit(f"BREAKDOWN FAILED: need {mp3} and {here / 'video/src'}")
bar = 240 / song["bpm"]
intro = song["intro_bars"] * bar
shots = ["shot 1", "shot 2 (kata bunyi)", "shot 3", "shot 4", "sorak"]   # what happens in each is in summary.md
rows, lyric = [f"| 0.00 | {intro:.2f} | Judul | - |"], []
for k, v in enumerate(song["verses"]):
    start = intro + k * 10 * bar
    for i in range(5):
        a = start + 2 * i * bar
        words = v["reply"] if i == 4 else " ".join(w for w, _ in song["lines"][v["lines"][i]]["words"])
        rows.append(f"| {a:.2f} | {a + 2 * bar:.2f} | {v['id']}: {shots[i]} | {words} |")
end = intro + len(song["verses"]) * 10 * bar
rows.append(f"| {end:.2f} | {end + song['outro_bars'] * bar + 1:.2f} | Penutup: {song['goodbye']} | - |")
(here / "production.md").write_text(
    f"# {song['title']}: produksi\n\nDibuat oleh breakdown.py dari song.json; jangan diedit tangan.\n\n"
    f"{song['bpm']} BPM, 1920x1080, 30 fps. Kredit: **Vocal: CHiAKi (DiffSinger)**\n\n"
    "| Mulai | Selesai | Shot | Lirik |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
(here / "video/public").mkdir(exist_ok=True)
shutil.copy2(mp3, here / "video/public/song.mp3")
shutil.copy2(here / "song.json", here / "video/src/song.json")
print("BREAKDOWN OK:", here / "production.md")

# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy", "librosa", "faster-whisper"]
# ///
"""Turn a finished song into a song folder with a video project that already knows when every word is sung.

  uv run -q prepare.py [audio link or path] [--song song/<id>] [--lyrics FILE] [--title T] [--lang id]

Run from the project root. Without --song it reserves the next free song/<n>. With --song it works there: without a
link or path it takes the one audio file lying in that folder that was not used before; finished steps are skipped, the word times are always
measured again; another audio file than last time replaces it, and the old one moves to out/old-<n>/.
"""
import argparse, difflib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("audio", nargs="?"); ap.add_argument("--lyrics"); ap.add_argument("--title")
ap.add_argument("--lang"); ap.add_argument("--song")
a = ap.parse_args()


def fail(msg):
    if not a.song and "song" in globals() and not any((song / "out").glob("original.*")):
        shutil.rmtree(song)          # the folder this run just made, still without audio
    sys.exit(f"PREPARE FAILED: {msg}")


def run(*cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        fail(f"{cmd[0]}: {(r.stderr or r.stdout)[-600:]}")
    return r.stdout


# 1. folder ---------------------------------------------------------------------------------------------------
if a.song:
    song = Path(a.song).resolve()
    if not song.is_dir():
        fail(f"no folder {song}")
else:
    if not a.audio:
        fail("give the audio link or path")
    if "://" not in a.audio and not Path(a.audio).expanduser().is_file():
        fail(f"no file {a.audio}")
    root = Path("song"); root.mkdir(exist_ok=True)
    n = max([int(p.name) for p in root.iterdir() if p.name.isdigit()], default=0) + 1
    while True:
        try:
            (root / str(n)).mkdir(); break
        except FileExistsError:
            n += 1
    song = (root / str(n)).resolve()
    (song / "summary.md").write_text("onprogress\n")
out, video = song / "out", song / "video"
out.mkdir(exist_ok=True)
old = json.loads((video / "src/song.json").read_text()) if a.song and (video / "src/song.json").exists() else {}
a.lang = a.lang or old.get("lang", "id")
print("FOLDER", song, flush=True)

# 2. audio ----------------------------------------------------------------------------------------------------
KINDS = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus", ".aac", ".mp4", ".webm"}


def download(url, to):
    run("curl", "-fsSL", "--proto", "=https,http", "--max-time", "300", "--max-filesize", "300M", "-o", to, "--", url)


original = next(iter(out.glob("original.*")), None)
if not a.audio:
    used = {p.read_bytes() for p in [*out.glob("original.*"), *out.glob("old-*/original.*")]}
    found = [p for p in sorted(song.iterdir()) if p.is_file() and p.suffix.lower() in KINDS and p.read_bytes() not in used]
    if not found and not original:
        fail(f"no audio yet: put the song file in {song}, or give its link")
    if len(found) > 1:
        fail(f"several audio files in {song}, give the path of the right one: " + ", ".join(p.name for p in found))
    if found: a.audio = str(found[0])
if a.audio:
    tmp = out / "download"
    if "://" in a.audio:
        m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:.*&)?id=)([\w-]+)", a.audio)
        download(f"https://drive.usercontent.google.com/download?id={m[1]}&export=download&confirm=t" if m else a.audio, tmp)
        page = tmp.read_bytes()[:3_000_000] if tmp.stat().st_size < 3_000_000 else b""
        if b"<html" in page[:2000].lower():      # a song page: Flow Music names its audio file in the page's metadata
            m = re.search(r'<meta property="og:audio" content="(https://[^"]+)"', page.decode("utf-8", "replace"))
            if not m:
                tmp.unlink()
                fail("Google Drive did not give the file. Is it shared with 'anyone with the link'?" if "drive.google" in a.audio else
                     "that link is a web page without an audio file (Suno, or a private song). Download the song there and give the file")
            download(html.unescape(m[1]), tmp)
    else:
        if not Path(a.audio).expanduser().is_file():
            fail(f"no file {a.audio}")
        shutil.copy2(Path(a.audio).expanduser(), tmp)
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name:format=format_name", "-of", "json", str(tmp)], capture_output=True, text=True)
    if r.returncode or not json.loads(r.stdout).get("streams"):
        tmp.unlink()
        fail("that is not an audio file. For a Drive link: is it shared with 'anyone with the link'?")
    if original and original.read_bytes() == tmp.read_bytes():
        tmp.unlink()
    else:
        if original:
            n = 1
            while (out / f"old-{n}").exists(): n += 1
            old_dir = out / f"old-{n}"; old_dir.mkdir()
            for p in (original, out / "vocals.wav", video / "public/song.mp3"):
                if p.exists(): p.rename(old_dir / p.name)
            print("OTHER AUDIO than last time; the old one is in", old_dir, flush=True)
        fmt = json.loads(r.stdout)["format"]["format_name"].split(",")[0].replace("mov", "m4a")
        original = tmp.rename(out / f"original.{fmt}")
probe = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags:stream_tags", "-of", "json", original))
tags = {k.lower(): v for s in [*probe.get("streams", []), probe["format"]] for k, v in s.get("tags", {}).items()}
length = float(probe["format"]["duration"])

# 3. video project (installs while the audio is analysed) -------------------------------------------------------
if not video.exists():
    shutil.copytree(HERE.parent / "assets/video", video)
(video / "public").mkdir(exist_ok=True)
npm = None if (video / "node_modules").exists() else subprocess.Popen(
    "npm install --silent --no-audit --no-fund && npx remotion browser ensure", shell=True, cwd=video, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
if not (video / "public/song.mp3").exists():
    codec = ["-c:a", "copy"] if original.suffix == ".mp3" else ["-c:a", "libmp3lame", "-b:a", "256k"]
    run("ffmpeg", "-v", "error", "-y", "-i", original, "-vn", "-map_metadata", "-1", *codec, video / "public/song.mp3")

# 4. the voice alone --------------------------------------------------------------------------------------------
vocals = out / "vocals.wav"
if not vocals.exists():
    print("separating the voice ...", flush=True)
    run("ffmpeg", "-v", "error", "-y", "-i", original, "-vn", "-ar", "44100", "-ac", "2", out / "full.wav")
    run("uv", "run", "-q", HERE / "separate.py", out / "full.wav", out / "vocals.part.wav", env={**os.environ, "UV_TORCH_BACKEND": "cpu"})
    (out / "vocals.part.wav").rename(vocals); (out / "full.wav").unlink()

# 5. what is sung when -------------------------------------------------------------------------------------------
import librosa
import numpy as np

FIT, EXTRA = 0.45, 1.3     # average word score; seconds of voice without a word
MODELS = {"id": "indonesian-nlp/wav2vec2-large-xlsr-indonesian", "en": "facebook/wav2vec2-base-960h"}   # both Apache-2.0
if a.lang not in MODELS:
    fail(f"--lang must be one of {', '.join(MODELS)}")
y, sr = librosa.load(vocals, sr=16000)
if librosa.feature.rms(y=y).max() < 0.01:
    fail("no singing found in this audio")

lyrics_file = song / "lyrics.txt"
tag = next((v for k, v in tags.items() if k.startswith("lyrics") or k == "unsyncedlyrics"), "")
if a.lyrics:
    lyrics_file.write_text(Path(a.lyrics).read_text()); source = "given"
elif lyrics_file.exists():
    source = "lyrics.txt"
elif len(tag.split()) > 5:
    lyrics_file.write_text(tag.replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"); source = "inside the file"
else:
    print("no lyrics: writing down what is heard ...", flush=True)
    from faster_whisper import WhisperModel
    segments, _ = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=6).transcribe(
        y, language=a.lang, condition_on_previous_text=False)
    text = "\n".join(s.text.strip() for s in segments)
    if not text.strip():
        fail("speech recognition heard no words; ask the user for the lyrics")
    lyrics_file.write_text(text + "\n"); source = "GUESSED"

words_of = lambda s: re.findall(r"\w+", re.sub(r"\[.*?\]", " ", s).lower())
if source in ("given", "lyrics.txt") and len(tag.split()) > 5 and words_of(tag) != words_of(lyrics_file.read_text()):
    (out / "lyrics-from-file.txt").write_text(tag.strip() + "\n")
    print("LYRICS IN THE AUDIO FILE DIFFER from lyrics.txt (saved as out/lyrics-from-file.txt):")
    x, z = words_of(lyrics_file.read_text()), words_of(tag)
    for op, i, j, k, m in difflib.SequenceMatcher(None, x, z, False).get_opcodes():
        if op != "equal": print(f"  '{' '.join(x[i:j])}' -> '{' '.join(z[k:m])}'")

sections, lines = [], []
for row in lyrics_file.read_text().splitlines():
    row = row.strip()
    if re.fullmatch(r"\[.*\]", row):
        sections.append({"name": row[1:-1], "line": len(lines)})
    elif re.search(r"\w", row):
        lines.append([w.strip("()") for w in row.split() if re.search(r"\w", w)])   # ( ) marks the backing singers
if not lines:
    fail(f"no lyrics in {lyrics_file}")

print("placing the words ...", flush=True)
DIGITS = dict(zip("1 2 3 4 5 6 7 8 9 10".split(), "satu dua tiga empat lima enam tujuh delapan sembilan sepuluh".split()))
say = lambda w: DIGITS.get(re.sub(r"\W", "", w), w) if a.lang == "id" else w
work = out / "align"; work.mkdir(exist_ok=True)
run("ffmpeg", "-v", "error", "-y", "-i", vocals, "-ac", "1", "-ar", "16000", work / "voice.wav")
(work / "words.json").write_text(json.dumps([[say(w) for w in l] for l in lines]))
run("uv", "run", "-q", HERE / "align.py", work / "voice.wav", work / "words.json", work / "times.json", MODELS[a.lang], env={**os.environ, "UV_TORCH_BACKEND": "cpu"})
spans = json.loads((work / "times.json").read_text())
(work / "voice.wav").unlink()
N = len(spans)
timed, unsure, i = [], {}, 0
for l, words in enumerate(lines):
    timed.append([[w, spans[i + k][0]] for k, w in enumerate(words)])
    weak = [w for k, w in enumerate(words) if spans[i + k][2] < 0.15]
    if weak: unsure[l] = weak
    i += len(words)
fit = float(np.mean([s[2] for s in spans]))
# singing that no word of the lyrics accounts for
level = librosa.amplitude_to_db(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0], ref=np.max) > -30
edges = [0.0] + [t for s in spans for t in s[:2]] + [len(y) / sr]
extra = [(p, q, float(level[int(p * 100):int(q * 100)].sum() / 100)) for p, q in zip(edges[::2], edges[1::2])]

# 6. beat, mouth, length -------------------------------------------------------------------------------------------
mix, _ = librosa.load(video / "public/song.mp3", sr=22050)
_, beats = librosa.beat.beat_track(y=mix, sr=22050, units="time")
if len(beats) < 8:
    fail("no beat found")
gaps = np.diff(beats)
slope, first = np.polyfit(np.arange(len(beats)), beats, 1)
steady = float(gaps.std() / gaps.mean())
loud = librosa.feature.rms(y=mix, hop_length=2205)[0]
sound_end = (np.nonzero(loud > 0.02 * loud.max())[0].max() + 1) / 10
duration = round(float(min(max(sound_end, spans[-1][1] + 2) + 2, max(length, spans[-1][1] + 3))), 2)
v24, _ = librosa.load(vocals, sr=24000)
r = librosa.feature.rms(y=v24, frame_length=1600, hop_length=800)[0]
r = np.clip(r / np.percentile(r[r > 0.05 * r.max()], 90), 0, 1); r[r < 0.12] = 0
(video / "src/mouth.json").write_text(json.dumps([round(float(v), 2) for v in r]))

drafted = re.match(r"# Lagu \w+: (.+)", (song / "summary.md").read_text()) if (song / "summary.md").exists() else None
title = a.title or old.get("title") or (drafted and drafted[1].strip()) or tags.get("title") or (Path(a.audio).stem if a.audio and "://" not in a.audio else "Ayo Bernyanyi")
row = lambda l: "    " + json.dumps(l, ensure_ascii=False)
data = {"title": title, "goodbye": old.get("goodbye", "Sampai jumpa!" if a.lang == "id" else "See you soon!"), "lang": a.lang, "beat": round(float(slope), 4), "beat0": round(float(first), 2), "duration": duration, "sections": sections}
(video / "src/song.json").write_text(json.dumps(data, ensure_ascii=False)[:-1] + ', "lines": [\n' + ",\n".join(map(row, timed)) + "\n] }\n")

if npm:
    _, err = npm.communicate()
    if npm.returncode: fail(f"npm install: {err[-600:]}")

# 7. report ---------------------------------------------------------------------------------------------------------
print(f"\n{'PREPARE OK' if fit >= FIT else 'LYRICS DO NOT FIT the singing, these times are worthless:'}  {song}\ntitle: {title} | artist in the file: {tags.get('artist', '-')} | {length:.1f} s, video {duration} s | {60 / slope:.0f} BPM")
print(f"lyrics: {source} ({len(lines)} lines, {N} words), fit {fit:.2f}")
if source == "GUESSED": print("LYRICS GUESSED: they were written down by speech recognition; the user must correct them first")
if steady > 0.12: print(f"TEMPO NOT STEADY ({steady:.2f}): hops on the beat may drift")
for l, words in unsure.items(): print(f"CHECK line {l} at {timed[l][0][1]}: unclear: {' '.join(words)}")
for p, q, v in extra:
    if v > EXTRA: print(f"SUNG BUT NOT IN THE LYRICS? {p:.1f}-{q:.1f} s")
for l, t in enumerate(timed):
    if sum(len(w) + 1 for w, _ in t) > 46: print(f"LONG line {l}: split it in lyrics.txt")
for l, t in enumerate(timed): print(f"{l:3d} {t[0][1]:7.2f}  {' '.join(w for w, _ in t)}")
if fit < FIT: sys.exit(2)

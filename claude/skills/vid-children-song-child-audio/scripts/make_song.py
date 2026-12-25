#!/usr/bin/env python3
"""Vocals and mix for one children's song described by <song>/song.json.

  make_song.py <song> check                       validate song.json and song.strudel
  make_song.py <song> vocals [--takes N] [--lines a,b]   CHiAKi sings each line; resumes, exit 2 if lines are unclear
  make_song.py <song> accept a,b                  the user listened and accepts these unclear lines
  make_song.py <song> replies                     Qwen sings the cheers (needs IOGW_BASE_URL, IOGW_API_KEY)
  make_song.py <song> mix                         backing + vocals + cheers -> out/<name>.mp3

A file <song>/recordings/<line>.wav (or .m4a/.mp3) replaces the computer voice for that line.
Run with ~/.local/share/chiaki/venv/bin/python (see setup.sh).
"""
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf, librosa

B = Path.home() / ".local/share/chiaki/Chiaki"
SR, HOP = 44100, 512
FPS = SR / HOP
LEAD = .5
MAX_ERROR = .15          # above this, or first word not recognised, a line counts as unclear

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("song", type=Path)
p.add_argument("cmd", choices=["check", "vocals", "accept", "replies", "mix"])
p.add_argument("names", nargs="?")
p.add_argument("--takes", type=int, default=10)
p.add_argument("--lines")
args = p.parse_args()
HERE = args.song.resolve()
OUT, VOC = HERE / "out", HERE / "out/vocals"
REPORT = OUT / "vocals.json"
SONG = json.loads((HERE / "song.json").read_text())
BEAT = 60 / SONG["bpm"]
BAR = 4 * BEAT
TOTAL_BARS = SONG["intro_bars"] + 10 * len(SONG["verses"]) + SONG["outro_bars"]


def key_of(name):
    """changes whenever something that alters the sung audio changes"""
    return hashlib.sha1(json.dumps([SONG["lines"][name], SONG["bpm"], SONG["transpose"]]).encode()).hexdigest()[:12]


def recording(name):
    return next((f for e in ("wav", "m4a", "mp3") for f in [HERE / f"recordings/{name}.{e}"] if f.exists()), None)


def used_lines():
    return list(dict.fromkeys(n for v in SONG["verses"] for n in v["lines"]))


def check():
    bad = []
    table = json.load(open(B / "files/phonemes.json"))
    for v in SONG["verses"]:
        if len(v["lines"]) != 4:
            bad.append(f"verse {v['id']}: needs exactly 4 lines (8 bars)")
        if not v.get("reply"):
            bad.append(f"verse {v['id']}: needs a 'reply' cheer")
        bad += [f"verse {v['id']}: unknown line '{n}'" for n in v["lines"] if n not in SONG["lines"]]
    for name, line in SONG["lines"].items():
        syl = line["syllables"]
        beats = sum(s[4] for s in syl)
        if beats > 7.5:
            bad.append(f"line {name}: {beats} beats; a line is 8 beats and needs at least 0.5 to breathe")
        if sum(c for _, c in line["words"]) != len(syl):
            bad.append(f"line {name}: syllable counts in 'words' do not add up to {len(syl)} syllables")
        for on, vowel, coda, note, _ in syl:
            bad += [f"line {name}: unknown sound '{s}'" for s in (on + " " + vowel + " " + coda).split() if "id/" + s not in table]
            if not 55 <= note + SONG["transpose"] <= 76:
                bad.append(f"line {name}: note {note} + transpose is outside the comfortable range 55-76")
    code = (HERE / "song.strudel").read_text()
    if f"setcpm({SONG['bpm']}/4)" not in code:
        bad.append(f"song.strudel needs setcpm({SONG['bpm']}/4)")
    if bad:
        sys.exit("CHECK FAILED:\n  " + "\n  ".join(bad))
    print(f"CHECK OK: {len(SONG['verses'])} verses, {TOTAL_BARS} bars, {TOTAL_BARS * BAR:.0f}s")


def vocals():
    import onnxruntime as ort
    from faster_whisper import WhisperModel
    VOC.mkdir(parents=True, exist_ok=True)
    report = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    beat, transpose = BEAT, SONG["transpose"]
    todo = []
    for name in (args.lines.split(",") if args.lines else used_lines()):
        old = report.get(name, {})
        if recording(name):
            print(f"{name:16} uses your recording")
        elif old.get("key") == key_of(name) and (VOC / f"{name}.wav").exists() and (not old["unclear"] or not args.lines):
            continue
        else:
            todo.append(name)
    if todo:
        load = lambda f: ort.InferenceSession(str(B / f), providers=["CPUExecutionProvider"])
        ling, durm = load("files/linguistic-dur.onnx"), load("files/dur.onnx")
        lingv, var = load("files/linguistic-variance.onnx"), load("files/variance.onnx")
        ac, voc = load("files/acoustic.onnx"), load("dsvocoder/chiaki_vocoder_2026.12.2.onnx")
        emb = lambda f, n: np.repeat(np.fromfile(B / f, np.float32)[None, None], n, 1)
        table = json.load(open(B / "files/phonemes.json"))
        asr = WhisperModel("medium", device="cpu", compute_type="int8")

    def render(syllables):
        # groups start on each vowel, so vowels land on the beat; a model predicts every sound's length
        groups, t, notes = [[["SP"], 0.0, None]], LEAD, []
        for on, v, co, n, b in ((o.split(), v, c.split(), n, b) for o, v, c, n, b in syllables):
            groups[-1][0] += ["id/" + c for c in on]
            groups.append([["id/" + v] + ["id/" + c for c in co], t, n + transpose])
            notes.append((t, n + transpose))
            t += b * beat
        groups.append([["SP"], t, None])
        total = t + .3
        ph = [p for g in groups for p in g[0]]
        word_div = np.array([[len(g[0]) for g in groups]], np.int64)
        word_dur = np.diff([round(x * FPS) for x in [g[1] for g in groups] + [total]])[None].astype(np.int64)
        ph_midi = np.array([[g[2] or 60 for g in groups for _ in g[0]]], np.int64)
        ph = ["en/l" if p == "id/l" else p for p in ph]  # the Italian-based "l" comes out as "r" or "d"
        tok = np.array([[table[p] for p in ph]], np.int64)
        lang = np.array([[{"id": 17, "en": 3}.get(p[:2], 0) for p in ph]], np.int64)
        enc, mask = ling.run(None, {"tokens": tok, "languages": lang, "word_div": word_div, "word_dur": word_dur})
        pred = durm.run(None, {"encoder_out": enc, "x_masks": mask, "ph_midi": ph_midi,
                               "spk_embed": emb("dsdur/embeds/chiaki.emb", len(ph))})[0][0]
        dur, i = [], 0
        for g, w in zip(groups, word_dur[0]):
            p = np.maximum(pred[i:i + len(g[0])], 1)
            i += len(g[0])
            dur += list(np.diff(np.round(np.cumsum(p) / p.sum() * w).astype(int), prepend=0))
        dur = np.maximum(np.array(dur, np.int64), 1)
        n_frames = int(dur.sum())
        times = np.arange(n_frames) / FPS
        midi = np.full(n_frames, float(notes[0][1]))
        for start, n in notes:
            midi[times >= start - .04] = n
        midi = np.convolve(np.pad(midi, 4, mode="edge"), np.hanning(9) / np.hanning(9).sum(), "valid")
        for k, (start, n) in enumerate(notes):  # gentle vibrato on long notes
            end = notes[k + 1][0] if k + 1 < len(notes) else t
            if end - start > .5:
                m = (times >= start + .25) & (times < end)
                midi[m] += .25 * np.sin(2 * np.pi * 5.5 * (times[m] - start - .25))
        f0 = (440 * 2 ** ((midi - 69) / 12)).astype(np.float32)[None]
        z = np.zeros((1, n_frames), np.float32)
        enc = lingv.run(["encoder_out"], {"tokens": tok, "languages": lang, "ph_dur": dur[None]})[0]
        br, te = var.run(None, {"encoder_out": enc, "ph_dur": dur[None], "pitch": midi.astype(np.float32)[None],
                                "breathiness": z, "tension": z, "retake": np.ones((1, n_frames, 2), bool),
                                "spk_embed": emb("dsvariance/embeds/chiaki.emb", n_frames), "steps": np.array(40, np.int64)})
        mel = ac.run(None, {"tokens": tok, "languages": lang, "durations": dur[None], "f0": f0, "tension": te,
                            "breathiness": br, "gender": z, "velocity": z + 1,
                            "spk_embed": emb("embeds/chiaki.emb", n_frames),
                            "depth": np.array(.3, np.float32), "steps": np.array(20, np.int64)})[0]
        return voc.run(None, {"mel": mel, "f0": f0})[0][0]

    def error(want, wav):
        heard = " ".join(s.text for s in asr.transcribe(librosa.resample(wav, orig_sr=SR, target_sr=16000),
                                                        language="id", condition_on_previous_text=False)[0])
        clean = lambda s: " ".join(re.sub("[^a-z ]", "", s.lower()).split())
        got, want = clean(heard), clean(want)
        row = list(range(len(got) + 1))
        for i, x in enumerate(want, 1):
            prev, row[0] = row[0], i
            for j, y in enumerate(got, 1):
                prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
        score = row[-1] / len(want)
        unclear = score > MAX_ERROR or got.split()[:1] != want.split()[:1]
        return (unclear, score), heard.strip()

    for name in todo:
        words = " ".join(w for w, _ in SONG["lines"][name]["words"])
        best = None
        for k in range(args.takes):  # takes differ a lot in clarity; keep the clearest
            wav = render(SONG["lines"][name]["syllables"])
            rank, heard = error(words, wav)
            if best is None or rank < best[0]:
                best = (rank, heard, wav)
                sf.write(VOC / f"{name}.wav", wav, SR)
                report[name] = {"key": key_of(name), "words": words, "heard": heard, "error": round(rank[1], 2),
                                "unclear": rank[0], "accepted": False}
                REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False))  # saved as we go: safe to kill
            if rank[1] == 0:
                break
        print(f"{name:16} {'UNCLEAR' if best[0][0] else 'ok':8} error {best[0][1]:4.0%}  heard: {best[1]}", flush=True)

    unclear = [n for n in used_lines() if not recording(n) and report.get(n, {}).get("unclear") and not report[n].get("accepted")]
    if unclear:
        print("UNCLEAR LINES, ask the user:", ",".join(unclear))
        sys.exit(2)
    print("VOCALS OK")


def accept():
    report = json.loads(REPORT.read_text())
    for name in args.names.split(","):
        report[name]["accepted"] = True
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print("ACCEPTED", args.names)


def replies():
    sing = ("Nyanyikan teks ini sebagai sahutan lagu anak-anak berbahasa Indonesia. Benar-benar bernyanyi "
            "dengan melodi naik yang sangat ceria, cepat, seperti anak-anak bersorak gembira penuh energi. Jangan hanya membaca.")
    cfg = {"speakers": {"q": {"engine": "tts", "voice": "longanlingxin", "instruction": SONG.get("cheer_style", sing)}},
           "lines": [{"id": v["id"], "speaker": "q", "text": v["reply"]} for v in SONG["verses"]]}
    work = OUT / "qwen"
    work.mkdir(parents=True, exist_ok=True)
    (work / "config.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False))
    script = Path.home() / ".claude/skills/vid-story-child-audio/scripts/qwen_tts.py"
    sys.exit(subprocess.run(["python3", str(script), "generate", "--config", str(work / "config.json"), "--work", str(work)]).returncode)


def mix():
    report = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    for n in used_lines():
        r = report.get(n, {})
        if not recording(n):
            if r.get("key") != key_of(n):
                sys.exit(f"MIX FAILED: line {n} has no up-to-date take; run vocals")
            if r["unclear"] and not r["accepted"]:
                sys.exit(f"MIX FAILED: line {n} is unclear and not accepted by the user")
    total = int((TOTAL_BARS * BAR + 1) * SR)
    ffmpeg = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
    ffmpeg("-i", str(OUT / "backing.webm"), "-af", "silenceremove=start_periods=1:start_threshold=-45dB",  # first kick = time 0
           "-ar", str(SR), "-ac", "1", str(OUT / "backing.wav"))
    bed, voice = np.zeros(total), np.zeros(total)
    backing = sf.read(OUT / "backing.wav")[0][:total]
    bed[:len(backing)] = backing

    def place(wav, at, level=.11):
        wav = wav * level / max(np.sqrt(np.mean(wav[np.abs(wav) > .01] ** 2)), 1e-6)
        i = max(int(at * SR), 0)
        wav = wav[:total - i]
        voice[i:i + len(wav)] += wav

    def fit(wav, room):
        wav, _ = librosa.effects.trim(wav, top_db=35)
        return librosa.effects.time_stretch(wav, rate=len(wav) / SR / room) if len(wav) / SR > room else wav

    for k, v in enumerate(SONG["verses"]):
        verse = (SONG["intro_bars"] + 10 * k) * BAR
        for j, name in enumerate(v["lines"]):
            at = verse + 2 * j * BAR
            if recording(name):   # a person's recording starts on the beat once its leading silence is cut
                place(fit(librosa.load(recording(name), sr=SR)[0], 2 * BAR - .1), at)
            else:
                place(sf.read(VOC / f"{name}.wav")[0], at - LEAD)
        place(fit(librosa.load(OUT / f"qwen/raw/{v['id']}.wav", sr=SR)[0], 2 * BAR - .15), verse + 8 * BAR)
    out = voice + bed * .7
    out *= min(1, .95 / np.abs(out).max())
    sf.write(OUT / "mix.wav", out, SR)
    mp3 = OUT / f"{SONG['name']}.mp3"
    ffmpeg("-i", str(OUT / "mix.wav"), "-af", "loudnorm=I=-15:TP=-1.5", "-ar", str(SR), "-b:a", "192k", str(mp3))
    print("MIX OK", mp3, round(total / SR, 1), "s")


{"check": check, "vocals": vocals, "accept": accept, "replies": replies, "mix": mix}[args.cmd]()

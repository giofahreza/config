#!/usr/bin/env python3
"""Synthesise an explainer's music bed and sound effects (no samples).

  uv run --with numpy python make_sound.py --timing T --spec S --narration N --out DIR

T  timing.json: {"fps": 30, "durationInFrames": n, "chapters": {"S01": start_frame, ...}}
S  sound.json:  {"chapters": {"S01": {"bpm": 84, "root": "C", "minor": false, "pulse": false}},
                 "sfx": [{"frame": 127, "name": "yawn", "db": 0}]}
N  the narration stem, as long as the video
"loop": true in T makes a seamless loop: sound past the end continues at the start, with no fades at the ends.
Writes DIR/music.mp3 and DIR/sfx.mp3, both exactly as long as the video.
Levels are set against the narration: music 15 dB under it while it speaks, 8 dB under in gaps.
"""
import argparse, json, pathlib, subprocess, sys
import numpy as np

SR = 44100
NOTES = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, attack=0.01, release=0.1):
    e = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    e[:a] *= np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def tone(f, sec, attack=0.01, decay=4.0):
    x = t(sec)
    return (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x)) * np.exp(-decay * x) * env(len(x), attack, 0.05)


def sweep(f0, f1, sec):
    f = np.linspace(f0, f1, int(sec * SR))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def noise(sec, smooth=1):
    n = rng.standard_normal(int(sec * SR) + smooth)
    c = np.cumsum(n)
    out = (c[smooth:] - c[:-smooth]) / smooth  # moving average = cheap low-pass
    return out / (np.abs(out).max() + 1e-9)


def swell(x, peak=0.5):
    n = len(x)
    k = int(n * peak)
    return x * np.concatenate([np.linspace(0, 1, k) ** 2, np.linspace(1, 0, n - k) ** 2])


def seq(parts, gap):
    out = np.zeros(int(gap * SR) * (len(parts) - 1) + max(len(p) for p in parts))
    for i, p in enumerate(parts):
        s = int(gap * SR) * i
        out[s:s + len(p)] += p
    return out


SFX = {
    "pop": lambda: sweep(300, 900, 0.09) * env(int(0.09 * SR), 0.005, 0.05),
    "whoosh": lambda: swell(noise(0.5, 12), 0.6),
    "chime": lambda: seq([tone(f, 0.9) for f in (784, 988, 1175)], 0.09),
    "ding": lambda: tone(1319, 0.8, decay=5),
    "tick": lambda: tone(2000, 0.05, 0.001, 60),
    "click": lambda: noise(0.03, 3) * np.exp(-150 * t(0.03)),
    "thud": lambda: tone(70, 0.45, 0.004, 9),
    "stamp": lambda: seq([tone(90, 0.35, 0.002, 12) + 0.5 * noise(0.35, 6) * np.exp(-30 * t(0.35))], 0),
    "beep": lambda: tone(880, 0.18, 0.005, 2),
    "blip": lambda: sweep(600, 250, 0.2) * env(int(0.2 * SR), 0.01, 0.1),
    "bubble": lambda: seq([sweep(f, f * 2, 0.1) * env(int(0.1 * SR), 0.01, 0.06) for f in (260, 340, 300)], 0.16),
    "breath": lambda: swell(noise(1.1, 25), 0.7),
    "yawn": lambda: swell(0.6 * sweep(330, 170, 1.4) + 0.4 * noise(1.4, 30), 0.4),
    "heartbeat": lambda: seq([tone(60, 0.2, 0.004, 18), tone(55, 0.25, 0.004, 16)], 0.22),
    "wind": lambda: swell(noise(2.5, 60), 0.5),
    "crackle": lambda: noise(1.8, 2) * (rng.random(int(1.8 * SR)) > 0.997) * env(int(1.8 * SR), 0.2, 0.4),
    "splash": lambda: swell(noise(0.7, 6), 0.15) + 0.3 * np.pad(sweep(700, 250, 0.2), (0, int(0.7 * SR) - int(0.2 * SR))),
    "printer": lambda: noise(0.6, 4) * (0.35 + 0.65 * (np.sin(2 * np.pi * 26 * t(0.6)) > 0)) * env(int(0.6 * SR), 0.02, 0.08),
    "horn": lambda: (tone(392, 0.45, 0.03, 1.5) + 0.8 * tone(494, 0.45, 0.03, 1.5)) * env(int(0.45 * SR), 0.03, 0.12),
    "cluck": lambda: seq([sweep(520, 760, 0.07) * env(int(0.07 * SR), 0.005, 0.03), sweep(560, 800, 0.07) * env(int(0.07 * SR), 0.005, 0.03), sweep(620, 1150, 0.2) * env(int(0.2 * SR), 0.01, 0.1)], 0.13),
    "clap": lambda: seq([noise(0.06, 2) * np.exp(-60 * t(0.06)) for _ in range(3)], 0.11),
    "fan": lambda: noise(1.6, 40) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t(1.6))) * env(int(1.6 * SR), 0.4, 0.4),
}


def place(buf, x, at, loop=False):
    s = max(0, int(at * SR))
    if loop and s + len(x) > len(buf):
        head = len(buf) - s
        place(buf, x[head:], 0, True)
    n = min(len(x), len(buf) - s)
    if n > 0:
        buf[s:s + n] += x[:n]


def music_bed(total, chapters, moods, loop=False):
    out = np.zeros(int(total * SR))
    ids = list(chapters)
    for k, cid in enumerate(ids):
        m = moods[cid]
        start = chapters[cid]
        end = chapters[ids[k + 1]] if k + 1 < len(ids) else total
        root = 130.81 * 2 ** (NOTES[m.get("root", "C")] / 12)
        beat = 60 / m.get("bpm", 90)
        third = 3 if m.get("minor") else 4
        # I-V-vi-IV (i-VI-III-VII in minor), one chord per bar
        prog = [(0, third), (8, 4), (3, 4), (10, 4)] if m.get("minor") else [(0, 4), (7, 4), (9, 3), (5, 4)]
        part = np.zeros(int((end - start + 1.0) * SR))
        bar, pos = 0, 0.0
        while pos < end - start:
            off, th = prog[bar % 4]
            f = root * 2 ** (off / 12)
            notes = [f, f * 2 ** (th / 12), f * 2 ** (7 / 12)]
            pad = sum(np.sin(2 * np.pi * n * t(beat * 4 + 0.3)) for n in notes) / 3
            place(part, 0.5 * pad * env(len(pad), 0.4, 0.5), pos)
            for i in range(8):  # plucked arpeggio
                place(part, 0.35 * tone(notes[(0, 1, 2, 1)[i % 4]] * 2, beat * 0.9, 0.005, 7), pos + i * beat / 2)
            for i in range(4):
                if i % 2 == 0:
                    place(part, 0.6 * tone(f / 2, beat * 1.4, 0.01, 3), pos + i * beat)
                if m.get("pulse"):
                    place(part, 0.3 * tone(60, 0.2, 0.004, 20), pos + i * beat)
            bar, pos = bar + 1, pos + beat * 4
        part = part[: int((end - start + 1.0) * SR)]
        place(out, part * env(len(part), 1.0, 1.0), start, loop)  # 1 s crossfade into the next chapter
    return out if loop else out * env(len(out), 0.5, 3.0)


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def write(path, x):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-",
                    "-ac", "2", "-c:a", "libmp3lame", "-q:a", "2", str(path)],
                   input=np.clip(x, -0.99, 0.99).astype(np.float32).tobytes(), check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--timing", "--spec", "--narration", "--out"):
        p.add_argument(a, required=True)
    a = p.parse_args()
    timing = json.loads(pathlib.Path(a.timing).read_text())
    spec = json.loads(pathlib.Path(a.spec).read_text())
    fps = timing.get("fps", 30)
    total = timing["durationInFrames"] / fps
    chapters = {c: f / fps for c, f in sorted(timing["chapters"].items(), key=lambda kv: kv[1])}
    if missing := [c for c in chapters if c not in spec["chapters"]]:
        sys.exit(f"SOUND FAILED: no mood for chapter(s) {missing}")
    if unknown := sorted({e["name"] for e in spec["sfx"]} - set(SFX)):
        sys.exit(f"SOUND FAILED: unknown sfx {unknown}; known: {sorted(SFX)}")
    if late := [e for e in spec["sfx"] if not 0 <= e["frame"] < timing["durationInFrames"]]:
        sys.exit(f"SOUND FAILED: sfx outside the video: {late}")

    loop = timing.get("loop", False)
    n = int(total * SR)
    voice = np.zeros(n)
    place(voice, read(a.narration), 0)
    win = int(0.05 * SR)
    frames = voice[: n // win * win].reshape(-1, win)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    speaking = rms > 0.01
    if not speaking.any():
        sys.exit("SOUND FAILED: narration is silent")
    voice_rms = np.sqrt((frames[speaking] ** 2).mean())

    music = music_bed(total, chapters, spec["chapters"], loop)
    music *= voice_rms * 10 ** (-8 / 20) / (np.sqrt((music ** 2).mean()) + 1e-9)
    # duck a further 7 dB while speaking, with 0.3 s of smoothing
    gain = np.where(speaking, 10 ** (-7 / 20), 1.0)
    gain = np.convolve(np.pad(gain, 3, mode="wrap" if loop else "edge"), np.ones(7) / 7, mode="valid")
    music *= np.interp(np.arange(n), np.arange(len(gain)) * win + win / 2, gain)

    fx = np.zeros(n)
    for e in spec["sfx"]:
        x = SFX[e["name"]]()
        x = x / (np.abs(x).max() + 1e-9) * min(0.9, voice_rms * 2) * 10 ** (e.get("db", 0) / 20)
        place(fx, x, e["frame"] / fps, loop)

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    write(out / "music.mp3", music)
    write(out / "sfx.mp3", fx)
    print(f"SOUND OK: {total:.2f}s, {len(chapters)} chapters, {len(spec['sfx'])} effects -> {out}")


if __name__ == "__main__":
    main()

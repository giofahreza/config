# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""Compose instrumental music in Python, play it with LMMS and measure the result.

One folder instrumental/<n>/ is one album (album.json, cover.jpg); its songs are in instrumental/<n>/1/, 2/, ...

  uv run -q studio.py new "<album>" "<song>" ["<song>" ...]   reserve instrumental/<n>/ with its songs (run from the project root)
  uv run -q studio.py add instrumental/<n> "<song>"   one more song at the end of the album
  uv run -q studio.py build instrumental/<n>/<k>      song.py -> work/ (LMMS project, stems, mix.mp3, music.json) + report
  uv run -q studio.py cover instrumental/<n>          cover.tsx -> cover.jpg with title and watermark (instrumental/<n>/<k>: for a single)
  uv run -q studio.py pack instrumental/<n>/<k>       work/ + album cover -> <name>.mp3 and <name>.zip (next free -v<v>, never overwrites)
  uv run -q studio.py tags instrumental/<n>           album.json + cover.jpg -> info in the newest MP3 of every song, sound untouched; lists the album
  uv run -q studio.py sounds                          list of instruments, ranges and drums

song.py is executed with everything in this file available; it must leave a Song in the variable `song`.
"""
import hashlib, json, os, random, re, shutil, subprocess, sys, urllib.request, zipfile, zlib
import xml.etree.ElementTree as E
from datetime import date
from pathlib import Path

HOME = Path.home()
ARTIST = "rezayo"
VIDEO = Path(__file__).resolve().parents[2] / "vid-instrumental-video/assets/video"   # drawing kit and watermark of the sibling skill
SF2 = HOME / ".local/share/vid-instrumental/GeneralUser-GS.sf2"
SF2_URL = "https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2"
SF2_SHA = "9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe"
LMMS = HOME / ".local/share/lmms-1.3.0-alpha.2/lmms-1.3.0-alpha.2-linux-x86_64.AppImage"

# name: (GM patch, lowest, highest note that sounds natural)
SOUNDS = {
    "piano": (0, "a1", "c7"), "epiano": (4, "e2", "c6"), "celesta": (8, "c4", "c7"), "musicbox": (10, "c4", "c7"),
    "vibes": (11, "f3", "f6"), "marimba": (12, "c3", "c6"), "nylon": (24, "e2", "b5"), "steel": (25, "e2", "b5"),
    "acoustic-bass": (32, "e1", "g3"), "finger-bass": (33, "e1", "g3"), "fretless-bass": (35, "e1", "g3"),
    "violin": (40, "g3", "a5"), "cello": (42, "c2", "a4"), "pizzicato": (45, "c2", "c6"), "harp": (46, "c2", "g6"),
    "strings": (48, "c2", "c6"), "slow-strings": (49, "c2", "c6"), "choir": (52, "c3", "g5"), "ooh": (53, "c3", "g5"),
    "horn": (60, "f2", "f5"), "oboe": (68, "bb3", "e6"), "clarinet": (71, "d3", "g6"), "flute": (73, "c4", "c7"),
    "panflute": (75, "g4", "e6"), "shakuhachi": (77, "d4", "d6"), "ocarina": (79, "c5", "c7"),
    "warm-pad": (89, "c2", "c6"), "halo-pad": (94, "c3", "c6"), "koto": (107, "c3", "c6"), "kalimba": (108, "c4", "c6"),
}
KITS = {"kit": 0, "room-kit": 8, "808-kit": 25, "jazz-kit": 32, "brush-kit": 40}
DRUMS = {"kick": 36, "stick": 37, "snare": 38, "clap": 39, "hat": 42, "openhat": 46, "lowtom": 45, "tom": 48, "crash": 49,
         "ride": 51, "tambourine": 54, "bongo": 60, "bongolow": 61, "conga": 63, "congalow": 64, "shaker": 70,
         "woodblock": 76, "triangle": 81}
README = """How to open this project

1. ONCE per computer: copy {sf2} (the instruments) into the SF2 folder of LMMS.
   LMMS shows where that is: Settings > Paths > SF2 directory. Without this file the project opens but stays silent.
2. Open {name}.mmpz in LMMS 1.3.0-alpha.2. Keep the "resources" folder, if there is one, next to it.
"""
AMBIENCE = ("rain", "wind", "waves", "crickets", "fire")

PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "sus2": (0, 2, 7),
        "sus4": (0, 5, 7), "7sus4": (0, 5, 7, 10), "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "maj9": (0, 4, 7, 11, 14),
        "m9": (0, 3, 7, 10, 14), "9": (0, 4, 7, 10, 14), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "69": (0, 4, 7, 9, 14),
        "dim": (0, 3, 6), "m7b5": (0, 3, 6, 10), "5": (0, 7)}


def pc(s):
    return (PC[s[0].lower()] + s[1:].count("#") - s[1:].count("b")) % 12


def midi(s):
    m = re.fullmatch(r"([a-gA-G])([#b]*)(-?\d)", s)
    if not m: raise SystemExit(f"SONG ERROR: '{s}' is not a note such as f#4 or bb3")
    return PC[m[1].lower()] + m[2].count("#") - m[2].count("b") + 12 * (int(m[3]) + 1)


NAME = ["c", "c#", "d", "eb", "e", "f", "f#", "g", "ab", "a", "bb", "b"]
note_name = lambda k: f"{NAME[k % 12]}{k // 12 - 1}"


class Chord:
    def __init__(self, name, start, length):
        m = re.fullmatch(r"([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?", name)
        if not m or m[2] not in QUAL: raise SystemExit(f"SONG ERROR: chord '{name}' unknown; endings: {' '.join(QUAL)}")
        self.name, self.start, self.length = name, start, length
        self.root = pc(m[1]); self.tones = [(self.root + i) % 12 for i in QUAL[m[2]]]; self.bass = pc(m[3]) if m[3] else self.root


class Section:
    def __init__(self, song, name, chords, scene, start):
        self.song, self.name, self.scene, self.start = song, name, scene, start
        self.chords, bars = [], [b.split() for b in chords.split("|") if b.strip()]
        B = song.beats
        for i, b in enumerate(bars):
            for j, c in enumerate(b):
                if c == "%": c = self.chords[-1].name
                self.chords.append(Chord(c, i * B + j * B / len(b), B / len(b)))
        self.bars, self.length, self.last = len(bars), len(bars) * B, {}

    def _vel(self, vel, at):
        return vel if isinstance(vel, (int, float)) else vel[0] + (vel[1] - vel[0]) * at / self.length

    def _add(self, inst, at, length, key, vel, kind):
        s = self.song
        if inst not in s.tracks: raise SystemExit(f"SONG ERROR: instrument '{inst}' was not added with song.inst()")
        plain = self.start + at
        if at % 1 > .49 and at % 1 < .51: at += s.swing / 6 * 1.0       # swing 1 = full triplet feel
        jit = s.human * s.bpm / 60
        s.tracks[inst]["notes"].append(dict(
            at=max(0, self.start + at + s.rnd.uniform(0, jit)), nominal=self.start + at, plain=plain, len=length, key=int(key),
            vel=max(12, min(127, round(self._vel(vel, at) + s.rnd.uniform(-4, 4)))), sec=self.name, kind=kind))

    def notes(self, inst, items, vel=80, kind="part"):
        """items: (beat in the section, length in beats, note name or number[, velocity])"""
        for i in items:
            self._add(inst, i[0], i[1], midi(i[2]) if isinstance(i[2], str) else i[2], i[3] if len(i) > 3 else vel, kind)
        return self

    def melody(self, inst, text, vel=88, legato=.96, start_bar=0):
        """'f#5:2 e5:1 -:1 | d5:4': note:beats, '-' is a rest, one group per bar; a note may be held over the bar with 'd5:4~ | d5:2 ...'"""
        B, held = self.song.beats, None
        bars = [b.split() for b in text.split("|") if b.strip()]
        if start_bar + len(bars) > self.bars: raise SystemExit(f"SONG ERROR: {self.name}/{inst}: melody longer than the section ({self.bars} bars)")
        for i, bar in enumerate(bars):
            p = 0
            for w in bar:
                m = re.fullmatch(r"([^:]+):([\d.]+)(~?)", w)
                if not m: raise SystemExit(f"SONG ERROR: {self.name}/{inst} bar {i+1}: '{w}' is not note:beats")
                n, d = m[1], float(m[2]); at = (start_bar + i) * B + p; p += d
                if n == "-": held = None; continue
                k = midi(n)
                if held and held[2] == k: held[1] += d
                else: held = [at, d, k]
                if m[3]: continue
                on = held[0] % B
                self._add(inst, held[0], held[1] * legato, k, self._vel(vel, held[0]) + (5 if on == 0 else 0 if on == int(on) else -5), "melody"); held = None
            if abs(p - B) > 1e-6: raise SystemExit(f"SONG ERROR: {self.name}/{inst} bar {i+1} has {p} beats, needs {B}: {' '.join(bar)}")
        return self

    def _voicing(self, c, low, n, prev):
        lo, best = midi(low), None
        pcs = list(dict.fromkeys(c.tones)); 
        if len(pcs) > n: pcs = [t for t in pcs if t != (c.root + 7) % 12] if len(pcs) - n == 1 else pcs[1:][:n]
        for inv in range(len(pcs)):
            ks, k = [], lo + (pcs[inv] - lo) % 12
            for j in range(n):
                t = pcs[(inv + j) % len(pcs)]; k = k if j == 0 else k + ((t - k) % 12 or 12); ks.append(k)
            for ks in (ks, [k - 12 for k in ks]):
                if ks[0] < lo - 2: continue
                cost = sum(min(abs(a - b) for b in prev) for a in ks) if prev else ks[0] - lo
                cost += 3 * sum(b - a == 1 for a, b in zip(ks, ks[1:])) + .2 * abs(ks[0] - lo)
                if best is None or cost < best[0]: best = (cost, ks)
        return best[1]

    def comp(self, inst, rhythm="0:4", low="g3", n=4, vel=62, strum=0.0):
        """Chords. rhythm: 'beat:length ...' inside each bar. Voices move as little as possible. strum: beats between strings"""
        B, prev = self.song.beats, self.song.voices.get(inst)
        hits = [tuple(map(float, h.split(":"))) for h in rhythm.split()]
        for c in self.chords:
            ks = prev = self._voicing(c, low, n, prev)
            inside = [(b * B + h, l) for b in range(self.bars) for h, l in hits if c.start <= b * B + h < c.start + c.length]
            if not inside or inside[0][0] > c.start and len(hits) == 1: inside = [(c.start, c.length)]
            for at, l in inside:
                for j, k in enumerate(ks): self._add(inst, at + j * strum, max(.1, min(l, c.start + c.length - at) - j * strum), k, vel, "comp")
        self.song.voices[inst] = prev
        return self

    def arp(self, inst, pattern="0 1 2 3 4 3 2 1", step=.5, low="d3", vel=58, ring=2.0):
        """Broken chord. Numbers count upwards through the chord tones from `low`, '-' is a rest; restarts with every chord"""
        lo = midi(low); pat = pattern.split()
        for c in self.chords:
            ladder = [k for k in range(lo, lo + 48) if k % 12 in c.tones]
            r = next((i for i, k in enumerate(ladder) if k % 12 == c.root), 0); ladder = ladder[r if ladder[r] - lo < 9 else 0:]
            for i in range(round(c.length / step)):
                w = pat[i % len(pat)]
                if w == "-": continue
                at = c.start + i * step
                self._add(inst, at, min(ring, c.start + c.length - at + .1), ladder[min(int(w), len(ladder) - 1)], self._vel(vel, at) + (6 if i == 0 else 0), "arp")
        return self

    def bass(self, inst, rhythm="0:4:1", low="e1", vel=76):
        """'beat:length:degree' in each bar; degree 1 = root (or the slash note), 3, 5 or 8"""
        B, lo = self.song.beats, midi(low)
        for h in rhythm.split():
            b0, l, d = h.split(":")
            for b in range(self.bars):
                at = b * B + float(b0); c = [c for c in self.chords if c.start <= at + 1e-6][-1]
                k = lo + (c.bass - lo) % 12
                if d == "8": k += 12
                elif d != "1": k += (c.tones[{"3": 1, "5": 2}[d]] - c.bass) % 12 if len(c.tones) > 2 else 7
                self._add(inst, at, min(float(l), self.length - at) * .95, k, vel, "bass")
        return self

    def drums(self, inst, vel=70, bars=None, **patterns):
        """kick='x...x...x...x...' one bar, any number of steps; X accent, x normal, o soft, . nothing; several bars split by |"""
        amp, B = {"X": 1.2, "x": 1, "o": .6}, self.song.beats
        for d, pat in patterns.items():
            if d not in DRUMS: raise SystemExit(f"SONG ERROR: no drum '{d}': {' '.join(DRUMS)}")
            ps = [p.replace(" ", "") for p in pat.split("|")]
            for b in (range(self.bars) if bars is None else bars):
                p = ps[b % len(ps)]
                for i, ch in enumerate(p):
                    if ch in amp: self._add(inst, b * B + i * B / len(p), .24, DRUMS[d], self._vel(vel, b * B) * amp[ch], "drum")
        return self


class Song:
    def __init__(self, title, bpm, key, beats=4, swing=0.0, human=.012, seed=1, tail=4):
        self.title, self.bpm, self.key, self.beats, self.swing, self.human, self.tail = title, bpm, key, beats, swing, human, tail
        self.rnd = random.Random(seed); self.tracks, self.sections, self.voices, self.amb = {}, [], {}, []
        r, mode = key.split(); self.scale = {(pc(r) + i) % 12 for i in ((0, 2, 4, 5, 7, 9, 11) if mode == "major" else (0, 2, 3, 5, 7, 8, 10, 11))}
        self.name = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")

    def inst(self, name, sound, level, pan=0, room=True):
        """level: loudness in dB against the lead (lead 0, chords -7, pad -12, bass -5, drums -6). pan -100..100. room: goes through the reverb"""
        if sound not in SOUNDS and sound not in KITS: raise SystemExit(f"SONG ERROR: no sound '{sound}'")
        self.tracks[name] = dict(sound=sound, level=level, pan=pan, room=room, notes=[])

    def ambience(self, kind, level=-22):
        if kind not in AMBIENCE: raise SystemExit(f"SONG ERROR: ambience is one of {AMBIENCE}")
        self.amb.append((kind, level))

    def section(self, name, chords, scene=""):
        if any(s.name == name for s in self.sections): raise SystemExit(f"SONG ERROR: two sections are called '{name}'")
        s = Section(self, name, chords, scene, sum(x.length for x in self.sections)); self.sections.append(s); return s

    length = property(lambda self: sum(x.length for x in self.sections))
    seconds = property(lambda self: (self.length + self.tail) * 60 / self.bpm)


# ---- LMMS project ------------------------------------------------------------------------------------------------
def lmms_xml(song, vol, master=100):
    r = E.fromstring(f'<lmms-project version="31" type="song" creator="LMMS" creatorversion="1.3.0-alpha.2"><head timesig_numerator="{song.beats}" timesig_denominator="4" bpm="{song.bpm}" masterpitch="0" mastervol="{master}"/><song><trackcontainer type="song" visible="1" width="1100" height="420" x="5" y="5" maximized="0" minimized="0"/></song></lmms-project>')
    box = r.find(".//trackcontainer")

    def track(name, v, pan, ch, plugin, attrs, clips):
        t = E.SubElement(box, "track", type="0", name=name, muted="0", solo="0")
        it = E.SubElement(t, "instrumenttrack", vol=f"{v:.2f}", pan=str(pan), pitch="0", pitchrange="1", mixch=str(ch), basenote="69", usemasterpitch="1")
        E.SubElement(E.SubElement(it, "instrument", name=plugin), plugin, **attrs)
        for nm, pos, ln, notes in clips:
            c = E.SubElement(t, "midiclip", type="1", name=nm, pos=str(round(pos * 48)), len=str(round(ln * 48)), steps="16", muted="0")
            for n in notes: E.SubElement(c, "note", pos=str(max(0, round((n["at"] - pos) * 48))), len=str(max(1, round(n["len"] * 48))), key=str(n["key"]), vol=str(round(n["vel"] / 127 * 100)), pan="0")

    for name, t in song.tracks.items():
        kit = t["sound"] in KITS
        clips = [(s.name, s.start, s.length, [n for n in t["notes"] if n["sec"] == s.name]) for s in song.sections]
        track(name, vol.get(name, 100), t["pan"], 1 if t["room"] else 2, "sf2player",
              dict(src=f"usersoundfont:{SF2.name}", bank="128" if kit else "0", patch=str(KITS[t["sound"]] if kit else SOUNDS[t["sound"]][0]), gain="4", reverbOn="0", chorusOn="0"), [c for c in clips if c[3]])
    for kind, _ in song.amb:
        L = song.length + song.tail
        track(f"Ambience {kind}", vol.get(kind, 100), 0, 2, "audiofileprocessor", dict(src=f"local:resources/{kind}.ogg", amp="100", sframe="0", eframe="1", lframe="0", looped="0", reversed="0", stutter="0", interp="1"),
              [("", 0, L, [dict(at=0, len=L, key=69, vel=127)])])
    fx = lambda wet: f'<fxchain enabled="1" numofeffects="1"><effect name="reverbsc" on="1" wet="{wet}" gate="0" autoquit="1" autoquit_numerator="4" autoquit_denominator="4" autoquit_syncmode="0"><ReverbSCControls input_gain="0" size="0.82" color="7000" output_gain="0"/><key><attribute name="file" value="reverbsc"/></key></effect></fxchain>'
    ch = lambda i, n, f="", s="": f'<mixerchannel num="{i}" name="{n}" volume="1" muted="0" soloed="0">{f}{s}</mixerchannel>'
    send = '<send channel="0" amount="1"/>'
    r.find("song").append(E.fromstring('<mixer visible="1" x="5" y="450" width="600" height="300" minimized="0" maximized="0">' + ch(0, "Master") + ch(1, "Room", fx(.3), send) + ch(2, "Dry", "", send) + "</mixer>"))
    E.indent(r)
    return b'<?xml version="1.0"?>\n<!DOCTYPE lmms-project>\n' + E.tostring(r, encoding="utf-8")


def make_ambience(kind, seconds, path):
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfilt
    sr, g = 44100, np.random.default_rng(7); n = int((seconds + 1) * sr); t = np.arange(n) / sr
    bp = lambda x, a, b: sosfilt(butter(2, (a, b), "bandpass", fs=sr, output="sos"), x, axis=0)
    slow = lambda rate: np.interp(t, np.arange(0, seconds + 3 / rate, 1 / rate), g.random(len(np.arange(0, seconds + 3 / rate, 1 / rate))))
    white = lambda: g.standard_normal((n, 2))
    if kind == "rain":
        x = bp(white(), 500, 9000) * (.8 + .2 * slow(.2))[:, None]
        drops = np.zeros((n, 2)); at = g.integers(0, n - 900, int(seconds * 14)); e = np.exp(-np.arange(800) / 90)
        for a in at: drops[a:a + 800] += (np.sin(2 * np.pi * g.uniform(900, 3200) * np.arange(800) / sr) * e * g.uniform(.3, 2.2))[:, None] * g.dirichlet([3, 3])
        x += drops
    elif kind == "wind": x = bp(white(), 120, 700) * (.15 + slow(.25) ** 2)[:, None]
    elif kind == "waves": x = bp(white(), 150, 4000) * (.08 + np.clip(np.sin(2 * np.pi * t / 9.5 + 1.2 * slow(.1)), 0, 1) ** 1.6)[:, None]
    elif kind == "crickets":
        x = np.zeros((n, 2))
        for f, rate, p in ((4300, .9, .3), (4750, .7, .7), (3900, .55, .5)):
            chirp = (np.sin(2 * np.pi * rate * t + 9 * p) > .2) * np.clip(np.sin(2 * np.pi * 17 * t), 0, 1) ** 2
            x += (np.sin(2 * np.pi * f * t) * chirp * (.4 + .6 * slow(.15)))[:, None] * np.array([1 - p, p])
    else:
        x = bp(white(), 60, 400) * (.5 + .5 * slow(2))[:, None]; e = np.exp(-np.arange(400) / 40)
        for a in g.integers(0, n - 500, int(seconds * 7)): x[a:a + 400] += (g.standard_normal(400) * e * g.uniform(.5, 5))[:, None] * g.dirichlet([3, 3])
    env = np.minimum(1, np.minimum(t / 4, np.maximum(0, (seconds - t) / 5)))
    x = (x * env[:, None]); x = x / np.abs(x).max() * .8
    with sf.SoundFile(path, "w", sr, 2, format="OGG", subtype="VORBIS") as f:
        for i in range(0, n, sr): f.write(x[i:i + sr])


def sh(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode: raise SystemExit(f"FAILED: {' '.join(map(str, cmd))[:200]}\n{(r.stderr or r.stdout)[-800:]}")
    return r.stdout + r.stderr


def lmms(what, project, out, work, sounds=SF2.parent):
    rc = work / f"lmmsrc-{what}.xml"
    rc.write_text(f'<?xml version="1.0"?>\n<!DOCTYPE lmms-config-file>\n<lmms configversion="3" version="1.3.0-alpha.2"><paths workingdir="{work}/lmms/" sf2dir="{sounds}/"/></lmms>\n')
    sh([LMMS, what, project, "-c", rc, "-f", "wav", "-o", out], timeout=900)


def setup():
    if not LMMS.exists(): raise SystemExit(f"FAILED: LMMS is missing: {LMMS}")
    if not SF2.exists():
        SF2.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve(SF2_URL, SF2)
        urllib.request.urlretrieve(SF2_URL.replace("GeneralUser-GS.sf2", "documentation/LICENSE.txt"), SF2.with_name("GeneralUser-GS-LICENSE.txt"))
    if hashlib.sha256(SF2.read_bytes()).hexdigest() != SF2_SHA: raise SystemExit(f"FAILED: {SF2} is not the expected file; remove it and run again")


def load(folder):
    env = dict(globals()); exec(compile((folder / "song.py").read_text(), str(folder / "song.py"), "exec"), env)
    song = env.get("song")
    if not isinstance(song, Song): raise SystemExit("SONG ERROR: song.py leaves no Song in `song`")
    for k in [k for k, t in song.tracks.items() if not t["notes"]]: print(f"NOTE {k} never plays"); del song.tracks[k]
    if not any(n["kind"] == "melody" for t in song.tracks.values() for n in t["notes"]): raise SystemExit("SONG ERROR: no melody")
    return song


# ---- what can be known from the notes ----------------------------------------------------------------------------
def check_notes(song):
    out = []; allnotes = []
    sec = {s.name: s for s in song.sections}
    where = lambda n: f"{n['sec']} bar {int((n['nominal'] - sec[n['sec']].start) // song.beats) + 1}"
    chord = lambda b: [c for s in song.sections if s.start <= b + 1e-6 for c in s.chords if s.start + c.start <= b + 1e-6][-1]
    for name, t in song.tracks.items():
        if t["sound"] in KITS: continue
        lo, hi = map(midi, SOUNDS[t["sound"]][1:])
        bad = [n for n in t["notes"] if not lo <= n["key"] <= hi]
        if bad: out.append(f"RANGE {name}: {len(bad)} notes outside {note_name(lo)}-{note_name(hi)}, first {note_name(bad[0]['key'])} in {where(bad[0])}")
        allnotes += [dict(n, track=name) for n in t["notes"]]
        mel = [n for n in t["notes"] if n["kind"] == "melody"]
        jumps = [(a, b) for a, b in zip(mel, mel[1:]) if a["sec"] == b["sec"] and abs(a["key"] - b["key"]) > 12]
        if jumps: out.append(f"LEAP {name}: more than an octave in {', '.join(sorted({where(b) for _, b in jumps}))}")
        strong = [n for n in mel if n["nominal"] % 2 < .01 and n["len"] >= .9]
        off = [n for n in strong if n["key"] % 12 not in chord(n["nominal"]).tones]
        if len(strong) > 4 and len(off) > .3 * len(strong): out.append(f"MELODY {name}: {len(off)} of {len(strong)} long notes on strong beats are not in the chord: {', '.join(where(n) for n in off[:6])}")
    allnotes.sort(key=lambda n: n["nominal"]); seen = set()
    for i, a in enumerate(allnotes):
        for b in allnotes[i + 1:]:
            if b["nominal"] >= a["nominal"] + a["len"]: break
            both = min(a["nominal"] + a["len"], b["nominal"] + b["len"]) - b["nominal"]
            if a["track"] != b["track"] and both >= .9 and abs(a["key"] - b["key"]) in (1, 13) and "drum" not in (a["kind"], b["kind"]):
                tones = chord(b["nominal"]).tones
                if a["key"] % 12 in tones and b["key"] % 12 in tones: continue
                k = (where(b), a["track"], b["track"])
                if k not in seen: seen.add(k); out.append(f"CLASH {k[0]}: {a['track']} {note_name(a['key'])} against {b['track']} {note_name(b['key'])}")
    same = {}
    for s in song.sections:
        k = tuple(sorted((tr, round(n["nominal"] - s.start, 2), n["key"]) for tr, t in song.tracks.items() for n in t["notes"] if n["sec"] == s.name))
        if k in same: out.append(f"REPEAT {s.name} has exactly the notes of {same[k]}")
        same.setdefault(k, s.name)
        if s.length * 60 / song.bpm > 45: out.append(f"LONG {s.name} lasts {s.length * 60 / song.bpm:.0f} s; split it so something changes")
    # five notes in a row with the same rhythm and the same steps, at any pitch, anywhere later in the piece
    figures = []
    for t in song.tracks.values():
        m = [n for n in t["notes"] if n["kind"] == "melody"]
        for g in zip(*(m[i:] for i in range(5))):
            if g[4]["plain"] - g[0]["plain"] < 4 * song.beats: figures.append((tuple((round(b["plain"] - a["plain"], 2), b["key"] - a["key"]) for a, b in zip(g, g[1:])), g[0]["plain"]))
    first = {}
    for f, at in figures: first[f] = min(at, first.get(f, at))
    if not any(at - first[f] >= 4 * song.beats for f, at in figures): out.append("THEME no figure of the melody ever comes back; let the main one return, at any pitch")
    return out


# ---- build -------------------------------------------------------------------------------------------------------
def build(folder):
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    setup(); song = load(folder); work = folder / "work"; res = work / "resources"; res.mkdir(parents=True, exist_ok=True)
    for kind, _ in song.amb: make_ambience(kind, song.seconds, res / f"{kind}.ogg")
    notes_report = check_notes(song)
    project, stems = work / f"{song.name}.mmp", work / "stems"

    def render_stems(vol):
        project.write_bytes(lmms_xml(song, vol)); shutil.rmtree(stems, ignore_errors=True); stems.mkdir()
        lmms("rendertracks", project, stems, work)
        got = {int(re.match(r"\d+", f.name)[0]): sf.read(f, dtype="float32") for f in stems.glob("*.wav")}
        names = [*song.tracks, *(k for k, _ in song.amb)]
        if len(got) != len(names): raise SystemExit(f"FAILED: {len(got)} stems for {len(names)} tracks")
        full = max(len(x) for x, _ in got.values())          # LMMS ends a stem early when the part stops early
        return {k: (np.pad(got[i][0], ((0, full - len(got[i][0])), (0, 0))), got[i][1]) for k, i in zip(names, sorted(got))}

    def loud(x, sr):                                    # level while it plays, highs counted a little more, as ears do
        m = x.mean(1); m = sosfiltfilt(butter(1, 60, "high", fs=sr, output="sos"), m); m = m + .6 * sosfiltfilt(butter(1, 1500, "high", fs=sr, output="sos"), m)
        b = m[:len(m) // (sr // 5) * (sr // 5)].reshape(-1, sr // 5); p = (b ** 2).mean(1); return 10 * np.log10(p[p > p.max() / 300].mean() + 1e-12)

    raw = render_stems({}); sr = next(iter(raw.values()))[1]
    want = {**{k: t["level"] for k, t in song.tracks.items()}, **dict(song.amb)}
    silent = [k for k, (x, _) in raw.items() if np.abs(x).max() < 1e-4]
    if silent: raise SystemExit(f"FAILED: no sound from {silent}")
    gain = {k: want[k] - loud(x, sr) for k, (x, _) in raw.items()}
    n = min(len(x) for x, _ in raw.values()); total = sum(x[:n] * 10 ** (gain[k] / 20) for k, (x, _) in raw.items())
    trim = 20 * np.log10(.75 / np.abs(total).max())     # the loudest moment of the mix at 0.75, so LMMS has room
    vol = {k: 100 * 10 ** ((g + trim) / 20) for k, g in gain.items()}
    top = max(vol.values()); master = 100
    if top > 200: master = min(200, 100 * top / 200); vol = {k: v * 100 / master for k, v in vol.items()}
    over = [k for k, v in vol.items() if v > 200.5]
    if over: notes_report.append(f"LEVEL {', '.join(over)} cannot get as loud as asked: raise its vel or give it more notes, else lower the other levels"); vol = {k: min(200, v) for k, v in vol.items()}
    project.write_bytes(lmms_xml(song, vol, round(master)))
    mixwav = work / "mix.wav"; lmms("render", project, mixwav, work)
    mix, sr = sf.read(mixwav, dtype="float32"); st = {k: x * vol[k] / 100 * round(master) / 100 for k, (x, _) in raw.items()}

    # MP3: one fixed gain and a limiter; the balance is that of the LMMS project
    meter = lambda f: (lambda t: (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)[-1])))(sh(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"]))
    lufs, _ = meter(mixwav); mp3 = work / "mix.mp3"; end = song.seconds
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", mixwav, "-af", f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.78:level=0:attack=3:release=80,afade=t=out:st={end - 3:.2f}:d=3,atrim=0:{end:.3f}", "-ar", "44100", "-b:a", "256k", "-metadata", f"title={song.title}", mp3])
    L, peak = meter(mp3)

    spb = 60 / song.bpm; report = []
    bounds = [(s.name, s.start * spb, (s.start + s.length) * spb, s.scene) for s in song.sections]
    if np.abs(mix).max() >= .999: report.append("CLIPPED the LMMS mix reaches full scale")
    if not -15.5 <= L <= -12.5: report.append(f"LOUDNESS {L} LUFS instead of -14")
    if peak > -.5: report.append(f"PEAK {peak} dBFS")
    m = np.abs(mix).max(1); q = m[:int((song.length * spb) * sr) // sr * sr].reshape(-1, sr).max(1)
    if (q < .004).any(): report.append(f"SILENCE at {', '.join(f'{i} s' for i in np.where(q < .004)[0][:8])}")
    band = lambda x: sosfiltfilt(butter(2, (300, 5000), "bandpass", fs=sr, output="sos"), x.mean(1))
    power = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12)
    lead = {}
    for name, t in song.tracks.items():
        for x in t["notes"]:
            if x["kind"] == "melody": lead.setdefault(x["sec"], {}).setdefault(name, []).append(x)
    B = {k: band(x) for k, x in st.items()}
    print(f"\n{song.title}: {song.bpm} BPM, {song.key}, {int(end // 60)}:{end % 60:04.1f}, {L} LUFS, peak {peak} dBFS")
    print(f"{'section':14}{'time':>7}{'level':>8}   plays (dB of each part in this section); 'lead' = melody against all the rest, 300-5000 Hz")
    for name, a, b, _ in bounds:
        i, j = int(a * sr), int(b * sr); lv = {k: power(x[i:j].mean(1)) for k, x in st.items()}; msg = ""
        if name in lead:
            lt = max(lead[name], key=lambda k: len(lead[name][k])); idx = np.zeros(len(mix), bool)
            for x in lead[name][lt]: idx[int(x["at"] * spb * sr):int((x["at"] + x["len"]) * spb * sr)] = True
            idx = idx[:min(len(v) for v in B.values())]; rest = sum(v[:len(idx)] for k, v in B.items() if k != lt)
            d = power(B[lt][:len(idx)][idx]) - power(rest[idx]); msg = f" | lead {lt} {d:+.1f}"
            if d < -2: report.append(f"BURIED {name}: melody of {lt} is {-d:.1f} dB under the rest; raise it, or thin out or move the parts in its range")
            if d > 14: report.append(f"BARE {name}: melody of {lt} is {d:.1f} dB over the rest")
        print(f"{name:14}{int(a // 60):>4}:{int(a % 60):02}{power(mix[i:j].mean(1)):>8.1f}   " + ", ".join(f"{k} {v:.0f}" for k, v in lv.items() if v > -65 and (k not in song.tracks or any(n["sec"] == name for n in song.tracks[k]["notes"]))) + msg)
    lev = [power(mix[int(a * sr):int(b * sr)].mean(1)) for _, a, b, _ in bounds]
    if len(lev) > 3 and max(lev) - min(lev) < 3: report.append(f"FLAT all sections within {max(lev) - min(lev):.1f} dB; let the music grow and rest")
    # does the sound begin where the notes say? first rise after each note of a part with a hard attack
    pick = [k for k, t in song.tracks.items() if t["sound"] in (*KITS, "piano", "marimba", "vibes", "musicbox", "kalimba", "harp", "epiano", "celesta", "nylon", "steel", "koto")]
    if pick:
        order = [*KITS, "piano", "marimba", "vibes", "musicbox", "kalimba", "harp", "epiano", "celesta", "nylon", "steel", "koto"]
        k0 = min(pick, key=lambda k: order.index(song.tracks[k]["sound"])); y, o, prev = np.abs(raw[k0][0].mean(1)), [], -9
        for x in sorted(song.tracks[k0]["notes"], key=lambda n: n["at"]):
            at = x["at"] * spb; i = int(at * sr)
            if at - prev > .3:
                base = y[max(0, i - 3000):max(1, i - 200)].max() if i > 3000 else 0
                j = np.where(y[max(0, i - 2000):i + sr // 5] > base * 1.4 + 2e-4)[0]
                if len(j): o.append((j[0] - min(i, 2000)) / sr * 1000)
            prev = at
        lag = float(np.median(o)) if o else 0; print(f"sound against note times ({k0}): {lag:+.0f} ms")
        if abs(lag) > 45: report.append(f"SYNC sound is {lag:.0f} ms away from the note times")

    fps = 30; k = sr // fps; e = np.sqrt((mix.mean(1)[:len(mix) // k * k].reshape(-1, k) ** 2).mean(1)); e = np.convolve(e, np.ones(9) / 9, "same"); e = e / (np.percentile(e, 98) + 1e-9)
    data = dict(title=song.title, name=song.name, bpm=song.bpm, beat=spb, beatsPerBar=song.beats, duration=round(end, 3), key=song.key,
                sections=[dict(name=n, from_=round(a, 3), to=round(b, 3), scene=s) for n, a, b, s in bounds],
                energy=[round(float(min(1, v)), 2) for v in e[:int(end * fps) + 1]],
                notes={k: [[round(n["at"] * spb, 3), round(n["len"] * spb, 2), n["key"], n["vel"]] for n in sorted(t["notes"], key=lambda n: n["at"])] for k, t in song.tracks.items()})
    (work / "music.json").write_text(json.dumps(data).replace('"from_"', '"from"'))
    for line in notes_report + report: print(line)
    print("NOTHING TO FIX FOUND BY MEASURING" if not notes_report + report else f"{len(notes_report + report)} to look at"); print(mp3)


COVER_ROOT = """import { AbsoluteFill, Still } from "remotion";
import { loadFont } from "@remotion/google-fonts/Quicksand";
import { Cover } from "./Cover";
import { Watermark } from "./Watermark";
import { M } from "./music";

const { fontFamily } = loadFont("normal", { weights: ["600"], subsets: ["latin"] });
const Page = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <svg viewBox="0 0 1000 1000"><Cover /><text x={500} y={165} textAnchor="middle" fontFamily={fontFamily} fontWeight={600} fontSize={Math.min(100, 1560 / M.title.length)} letterSpacing={3} fill="#fff" style={{ textShadow: "0 3px 22px rgba(0,0,0,.7)" }}>{M.title}</text></svg>
    <Watermark width={250} right={375} top={885} opacity={0.92} />
  </AbsoluteFill>
);
export const Root = () => <Still id="cover" component={Page} width={1000} height={1000} />;
"""


def album_of(folder):
    """(album.json, its entry for this song, track number); (None, None, 0) for a piece from before there were albums"""
    f = folder.parent / "album.json"
    if not f.exists(): return None, None, 0
    album = json.loads(f.read_text()); i = [s["folder"] for s in album["songs"]]
    if folder.name not in i: raise SystemExit(f"FAILED: song {folder.name} is not in {f}")
    return album, album["songs"][i.index(folder.name)], i.index(folder.name) + 1


def cover_file(folder):
    pic, art = folder / "cover.jpg", folder / "cover.tsx"
    if not pic.exists() or not art.exists() or pic.stat().st_mtime < art.stat().st_mtime: raise SystemExit(f"FAILED: no cover in {folder}, or cover.tsx is newer than cover.jpg; run cover first")
    return pic


def write_mp3(src, out, title, folder):
    """the sound of src, unchanged, with cover, names and numbers"""
    album, song, k = album_of(folder); tags = dict(title=title, artist=ARTIST)
    if album:
        if song["title"] != title: raise SystemExit(f"FAILED: song.py says '{title}', album.json says '{song['title']}'; make them the same")
        tags |= dict(artist=album["artist"], album_artist=album["artist"], album=album["title"], track=f"{k}/{len(album['songs'])}", genre=album["genre"], date=str(album["year"]), TSRC=song["isrc"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", cover_file(folder.parent if album else folder), "-map", "0:a", "-map", "1:v", "-map_metadata", "-1", "-c:a", "copy", "-c:v", "mjpeg", "-q:v", "2", "-vf", "scale=1500:1500", "-id3v2_version", "3",
        *(x for t, v in tags.items() if v for x in ("-metadata", f"{t}={v}")), "-metadata:s:v", "comment=Cover (front)", "-disposition:v", "attached_pic", "-f", "mp3", out])


def tags(folder):
    if not (folder / "album.json").exists(): raise SystemExit("FAILED: no album.json; give the album folder")
    album = json.loads((folder / "album.json").read_text()); sound = lambda f: sh(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a", "-c", "copy", "-f", "md5", "-"])
    print(f"{album['title']} | {album['artist']} | {album['genre']} | {album['year']} | UPC {album['upc'] or 'open'}")
    for k, s in enumerate(album["songs"], 1):
        d = folder / s["folder"]; mp3 = max(d.glob("*.mp3"), key=lambda f: f.stat().st_mtime, default=None)
        if mp3:
            tmp = d / "work/tagged.tmp"; tmp.parent.mkdir(exist_ok=True); write_mp3(mp3, tmp, json.loads((d / "music.json").read_text())["title"], d)
            if sound(tmp) != sound(mp3): tmp.unlink(); raise SystemExit(f"FAILED: the sound of {mp3} would change; left as it was")
            os.replace(tmp, mp3)
        print(f"{k}. {s['title']} | {mp3.relative_to(folder) if mp3 else 'not made yet'} | ISRC {s['isrc'] or 'open'}")
    for d in folder.iterdir():
        if d.name.isdigit() and d.name not in [s["folder"] for s in album["songs"]]: print(f"NOTE folder {d.name} is not in album.json")


def cover(folder):
    """cover.tsx (the picture) + title + watermark -> cover.jpg, 3000x3000"""
    art, data, p = folder / "cover.tsx", folder / "work/music.json", folder / "work/cover"
    if not art.exists(): raise SystemExit("FAILED: write cover.tsx first (SKILL.md, section 4)")
    if (folder / "album.json").exists():      # an album has no music of its own: any song's data, with the title of the album
        built = sorted(folder.glob("*/work/music.json"))
        if not built: raise SystemExit("FAILED: build a song first")
        data.parent.mkdir(exist_ok=True); data.write_text(json.dumps(json.loads(built[0].read_text()) | dict(title=json.loads((folder / "album.json").read_text())["title"])))
    if not data.exists(): raise SystemExit("FAILED: run build first, the title comes from there")
    if p.exists(): shutil.rmtree(p)
    shutil.copytree(VIDEO, p)
    if (folder / "video/src").exists(): shutil.copytree(folder / "video/src", p / "src", dirs_exist_ok=True)   # things already drawn for this piece
    for f in ("public/watermark.png", "src/Watermark.tsx"): shutil.copy(VIDEO / f, p / f)
    shutil.copy(art, p / "src/Cover.tsx"); shutil.copy(data, p / "src/music.json"); (p / "src/Root.tsx").write_text(COVER_ROOT)
    shared = Path.home() / ".local/share/vid-instrumental/video"; shared.mkdir(parents=True, exist_ok=True)   # the same copy vid-instrumental-video uses
    if not (shared / "node_modules/.package-lock.json").exists(): shutil.copy(p / "package.json", shared); sh(["npm", "install", "--no-audit", "--no-fund"], cwd=shared)
    (p / "node_modules").symlink_to(shared / "node_modules")
    sh(["npm", "run", "lint"], cwd=p); sh(["npx", "remotion", "still", "src/index.ts", "cover", folder / "cover.jpg", "--scale=3", "--image-format=jpeg", "--jpeg-quality=90"], cwd=p)
    print(folder / "cover.jpg")


def pack(folder):
    song = load(folder); work = folder / "work"; src = work / f"{song.name}.mmp"
    if not (work / "mix.mp3").exists() or (work / "mix.mp3").stat().st_mtime < (folder / "song.py").stat().st_mtime: raise SystemExit("FAILED: song.py is newer than the last build; run build first")
    write_mp3(work / "mix.mp3", work / "tagged.mp3", song.title, folder)      # first: it stops when the cover or the album is not right
    v, name = 1, song.name
    while (folder / f"{name}.mp3").exists() or (folder / f"{name}.zip").exists(): v += 1; name = f"{song.name}-v{v}"
    raw = src.read_bytes(); used = [f"{k}.ogg" for k, _ in song.amb]
    with zipfile.ZipFile(folder / f"{name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{name}/{name}.mmpz", len(raw).to_bytes(4, "big") + zlib.compress(raw))
        for u in used: z.write(work / "resources" / u, f"{name}/resources/{u}")
        z.write(SF2, f"{name}/{SF2.name}"); z.write(SF2.with_name("GeneralUser-GS-LICENSE.txt"), f"{name}/GeneralUser-GS-LICENSE.txt")
        z.writestr(f"{name}/README.txt", README.format(name=name, sf2=SF2.name))
    # open the package somewhere else, as another computer would
    test = work / "unpacked"; shutil.rmtree(test, ignore_errors=True)
    with zipfile.ZipFile(folder / f"{name}.zip") as z: z.extractall(test)
    lmms("render", test / name / f"{name}.mmpz", test / "t.wav", work, test / name)
    import numpy as np, soundfile as sf
    a, _ = sf.read(work / "mix.wav", dtype="float32"); b, _ = sf.read(test / "t.wav", dtype="float32"); n = min(len(a), len(b)); r = [float(np.sqrt((x[:n] ** 2).mean())) for x in (a, b)]
    if abs(len(a) - len(b)) > 4410 or abs(20 * np.log10((r[1] + 1e-9) / r[0])) > .5: (folder / f"{name}.zip").unlink(); raise SystemExit(f"FAILED: the unpacked project sounds different ({r})")
    shutil.rmtree(test); shutil.copy(work / "tagged.mp3", folder / f"{name}.mp3")
    shutil.copy(work / "music.json", folder / "music.json")
    print(f"{folder / name}.mp3\n{folder / name}.zip  (unpacked elsewhere and played: same length and level)")


def add(folder, title):
    f = folder / "album.json"
    if not f.exists(): raise SystemExit("FAILED: no album.json; give the album folder")
    album = json.loads(f.read_text()); n = max([int(p.name) for p in folder.iterdir() if p.name.isdigit()], default=0) + 1
    (folder / str(n)).mkdir(); (folder / str(n) / "summary.md").write_text("onprogress\n")
    album["songs"].append(dict(folder=str(n), title=title, isrc="")); f.write_text(json.dumps(album, indent=2, ensure_ascii=False) + "\n"); print(f"{folder / str(n)}: {title}")


def new(title, *songs):
    root = Path("instrumental"); root.mkdir(exist_ok=True); n = max([int(p.name) for p in root.iterdir() if p.name.isdigit()], default=0) + 1
    while True:
        try: (root / str(n)).mkdir(); break
        except FileExistsError: n += 1
    me = root / str(n); (me / "summary.md").write_text("onprogress\n"); print(me)
    (me / "album.json").write_text(json.dumps(dict(title=title, artist=ARTIST, genre="Instrumental", year=date.today().year, upc="", songs=[])))
    for s in songs: add(me, s)
    for f in sorted([*root.glob("*/song.py"), *root.glob("*/*/song.py")], key=lambda f: [int(x) for x in f.parent.parts[1:]]):
        t = f.read_text(); name = re.search(r'Song[(]"([^"]*)', t)
        print(f"earlier: {f.parent}: {name and name[1]} | {' '.join(re.findall(r'bpm=[^,)]+|key=[^,)]+', t))} | {', '.join(re.findall(r'song[.]inst[(][^,]+, *.([a-z0-9-]+)', t))}")


if __name__ == "__main__":
    a = sys.argv[1:]; one = {"build": build, "cover": cover, "pack": pack, "tags": tags}
    if a == ["sounds"]:
        print("\n".join(f"{k:15}{v[1]}-{v[2]}" for k, v in SOUNDS.items())); print("kits:", *KITS); print("drums:", *DRUMS); print("ambience:", *AMBIENCE)
    elif len(a) >= 3 and a[0] == "new": new(*a[1:])
    elif len(a) == 3 and a[0] == "add": add(Path(a[1]).resolve(), a[2])
    elif len(a) == 2 and a[0] in one: one[a[0]](Path(a[1]).resolve())
    else: raise SystemExit(__doc__)

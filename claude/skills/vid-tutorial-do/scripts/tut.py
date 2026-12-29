#!/usr/bin/env -S uv run -q --script
# /// script
# dependencies = ["numpy"]
# ///
"""tut.py <step> <folder>     one tutorial video, driven by <folder>/tutorial.json

  voice    make the clips that are new or changed, then hear them back
  timing   cue frames from the real clip lengths -> src/timing.ts, subtitles.srt, narration.mp3, the owl's beak
  sync     measure the delay between the logged actions and the picture
  edit     cut the take to the narration -> public/record.mp4, src/screen.ts
  sound    music and effects; every tap clicks by itself
  stills   <folder> <out.png> [frames]   contact sheet; without frames, three per shot
  render   <folder> [v2]   lint, audit, render, master, measure -> out/final.mp4, or out/final-v2.mp4

A frame in tutorial.json is a number, "n003" (start of the line), "n003:2" (its third word), "shot:fix" or "end", each with an optional +8 / -8.
A moment in the take is a number of seconds or an action's name, with an optional +0.5 / -0.5.
A second recording (another app, or the data itself) lies in record/<name>/ and its moments are written "<name>/2.5" or "<name>/action+0.5".
"""
import concurrent.futures as cf, json, pathlib, re, shutil, subprocess, sys, tempfile
import numpy as np
SK = pathlib.Path.home() / ".claude/skills"; QWEN = SK / "vid-story-child-audio/scripts/qwen_tts.py"; HERE = pathlib.Path(__file__).resolve().parent; FPS = 30
step, D = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); R = D / "remotion"; J = json.loads((D / "tutorial.json").read_text()); CFG = D / "tts/qwen-tts.config.json"; WORK = D / "tts/work"
def run(*c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"FAILED {' '.join(map(str, c))[:160]}\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout + r.stderr
def gateway(cmds):  # the key is only set in the user's interactive shell
    with tempfile.NamedTemporaryFile("w", suffix=".zsh") as f:
        f.write("p=()\n" + "".join(f"{c} & p+=($!)\n" for c in cmds) + "for x in $p; do wait $x || exit 1; done\n"); f.flush(); return run("zsh", "-i", f.name)
def timing(): return json.loads((WORK / "timing.json").read_text())
def frame(v, T, where="edit"):
    if isinstance(v, int): return v
    m = re.fullmatch(r"(shot:\w+|end|n\d+)(?::(\d+))?([+-]\d+)?", v)
    if not m: sys.exit(f"{where} in tutorial.json: not a frame: {v}")
    k, w, p = m.groups()
    try: b = T["durationInFrames"] - 1 if k == "end" else T["shots"][k[5:]][0] if k[0] == "s" else T["words"][k][int(w)] if w else T["cues"][k]
    except (KeyError, IndexError): sys.exit(f"{where} in tutorial.json: no such frame: {v}; shots are {list(T['shots'])}")
    return b + int(p or 0)

def voice():
    old = {l["id"]: l for l in json.loads(CFG.read_text())["lines"]} if CFG.exists() else {}; L = []; new = []
    for l in J["lines"]:
        e = dict(id=l["id"], speaker="narrator", text=l["say"], **({"caption": l["caption"]} if l.get("caption") else {}), instruction_extra=l.get("note", "")); o = old.get(l["id"], {})
        if (o.get("text"), o.get("instruction_extra")) != (e["text"], e["instruction_extra"]) or not (WORK / f"raw/{l['id']}.wav").exists(): new.append(l["id"])
        if re.search(r"[,;:]\s*$", l["say"]): sys.exit(f"{l['id']} ends in a comma: the voice then invents words. Make it a full sentence.")
        L.append(e)
    if not new: return print("no line changed")
    CFG.write_text(json.dumps(dict(speakers=dict(narrator=dict(engine="tts", voice=J["voice"], instruction=J["voice_note"])), mix=dict(loudnorm="I=-15:TP=-1.5:LRA=11"), lines=L), indent=1, ensure_ascii=False))
    n = min(5, len(new)); ch = [new[i::n] for i in range(n)]
    try: gateway([f"python3 {QWEN} generate --config {CFG} --work {WORK} --only {','.join(c)}" for c in ch])
    except SystemExit: CFG.unlink(); raise   # so that the next run makes them again
    run("python3", QWEN, "preview", "--config", CFG, "--work", WORK)
    print(run("uv", "run", "-q", "--with", "faster-whisper", "--with", "numpy", "python", HERE / "asr.py", D, ",".join(new)))

def do_timing():
    dur = json.loads((WORK / "durations.json").read_text()); heard = json.loads((WORK / "words.json").read_text()); c = json.loads(CFG.read_text()); t = 0; st = {}
    for l, s in zip(c["lines"], J["lines"]):
        i = l["id"]; t = round(t + max(s.get("gap", .5), .3), 2); st[i] = l["start"] = t; t += dur[i]; l["window_end"] = round(t + .3, 2)
    N = round((t + J.get("tail", 1.6)) * FPS); c["duration_s"] = round(N / FPS, 3); CFG.write_text(json.dumps(c, indent=1, ensure_ascii=False))
    names = list(dict.fromkeys(l["shot"] for l in J["lines"])); first = {n: next(l["id"] for l in J["lines"] if l["shot"] == n) for n in names}
    b = [0] + [round(st[first[n]] * FPS) - 6 for n in names[1:]] + [N]; shots = {n: [b[i], b[i + 1]] for i, n in enumerate(names)}
    W = {l["id"]: [round((st[l["id"]] + x) * FPS) for _, x in heard[l["id"]]] for l in J["lines"]}
    T = dict(fps=FPS, durationInFrames=N, shots=shots, cues={k: round(v * FPS) for k, v in st.items()}, words=W)
    (WORK / "timing.json").write_text(json.dumps(T, indent=1))
    u = lambda k: " | ".join(f'"{x}"' for x in k)
    (R / "src/timing.ts").write_text(f"// generated by tut.py timing\nexport const timing: {{ fps: number; durationInFrames: number; cues: Record<string, number>; shots: Record<{u(names)}, [number, number]>; words: Record<{u(W)}, number[]> }} = {json.dumps(T, indent=2)};\n")
    ts = lambda x: f"{int(x // 3600):02}:{int(x // 60 % 60):02}:{int(x % 60):02},{int(round(x * 1000)) % 1000:03}"
    (D / "out/subtitles.srt").write_text("\n".join(f"{i}\n{ts(l['start'])} --> {ts(l['start'] + dur[l['id']])}\n{l.get('caption') or l['text']}\n" for i, l in enumerate(c["lines"], 1)))
    o = run("python3", QWEN, "build", "--config", CFG, "--work", WORK, "--out", D / "tts/out"); print(run("python3", SK / "vid-explainer-do/scripts/mouth.py", D).strip()); shutil.copy(D / "tts/out/narration.mp3", R / "public/audio/")
    if "sped up" in o: print("WARNING: a clip was sped up")
    print(f"{N / FPS:.1f}s", shots)
    for l in J["lines"]: print(l["id"], T["cues"][l["id"]], " ".join(f"{i}:{w}@{W[l['id']][i]}" for i, (w, _) in enumerate(heard[l["id"]])))

def takes(): return {"" if f.parent.name == "record" else f.parent.name: (json.loads(f.read_text()), f.parent) for f in [D / "record/events.json", *sorted((D / "record").glob("*/events.json"))] if f.exists()}
def sync():
    for n, (e, at) in takes().items(): print(f"[{n or 'main'}]", end=" "); sync_one(e, at)
def sync_one(e, at):
    w = 270; h = round(e["size"][1] * w / e["size"][0])
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", at / e["video"], "-vf", f"fps=30,scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w)
    c = np.array([0] + [int((np.abs(v[i].astype(int) - v[i - 1]) > 12).sum()) for i in range(1, len(v))]); lag = []
    for q in e["events"]:
        if q["k"] not in ("tap", "key") : continue
        a = max(int((q["t"] - .1) * 30), 1); hit = [i / 30 - q["t"] for i in range(a, min(a + 33, len(c))) if c[i] > (400 if e["kind"] == "phone" else 25)]
        if hit: lag.append(hit[0]); print(q["n"], round(hit[0], 2), end="  ")
    if not lag: return print("no action changed the picture, offset stays", e["offset"])
    e["offset"] = round(float(np.median(lag)), 3); (at / "events.json").write_text(json.dumps(e, indent=0)); print(f"\noffset {e['offset']}s, spread {np.percentile(lag, 25):.2f}..{np.percentile(lag, 75):.2f}")

def edit():
    K = takes(); T = timing(); N = T["durationInFrames"]; E = {(k and k + "/") + q["n"]: {**q, "t": q["t"] + e["offset"], "in": k} for k, (e, _) in K.items() for q in e["events"]}; e = next(iter(K.values()))[0]; W, H = e["size"]
    if any(x["size"] != e["size"] or x["kind"] != e["kind"] for x, _ in K.values()): sys.exit("all recordings of a video need the same kind and size")
    src = np.full(N, np.nan); segs = []; seg = []; taps = []
    def moment(v):
        if not isinstance(v, str): return "", v
        if (m := re.fullmatch(r"(\w+)/([\d.]+)", v)) and m[1] in K: return m[1], float(m[2])
        n, p = (v, 0) if v in E else (lambda m: (m[1], float(m[2])) if m else (v, 0))(re.fullmatch(r"(.+?)([+-][\d.]+)", v))
        if n not in E: sys.exit(f"no such action in the take: {v}")
        return E[n]["in"], E[n]["t"] + p
    for a in J["edit"] + [None]:
        if a is None:
            if seg: segs.append(seg); seg = []
            continue
        f, (k, t) = frame(a[0], T), moment(a[1])
        if seg and k != seg[-1][2]: sys.exit(f"{a} is from another recording: start a new cut with null.")
        if seg and (f <= seg[-1][0] or t < seg[-1][1]): sys.exit(f"edit runs backwards at {a}: frame {f} after {seg[-1][0]}, moment {t:.2f} after {seg[-1][1]:.2f}. Start a new cut with null.")
        seg.append((f, t, k))
        if a[1] in E and E[a[1]]["k"] == "tap": taps.append([f, E[a[1]]["x"], E[a[1]]["y"]])
    for s in segs:
        f, t, _ = zip(*s); src[f[0]:f[-1] + 1] = np.interp(range(f[0], f[-1] + 1), f, t)
    gaps = np.flatnonzero(np.isnan(src))
    if len(gaps): sys.exit(f"the edit leaves frames without picture: {gaps[0]}..{gaps[-1]}. Give each cut its first and last frame.")
    # Android records only when something changes; seeking needs steady frames, and the recorder loses a little brightness
    base = {k: at / x["video"] for k, (x, at) in K.items()}; rate = 30; tmp = tempfile.TemporaryDirectory(dir=D / "record")
    if e["kind"] == "phone":
      rate = 60
      for k, raw in base.items(): base[k] = pathlib.Path(tmp.name) / f"steady{k}.mp4"; run("ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", "fps=60,format=yuv420p,lutyuv=y=min(val+4\\,235)", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "6", "-g", "30", base[k])
    size = W * H * 3 // 2; (R / "public").mkdir(exist_ok=True)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "15", "-colorspace", "bt709", "-color_range", "tv", str(R / "public/record.mp4")], stdin=subprocess.PIPE)
    for s in segs:
        a = int(s[0][1] * rate); rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a / rate:.4f}", "-i", str(base[s[0][2]]), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); n = -1; buf = b""
        for i in range(s[0][0], s[-1][0] + 1):
            while n < int(src[i] * rate) - a:
                b = rd.stdout.read(size); n += 1
                if len(b) < size: break      # past the end of the take: hold the last picture
                buf = b
            if not buf: sys.exit(f"the take has no picture at {src[i]:.1f}s")
            wr.stdin.write(buf)
        rd.kill()
    wr.stdin.close()
    if wr.wait(): sys.exit("encoding failed")
    (R / "src/screen.ts").write_text(f'// generated by tut.py edit\nexport const SCREEN = {{ w: {W}, h: {H}, phone: {"true" if e["kind"] == "phone" else "false"} }};\n/** [frame, x, y] of every real tap or click */\nexport const TAPS: [number, number, number][] = {json.dumps(taps)};\n')
    json.dump(taps, open(WORK / "taps.json", "w")); fast = [(s[i][0], round((s[i + 1][1] - s[i][1]) * 30 / (s[i + 1][0] - s[i][0]), 1)) for s in segs for i in range(len(s) - 1)]
    print(f"{N} frames, {len(segs)} cuts, {len(taps)} taps; speed after frame:", ", ".join(f"{f}:{x}x" for f, x in fast if x > 3) or "never above 3x")
    for n, q in E.items():   # typed text must stay long enough to be read
        if q["k"] != "type" or not n.endswith("."): continue
        nxt = min((x["t"] for x in E.values() if x["in"] == q["in"] and x["t"] > q["t"]), default=q["t"] + 60)
        on = sum(1 for s in segs if s[0][2] == q["in"] for i in range(s[0][0], s[-1][0] + 1) if q["t"] <= src[i] < nxt)
        if 0 < on < 45: print(f"READING: the finished text of '{n[:-1]}' is on screen for {on / 30:.1f}s before the next action; a question or sentence needs 2 s or more")

def sound():
    T = timing(); T["chapters"] = {f"S{i + 1:02}": frame(m["at"], T, "music") for i, m in enumerate(J["music"])}; (WORK / "timing.json").write_text(json.dumps(T, indent=1))
    fx = [dict(frame=t[0], name="click", db=-3) for t in json.loads((WORK / "taps.json").read_text())] + [dict(frame=frame(f, T, "sfx"), name=n, db=d) for f, n, d in J["sfx"]]
    spec = dict(chapters={f"S{i + 1:02}": {k: v for k, v in m.items() if k != "at"} for i, m in enumerate(J["music"])}, sfx=sorted(fx, key=lambda x: x["frame"])); (D / "sound.json").write_text(json.dumps(spec, indent=1))
    print(run("uv", "run", "-q", "--with", "numpy", "python", SK / "vid-explainer-do/scripts/make_sound.py", "--timing", WORK / "timing.json", "--spec", D / "sound.json", "--narration", D / "tts/out/narration.mp3", "--out", R / "public/audio").strip())

def lint():
    with cf.ThreadPoolExecutor() as x: r = list(x.map(lambda c: subprocess.run(c, cwd=R, capture_output=True, text=True), (["npx", "tsc"], ["npx", "eslint", "src"])))
    if any(q.returncode for q in r): sys.exit("\n".join((q.stdout + q.stderr)[-1500:] for q in r))
def stills():
    lint(); T = timing(); fr = sys.argv[4] if len(sys.argv) > 4 else ",".join(str(a + round((b - a) * q)) for a, b in T["shots"].values() for q in (.2, .55, .9)); n = len(fr.split(","))
    with tempfile.TemporaryDirectory() as t: run("node", "stills.mjs", t, fr, cwd=R); run("ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", f"{t}/f*.jpg", "-vf", f"scale=640:-2,tile=3x{-(-n // 3)}", "-frames:v", "1", sys.argv[3])
    print(sys.argv[3], "frames", fr)

def render():
    lint(); out = D / "out"; v = f"-{sys.argv[3]}" if len(sys.argv) > 3 else ""; RAW, FIN = out / f"render{v}.mp4", out / f"final{v}.mp4"; a = tempfile.mkdtemp(prefix="audit-")
    with cf.ThreadPoolExecutor() as x:
        A = x.submit(subprocess.run, ["node", "audit.mjs", a], cwd=R, capture_output=True, text=True); V = x.submit(run, "npx", "remotion", "render", "Video", RAW, "--concurrency=4", "--log=error", cwd=R)
        A = A.result(); V.result()
    print("audit", "clean" if A.returncode == 0 else "FAULTS", "|", "\n".join(l for l in (A.stdout + A.stderr).splitlines() if "FAULT" in l or "faults" in l or A.returncode > 1))
    loud = lambda f: {k: float(v) for k, v in re.findall(r"^\s+(I|Peak):\s+(-?[\d.]+)", run("ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"), re.M)}
    g = -14 - loud(RAW)["I"]; run("ffmpeg", "-v", "error", "-y", "-i", RAW, "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=disabled", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", FIN)
    p = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames:format=duration", "-of", "json", FIN)); print(FIN, p["format"]["duration"] + "s", [(s["codec_name"], s.get("width"), s.get("nb_frames")) for s in p["streams"]], "expected", timing()["durationInFrames"], "frames; loudness", loud(FIN))
    if A.returncode: sys.exit(1)   # the close-ups of the faults stay
    shutil.rmtree(a)

{"voice": voice, "timing": do_timing, "sync": sync, "edit": edit, "sound": sound, "stills": stills, "render": render}[step]()

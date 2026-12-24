#!/usr/bin/env python3
"""Qwen Audio through IO Gateway for a story video (see references/config-example.json).

  qwen_tts.py generate --config C --work DIR [--only n1,s2]   render each line to DIR/raw/<id>.wav
  qwen_tts.py preview  --config C --work DIR                  join the clips in line order -> DIR/preview.mp3 and durations.json
  qwen_tts.py build    --config C --work DIR --out DIR        trim, level, place at cue times -> narration.mp3 / dialogue.mp3

generate and preview work before cue times exist; only build needs duration_s, start and window_end.

Fails closed: any problem ends the run with `AUDIO FAILED: <reason>` on stderr and a non-zero exit,
and `build` leaves --out untouched unless every line fits its window. Callers must stop on a non-zero exit.
Needs IOGW_BASE_URL and IOGW_API_KEY in the environment (never in the config) plus ffmpeg and ffprobe;
realtime speakers also need the `websockets` package (>=15). Audio requests use the configured gateway account.
"""
import argparse
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

DEFAULTS = {
    "tts": {"model": "cmp:qwen-audio-3.0-tts-plus", "format": "wav"},
    "realtime": {"model": "cmp:qwen-audio-3.0-realtime-plus", "sample_rate": 24000},
    "mix": {
        "loudnorm": "I=-17:TP=-1.5:LRA=11",
        "phone_filter": "highpass=f=260,lowpass=f=3500,equalizer=f=1400:t=q:w=1:g=2,volume=0.95",
        "gap_after_line_s": 0.15,
        "max_speedup": 1.25,
    },
}
MIN_CLIP_S = 0.3
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse")


class AudioFailed(Exception):
    pass


def fail(msg):
    raise AudioFailed(msg)


def load_config(path, timed=True):
    cfg = json.loads(Path(path).read_text())
    if "host" in cfg:
        fail("config field 'host' is no longer supported; set IOGW_BASE_URL in the environment")
    for k in ("tts", "realtime", "mix"):
        cfg[k] = {**DEFAULTS[k], **cfg.get(k, {})}
    for k in (("duration_s",) if timed else ()) + ("speakers", "lines"):
        if not cfg.get(k):
            fail(f"config is missing '{k}'")
    for name, spk in cfg["speakers"].items():
        if spk.get("engine") not in ("tts", "realtime") or not spk.get("voice") or not spk.get("instruction"):
            fail(f"speaker '{name}' needs engine (tts|realtime), voice and instruction")
    seen = set()
    for ln in cfg["lines"]:
        i = ln.get("id")
        if not i or i in seen:
            fail(f"line id missing or duplicated: {i!r}")
        seen.add(i)
        if ln.get("speaker") not in cfg["speakers"]:
            fail(f"{i}: unknown speaker {ln.get('speaker')!r}")
        if not str(ln.get("text", "")).strip():
            fail(f"{i}: empty text")
        if timed and not 0 <= ln.get("start", -1) < ln.get("window_end", -1) <= cfg["duration_s"]:
            fail(f"{i}: needs 0 <= start < window_end <= duration_s")
    ordered = sorted(cfg["lines"], key=lambda ln: ln["start"]) if timed else []
    for a, b in zip(ordered, ordered[1:]):
        if a["window_end"] > b["start"]:
            fail(f"{a['id']} window_end {a['window_end']} runs into {b['id']} start {b['start']}")
    return cfg


def api_key():
    k = os.environ.get("IOGW_API_KEY", "").strip()
    if not k:
        fail("IOGW_API_KEY is not set in the environment")
    return k


def gateway_base_url():
    raw = os.environ.get("IOGW_BASE_URL", "").strip().rstrip("/")
    if not raw:
        fail("IOGW_BASE_URL is not set in the environment")
    parsed = urllib.parse.urlsplit(raw)
    if (parsed.scheme not in ("http", "https") or not parsed.netloc
            or parsed.username or parsed.password or parsed.query or parsed.fragment):
        fail("IOGW_BASE_URL must be an HTTP(S) gateway URL without credentials, query, or fragment")
    return raw


def gateway_websocket_base_url():
    parsed = urllib.parse.urlsplit(gateway_base_url())
    scheme = "wss" if parsed.scheme == "https" else "ws"
    return urllib.parse.urlunsplit((scheme, parsed.netloc, parsed.path, "", ""))


def gateway_model(model):
    return model if model.startswith("cmp:") else f"cmp:{model}"


def need_tools(cfg, calls_api=False):
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            fail(f"{tool} is not installed")
    if calls_api and any(s["engine"] == "realtime" for s in cfg["speakers"].values()):
        try:
            import websockets  # noqa: F401
        except ImportError:
            fail("realtime speakers need the websockets package (>=15) in the Python running this script, e.g. a venv")


def run(cmd):
    try:
        return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    except subprocess.CalledProcessError as e:
        fail(f"{cmd[0]} failed: {e.stderr.strip()[-300:]}")


def duration(p) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).strip() or 0)


def instruction_for(cfg, line):
    base = line.get("instruction") or cfg["speakers"][line["speaker"]]["instruction"]
    return f"{base} {line['instruction_extra']}" if line.get("instruction_extra") else base


def post_audio(url, body, label):
    data = json.dumps(body).encode()
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, headers={
            "Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                content_type = resp.headers.get_content_type()
                audio = resp.read()
            if not (content_type.startswith("audio/") or content_type == "application/octet-stream"):
                fail(f"{label}: gateway returned unexpected content type {content_type}")
            if not audio:
                fail(f"{label}: gateway returned empty audio")
            return audio
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt == 3:
                fail(f"{label}: HTTP {e.code} {e.read().decode(errors='replace')[:200]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 3:
                fail(f"{label}: network error {e}")
        time.sleep(2 * (attempt + 1))


def tts_line(cfg, line, out: Path):
    t, spk = cfg["tts"], cfg["speakers"][line["speaker"]]
    audio = post_audio(f"{gateway_base_url()}/v1/audio/speech", {
        "model": gateway_model(t["model"]),
        "input": line["text"],
        "voice": spk["voice"],
        "instructions": instruction_for(cfg, line),
        "response_format": t["format"],
    }, line["id"])
    out.write_bytes(audio)


async def realtime_line(cfg, line, out: Path):
    import websockets

    r, spk = cfg["realtime"], cfg["speakers"][line["speaker"]]
    query = urllib.parse.urlencode({"model": gateway_model(r["model"])})
    url = f"{gateway_websocket_base_url()}/v1/realtime?{query}"
    audio = bytearray()
    async with websockets.connect(url, additional_headers={"Authorization": f"Bearer {api_key()}"}, max_size=None) as ws:
        await asyncio.wait_for(ws.recv(), 60)  # session.created
        await ws.send(json.dumps({"type": "session.update", "session": {
            "modalities": ["audio", "text"], "voice": spk["voice"], "instructions": instruction_for(cfg, line),
            "input_audio_format": "pcm", "output_audio_format": "pcm"}}))
        while True:
            ev = json.loads(await asyncio.wait_for(ws.recv(), 60))
            if ev["type"] == "error":
                fail(f"{line['id']}: session.update failed: {json.dumps(ev)[:200]}")
            if ev["type"] == "session.updated":
                break
        await ws.send(json.dumps({"type": "conversation.item.create", "item": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": line["text"]}]}}))
        await ws.send(json.dumps({"type": "response.create", "response": {"modalities": ["audio", "text"]}}))
        while True:
            ev = json.loads(await asyncio.wait_for(ws.recv(), 90))
            if ev["type"] == "response.audio.delta":
                audio.extend(base64.b64decode(ev["delta"]))
            elif ev["type"] == "error":
                fail(f"{line['id']}: generation failed: {json.dumps(ev)[:200]}")
            elif ev["type"] == "response.done":
                break
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(r["sample_rate"])
        w.writeframes(bytes(audio))


def generate(cfg, work: Path, only):
    api_key()
    need_tools(cfg, calls_api=True)
    ids = {ln["id"] for ln in cfg["lines"]}
    only = set(only.split(",")) if only else None
    if only and only - ids:
        fail(f"unknown line ids: {', '.join(sorted(only - ids))}")
    raw = work / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for line in cfg["lines"]:
        if only and line["id"] not in only:
            continue
        out = raw / f"{line['id']}.wav"
        out.unlink(missing_ok=True)  # a failed line must never leave an old clip behind
        spk, t = cfg["speakers"][line["speaker"]], time.time()
        if spk["engine"] == "realtime":
            asyncio.run(realtime_line(cfg, line, out))
        else:
            tts_line(cfg, line, out)
        d = duration(out)
        if d < MIN_CLIP_S:
            fail(f"{line['id']}: generated clip is {d:.2f}s long, treating it as empty")
        print(f"{line['id']:3} {line['speaker']:8} {spk['engine']:8} {spk['voice']:14} {d:5.2f}s clip {time.time() - t:4.1f}s", flush=True)
    print("GENERATE OK", flush=True)


def trim_clip(work: Path, line):
    raw = work / "raw" / f"{line['id']}.wav"
    if not raw.exists():
        fail(f"{line['id']}: no generated clip at {raw}; run generate first")
    trim = work / "norm" / f"{line['id']}.trim.wav"
    trim.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", TRIM, "-ar", "44100", "-ac", "1", str(trim)])
    d = duration(trim)
    if d < MIN_CLIP_S:
        fail(f"{line['id']}: nothing left after trimming silence ({d:.2f}s)")
    return trim, d


def preview(cfg, work: Path, gap=0.6):
    need_tools(cfg)
    cmd, fc, labels, durations, at = ["ffmpeg", "-y", "-v", "error"], [], [], {}, 0.0
    for i, line in enumerate(cfg["lines"]):
        clip, d = trim_clip(work, line)
        cmd += ["-i", str(clip)]
        extra = f",{line['af']}" if line.get("af") else ""
        fc.append(f"[{i}:a]loudnorm={cfg['mix']['loudnorm']},aresample=44100{extra},adelay={int(round(at * 1000))}:all=1[a{i}]")
        labels.append(f"[a{i}]")
        durations[line["id"]] = round(d, 2)
        print(f"{line['id']:3} {line['speaker']:8} {d:5.2f}s")
        at += d + gap
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0[out]")
    out = work / "preview.mp3"
    run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-c:a", "libmp3lame", "-q:a", "2", str(out)])
    (work / "durations.json").write_text(json.dumps(durations, indent=1))
    print(f"spoken {sum(durations.values()):.1f}s in {len(durations)} lines\nPREVIEW OK: {out}", flush=True)


def build(cfg, work: Path, out_dir: Path):
    need_tools(cfg)
    mix, norm, total = cfg["mix"], work / "norm", cfg["duration_s"]
    norm.mkdir(parents=True, exist_ok=True)
    report, clips = [], {}
    for line in cfg["lines"]:
        trim, d = trim_clip(work, line)
        dest, note = norm / f"{line['id']}.wav", ""
        limit = line["window_end"] - line["start"] - mix["gap_after_line_s"]
        af = []
        if d > limit and d / limit <= mix["max_speedup"]:
            af.append(f"atempo={d / limit:.4f}")
            note, d = f"sped up x{d / limit:.2f}", limit
        af += [f"loudnorm={mix['loudnorm']}", "aresample=44100", "aformat=channel_layouts=mono"]
        if cfg["speakers"][line["speaker"]].get("phone_filter"):
            af.append(mix["phone_filter"])
        if line.get("af"):  # per-line level or muffle, after loudnorm so it survives
            af.append(line["af"])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(trim), "-af", ",".join(af), "-ar", "44100", "-ac", "1", str(dest)])
        clips[line["id"]] = dest
        report.append({"id": line["id"], "speaker": line["speaker"], "start": line["start"], "dur": round(d, 2),
                       "window_end": line["window_end"], "fits": line["start"] + d <= line["window_end"], "note": note})
    (work / "build-report.json").write_text(json.dumps(report, indent=1))
    for r in report:
        print(f"{r['id']:3} {r['speaker']:8} start {r['start']:6.2f} dur {r['dur']:5.2f} window_end {r['window_end']:5.1f} "
              f"{'OK' if r['fits'] else '** TOO LONG **'} {r['note']}")
    bad = [r["id"] for r in report if not r["fits"]]
    if bad:
        fail(f"line(s) {', '.join(bad)} overrun their window even at x{mix['max_speedup']} speed-up; "
             "ask the user (a pace instruction_extra, or approval to change the text)")

    stems = work / "stems"
    stems.mkdir(exist_ok=True)
    groups = {"narration.mp3": [ln for ln in cfg["lines"] if ln["speaker"] == "narrator"],
              "dialogue.mp3": [ln for ln in cfg["lines"] if ln["speaker"] != "narrator"]}
    made = []
    for name, sel in groups.items():
        if not sel:
            print(f"{name}: no lines, skipped")
            continue
        cmd, fc, labels = ["ffmpeg", "-y", "-v", "error"], [], []
        for i, line in enumerate(sel):
            cmd += ["-i", str(clips[line["id"]])]
            fc.append(f"[{i}:a]adelay={int(round(line['start'] * 1000))}:all=1[a{i}]")
            labels.append(f"[a{i}]")
        fc.append("".join(labels) + f"amix=inputs={len(sel)}:normalize=0,apad=whole_dur={total},atrim=0:{total},"
                  "aformat=channel_layouts=stereo[out]")
        run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "44100", "-c:a", "libmp3lame", "-q:a", "2", str(stems / name)])
        d = duration(stems / name)
        if abs(d - total) > 0.05:
            fail(f"{name} is {d:.2f}s, expected {total}s")
        print(name, "duration", d)
        made.append(name)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in made:
        shutil.copy2(stems / name, out_dir / name)
    print("BUILD OK:", ", ".join(str(out_dir / n) for n in made), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--only")
    v = sub.add_parser("preview")
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    for s in (g, v, b):
        s.add_argument("--config", required=True)
        s.add_argument("--work", required=True)
    a = p.parse_args()
    try:
        cfg = load_config(a.config, timed=a.cmd == "build")
        if a.cmd == "generate":
            generate(cfg, Path(a.work), a.only)
        elif a.cmd == "preview":
            preview(cfg, Path(a.work))
        else:
            build(cfg, Path(a.work), Path(a.out))
    except AudioFailed as e:
        sys.exit(f"AUDIO FAILED: {e}")
    except Exception as e:  # network, websocket, timeout, bad JSON: all stop the run
        sys.exit(f"AUDIO FAILED: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()

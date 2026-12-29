# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""<song> is instrumental/<album>/<song>, or an older instrumental/<n>

  uv run -q video.py start <song> [audio.mp3]   video/ from the starter, with the music and its data
  uv run -q video.py sheet <song> <out folder>   lint, then one picture early, in the middle and late in every section
  uv run -q video.py render <song>                 <name>.mp4 (next free -v<k>), then measures it
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRAND = ("public/watermark.png", "src/Watermark.tsx", "src/Root.tsx")   # the watermark; the same in every video


def sh(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode: raise SystemExit(f"FAILED: {' '.join(map(str, cmd))[:160]}\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout + r.stderr


def newest(folder, ext):
    fs = [f for f in folder.glob(f"*.{ext}")]
    return max(fs, key=lambda f: f.stat().st_mtime) if fs else None


def start(folder, audio=None):
    v = folder / "video"; data = folder / "music.json"
    mp3 = Path(audio).resolve() if audio else newest(folder, "mp3")
    if not data.exists() or not mp3: raise SystemExit("FAILED: music.json and an MP3 are needed; they come from vid-instrumental-music (studio.py pack)")
    if not v.exists(): shutil.copytree(HERE.parent / "assets/video", v)
    (v / "public").mkdir(exist_ok=True); shutil.copy(data, v / "src/music.json")
    sh(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-map", "0:a", "-c", "copy", v / "public/music.mp3"])   # without the cover picture
    for f in BRAND: shutil.copy(HERE.parent / "assets/video" / f, v / f)
    d = json.loads(data.read_text()); sec = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
    if abs(sec - d["duration"]) > .3: raise SystemExit(f"FAILED: {mp3.name} lasts {sec:.1f} s, music.json says {d['duration']}: they are from different versions")
    if not (v / "node_modules").exists():                # one copy (850 MB) for all videos
        shared = Path.home() / ".local/share/vid-instrumental/video"; shared.mkdir(parents=True, exist_ok=True)
        if not (shared / "node_modules/.package-lock.json").exists(): shutil.copy(v / "package.json", shared); sh(["npm", "install", "--no-audit", "--no-fund"], cwd=shared)
        (v / "node_modules").symlink_to(shared / "node_modules")
    print(f"{v}\nmusic: {mp3.name}, {d['bpm']} BPM, instruments: {', '.join(d['notes'])}")
    for s in d["sections"]: print(f"{s['from']:7.1f}-{s['to']:<7.1f}{s['name']}: {s['scene']}")
    print(f"the last note rings until {d['duration']:.1f}")


def sheet(folder, out):
    from PIL import Image, ImageDraw
    v = folder / "video"; out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True); sh(["npm", "run", "lint"], cwd=v)
    d = json.loads((v / "src/music.json").read_text()); shots = []
    for s in d["sections"]:
        for q in (.06, .5, 1):       # the last one just before the change to the next scene
            t = s["from"] + q * (s["to"] - s["from"]) - (0 if q < 1 else min(2.4, d["beat"] * 4) + .3); shots.append((s["name"], min(d["duration"] - 4, t)))
    frames = sorted({round(t * 30) for _, t in shots}); tmp = out / "frames"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    sh(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", out / "bundle"], cwd=v)
    from concurrent.futures import ThreadPoolExecutor
    shot = lambda f: sh(["npx", "remotion", "still", out / "bundle", "video", tmp / f"{f}.png", f"--frame={f}"], cwd=v)
    with ThreadPoolExecutor(3) as ex: list(ex.map(shot, frames))
    W, H = 640, 360
    for page in range(0, len(shots), 9):
        part = shots[page:page + 9]; im = Image.new("RGB", (W * 3, (H + 24) * -(-len(part) // 3)), "white"); dr = ImageDraw.Draw(im)
        for i, (n, t) in enumerate(part):
            x, y = i % 3 * W, i // 3 * (H + 24); im.paste(Image.open(tmp / f"{round(t * 30)}.png").convert("RGB").resize((W, H)), (x, y + 24)); dr.text((x + 6, y + 6), f"{n}  {t:.1f} s  frame {round(t * 30)}", fill="black")
        im.save(out / f"sheet-{page // 9 + 1}.png"); print(out / f"sheet-{page // 9 + 1}.png")
    print(f"full size: {tmp}")


def render(folder):
    import numpy as np
    v = folder / "video"; d = json.loads((v / "src/music.json").read_text()); sh(["npm", "run", "lint"], cwd=v)
    for f in BRAND:
        if not (v / f).exists() or (v / f).read_bytes() != (HERE.parent / "assets/video" / f).read_bytes(): raise SystemExit(f"FAILED: {f} is missing or changed, so the watermark is not certain; run start again")
    k, name = 1, d["name"]
    while (folder / f"{name}.mp4").exists(): k += 1; name = f"{d['name']}-v{k}"
    mp4 = folder / f"{name}.mp4"; sh(["npx", "remotion", "render", "src/index.ts", "video", mp4, "--concurrency=5", "--audio-bitrate=256k"], cwd=v)
    info = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration", "-of", "json", mp4]))["streams"]; bad = []
    kinds = {s["codec_type"]: s for s in info}
    if set(kinds) != {"video", "audio"}: bad.append(f"streams: {list(kinds)}")
    if abs(float(kinds["video"]["duration"]) - d["duration"]) > .1: bad.append(f"video lasts {kinds['video']['duration']} s, music {d['duration']}")
    # small grey pictures, 6 per second: is something always moving, does the picture jump?
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=6,scale=320:180,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype("float32"); ch = np.abs(np.diff(g, axis=0)).mean((1, 2)); n = int((d["duration"] - 4) * 6)
    still = [i / 6 for i in range(12, n - 12, 12) if ch[i:i + 12].mean() < .12]
    if still: bad.append("almost nothing moves at " + ", ".join(f"{x:.0f} s" for x in still[:10]))
    med = np.array([np.median(ch[max(0, i - 9):i + 10]) for i in range(len(ch))]); jump = [i / 6 for i in range(9, n) if ch[i] > 5 * med[i] + 4]
    if jump: bad.append("the picture jumps at " + ", ".join(f"{x:.1f} s" for x in jump[:10]))
    dark = [i / 6 for i in range(18, n, 6) if g[i].mean() < 14]
    if dark: bad.append("almost black at " + ", ".join(f"{x:.0f} s" for x in dark[:10]))
    m = re.search(r"I:\s+(-?[\d.]+) LUFS(?![\s\S]*I:\s+-?[\d.]+ LUFS)", sh(["ffmpeg", "-hide_banner", "-i", mp4, "-vn", "-af", "ebur128", "-f", "null", "-"]))
    print(f"{mp4}\n{kinds['video'].get('width')}x{kinds['video'].get('height')}, {float(kinds['video']['duration']):.1f} s, {m and m[1]} LUFS, {mp4.stat().st_size / 1e6:.0f} MB, movement {ch[:n].mean():.2f}")
    print("\n".join(f"CHECK {b}" for b in bad) or "NOTHING TO FIX FOUND BY MEASURING")


if __name__ == "__main__":
    a = sys.argv[1:]; f = {"start": (start, 2, 3), "sheet": (sheet, 3, 3), "render": (render, 2, 2)}.get(a[0] if a else "")
    if not f or not f[1] <= len(a) <= f[2]: raise SystemExit(__doc__)
    f[0](Path(a[1]).resolve(), *a[2:])

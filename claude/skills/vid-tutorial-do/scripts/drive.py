"""Drives the real app and records it. Import it in <folder>/record/take.py:

    import sys; sys.dont_write_bytecode = True
    from drive import Phone, Desk

Run the take with the bundled scripts directory on PYTHONPATH, for example:
    PYTHONPATH="<installed vid-tutorial-do>/scripts" python3 <folder>/record/take.py
    with Phone("<state dir>", "<folder>/record") as d:          # Desk(...) for a desktop app
        d.tap("name", "Server name")        # phone: visible text or description; both: x, y
        d.type("url", "http://192.168.1.10:8787")
        d.key("run", "ENTER")               # phone: Android key names; desk: xdotool names (Return, ctrl+s)
        d.wait(2)

Every action has a name; the edit list refers to it. `type` logs two events: "<name>" at the first and "<name>." after the last character.
Writes screen.mp4 / screen.mkv and events.json into <folder>/record.

From the shell, to explore a screen before writing the take:
    drive.py <state dir> ls | shot:file.png | tap:x,y | find:Text | type:text | key:NAME | wait:sec ...
"""
import html, json, os, pathlib, re, subprocess, sys, time

class _Base:
    def __init__(s, state, out=None):
        s.state = pathlib.Path(state); s.out = pathlib.Path(out) if out else None; s.ev = []; s.rec = None
    def _log(s, n, k, x=0, y=0):
        if any(e["n"] == n for e in s.ev): raise SystemExit(f"event name used twice: {n}")
        s.ev.append(dict(n=n, k=k, x=x, y=y, t=round(time.time() - s.t0, 3)))
    def wait(s, sec): time.sleep(sec)
    def __enter__(s): s._start(); time.sleep(1.5); return s
    def __exit__(s, *e):
        time.sleep(1.5); s._stop()
        (s.out / "events.json").write_text(json.dumps(dict(kind=s.kind, size=s.size, video=s.file, offset=0, events=s.ev), indent=0))
        print("take stopped by an error" if e[0] else "take complete", f"{s.ev[-1]['t'] if s.ev else 0}s, {len(s.ev)} events")

class Phone(_Base):
    kind = "phone"; size = [1080, 2280]; file = "screen.mp4"
    def __init__(s, state, out=None): super().__init__(state, out); s.serial = (s.state / "serial").read_text().strip()
    def a(s, *c): return subprocess.run(["adb", "-s", s.serial, *c], capture_output=True).stdout
    def nodes(s):
        s.a("shell", "uiautomator dump /sdcard/u.xml"); o = []
        for n in re.findall(r"<node [^>]*>", s.a("exec-out", "cat /sdcard/u.xml").decode(errors="replace")):
            g = lambda k: html.unescape(re.search(rf' {k}="([^"]*)"', n).group(1)); b = list(map(int, re.findall(r"\d+", g("bounds")))); t = g("text") or g("content-desc")
            if t: o.append((t, (b[0] + b[2]) // 2, (b[1] + b[3]) // 2, g("clickable") == "true"))
        return o
    def find(s, text):
        for _ in range(8):
            L = s.nodes(); m = [q for q in L if q[0] == text] or [q for q in L if text.lower() in q[0].lower()]
            if m: return sorted(m, key=lambda q: not q[3])[0][1:3]
            time.sleep(.5)
        raise SystemExit(f"not on screen: {text!r}; there is: {[q[0][:30] for q in L]}")
    def _start(s):
        s.t0 = time.time(); s.rec = subprocess.Popen(["adb", "-s", s.serial, "shell", "screenrecord --bit-rate 16000000 --time-limit 178 /sdcard/take.mp4"])  # Android stops at 3 minutes
    def _stop(s):
        s.a("shell", "pkill -INT screenrecord"); s.rec.wait(); time.sleep(1); s.a("pull", "/sdcard/take.mp4", str(s.out / s.file))
        if s.ev and s.ev[-1]["t"] > 175: print("WARNING: longer than one Android recording (178 s): split the take or shorten the waits")
    def tap(s, name, x, y=None, wait=1.2):
        if y is None: x, y = s.find(x)
        s.a("shell", "input", "tap", str(x), str(y)); s._log(name, "tap", x, y); time.sleep(wait)
    def drag(s, name, x, y, x2, y2, ms=600, wait=1): s._log(name, "tap", x, y); s.a("shell", "input", "swipe", *map(str, (x, y, x2, y2, ms))); time.sleep(wait)
    def type(s, name, text, step=2, wait=.6):
        s._log(name, "type")
        for i in range(0, len(text), step): s.a("shell", "input text '" + text[i:i + step].replace("'", "'\\''").replace(" ", "%s") + "'")
        s._log(name + ".", "type"); time.sleep(wait)
    def key(s, name, k, wait=1): s.a("shell", "input", "keyevent", k); s._log(name, "key"); time.sleep(wait)
    def shot(s, f): pathlib.Path(f).write_bytes(s.a("exec-out", "screencap", "-p"))

class Desk(_Base):
    kind = "desk"; file = "screen.mkv"
    def __init__(s, state, out=None):
        super().__init__(state, out); s.disp = (s.state / "display").read_text().strip(); s.size = list(map(int, (s.state / "size").read_text().split("x"))); s.pos = [v // 2 for v in s.size]
    def x(s, *a): subprocess.run(["xdotool", *map(str, a)], check=True, env={**os.environ, "DISPLAY": s.disp})
    def _start(s):
        s.x("mousemove", *s.pos); s.t0 = time.time()
        s.rec = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-framerate", "30", "-video_size", "x".join(map(str, s.size)), "-i", s.disp, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv444p", str(s.out / s.file)], stdin=subprocess.PIPE)
        time.sleep(1)
        if s.rec.poll() is not None: raise SystemExit("the recorder did not start")
    def _stop(s): s.rec.communicate(b"q")
    def move(s, x, y, sec=.6):
        a = tuple(s.pos); n = max(2, int(sec * 60)); t = time.time()
        for i in range(1, n + 1):
            u = i / n; u = u * u * (3 - 2 * u); time.sleep(max(0, t + sec * i / n - time.time())); s.x("mousemove", round(a[0] + (x - a[0]) * u), round(a[1] + (y - a[1]) * u))
        s.pos = [x, y]
    def tap(s, name, x, y, sec=.6, button=1, wait=.8): s.move(x, y, sec); s.x("click", button); s._log(name, "tap", x, y); time.sleep(wait)
    def drag(s, name, x, y, x2, y2, sec=1.2, wait=.8):
        s.move(x, y); s.x("mousedown", 1); s._log(name, "tap", x, y); time.sleep(.1); s.move(x2, y2, sec); time.sleep(.1); s.x("mouseup", 1); s._log(name + ".", "drop", x2, y2); time.sleep(wait)
    def type(s, name, text, step=1, wait=.6, delay=.07):
        s._log(name, "type")
        for c in text: s.x("type", "--delay", "0", "--", c); time.sleep(delay)
        s._log(name + ".", "type"); time.sleep(wait)
    def scroll(s, name, n, each=.12, wait=.6):   # n wheel steps, down when positive
        s._log(name, "scroll")
        for _ in range(abs(n)): s.x("click", 5 if n > 0 else 4); time.sleep(each)
        s._log(name + ".", "scroll"); time.sleep(wait)
    def key(s, name, k, wait=.8): s.x("key", k); s._log(name, "key"); time.sleep(wait)
    def shot(s, f): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-i", s.disp, "-frames:v", "1", f], check=True)

if __name__ == "__main__":
    st = pathlib.Path(sys.argv[1]); d = Phone(st) if (st / "serial").exists() else Desk(st); d.t0 = time.time()
    for i, c in enumerate(sys.argv[2:]):
        k, _, v = c.partition(":")
        if k == "tap": d.tap(str(i), *map(int, v.split(",")))
        elif k == "find": print("tap", d.find(v)); d.tap(str(i), v)
        elif k == "ls": [print(q[1], q[2], "*" if q[3] else " ", repr(q[0][:70])) for q in d.nodes()]
        elif k == "type": d.type(str(i), v)
        elif k == "key": d.key(str(i), v)
        elif k == "wait": time.sleep(float(v))
        elif k == "shot": d.shot(v); print(v)
        else: sys.exit(f"unknown: {c}")

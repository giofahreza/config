#!/usr/bin/env python3
"""Cut one take of "<bridge> <first sentence>" at the pause between them.

  split_seam.py TAKE.wav --bridge "..." --first "..." --head raw/n001.wav --tail raw/<bridge id>.wav

head is the first sentence (opens the video), tail is the bridge (closes it).
"""
import argparse, re, subprocess, sys

p = argparse.ArgumentParser()
p.add_argument("take")
p.add_argument("--bridge", required=True)
p.add_argument("--first", required=True)
p.add_argument("--head", required=True)
p.add_argument("--tail", required=True)
p.add_argument("--min-pause", type=float, default=0.15)
a = p.parse_args()

log = subprocess.run(["ffmpeg", "-i", a.take, "-af", f"silencedetect=noise=-35dB:d={a.min_pause}", "-f", "null", "-"],
                     capture_output=True, text=True, check=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.take],
                             capture_output=True, text=True, check=True).stdout)
# the pause nearest to where the bridge should end by its share of the text; a comma inside it is not the seam
expected = total * len(a.bridge) / (len(a.bridge) + len(a.first))
pauses = [(s, e) for s, e in zip(starts, ends) if s > 0.3]  # skip leading silence
pause = min(pauses, key=lambda x: abs((x[0] + x[1]) / 2 - expected), default=None)
if not pause:
    sys.exit(f"SPLIT FAILED: no pause of {a.min_pause}s after the bridge; regenerate the take")
s, e = pause
for out, flt in ((a.tail, f"atrim=0:{s + 0.07:.3f}"), (a.head, f"atrim={e - 0.05:.3f},asetpts=PTS-STARTPTS")):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.take, "-af", flt, out], check=True)
print(f"SPLIT OK: pause {s:.2f}-{e:.2f}s -> bridge {a.tail} ({s + 0.07:.2f}s), first sentence {a.head}")

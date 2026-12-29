"""asr.py <folder> [ids]: hears every clip and writes tts/work/words.json ([word, seconds]). Three clips at a time on one model."""
import json, pathlib, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from faster_whisper import WhisperModel
d = pathlib.Path(sys.argv[1]) / "tts"; only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
c = json.loads((d / "qwen-tts.config.json").read_text()); lang = json.loads((d.parent / "tutorial.json").read_text()).get("language", "id")
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout, np.float32).copy()
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4, num_workers=3)
def one(l):
    seg, _ = m.transcribe(load(d / f"work/raw/{l['id']}.wav"), language=lang, word_timestamps=True)
    return l, [[x.word.strip(), round(x.start, 2)] for s in seg for x in s.words]
f = d / "work/words.json"; out = json.loads(f.read_text()) if f.exists() else {}
with ThreadPoolExecutor(3) as ex:
    for l, w in ex.map(one, [l for l in c["lines"] if not only or l["id"] in only]):
        out[l["id"]] = w; print(l["id"], "wrote:", l["text"], "\n     heard:", " ".join(x for x, _ in w), flush=True)
f.write_text(json.dumps(out, ensure_ascii=False))

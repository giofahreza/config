# /// script
# requires-python = "==3.12.*"
# dependencies = ["torch", "torchaudio", "transformers<5", "soundfile", "numpy"]
# ///
"""align.py <vocals 16k mono wav> <words.json> <out.json> <model>: finds where each known word is sung.

words.json: [[word, ...] per line]. out.json: [[start, end, score 0-1], ...] for every word in order.
Unlike speech recognition it does not have to understand the words, only to place them.
"""
import json, re, sys
import numpy as np
import soundfile as sf
import torch
import torchaudio.functional as F
from transformers import Wav2Vec2CTCTokenizer, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

torch.set_num_threads(6)
y, sr = sf.read(sys.argv[1], dtype="float32")
name = sys.argv[4]
tok = Wav2Vec2CTCTokenizer.from_pretrained(name); fe = Wav2Vec2FeatureExtractor.from_pretrained(name)
model = Wav2Vec2ForCTC.from_pretrained(name).eval()
vocab = tok.get_vocab(); blank = tok.pad_token_id; bar = vocab["|"]
upper = "a" not in vocab
HOP, SIZE, PAD = 320, 20 * 16000, 2 * 16000     # 20 s pieces with 2 s of context on both sides
parts = []
with torch.no_grad():
    for a in range(0, len(y), SIZE):
        lo, hi = max(0, a - PAD), min(len(y), a + SIZE + PAD)
        x = fe(np.pad(y[lo:hi], (0, 400)), sampling_rate=16000, return_tensors="pt").input_values
        p = model(x).logits[0].log_softmax(-1)
        s = (a - lo) // HOP
        parts.append(p[s:s + (min(len(y), a + SIZE) - a) // HOP])
logp = torch.cat(parts)
star = logp.shape[1]                             # stands for anything sung that is not in the lyrics
logp = torch.cat([logp, torch.full((len(logp), 1), float(np.log(0.05)))], 1)
targets, owner, n = [], [], 0
for line in json.load(open(sys.argv[2])):
    targets.append(star); owner.append(-1)
    for w in line:
        w = re.sub(r"[^\w]", "", w.upper() if upper else w.lower())
        ids = [vocab[c] for c in w if c in vocab] or [star]
        if targets[-1] != star: targets.append(bar); owner.append(-1)
        targets += ids; owner += [n] * len(ids); n += 1
targets.append(star); owner.append(-1)
path, scores = F.forced_align(logp[None], torch.tensor([targets], dtype=torch.int32), blank=blank)
spans = F.merge_tokens(path[0], scores[0].exp(), blank=blank)
out = [[None, None, []] for _ in range(n)]
for s, o in zip(spans, owner):
    if o < 0: continue
    if out[o][0] is None: out[o][0] = s.start * HOP / sr
    out[o][1] = s.end * HOP / sr; out[o][2].append(s.score)
json.dump([[round(a, 2), round(b, 2), round(float(np.mean(c)), 2)] for a, b, c in out], open(sys.argv[3], "w"))

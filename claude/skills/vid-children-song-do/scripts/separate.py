# /// script
# requires-python = "==3.12.*"
# dependencies = ["demucs", "soundfile", "numpy", "torch", "torchaudio", "torchcodec"]
# ///
"""separate.py <in.wav 44.1k stereo> <vocals.wav>: keeps only the singing (htdemucs, runs on the CPU)."""
import sys
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model

torch.set_num_threads(6)
w, sr = sf.read(sys.argv[1], dtype="float32")
x = torch.from_numpy(w.T.copy())
r = x.mean(0)
mean, std = r.mean(), r.std()
m = get_model("htdemucs").eval()
with torch.no_grad():
    o = apply_model(m, ((x - mean) / std)[None], split=True, overlap=0.1, device="cpu")[0]
sf.write(sys.argv[2], (o[m.sources.index("vocals")] * std + mean).numpy().T, sr)

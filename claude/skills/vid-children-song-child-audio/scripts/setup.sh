#!/usr/bin/env bash
# One-time machine setup, safe to re-run: CHiAKi voicebank + Python venv, and the Strudel renderer.
set -euo pipefail
C=$HOME/.local/share/chiaki
S=$HOME/.local/share/strudel-render
SHA=2fe632a2b28c7151422da4b1c9d706477717b1d86bbd69615d5c3c33ad6540b3
mkdir -p "$C" "$S"
if [ ! -f "$C/Chiaki/dsconfig.yaml" ]; then
  curl -L -o "$C/Chiaki.zip" https://huggingface.co/chiakic/chiaki-diffsinger/resolve/v1.8.3/Chiaki.zip
  echo "$SHA  $C/Chiaki.zip" | sha256sum -c
  python3 -I -m zipfile -e "$C/Chiaki.zip" "$C" && rm "$C/Chiaki.zip"
fi
[ -x "$C/venv/bin/python" ] || python3 -m venv "$C/venv"
"$C/venv/bin/python" -c 'import numpy, onnxruntime, soundfile, librosa, faster_whisper' 2>/dev/null ||
  "$C/venv/bin/pip" -q install numpy onnxruntime soundfile librosa faster-whisper
[ -d "$S/node_modules/@strudel/web" ] || (cd "$S" && { [ -f package.json ] || npm init -y >/dev/null; } && npm i @strudel/web@1 playwright-core)
echo SETUP OK

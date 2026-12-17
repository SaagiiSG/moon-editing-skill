#!/bin/bash
# Build the Mongolian ASR model for faster-whisper (CT2, int8) -> ~/.cache/ct2-whisper-mn (or $1).
#
# Why: stock Whisper large-v3 is largely unusable for Mongolian. bayartsogt/whisper-large-v2-mn-13 is a Whisper
# large-v2 fine-tuned on Mongolian (self-reported on Common Voice 11 test: WER 20.0 %, CER 6.6 %, unverified;
# casual speech will be worse). Converted to CT2 int8 it runs on 4 CPU cores. The Hugging Face transformers
# fp32 pipeline does NOT: it ran 20+ min on 2.5 min of audio with no progress output.
#
# Needs: huggingface.co (+ CDN), download.pytorch.org or PyPI. ~6 GB model download, ~1.5 GB output, ~2 min.
# Use: ASR_LANG=mn python3 tools/transcribe.py <wav> <out.json> <secs>   (picks the model up by default)
set -euo pipefail
OUT="${1:-$HOME/.cache/ct2-whisper-mn}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
[ -f "$OUT/model.bin" ] && { echo "[mn-asr] already built: $OUT"; exit 0; }

pipi() { pip install --quiet "$@" 2>/dev/null || pip install --quiet --break-system-packages "$@"; }
python3 -c "import torch" 2>/dev/null || pipi torch --index-url https://download.pytorch.org/whl/cpu
python3 -c "import transformers, ctranslate2" 2>/dev/null || pipi transformers ctranslate2

python3 -I - "$WORK" <<'PY'
import os, sys
from huggingface_hub import snapshot_download, hf_hub_download
work = sys.argv[1]
src = snapshot_download("bayartsogt/whisper-large-v2-mn-13", allow_patterns=["*.json", "*.txt", "pytorch_model.bin"])
dst = os.path.join(work, "src"); os.makedirs(dst)
for f in os.listdir(src):
    if f != ".cache": os.symlink(os.path.join(src, f), os.path.join(dst, f))
# The fine-tune ships no generation_config / tokenizer.json: take them from the base large-v2.
hf_hub_download("openai/whisper-large-v2", "generation_config.json", local_dir=dst)
hf_hub_download("Systran/faster-whisper-large-v2", "tokenizer.json", local_dir=os.path.join(work, "tok"))
PY
ct2-transformers-converter --model "$WORK/src" --output_dir "$OUT" --quantization int8 --force >/dev/null
cp "$WORK/tok/tokenizer.json" "$WORK/src/preprocessor_config.json" "$OUT/"
echo "[mn-asr] built: $OUT"

#!/bin/bash
# instala o robô de voz (Qwen3-TTS 1.7B Base, Apache 2.0) em /opt/vozqwen. Rede: huggingface.co e us.aws.cdn.hf.co
set -e
M=Qwen3-TTS-12Hz-1.7B-Base; mkdir -p /opt/vozqwen && cd /opt/vozqwen; which uv >/dev/null || pip install -q uv
[ -x bin/python ] || uv venv -q --python 3.11 .
uv pip install -q --python ./bin/python qwen-tts==0.1.1 soundfile librosa
curl -sS -f https://huggingface.co/api/models/Qwen/$M | python3 -c "import json,sys;[print(s['rfilename']) for s in json.load(sys.stdin)['siblings'] if s['rfilename'][0]!='.']" > lista
while read f; do mkdir -p $M/$(dirname $f); [ -s $M/$f ] || { curl -sSL -f --retry 6 --retry-delay 30 -o $M/$f.tmp https://huggingface.co/Qwen/$M/resolve/main/$f; mv $M/$f.tmp $M/$f; }; done < lista
echo "robô pronto"

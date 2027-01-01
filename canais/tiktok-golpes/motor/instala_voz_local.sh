#!/bin/bash
# instala a voz gratuita (Chatterbox pt-BR, MIT) em /opt/vozlocal. ~6 GB + 5 GB de arquivos. Rede: huggingface.co e us.aws.cdn.hf.co
set -e
mkdir -p /opt/vozlocal/modelo && cd /opt/vozlocal
which uv >/dev/null || pip install -q uv
[ -x bin/python ] || uv venv -q --python 3.11 .
uv pip install -q --python ./bin/python chatterbox-tts==0.1.7 soundfile "setuptools<81"
H=https://huggingface.co/ResembleAI; cd modelo
b(){ [ -s "$1" ] || { curl -sSL -f --retry 6 --retry-delay 30 -o "$1.tmp" "$2/resolve/main/$1" && mv "$1.tmp" "$1"; }; }
for f in ve.pt s3gen_v3.pt grapheme_mtl_merged_expanded_v1.json conds.pt Cangjie5_TC.json; do b $f $H/chatterbox; done
b t3_pt_br.safetensors $H/Chatterbox-Multilingual-pt-br
echo "4b16d836bc59 ve.pt
f7abce4b196d s3gen_v3.pt
074aaf65255e t3_pt_br.safetensors" | while read h f; do [ "$(sha256sum $f | cut -c1-12)" = $h ] || { echo "arquivo errado: $f"; exit 1; }; done
ln -sf t3_pt_br.safetensors t3_mtl23ls_v2.safetensors; ln -sf s3gen_v3.pt s3gen.pt  # nomes que o programa procura
echo "voz local pronta"

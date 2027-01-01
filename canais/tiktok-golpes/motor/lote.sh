#!/bin/bash
# uso: motor/lote.sh PASTA:saida.mp4 ...  renderiza um por vez
cd "$(dirname "$0")/.."
for x in "$@"; do p=${x%%:*}; s=$p/saida/${x##*:}; mkdir -p $p/saida
node motor/render.js $p folha && node motor/render.js $p completo && python3 motor/som.py $p $s && echo "fechou $s" || echo "FALHOU $p"; done; echo FIM

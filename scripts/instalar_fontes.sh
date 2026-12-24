#!/usr/bin/env bash
# Baixa as fontes do canal (licença OFL) do repositório google/fonts.
set -euo pipefail
DEST="$(cd "$(dirname "$0")/.." && pwd)/assets/marca/fontes"
SYS="$HOME/.local/share/fonts/canal"
BASE=https://raw.githubusercontent.com/google/fonts/main/ofl
mkdir -p "$DEST" "$SYS"
get() { [ -s "$DEST/$2" ] || curl -fsSL --retry 3 -o "$DEST/$2" "$BASE/$1"; }
get "librebaskerville/LibreBaskerville%5Bwght%5D.ttf" LibreBaskerville.ttf
get "librebaskerville/OFL.txt" LibreBaskerville-OFL.txt
get "inter/Inter%5Bopsz,wght%5D.ttf" Inter.ttf
get "inter/OFL.txt" Inter-OFL.txt
get "ibmplexmono/IBMPlexMono-Regular.ttf" IBMPlexMono-Regular.ttf
get "ibmplexmono/IBMPlexMono-Bold.ttf" IBMPlexMono-Bold.ttf
get "ibmplexmono/OFL.txt" IBMPlexMono-OFL.txt
cp "$DEST"/*.ttf "$SYS/"
fc-cache -f "$SYS"

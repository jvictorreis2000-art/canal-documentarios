#!/bin/bash
# trechos do filme oficial de 1962 (StarfishPrimeInterimReportByCommanderJTF8). uso: cortes.sh filme.ogv
c() { ffmpeg -v error -y -ss $2 -t $3 -i "$F" -an -vf "crop=368:272:16:14,hqdn3d=2:2:5:5,scale=1296:-2:flags=lanczos,unsharp=5:5:0.5,fps=30" -c:v libx264 -crf 17 -pix_fmt yuv420p clipes/$1.mp4; }
F=$1
c laranja 1867.0 7 & c raios 1874.5 12 & c mauna 1909 22 & c samoa 1935.5 13 & wait
c tonga 689.5 22 & c ilha 11.5 7 & c base 51.5 4 & c antena 33.8 4 & c antena2 25.8 4 & wait
c sala 229.5 4 & c corrida 233.8 4 & c mesa 242 4 & c equipe 246 4 & c plataforma 223.8 4 & c fogo 249.5 9 & c sobe 260 28 & wait

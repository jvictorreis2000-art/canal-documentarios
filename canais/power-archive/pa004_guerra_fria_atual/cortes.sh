#!/bin/bash
# trechos dos filmes oficiais. uso: cortes.sh PASTA (prep.mp4 = DVIDS 577592, nov.mp4 = 1030304 reduzido a 1920, mai.mp4 = 1008480, trident.mp4 = 1009260)
c() { ffmpeg -v error -y -ss $3 -t $4 -i "$N/$2.mp4" -an -vf "${5}fps=30" -c:v libx264 -crf 17 -pix_fmt yuv420p clipes/$1.mp4; }
N=$1
c topo prep 280.6 5; c vazio prep 308 9; c escuro prep 870 12; c ponta prep 860 8; c silo prep 88 10
c tampa nov 7 11.6 "crop=1420:1066:250:8,"; c noite mai 27 12; c trident trident 79 14 "crop=640:356:0:62,"

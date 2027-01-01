#!/bin/bash
# trechos dos filmes oficiais. uso: cortes.sh PASTA (baltico = DVIDS 951737, nimitz = 1002985, corrente = 902037, mergulho = 702875)
N=$1; c() { ffmpeg -v error -y -ss $3 -t $4 -i "$N/$2.mp4" -an -vf "${5}fps=30" -c:v libx264 -crf 17 -pix_fmt yuv420p clipes/$1.mp4; }
c solta nimitz 13 7; c agua nimitz 65 13; c elo corrente 61 10; c cabo mergulho 27.2 2.9; c mao mergulho 30.2 3.9
c radar baltico 30 5; c longe baltico 54 10; c ondas baltico 163 9

python3 montar.py > render/log.txt 2>&1
F=saida/pa004_ogivas_v1.mp4; E=/home/user/canal-documentarios/escritorio/videos
ffmpeg -v error -y -i $F -vf scale=720:1280 -c:v libx264 -preset veryfast -crf 25 -maxrate 3M -bufsize 6M -c:a aac -b:a 128k -movflags +faststart $E/pa004_v1.mp4
ffmpeg -v error -y -ss 0.5 -i $F -frames:v 1 -vf scale=540:-2 -q:v 4 $E/pa004_v1.jpg; echo fechou >> render/log.txt

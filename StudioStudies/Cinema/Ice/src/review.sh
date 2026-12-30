set -e
ffmpeg -y -v error -i renders/IceCut.mp4 -ss 16 -t 8.4 -i ../Video.mp4 -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart Cinema/Ice/World-Shift-Ice.mp4
ffmpeg -y -v error -i Cinema/Ice/World-Shift-Ice.mp4 -vf "select='eq(n,0)+eq(n,47)+eq(n,75)+eq(n,136)+eq(n,166)+eq(n,190)+eq(n,213)+eq(n,221)',scale=216:384,tile=4x2" -frames:v 1 -q:v 2 Cinema/Ice/World-Shift-Ice.jpg
ffprobe -v error -show_entries stream=nb_frames,duration Cinema/Ice/World-Shift-Ice.mp4
for f in ../Video.mp4 Cinema/Ice/World-Shift-Ice.mp4; do start=0; if [[ $f == ../* ]]; then start=16; fi; ffmpeg -v error -ss $start -i "$f" -t 8.4 -map 0:a -f s16le -|shasum -a 256;done

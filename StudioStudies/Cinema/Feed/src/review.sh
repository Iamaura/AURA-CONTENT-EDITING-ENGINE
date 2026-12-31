set -e
ffmpeg -y -v error -i renders/Feed.mp4 -ss 16 -t 8.4 -i ../Video.mp4 -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart Cinema/Feed/Feed.mp4
ffmpeg -y -v error -i Cinema/Feed/Feed.mp4 -vf "select='eq(n,18)+eq(n,31)+eq(n,38)+eq(n,41)+eq(n,48)+eq(n,59)+eq(n,64)+eq(n,84)',scale=270:480,tile=4x2" -frames:v 1 -q:v 2 Cinema/Feed/Feed.jpg
ffprobe -v error -show_entries stream=nb_frames,duration Cinema/Feed/Feed.mp4
for f in ../Video.mp4 Cinema/Feed/Feed.mp4; do start=0; if [[ $f == ../* ]]; then start=16; fi; ffmpeg -v error -ss $start -i "$f" -t 8.4 -map 0:a -f s16le -|shasum -a 256;done

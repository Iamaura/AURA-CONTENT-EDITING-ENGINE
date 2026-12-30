set -eu
d=Cinema/Focus/ui
f=$1
shasum -a 256 "$f" | cut -d ' ' -f 1 > "$d/reference.sha256"
for crop in 'heart 54 52 36 1218' 'comment 54 52 156 1218' 'repost 48 52 258 1218' 'send 54 52 356 1218' 'save 46 52 884 1218' 'tag 56 56 41 1114' 'mute 56 56 873 1114';do
 read -r name w h x y <<<"$crop"
 ffmpeg -v error -y -i "$f" -vf "format=rgb24,crop=$w:$h:$x:$y" -frames:v 1 "$d/$name.png"
done

set -eu
restore_picture() {
 if [ ! -e "renders/$2.mp4" ]; then
 ffmpeg -n -v error -i "$1.mp4" -map 0:v:0 -c copy "renders/$2.mp4"
 fi
}
restore_picture Five-Voices Mixed
restore_picture Choose-Pace Story2
restore_picture Five-Studies Resolve-Final
restore_picture Triple-Take Social
restore_picture Live-Take Live
restore_picture Signal-Take Signal
restore_picture Off-Trends Worlds
restore_picture Push-In Push
restore_picture Cinema/World-Shift WorldShift
restore_picture Cinema/Ice/World-Shift-Ice IceCut
restore_picture Cinema/Continuum/Continuum Continuum
restore_picture Cinema/Focus/Focus Focus

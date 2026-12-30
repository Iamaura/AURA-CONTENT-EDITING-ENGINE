set -e
while ! test -s Cinema/proof/Time.jpg; do
 if grep -q 'Traceback' Cinema/proof/chrono.log;then cat Cinema/proof/chrono.log; exit 1;fi
 sleep 2
done
python3 - <<'PY'
import subprocess as sp
for key,n in zip('Signal Tumble Time Press Archive Reserve Booth'.split(),[60,53,42,25,18,41,13]):
 p='Cinema/plates/Cine'+key+'.mp4'
 assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',p]))==n
 print(key,n)
PY
zsh source/run.sh Cinema/src/cut.lua || (sleep 1; zsh source/run.sh Cinema/src/cut.lua)
for j in {1..70}; do
 if ffprobe -v quiet -show_entries stream=nb_frames renders/WorldShift.mp4|grep -q 252;then
  zsh source/run.sh Cinema/src/export.lua
  zsh Cinema/src/review.sh|tee Cinema/proof/audio.txt
  sleep 2
  unzip -tq Cinema/World-Shift.drp
  exit 0
 fi
 sleep 2
done
exit 1

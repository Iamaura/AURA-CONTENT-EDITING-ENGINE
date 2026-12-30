set -e
while ! test -s Cinema/Ice/proof/Time.jpg; do
 if grep -q 'Traceback' Cinema/Ice/proof/finish.log;then cat Cinema/Ice/proof/finish.log; exit 1;fi
 sleep 2
done
python3 - <<'PY'
import subprocess as sp
for key,n in zip('Signal Tumble Time Press Archive Reserve Booth'.split(),[60,53,42,25,18,41,13]):
 p=('Cinema/Ice/plates/Ice' if key in ('Time','Signal','Reserve','Tumble') else 'Cinema/plates/Cine')+key+'.mp4'
 assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',p]))==n
 print(key,n)
PY
zsh source/run.sh Cinema/Ice/src/cut.lua || (sleep 1; zsh source/run.sh Cinema/Ice/src/cut.lua)
for j in {1..70}; do
 if ffprobe -v quiet -show_entries stream=nb_frames renders/IceCut.mp4|grep -q 252;then
  zsh source/run.sh Cinema/Ice/src/export.lua
  zsh Cinema/Ice/src/review.sh|tee Cinema/Ice/proof/audio.txt
  sleep 2
  unzip -tq Cinema/Ice/World-Shift-Ice.drp
  exit 0
 fi
 sleep 2
done
exit 1

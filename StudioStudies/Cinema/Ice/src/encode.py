from revision import *
shots=[('Signal',0,60,social),('Tumble',60,113,turn),('Time',113,155,timepiece),('Press',155,180,printscene),('Archive',180,198,printscene),('Reserve',198,239,reserve),('Booth',239,252,lambda a,n:a)]
for name,start,stop,fn in shots:
 if name not in sys.argv:continue
 p=sp.Popen(['ffmpeg','-v','error','-ss',str(start/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v',str(stop-start),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 o=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','14','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','Cinema/Ice/plates/Ice'+name+'.mp4'],stdin=sp.PIPE)
 board=I.new('RGB',(8*144,256));ids=np.linspace(start,stop-1,8).astype(int).tolist()
 for n in range(start,stop):
  im=I.frombytes('RGB',(W,H),p.stdout.read(W*H*3));a=fn(grade(im,n),n)
  if n in ids:board.paste(size(a,144,256),(ids.index(n)*144,0))
  o.stdin.write(a.tobytes())
 o.stdin.close();assert o.wait()==0
 board.save('Cinema/Ice/proof/'+name+'.jpg',quality=95)

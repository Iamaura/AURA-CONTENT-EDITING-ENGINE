from revision import *
p=sp.Popen(['ffmpeg','-v','error','-ss','6.6','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','41','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for i in range(41):
 raw=I.frombytes('RGB',(W,H),p.stdout.read(W*H*3))
 a=moneyArt(grade(raw,i+198));a.save('Cinema/Continuum/print/bill%04d.jpg'%(i+1),quality=97,subsampling=0)

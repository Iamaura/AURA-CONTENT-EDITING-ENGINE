from world import *
p=sp.Popen(['ffmpeg','-v','error','-ss',str(113/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','42','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for i in range(42):
 im=I.frombytes('RGB',(W,H),p.stdout.read(W*H*3))
 a=tone(fit(head(im),840,840),'#080b0d','#fff3d8','#806653')
 word(a,'A U R A','Arial Bold',420,122,203,38,ivory)
 word(a,'Chronometer','Didot:1',420,705,233,43,ivory)
 a.save('Cinema/dial/art%04d.jpg'%(i+1),quality=96)

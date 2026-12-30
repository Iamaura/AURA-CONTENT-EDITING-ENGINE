from world import *
def read(n):
 import io
 return I.open(io.BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(n/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','1','-vcodec','png','-f','image2pipe','-']))).convert('RGB')
bg=I.new('RGB',(1500,2540),'#100f12')
for i,n in enumerate([80,124,187,205,62,95,150,110]):
 x,y=[(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)][i]
 b=read(n)
 b=fit(b.crop((0,230,850,1520)),532,850)
 b=tone(b,'#07090f','#b8b5ac' if i%3 else '#6a88c5')
 place(bg,b,750+x*568,1270+y*902)
bg=bg.filter(B.GaussianBlur(3))
def push(im,n):
 if n>=16:return feed(im,n)
 a=feed(im,19).crop((0,100,1080,1830))
 a.paste('#faf9f6',(0,1318,1080,1489))
 tag(a,f'{128300+n*n*1617:,}',33,1403,132,K,'lm','Arial Black')
 tag(a,'views',1030,1423,67,K,'rm','Arial Bold')
 t=n/16
 s=.472+.528*(1-(1-t)**2.3)
 base=zoom(bg,2*s,750,1270)
 base=I.blend(base,I.new('RGB',(W,H),'#faf9f6'),ease((n-12)/4))
 place(base,size(a,W*s,1730*s),540,960-5*s)
 return base
p=sp.Popen(['ffmpeg','-v','error','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','73','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
o=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','worlds/WorldPush.mp4'],stdin=sp.PIPE)
for n in range(73):
 im=I.frombytes('RGB',(W,H),p.stdout.read(W*H*3))
 o.stdin.write(push(im,n).tobytes())
o.stdin.close();assert o.wait()==0

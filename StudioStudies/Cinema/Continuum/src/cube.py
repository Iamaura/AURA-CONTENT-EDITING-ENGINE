from shift import *
from ctypes import c_double,c_void_p,CDLL
project=Path('Cinema/Continuum')
lib=CDLL(str(project/'src/die.dylib'))
lib.render.argtypes=[c_void_p]*4+[c_double]*5
lib.render.restype=None
def rot(t):
 return np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]],dtype='d')
def motion(t):
 # The corner height at impact depends on the true box orientation.
 k=ease(t/12)
 th=max(0,t-3)
 spin=th*(.194-.00123*th)*ease(th/7)
 R=rot(-spin*.64)@np.roll(rot(spin),(2,2),(0,1))@np.roll(rot(spin*.74),(1,1),(0,1))
 w=1080-646*k-125*ease((t-12)/29)
 h=1920-1486*k-125*ease((t-12)/29)
 x=540+152*k+74*sin(t*.186)*k-39*max(0,t-26)-19*max(0,t-40)
 def contact(ti):
  a=ti-3;sp=a*(.194-.00123*a)
  r=rot(-sp*.64)@np.roll(rot(sp),(2,2),(0,1))@np.roll(rot(sp*.74),(1,1),(0,1))
  return 1670-(.88*np.abs(r[1]).sum()+.12)*(.5*(434-125*ease((ti-12)/29)))
 if t<12:y=960-128*k
 elif t<22:y=832+(contact(22)-832)*((t-12)/10)**2
 else:
  a,b=(22,36) if t<36 else ((36,46) if t<46 else (46,54))
  y=contact(a)+(contact(b)-contact(a))*((t-a)/(b-a))-6.05*(t-a)*(b-t)
 return R,x,y,w,h
def cube(im,n):
 t=n-60
 portrait=np.ascontiguousarray(I.open(project/f'die/portrait{t+1:04d}.jpg').convert('RGB'))
 post=np.ascontiguousarray(I.open(project/f'die/social{min(t+1,14):04d}.jpg').convert('RGB'))
 R,x,y,w,h=motion(t)
 # Reflected room light and contact shade have independent softness.
 hit=max(math.exp(-abs(t-j)/1.65) for j in (22,36,46))
 a=zoom(im,1+.043*hit,540,960+16*hit)
 if t<15:
  k=1-ease(t/15)
  a=E.Brightness(a.filter(B.GaussianBlur(14*k))).enhance(1-.77*k)
 if x < -360:return a
 if t>7:
  sh=I.new('L',(270,480))
  d=D.Draw(sh)
  d.ellipse((x/4-54,405,x/4+54,421),int(40+133*hit))
  a.paste((16,6,7),(0,0,1080,1920),sh.filter(B.GaussianBlur(11-8*hit)).resize((1080,1920),2))
 def sample(dt):
  r,cx,cy,ww,hh=motion(t+dt)
  buf=np.zeros((1920,1080,4),dtype='uint8');r=np.ascontiguousarray(r)
  lib.render(buf.ctypes.data,post.ctypes.data,portrait.ctypes.data,r.ctypes.data,cx,cy,ww,hh,t)
  return I.alpha_composite(a.convert('RGBA'),I.fromarray(buf)).convert('RGB')
 b=sample(0)
 if t>=4:
  f=.12 if t<=14 else .195
  b=I.blend(b,I.blend(sample(-f),sample(f),.5),.45)
 return b
if __name__=='__main__':
 p=sp.Popen(['ffmpeg','-v','error','-ss','2','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','53','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 test='test' in sys.argv
 ids=[0,5,9,13,17,22,26,30,35,40,44,48]
 board=I.new('RGB',(6*144,512))
 if not test:o=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','14','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',str(project/'plates/RollThrough.mp4')],stdin=sp.PIPE)
 for n in range(53):
  raw=p.stdout.read(W*H*3)
  if test and n not in ids:continue
  a=cube(grade(I.frombytes('RGB',(W,H),raw),n+60),n+60)
  if not test:o.stdin.write(a.tobytes())
  if n in ids:
   j=ids.index(n);board.paste(size(a,144,256),(144*(j%6),256*(j//6)))
 if not test:o.stdin.close();assert o.wait()==0
 board.save(project/'proof/dice.jpg',quality=95)

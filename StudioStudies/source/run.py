import studies as v
from studies import *
st=v.stills={}
mode=sys.argv[1]
if mode=='render':v.layer='back'
which=list(map(int,sys.argv[2:]))
def frames():
 p=sp.Popen(['ffmpeg','-loglevel','error','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','198','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 for n in range(198):
  yield n,I.frombytes('RGB',(W,H),p.stdout.read(W*H*3))
 assert p.wait()==0
for n,im in frames():
 if n%3==0 or n%29==0:st[n]=size(im,648,1152)
for n in range(198):
 if n not in st:st[n]=st[n-n%3]
st.update({n:size(b,1080,1920) for n,b in st.items() if n%3==0 and n<15})
def get(n):
 a=st[n];return size(a,W,H) if a.width!=W else a
v.footage=get
for i in which:
 fn=[v.spread,v.blue,getattr(v,'cut',None),getattr(v,'wear',None),getattr(v,'mask',None)][i-1]
 t=time.time()
 if mode=='proof':board=I.new('RGB',(5*243,432))
 else:o=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-r','30','-s','1080x1920','-pix_fmt','rgb24','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-movflags','faststart',f'renders/design{i}.mp4'],stdin=sp.PIPE)
 seq=[24,43,79,146,190]
 for n,im in frames():
  if mode=='proof' and n not in seq:continue
  b=finish(fn(im,n),n,i!=1)
  if mode=='proof':board.paste(size(b,243,432),(243*seq.index(n),0))
  else:o.stdin.write(b.tobytes())
 if mode=='proof':board.save(f'proof/{i}.jpg',quality=95)
 else:o.stdin.close();assert o.wait()==0
 print(i,time.time()-t,flush=True)

import shift
from shift import *
from PIL import ImageDraw
dest=Path('Cinema/Ice')
black='#0a0a0c'
heart='#ff3040'
@lru_cache(12)
def icon(name):
 a=I.new('RGBA',(300,300));d=D.Draw(a)
 def line(points,w=21,c=black):
  d.line(points,fill=c,width=w,joint='curve')
  for x,y in (points[0],points[-1]):d.ellipse((x-w//2,y-w//2,x+w//2,y+w//2),c)
 if name.startswith('like'):
  t=np.linspace(0,2*pi,180)
  points=list(zip(150+8.24*16*np.sin(t)**3,128-8.15*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))))
  if name=='liked':d.polygon(points,heart)
  else:line(points)
 if name=='talk':
  d.ellipse((24,21,272,265),outline=black,width=21)
  d.polygon([(177,237),(253,195),(274,275)],'white');line([(176,252),(274,277),(254,202)])
 if name=='send':line([(20,39),(279,39),(158,272),(113,138),(20,39),(113,138),(279,39)])
 if name=='repost':
  line([(45,183),(45,105),(57,75),(82,61),(247,61),(213,24)])
  line([(247,61),(210,99)])
  line([(255,115),(255,190),(243,221),(218,236),(52,236),(86,272)])
  line([(52,236),(87,199)])
 if name=='save':line([(50,271),(50,32),(250,32),(250,271),(150,186),(50,271)])
 if name=='tick':
  d.polygon([(150+cos(i*pi/12)*(144 if i%2 else 124),150+sin(i*pi/12)*(144 if i%2 else 124)) for i in range(24)],'#119af7')
  line([(83,148),(128,194),(220,105)],24,'white')
 return a
def ico(a,name,x,y,s):
 place(a,size(icon(name),s,s),x,y)
@lru_cache(1)
def furniture():
 a=I.new('RGB',(W,H),'white');d=D.Draw(a)
 word(a,'Instagram','SnellRoundhand:2',232,85,394,112,black)
 d.line([(462,75),(481,94),(500,75)],black,7)
 ico(a,'like',848,84,81);ico(a,'send',982,84,79)
 d.line((0,166,1080,166),'#e9e9e9',2)
 for j in range(360):
  d.arc((32,188,156,312),j,j+2,fill=(255-int(107*max(0,sin(j*pi/180-2.8))),42+round(134*max(0,sin(j*pi/180))),89+int(144*max(0,-sin(j*pi/180)))),width=7)
 tag(a,'iamaura',183,220,45,black,'lm','Arial Bold')
 tag(a,'Original audio',183,277,36,black,'lm','Arial')
 for x in [966,990,1014]:d.ellipse((x,243,x+12,255),black)
 for name,x in zip(['liked','talk','repost','send','save'],[65,320,546,756,1009]):ico(a,name,x,1474,73)
 tag(a,'iamaura',37,1693,46,black,'lm','Arial Bold')
 tag(a,'AURA Studio Session',235,1693,46,black,'lm','Arial')
 tag(a,'View all comments',37,1769,40,'#717177','lm','Arial')
 tag(a,'Just now',37,1836,35,'#77777b','lm','Arial')
 return a
def compact(n):return f'{n/1000:.1f}K' if n>9999 else f'{n:,}'
def instagram(im,n):
 a=furniture().copy()
 circle(a,head(im),94,250,99)
 a.paste(im.crop((0,207,1080,1287)),(0,334))
 t=clamp((n-30)/30)
 counts=[int(4839+409600*t**1.67),int(102+21506*t**1.3),int(54+8965*t**1.61),int(133+45718*t**1.8)]
 for v,x in zip(counts,[112,364,590,800]):tag(a,compact(v),x,1476,41,black,'lm','Arial Bold')
 tag(a,f'{int(71869+4640030*t**1.48):,} views',32,1591,78,black,'lm','Arial Bold')
 return a
def social(im,n):
 if n<=30:return im
 a=instagram(im,n)
 if n>=36:return a
 t=ease((n-30)/6)
 y=round(334*t);k=round(506*t)
 a.paste(im.crop((0,round(207*t),1080,1920-k-y+round(207*t))),(0,y))
 full=instagram(im,n)
 a.paste(full.crop((0,334-y,1080,334)),(0,0));a.paste(full.crop((0,1414,1080,1414+k)),(0,H-k))
 return a
path=Path('Cinema/src/shift.py').read_text()
code=path[path.index('def turn('):path.index('def printpic(')]
exec(code.replace('face=panel(im,n)','face=instagram(im,n)').replace('976-395','1080-499').replace('1564-983','1920-1339').replace('t/.21','t/.25').replace('tex=softbox(tex,normal,t)','tex=softbox(tex,normal,t) if t>.05 else tex'))
@lru_cache(1)
def bill():
 return I.open(dest/'Reserve.png').convert('RGB')
def moneyArt(im):
 a=bill().copy()
 pic=fit(head(im),514,525)
 l=O.autocontrast(pic.convert('L'),1);l=E.Contrast(l).enhance(1.15)
 v0=np.asarray(l,'f')/255
 y0,x0=np.indices(v0.shape,dtype='f')
 # Vary line width with the tone of the performer.
 ridge=np.sin(y0*1.86+3*np.sin(x0*.049)+np.sin(y0*.051)+v0*.83)
 hatch=np.cos(x0*1.42+y0*.58)
 tonefield=np.clip(.42*v0+.58*np.clip(2.65*v0-.85+.86*ridge+.34*hatch,0,1),0,1)
 mat=O.colorize(I.fromarray(np.uint8(tonefield*255)),'#101b1d','#ede6ce','#56635c')
 matte=I.new('L',pic.size);D.Draw(matte).ellipse((4,1,510,522),255)
 a.paste(mat,(447,132),matte.filter(B.GaussianBlur(1.5)))
 return a
def reserve(im,n):
 t=n-198
 b=moneyArt(im)
 if t==14:b.save(dest/'proof/portrait-note.jpg',quality=95)
 z=ease((t-21)/15)
 y=round(-290+838*ease((t+2)/6)-575*z)
 a=I.blend(cell(im,n),tone(im.filter(B.GaussianBlur(21)),'#050706','#3a4139'),ease(t/7))
 # Deep recessed receiving tray
 tray=I.new('RGB',(1080,1920),'#101210')
 d=D.Draw(tray)
 for i in range(12):
  g=round(21+29*math.sin(i*.3))
  d.line([(i*7,0),(i*7,1920)],(g,g,g),6);d.line([(1079-i*7,0),(1079-i*7,1920)],(g,g,g),6)
 a=I.blend(a,tray,.85*ease(t/7))
 machine=press.copy()
 for i in range(8):
  x=132+i*116
  for y0 in [276,342]:
   for l in range(3):
    k=round(25*sin(t*1.1+l*2.094))
    D.Draw(machine).line((x-31,y0+k,x+31,y0+k),(65,64,61,255),3)
 place(a,machine,540,y,0,10)
 tag(a,'%06d'%(100*min(6,1+t//4)),540,y-100,63,'#daff9b','mm')
 # Paper emerges at the roller and collects in the tray with staggered corners.
 for j in range(6):
  age=t-3-j*3
  if age<0:continue
  lead=j==5
  k=clamp(age/10)
  zz=z if lead else 0
  width=931+60*k+zz*4190
  h=width*.425
  axis=xx2*width*(.94+.06*vv+.06*sin(pi*k))
  flex=np.sin(pi*vv)*sin(k*pi)*122
  travel=866*k if not lead else 714*k
  cy=(y+70-h*.43+travel+max(0,age-10)*12)*(1-zz)+960*zz
  angle=(.057*sin(j*4+age*.36)+.119*sin(k*pi))*(1-zz)-.063*zz
  tx=540+(j-2.5)*9*(1-zz)+zz*width*.134
  ty=yy2*h+flex+41*np.sin(uu*pi)*sin(k*pi)+14*np.sin(uu*7+j)
  z2=flex+27*np.sin(uu*pi)+31*np.sin(vv*5+j)*sin(k*pi)
  x=tx+axis*cos(angle)-ty*sin(angle)
  y2=cy+ty*cos(angle)+axis*sin(angle)
  # Shadows fall on the preceding note as the paper leaves the mouth.
  poly=list(zip(x[0],y2[0]+34))+list(zip(x[:,-1],y2[:,-1]+34))+list(zip(x[-1,::-1],y2[-1,::-1]+34))+list(zip(x[::-1,0],y2[::-1,0]+34))
  sh=I.new('L',(270,480));D.Draw(sh).polygon([(int(xx/4),int(yy/4)) for xx,yy in poly],126)
  before=a
  a=I.composite(I.new('RGB',(W,H),'#090c0b'),a,sh.filter(B.GaussianBlur(4)).resize((W,H),2))
  a=mesh(a,b,uu,vv,x,y2,z2)
  limit=max(0,y+76)
  if limit and zz<.2:a.paste(before.crop((0,0,W,limit)),(0,0))
 # Mechanism occupies the frame instead of floating over the shot.
 k=1+.24*ease((t-1)/9)*(1-z)
 a=zoom(a,k,540,960-(k-1)*132)
 return I.blend(a,zoom(im,1.38,471,960),ease((t-36)/5))
projection2=json.loads((dest/'src/projection.json').read_text())
def lens(j):
 watch=I.open(dest/f'frames/ice{j:04d}.png').convert('RGBA')
 raw=watch.convert('RGB')
 tex=I.open(root/f'dial/art{j:04d}.jpg').convert('RGB')
 A=[];rhs=[]
 for (x,y),(p,q) in zip(projection2[j-1],[(0,0),(840,0),(840,840),(0,840)]):
  A.extend([[x,y,1,0,0,0,-x*p,-y*p],[0,0,0,x,y,1,-x*q,-y*q]])
  rhs.extend([p,q])
 h=np.linalg.solve(A,rhs)
 def project(im):return im.transform(watch.size,I.Transform.PERSPECTIVE,h,2)
 m=I.new('L',tex.size);D.Draw(m).ellipse((7,7,833,833),255);portrait=project(m.filter(B.GaussianBlur(4)))
 # Separate the dial glass from metal for independent grades.
 base=raw.filter(B.GaussianBlur(.84))
 glass=I.blend(base.filter(B.GaussianBlur(.8)),project(tex),.29)
 metal=I.blend(base,raw,.21).point([min(255,round(263*(i/255)**.76*c)) for c in (.963,1,1.045) for i in range(256)])
 metal=metal.filter(B.UnsharpMask(radius=2.9,percent=68,threshold=12))
 result=I.composite(glass,metal,portrait)
 alpha=watch.getchannel('A')
 spec=I.composite(metal.convert('L'),I.new('L',watch.size),alpha).point(lambda p:max(0,p-192)*4)
 spec=C.subtract(spec,portrait)
 bloom=spec.filter(B.GaussianBlur(5))
 result=C.add(result,O.colorize(bloom,'black','#a1c4f9'))
 # Focus progressively falls away beyond the dial and bezel.
 y,x=np.mgrid[:160,:90]
 focus=I.fromarray(np.uint8(255*np.clip((np.hypot(y-80,x-45)-34-11*min(j,32)/32)/28,0,1))).resize(watch.size,2)
 result=I.composite(result.filter(B.GaussianBlur(3.1)),result,focus)
 # Diffraction along two axes at selected highlight peaks, no graphic stars.
 spark=I.new('L',watch.size)
 d=D.Draw(spark)
 for i in range(6):
  point=(i*7+6)
  amp=math.exp(-((j-point)/1.8)**2)
  if amp<.03:continue
  angle=i*2.38+.35
  scale=1.30
  p0,q0=420+scale*420*cos(angle),420+scale*420*sin(angle)
  inv=np.linalg.inv(np.array([*h,1]).reshape(3,3))
  px,py,pz=inv@[p0,q0,1.]
  x0,y0=int(px/pz),int(py/pz)
  if not (0<x0<900 and 0<y0<1600):continue
  v1=np.asarray(spec.crop((x0-20,y0-20,x0+21,y0+21)).filter(B.GaussianBlur(2)))
  y1,x1=np.unravel_index(v1.argmax(),v1.shape)
  x0+=int(x1)-20;y0+=int(y1)-20
  strength=min(1,float(v1.max())/103)*amp
  for angle2 in [.29,1.86]:
   for length in range(62,1,-2):
    dx=length*cos(angle2);dy=length*sin(angle2)
    d.line((x0-dx,y0-dy,x0+dx,y0+dy),int(255*strength*(1-length/63)**3),2)
 result=C.add(result,O.colorize(spark.filter(B.GaussianBlur(1)),'black','#d8f3ff'))
 result.putalpha(alpha)
 return result
def timepiece(im,n):
 j=n-112
 b=lens(j)
 k=ease(j/10)
 s=.43+.57*k+.65*ease((j-36)/6)
 a=I.blend(im,tone(im.filter(B.GaussianBlur(26)),'#020309','#213046'),k)
 place(a,size(b,W*s,H*s),540+(1-k)*284,960+1150*(1-k))
 if j>=39:a=I.blend(a,printscene(im,155),ease((j-39)/4))
 return a

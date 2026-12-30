from world import *
import world as w
from functools import lru_cache
root=Path('Cinema')
Y,X=np.mgrid[:192,:108]
def matte(arr):
 return I.fromarray(np.clip(arr*255,0,255).astype('uint8')).resize((1080,1920),2)
def grade(im,n):
 # Loose animated isolation over the illuminated half of the booth
 h=np.interp(n,[0,35,60,100,146,180,220,251],[42,43,50,42,47,50,42,48])
 edge=h+2*np.sin((Y-70)/11)-.002*np.maximum(0,Y-80)**2
 mask=matte(np.clip(.56+(edge-X)/17,0,1)*np.clip((Y-14)/22,0,1))
 bg=im.filter(B.GaussianBlur(4)).point([min(255,max(0,int(x*k+b))) for k,b in [(.61,-11),(.71,-8),(.76,-4)] for x in range(256)])
 fg=im.point([min(255,max(0,int(128+(x-128)*1.062+c-.12*max(0,x-193)))) for c in (1,0,-1) for x in range(256)])
 return I.composite(fg,bg,mask)
def sheen(a,t,amount=.22):
 m=matte(amount*np.exp(-((X+Y*.31-t)/11)**2))
 return I.composite(I.new('RGB',(W,H),'#fff7ed'),a,m)
def panel(im,n):
 p=post.copy();circle(p,head(im),84,89,103)
 p.paste(im.crop((0,188,1080,1228)),(0,169))
 k=clamp((n-30)/29)
 count=int(132771+4579128*k**1.62)
 tag(p,f'{count:,}',33,1403,132,K,'lm','Arial Black')
 tag(p,'views',1030,1423,67,K,'rm','Arial Bold')
 return p
def social(im,n):
 if n<31:return im
 s=ease((n-30)/10)
 a=im.copy()
 if s:
  bg=im.filter(B.GaussianBlur(23)).point(lambda t:t*.25)
  a=I.blend(a,bg,s)
 p=panel(im,n)
 sc=1-.096*s
 x=540+7*sin(n*.17)*s
 y=960
 h=round(1040+880*(1-s))
 k=round(188*s)
 panel2=I.new('RGB',(1080,h+690),'#faf9f6')
 panel2.paste(im.crop((0,k,1080,k+h)),(0,169))
 panel2.paste(p.crop((0,0,1080,169)),(0,0))
 panel2.paste(p.crop((0,1209,1080,1730)),(0,h+169))
 # Centre of the live window rises to clear the counter
 place(a,size(panel2,1080*sc,(h+690)*sc),x,y+176*(1-s),1.9*s*sin(n*.19),4)
 return sheen(a,(n-34)*8,.15*s)
@lru_cache(6)
def facet(i):
 y,x=np.mgrid[:600,:600]
 dist=300-np.maximum(abs(x-300),abs(y-300))
 edge=np.exp(-dist/32)
 caustic=np.exp(-(x+y-603)**2/76000)+.48*np.sin(y*.005+x*.004)
 glint=np.exp(-(dist-4)**2/10)
 a=np.stack([105+84*caustic-65*edge,11+10*caustic,14+7*caustic],2)+glint[:,:,None]*116
 pts=([(0,0)] if i%2 else [])+([(-1,-1),(1,1)] if i>=2 else [])+([(-1,1),(1,-1)] if i>=4 else [])+([(-1,0),(1,0)] if i==6 else [])
 for dx,dy in pts:
  xx=x-300-155*dx;yy=y-300-155*dy
  r=np.hypot(xx,yy)
  a[r<=57]=[44,6,4]
  a[(r<56)&(r>51)&(yy>15)]=[255,166,89]
  gold=(r<50)
  a[gold]=(np.clip((.94+.15*yy/50-.12*xx/50-.43*(r/50)**5),0,1)[gold,None]*[255,232,187])
 return I.fromarray(np.uint8(np.clip(a,0,255)))
def softbox(tex,normal,t):
 x,y=np.meshgrid(np.arange(150),np.arange(150))
 b=260*normal[0]+220*normal[1]+sin(16*t)*35
 ramp=(x+.36*y-b-85)
 arr=.52*np.exp(-(ramp/13)**2)+.2*np.exp(-((ramp-19)/3)**2)+.12*np.exp(-((ramp+70)/52)**2)
 return I.composite(I.new('RGB',tex.size,'#ffe5ba'),tex,I.fromarray(np.uint8(255*arr)).resize(tex.size,2))
def turn(im,n):
 t=(n-60)/52
 start=ease(t/.21);end=ease((t-.64)/.36)
 a=im.filter(B.GaussianBlur(16)).point(lambda x:x*.38)
 if n<70:a=I.blend(a,im,.63*start)
 else:a=I.blend(im,a,.37+.63*end)
 face=panel(im,n)
 side=976-395*start+653*end
 height=1564-983*start+648*end
 theta=2*pi*ease((t-.02)/.89)
 phi=1.05*sin(pi*t)*sin(theta*.76)
 roll=-.43*sin(theta)
 def R(q):return np.array([[cos(q),-sin(q),0],[sin(q),cos(q),0],[0,0,1]])
 rot=R(roll)@np.roll(R(theta),(2,2),(0,1))@np.roll(R(phi),(1,1),(0,1))
 cx=540+152*sin(pi*t);cy=960+292*sin(pi*t)**2
 vx,vy=np.meshgrid(np.linspace(0,1,17),np.linspace(0,1,17))
 for i in [0,1,2]:
  for sign in [-1,1]:
   normal=sign*rot[:,i]
   if normal[2]<side/(5300+side):continue
   P=np.zeros((17,17,3))
   P[:,:,i]=sign;P[:,:,(i+1)%3]=(vx*2-1)*sign;P[:,:,(i+2)%3]=vy*2-1
   P=(P*[side,height,side]/2)@rot.T
   f=2650/(2650+side/2-P[:,:,2])
   tex=facet(i+1 if sign==1 else 6-i)
   if i==2 and sign==1:tex=face if t<.45 else fit(im,980,980,(.5,.34))
   light=.72+.29*normal[2]-.21*normal[0]-.25*normal[1]
   tex=tex.point(lambda x:x*light)
   tex=softbox(tex,normal,t)
   a=mesh(a,tex,vx,vy,cx+P[:,:,0]*f,cy+P[:,:,1]*f,P[:,:,2])
 if n>=104:a=I.blend(a,im,ease((n-104)/7))
 return a

def printpic(im,w0,h0,cash=False):
 b=fit(head(im),w0,h0)
 a=np.asarray(O.autocontrast(b.convert('L'),1),dtype=np.float32)/255
 y,x=np.indices(a.shape,dtype=np.float32)
 if cash:
  r=np.sqrt((x-w0*.5)**2+(y-h0*.43)**2)
  screen=np.sin(y*1.79+2.5*np.sin(x*.047)+np.cos(r*.087)+a*.6)+.35*np.cos(x*1.7-y*.2)
 else:screen=np.sin(1.09*x+.6*y)+np.cos(.6*x-1.09*y)
 a=np.clip(.68*a+.32*np.clip(3*a-1+screen*.82,0,1),0,1)
 return O.colorize(I.fromarray(np.uint8(255*a)),green if cash else '#1c1a16','#e1e3be' if cash else '#e8e0ce')
def cell(im,n):
 a=film(im,n)
 wob=sin(n*2.17)
 a=O.expand(a,6,fill='#271a10').crop((6+round(wob*3),6+round(cos(n)*4),1086+round(wob*3),1926+round(cos(n)*4)))
 d=D.Draw(a)
 for i in (104,966):d.line((i,0,i+int(wob*3),1920),'#6c5936',1)
 a=E.Brightness(a).enhance(.98+.04*wob)
 leak=matte(np.exp(-((X+Y*.135-11)/21)**2)*(.06+.63*math.exp(-((n-188)/3.3)**2)))
 return I.composite(I.new('RGB',(W,H),'#ff7730'),a,leak)
w.film=cell
vv,uu=np.mgrid[0:1:71j,0:1:53j];xx2=uu-.5;yy2=vv-.5
grainmap=O.autocontrast(fit(archive('paper'),1010,1400).convert('L'),1)
fiber=I.fromarray(np.uint8(np.clip(128+(np.asarray(grainmap,dtype=float)-128)*.15+np.random.default_rng(9).normal(0,4,(1400,1010)),0,255))).convert('RGB')
def printscene(im,n):
 if n>=188:return cell(im,n)
 p=paper.copy();p.paste(printpic(im,706,594),(30,498))
 p=C.add(p.filter(B.GaussianBlur(.44)),fiber,1,-128)
 pull=ease((n-155)/8);t=ease((n-172)/15)
 scale=(2.86-1.93*pull)*(1-t)+1.5*t
 a=cell(im,n) if n>=173 else tone(im.filter(B.GaussianBlur(21)),'#080606','#543419')
 # The inked photograph aligns with the gate as newsprint peels away
 edge=10*np.sin(uu*17+vv*3)
 bend=np.maximum(0,uu-.97+1.24*t)
 curl=math.pi*np.minimum(bend*1.26,1.0)
 z=(58*np.sin(uu*5+vv*1.2)+edge)*pull+np.sin(curl)*191
 x=(xx2*1010+(1-pull)*122)*scale-490*bend*(1-np.cos(curl))
 y=(yy2*1400-(1-pull)*80)*scale-220*bend*np.sin(curl)
 rot=-.071*pull+.36*t
 depth=3400/(3400-z)
 x1=540+(x*cos(rot)-y*sin(rot))*depth-1430*t**2
 y1=960+(y*cos(rot)+x*sin(rot))*depth-160*t
 return mesh(a,p,uu,vv,x1,y1,z)
for i in range(24):
 D.Draw(note).line([(x,27+i*.58+3*sin(x*.057+i*.21)) for x in range(45,1154,2)],'#789276',1)
for i in [67,1014]:
 tag(note,'AURA • SERIES 01',i,395,12,green)
def reserve(im,n):
 t=n-198
 b=note.copy();b.paste(printpic(im,370,378,True),(415,96),mask)
 d=D.Draw(b);tag(b,'A%08d'%(13700241+t//5),244,398,15,green)
 z=ease((t-20)/16)
 a=I.blend(cell(im,n),tone(im.filter(B.GaussianBlur(22)),'#030505','#294238'),ease(t/10))
 y=round(-270+636*ease((t+2)/6)-500*z)
 machine=press.copy()
 for i in range(8):
  x=132+i*116
  for y0 in [276,342]:
   for l in range(3):
    k=round(25*sin(t*.87+l*2.094))
    D.Draw(machine).line((x-29,y0+k,x+29,y0+k),(77,76,69,255),2)
 place(a,machine,540,y,0,10)
 tag(a,'%06d'%(100*min(4,1+t//5)),540,y-100,63,'#daff9b','mm')
 for j in range(4):
  age=t-3-5*j
  if age<0:continue
  k=clamp(age/14);lead=j==3
  width=940+(3.76*z*1080 if lead else 0)
  h=width*.475
  curl=np.sin(vv*pi)*sin(pi*k)
  x=xx2*width*(.9+.1*vv)+60*curl
  cy=(y+75+age*73 if not lead else (y+75+220*k)*(1-z)+960*z)
  y2=cy+h*yy2*(.26+.74*k)+curl*130
  if not lead:y2+=max(0,age-12)**2*5
  else:y2+=140*sin(pi*z)*np.sin(uu*pi)
  fold=ease((age-5)/6) if not lead else 0
  theta=np.maximum(0,vv-.27)*fold*2.55
  y2-=h*np.maximum(0,vv-.27)*(1-np.cos(theta))*.65
  before=a
  a=mesh(a,b,uu,vv,x+540,y2,220*curl+np.abs(xx2)*180*sin(z*pi)+h*np.maximum(0,vv-.27)*np.sin(theta))
  edge=max(0,round(y+76))
  if edge and z<.1:a.paste(before.crop((0,0,1080,edge)),(0,0))
 return I.blend(a,zoom(im,1.38,471,960),ease((t-36)/5))
import json
projection=json.loads((root/'src/projection.json').read_text())
def crystal(j):
 a=I.open(root/f'dial/time{j:04d}.png').convert('RGBA')
 b=I.open(root/f'dial/art{j:04d}.jpg').convert('RGB')
 A=[];rhs=[]
 for (x,y),(p,q) in zip(projection[j-1],[(0,0),(840,0),(840,840),(0,840)]):
  A.extend([[x,y,1,0,0,0,-x*p,-y*p],[0,0,0,x,y,1,-x*q,-y*q]])
  rhs.extend([p,q])
 h=np.linalg.solve(A,rhs)
 def project(im):return im.transform(a.size,I.Transform.PERSPECTIVE,h,2)
 m=I.new('L',b.size);D.Draw(m).ellipse((9,9,831,831),255)
 # Luminance key to reduce the broad reflection without erasing the hands.
 key=a.convert('L').point(lambda x:round(255*ease((x-137)/70)))
 key=C.multiply(key.filter(B.MinFilter(5)).filter(B.GaussianBlur(2)),project(m.filter(B.GaussianBlur(6))))
 mask2=I.blend(project(m),key,.77).point(lambda x:x*.84)
 a.paste(project(b),(0,0),mask2)
 return a
def timepiece(im,n):
 j=n-112
 while not (root/f'dial/time{j:04d}.png').exists():time.sleep(1)
 time.sleep(.28)
 b=crystal(j)
 k=ease(j/10)
 s=.43+.57*k+.65*ease((j-36)/6)
 a=I.blend(im,tone(im.filter(B.GaussianBlur(26)),'#04050a','#533523'),k)
 place(a,size(b,W*s,H*s),540+(1-k)*284,960+1150*(1-k))
 if j>=39:
  target=printscene(im,155)
  a=I.blend(a,target,ease((j-39)/4))
 return a

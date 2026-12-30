from studies import *
import ctypes as ct
lib=ct.CDLL('./source/paper.dylib')
def ease(t):
 t=clamp(t);return t*t*(3-2*t)
def mesh(a,b,u,v,x,y,z):
 out=np.array(a);tex=np.ascontiguousarray(b);pts=np.ascontiguousarray(np.stack(np.broadcast_arrays(x,y,z,u,v),-1),dtype='d')
 ptr=lambda ar:ct.c_void_p(ar.ctypes.data)
 lib.draw(ptr(out),ptr(tex),b.width,b.height,ptr(pts),u.shape[1]-1,u.shape[0]-1)
 return I.fromarray(out)
def head(im):return im.crop((0,324,679,1214))
def circle(a,b,x,y,d):
 m=I.new('L',(d,d));D.Draw(m).ellipse((0,0,d-1,d-1),255);a.paste(fit(b,d,d),(x-d//2,y-d//2),m)
def zoom(b,s,x=540,y=960):
 return b.transform((W,H),I.Transform.AFFINE,(1/s,0,x-540/s,0,1/s,y-960/s),2)
post=I.new('RGB',(1080,1730),'#faf9f6');dr=D.Draw(post)
tag(post,'iamaura',166,65,46,K,'lm','Arial Bold');tag(post,'Original audio',166,116,30,K,'lm','Arial')
tag(post,'•••',1000,90,39,K,'mm','Arial Bold')
for r,c in [(61,'#ed4228'),(56,'white')]:dr.ellipse((84-r,89-r,84+r,89+r),fill=c)
dr.line([(60,1297),(28,1266),(28,1243),(42,1234),(61,1245),(78,1234),(92,1243),(92,1266),(60,1297)],K,6)
dr.ellipse((129,1232,191,1294),outline=K,width=6);dr.line([(228,1235),(299,1235),(260,1294),(253,1260),(228,1235),(253,1260),(299,1235)],K,6)
dr.line([(982,1296),(982,1233),(1035,1233),(1035,1296),(1008,1278),(982,1296)],K,6)
tag(post,'iamaura',35,1530,43,K,'lm','Arial Bold');tag(post,'AURA Studio Session',224,1530,43,K,'lm','Arial')
tag(post,'View all comments',35,1619,39,'#767676','lm','Arial')
def feed(im,n):
 p=post.copy();circle(p,head(im),84,89,103)
 p.paste(im.crop((0,161,1080,1201)),(0,169))
 count=int(128300+min(n,54)**2*1617)
 tag(p,f'{count:,}',33,1403,132,K,'lm','Arial Black')
 tag(p,'views',1030,1423,67,K,'rm','Arial Bold')
 s=2.32-1.32*ease(n/19)
 y=690+170*ease(n/19)
 if n<55:
  panel=I.new('RGB',(1080,1920),'#faf9f6');panel.paste(p,(0,95))
  return zoom(panel,s,540-175*(1-ease(n/19)),y+95)
 a=I.new('RGB',(W,H),'#faf9f6')
 dy=int(1750*ease((n-55)/18))
 a.paste(p,(0,95-dy));a.paste(im,(0,1845-dy))
 return a
watch=I.open('worlds/watch.png').convert('RGBA')
def dial(im,n):
 b=watch.copy();circle(b,tone(head(im),'#151313','#fff6e3'),520,1092,570)
 word(b,'A U R A','Arial Bold',520,886,140,28,'white')
 word(b,'PACE','Didot:1',520,1258,188,52,ivory)
 d=D.Draw(b)
 for j in [0,1]:
  t=(n-116)*.16+j*2.9
  d.line((520+188*sin(t),1092-188*cos(t),520+280*sin(t),1092-280*cos(t)),'#fc4023',7)
 for i in range(3):
  t=i*2.09+n*.038;x=520+378*cos(t);y=1092+378*sin(t);r=6+32*max(0,sin(n*.57+4*i))**4
  d.polygon([(x+cos(k*pi/4)*r*(1 if k%2==0 else .14),y+sin(k*pi/4)*r*(1 if k%2==0 else .14)) for k in range(8)],'white')
 s=ease((n-113)/8);q=ease((n-127)/11);u=ease((n-146)/9)
 scale=.15+.37*s+.67*q+3.1*u
 x=770-230*q;y=1460-520*q
 ang=.32*(1-q)
 a=im.copy()
 if q:a=I.blend(a,tone(im,'#0a0a0b','#46413e'),q)
 c=cos(ang)/scale;f=sin(ang)/scale
 b=b.transform((W,H),I.Transform.AFFINE,(c,f,520-x*c-y*f,-f,c,1092+x*f-y*c),2)
 a.paste(b,(0,0),b);return a
paper=stock(1010,1400,'#f9f3e2').copy();d=D.Draw(paper)
word(paper,'The Aura Times','Baskerville:3',505,135,936,157)
for y in [36,225,271,485,1321,1364]:d.line((28,y,982,y),K,3)
tag(paper,'VOL. 1     •     THE CULTURE EDITION                    MUSIC     /     25¢',32,248,21)
word(paper,'SLOW DANCE','Bodoni 72:2',505,379,950,176)
for i in range(4):
 x=32+i*240
 for j in range(64):
  y=506+j*12
  if i==3 or j>49:tag(paper,['The pace is his own. A song','moves inside the still frame','as a voice carries across the','room. The image turns into','another life on the page.'][j%5],x,y,11)
word(paper,'IAMAURA    /    LIVE FROM THE BOOTH','Arial Bold',359,1126,645,26)
tag(paper,'AURA PRESS     /     ARTS & SOUND',32,1344,18)
v,u=np.mgrid[0:1:43j,0:1:35j];rng=np.random.default_rng(201)
xx,yy=u-.5,v-.5
rnd=rng.uniform(-1,1,u.shape)
def news(im,n,a):
 p=paper.copy();p.paste(tone(fit(head(im),706,594),'#1d1916','#f6efdd'),(30,498))
 k=ease((n-154)/8);t=ease((n-172)/16);ang=-.074*k+1.8*t
 sc=(2.65-1.7*k)*(1-t*.98)
 x=xx*1010*sc+(115*(1-k));y=yy*1400*sc-102*t
 z=15*np.sin(12*u)
 phi=xx*5.2;theta=yy*2.84;r=(282+60*rnd)*t
 x+=r*np.sin(phi)*np.cos(theta);y+=r*np.sin(theta)
 z+=r*np.cos(phi)*np.cos(theta)+np.sin(t*pi)*rnd*83
 a=mesh(a,p,u,v,540+x*cos(ang)-y*sin(ang),960+y*cos(ang)+x*sin(ang)-ease((n-185)/6)*1560,z)
 return a
def film(im,n):
 a=I.new('RGB',(W,H),'#151411');d=D.Draw(a)
 offset=int(1130*(1-ease((n-180)/12)))
 for j in [-1,0,1,2]:
  y=960+1130*j-offset
  place(a,tone(fit(im.crop((0,190,980,1450)),857,1082),'#120f14','#ffeed2','#aa5530') if j else fit(im.crop((0,190,980,1450)),857,1082),540,y)
  tag(a,'AURA  400   ▸   %02d'%(j+24),745,y+557,22,'#f6ae40')
 for y in range(-110,2020,113):
  for x in [22,996]:
   k=y-offset%113;d.rounded_rectangle((x,k,x+61,k+74),9,ivory)
 return finish(a,n)
press=size(I.open('worlds/press.png').convert('RGBA'),1080,468)
green='#16382e'
note=stock(1200,570,'#e0e4c5').copy();d=D.Draw(note)
for i in [10,17,26,42]:d.rectangle((i,i,1199-i,569-i),outline=green,width=4 if i==17 else 2)
for x in (195,1005):
 for j in range(62):
  a=j*pi/31
  d.line([(x+120*cos(t)*cos(a)-58*sin(t)*sin(a),284+120*cos(t)*sin(a)+58*sin(t)*cos(a)) for t in np.arange(0,6.4,.06)],'#547865',1)
 for y in (94,475):word(note,'100','Bodoni 72:2',x,y,201,82,green)
 d.ellipse((x-74,210,x+74,358),ivory,green,5)
 word(note,'A','Didot:1',x,284,85,103,green)
for i in range(0,42,4):d.ellipse((379+i,55+i,821-i,515-i),outline=green,width=2)
word(note,'A U R A   R E S E R V E','Arial Bold',600,55,490,45,green)
word(note,'ONE HUNDRED • STUDIO NOTES','Arial Black',600,519,485,35,green)
for x in [355,848]:
 ob=glyph('AURA 00001996','Courier New Bold',232,26,green);place(note,ob,x,280,90)
mask=I.new('L',(370,378));D.Draw(mask).ellipse((0,0,369,377),255)
def money(im,n):
 b=note.copy();pic=tone(fit(head(im),370,378),green,ivory)
 pic=np.array(pic);pic[::3]=pic[::3]*.63;b.paste(I.fromarray(pic),(415,96),mask)
 t=n-198;z=ease((t-19)/16)
 a=I.blend(film(im,n),I.new('RGB',(W,H),'#101511'),ease(t/8))
 y=round(-270+636*ease((t+2)/6)-500*z)
 place(a,press,540,y)
 tag(a,'%06d'%(100*int(t/3+1)),540,y-100,63,'#daff9b','mm')
 for j in range(4):
  age=t-3-5*j
  if age<0:continue
  k=clamp(age/14);lead=j==3
  w=935+(3.37*z*1080 if lead else 0)
  h=w*.475
  curl=np.sin(v*pi)*sin(pi*k)
  x=xx*w*(.9+.1*v)+60*curl
  cy=(y+75+age*71 if not lead else (y+75+220*k)*(1-z)+960*z)
  Y=cy+h*(v-.5)*(.26+.74*k)+curl*130
  if not lead:Y+=max(0,age-12)**2*5
  else:Y+=140*sin(pi*z)*np.sin(u*pi)
  fold=ease((age-5)/6) if not lead else 0
  theta=np.maximum(0,v-.27)*fold*2.55
  Y=Y-h*np.maximum(0,v-.27)*(1-np.cos(theta))*.65
  before=a
  a=mesh(a,b,u,v,x+540,Y,220*curl+np.abs(xx)*180*sin(z*pi)+h*np.maximum(0,v-.27)*np.sin(theta))
  edge=max(0,round(y+76))
  if edge and z<.1:a.paste(before.crop((0,0,1080,edge)),(0,0))
 return a
def frame(im,n):
 if n<73:return feed(im,n)
 if n<113:
  if n<95:
   a=im.copy();place(a,I.open('layers/MixVarsity.png'),540,1040);return a
  return im
 if n<155:return dial(im,n)
 if n<191:return news(im,n,film(im,n) if n>=180 else I.new('RGB',(W,H),'#171613'))
 if n<198:return film(im,n)
 if n<239:return money(im,n)
 return im
cuts=[0,73,113,155,180,198,239,252]
def run(proof):
 p=sp.Popen(['ffmpeg','-v','error','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','252','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 ids=[5,32,51,68,83,120,140,151,166,180,186,194,205,213,222,234]
 board=I.new('RGB',(8*150,2*267))
 for n in range(252):
  raw=p.stdout.read(1080*1920*3)
  if proof and n not in ids:continue
  a=frame(I.frombytes('RGB',(W,H),raw),n)
  if n in ids:
   j=ids.index(n);board.paste(size(a,150,267),((j%8)*150,(j//8)*267))
  if not proof:
   if n in cuts:
    name=['Feed','Roll','Pace','News','Film','Press','Return'][cuts.index(n)]
    o=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','14','-threads','4','-preset','veryfast','-pix_fmt','yuv420p','worlds/World'+name+'.mp4'],stdin=sp.PIPE)
   o.stdin.write(a.tobytes())
   if n+1 in cuts:o.stdin.close();assert o.wait()==0
 board.save('proof/flow.jpg',quality=94)
if __name__=='__main__':run('proof' in sys.argv)

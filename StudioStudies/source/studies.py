from PIL import Image as I, ImageDraw as D, ImageFont as F,ImageFilter as B, ImageOps as O, ImageChops as C, ImageEnhance as E
from functools import lru_cache
from pathlib import Path
import subprocess as sp,numpy as np,random,sys,math,time
from math import sin,cos,pi
from bisect import bisect_right
W,H=1080,1920
K='#141312'; ivory='#f1ecdf'; red='#cc3022'; mono='Courier New Bold'
def clamp(x):return min(1,max(0,x))
def size(im,w,h):return im.resize((max(1,round(w)),max(1,round(h))),2)
def fit(im,w,h,center=(.5,.5)):return O.fit(im,(w,h),method=2,centering=center)
def tone(im,lo=K,hi=ivory,mid=None):return O.colorize(O.autocontrast(im.convert('L'),1),lo,hi,mid)
def place(a,b,x,y,angle=0,shadow=0):
 if angle:b=b.convert('RGBA').rotate(angle,2,expand=True)
 x,y=int(x-b.width*.5),int(y-b.height*.5)
 alpha=b.getchannel(3) if b.mode=='RGBA' else None
 if shadow:
  s=shadow*3;m=I.new('L',(b.width+s*2,b.height+s*2));m.paste(alpha.point(lambda v:v*.64) if alpha else I.new('L',b.size,160),(s,s));a.paste('#100c09',(x-s+4,y-s+shadow,x-s+4+m.width,y-s+shadow+m.height),m.filter(B.GaussianBlur(shadow)))
 if a.mode=='RGBA':a.alpha_composite(b.convert('RGBA'),(x,y))
 else:a.paste(b,(x,y),alpha)
@lru_cache(None)
def font(face,n):
 face,_,index=face.partition(':')
 return F.truetype('/System/Library/Fonts/Supplemental/'+face+('.ttc' if index else '.ttf'),n,index=int(index or 0))
@lru_cache(300)
def glyph(s,face,w,h,color=K,edge=0,ink=K):
 f=font(face,300);l,t,r,b=f.getbbox(s,stroke_width=edge)
 ob=I.new('RGBA',(r-l+12,b-t+12));D.Draw(ob).text((6-l,6-t),s,color,f,stroke_width=edge,stroke_fill=ink)
 ob=ob.crop(ob.getbbox());return ob.resize((int(w),int(h)),1)
def word(a,s,f,x,y,w,h,c=K,r=0):place(a,glyph(s,f,w,h,c),x,y,r)
def tag(a,s,x,y,n=22,c=K,anchor='lm',face=mono):
 D.Draw(a).text((x,y),s,c,font(face,n),anchor)
@lru_cache(None)
def archive(key):
 b=I.open('assets/'+str(key)+'.jpg').convert('RGB');b.thumbnail((1880,2100));return b
@lru_cache(32)
def stock(w,h,col=ivory):
 m=O.autocontrast(fit(archive('paper'),w,h).convert('L'),1)
 return C.multiply(I.new('RGB',(w,h),col),O.colorize(m,'#e2e1de','#ffffff'))
@lru_cache(80)
def edge(w,h,seed,grain):
 rng=random.Random(seed);a=I.new('L',(w,h));pts=[]
 for n,x,y,u,v in [(w,0,0,1,0),(h,w,0,0,1),(w,w,h,-1,0),(h,0,h,0,-1)]:
  z=grain*.5
  for i in range(0,n,3):
   z=.94*z+rng.uniform(-.2,.26)*grain
   d=max(1,min(grain*1.7,z)+rng.uniform(0,.22)*grain)
   pts.append((x+u*i-v*d,y+v*i+u*d))
 D.Draw(a).polygon(pts,255);return a
def torn(im,seed=3,g=12):
 b=im.convert('RGBA');b.putalpha(edge(*im.size,seed,g));return b
def photo(im,w,h,seed=2,g=6):
 a=I.new('RGB',(w+14,h+14),'#e8e4db');a.paste(fit(im,w,h),(7,7));return torn(a,seed,g)
def grain(w,h,n,amt):
 return I.fromarray(np.random.default_rng(n).normal(128,amt,(h,w)).clip(0,255).astype('uint8'))
dust=[grain(W,H,j,8) for j in range(3)]
def finish(im,n,fx=1):
 return C.add(im,dust[n//3%3].convert('RGB'),1,-128) if fx else im
def footage(n):
 return stills[n]
def crop(im,k):
 return im.crop([(0,225,633,1300),(6,467,519,1002),(10,1110,553,1877),(625,339,1080,1012),(0,239,940,1460),(0,1187,1050,1920),(0,551,991,1055)][k])
cuts=[0,12,32,54,60,84,113,134,156,166,176,198]
phr=['on set','MOVE','TRENDS','new take','ROLL','then','we set','PACE','deep cut','SLOW','DANCE']
def step(n):
 j=bisect_right(cuts,n)-1
 return j,n-cuts[j],phr[j]
# 01. Two different stocks on either side of a flexible spine.
@lru_cache(24)
def spreadType(j):
 paper=stock(535,1540,'#fffefa').copy()
 words=[['on','set'],['M','O','VE'],['TR','EN','DS'],['new','take'],['R','O','LL'],['R','O','LL'],['we','set'],['P','A','CE'],['deep','cut'],['SL','OW'],['D','AN','CE']][j]
 for k,s in enumerate(words):
  if j in [0,3,6,8]:
   word(paper,s,'Didot:1',265,475+k*440,465 if len(s)>2 else 283,355)
  else:
   x=[223,280,313][k];y=[287,724,1190][k]
   if len(words)==2:x,y=264,450+k*570
   word(paper,s,'Arial Black',x,y,517 if len(s)>1 else 491,576 if len(words)==3 else 720,('#121212','#737574','#070706')[k])
 return paper
sx=np.arange(1080);fold=np.exp(-abs(sx-540)/39)*.44+.095*np.exp(-abs(sx-541)/5)+.09*np.exp(-abs(sx-1060)/9)
spine=I.fromarray(np.tile((255*(1-fold)).astype('uint8'),(1540,1))).convert('RGB')
def spread(im,n):
 j,t,s=step(n)
 a=stock(W,H,'#efeeeb').copy()
 tag(a,'A U R A',42,80,33,face='Arial Black');tag(a,'STUDIO    /    01',1035,80,22,anchor='rm')
 D.Draw(a).line((44,126,1036,126),K,2)
 m=I.new('RGB',(1080,1540),'white');rev=j in (4,5,6,9)
 z=1+.09*(n%52)/52
 b=tone(fit(im.crop((0,150,int(620/z),1810)),540,1540,(.23,.32)),'#101010','#e2ded8','#817d79')
 m.paste(b,(540 if rev else 0,0))
 x=0 if rev else 540
 p=spreadType(j)
 m.paste(p,(x,0))
 if t<3 and j not in (0,5):
  reveal=[134,304,495][t];m.paste(spreadType(j-1).crop((reveal,0,535,1540)),(x+reveal,0))
 if j in (1,2,4,5,7,10):
  word(m,{1:'on set',2:'off',4:'new take',5:'then',7:'we set',10:'slow'}[j],'Bodoni 72:1',808 if rev else 267,1306,(170 if j==2 else 265 if j in (5,10) else 382),90,ivory)
 m=C.multiply(m,spine)
 for k in range(5):
  d=D.Draw(m);d.line((3*k,0,3*k,1540),['#433c36','#a09e98','#71665c','#bbb8b1','#e5dfd6'][k],2)
  d.line((1079-3*k,0,1079-3*k,1540),['#433c36','#a09e98','#71665c','#bbb8b1','#e5dfd6'][k],2)
 place(a,size(m,1040,1530),540,956,0,11)
 tag(a,'IAMAURA     /     IN SESSION',46,1814,22);tag(a,'%02d  —  %02d'%(2*j+2,2*j+3),1037,1814,22,anchor='rm')
 return a
# 02. Cyan photographic proofs. Lining up the top print changes the reading order.
def night(im):
 return O.colorize(O.autocontrast(im.convert('L'),1),'#060913','#f5f8ff','#1548c0',midpoint=150)
@lru_cache(5)
def table(k):
 a=tone(fit(archive('wood_table_worn'),W,H),'#0f0c0c','#725443','#352721')
 for i,(x,y,w,h,ang,u) in enumerate([(174,373,512,456,13,1),(794,243,591,325,-9,3),(218,1250,443,683,7,2),(828,1404,585,681,-13,0),(453,1641,750,327,11,5),(910,665,438,498,-6,3)]):
  b=crop(footage((29*i+21*k)%195),u)
  if k==3 and i==4:b=archive(266437).crop((70,540,1490,881))
  b=night(b) if (i+k)%3 else tone(b,'#171618','#efeee7')
  place(a,photo(b,w,h,i+11),x,y,ang,13)
 return a
@lru_cache(40)
def strip(s,j):
 w=min(837,180+len(s)*95);p=stock(w,230,'#ecebe4').copy()
 word(p,s,'SignPainter:0',w//2,110,w-104,133,'#171826')
 return torn(p,14+j,26)
def blue(im,n):
 j,t,s=step(n);k=bisect_right([60,113,166],n)
 a=table(k).copy();pos=[(530,753,-7),(481,830,6),(554,776,-4),(495,800,9)][k]
 w,h=[(764,930),(792,1001),(855,807),(759,971)][k]
 b=night(fit(crop(im,0),w,h,(.22,.38)))
 b=C.add(b,scuff(w,h),1,-125)
 tag(b,'AURA    400  TX                 %02d A'%(n//6+1),29,h-38,21,'#f7dfaa')
 place(a,photo(b,w,h,13,5),*pos,12)
 if layer=='back':
  if k in [1,3]:
   key='vintage_video_camera' if k==1 else 'portable_cassette_player'
   v=prop(key,329 if k==1 else 462)
   place(a,v,878 if k==1 else 262,1606 if k==1 else 1600,-14 if k==1 else 16,16)
  return a
 if layer=='type':a=I.new('RGBA',a.size)
 if j==2:s='AURA Edition'
 if j==7:s='PACE'
 if j in [1,2,4,5,7,10]:
  word(a,{1:'on set',2:'move',4:'new take',5:'roll',7:'we set',10:'slow'}[j],'SignPainter:1',338,1054,385,102,'#f4ead4',-6)
 p=strip(s,j);place(a,p,566+(-15 if t<2 else 0),1280,[-8,6,-11,5][k],5)
 if layer=='all' and k in [1,3]:
  key='vintage_video_camera' if k==1 else 'portable_cassette_player'
  v=prop(key,329 if k==1 else 462)
  place(a,v,878 if k==1 else 262,1606 if k==1 else 1600,-14 if k==1 else 16,16)
 return a
@lru_cache(8)
def prop(key,w):
 v=I.open('../AMGL-Vol1/Private/Period/'+key+'/product.png').convert('RGBA');v=v.crop(v.getbbox())
 return size(v,w,w*v.height/v.width)

@lru_cache(6)
def scuff(w,h):
 a=I.new('RGB',(w,h),(125,)*3);d=D.Draw(a);rr=random.Random(w)
 for j in range(4):
  slope=rr.uniform(-.3,.2);y=rr.randrange(h)
  for x in range(w):
   c=125+rr.randrange(5,61);d.point((x,y+int(slope*x+.8*sin(x/51))),(c,)*3)
 for _ in range(128):
  x=rr.randrange(w);y=rr.randrange(h);d.line((x,y,x+rr.randrange(1,6),y+2),(177,)*3,1)
 return a
# 03. Salvaged print, stamps, tissue, type fragments
forest='#143e35';ochre='#deb747';rust='#b42c17'
@lru_cache(5)
def book(k):
 a=stock(W,H,'#f2efe6').copy()
 layer=stock(910,1620,'#d6b889').copy()
 m=I.new('L',layer.size);D.Draw(m).polygon([(0,0),(905,6),(905,1340),(550,1617),(317,1617),(4,1350)],255)
 layer.putalpha(m);place(a,layer,524,980,-1,7)
 d=D.Draw(a)
 for x,y,r in [(902,649,43),(194,1241,31),(768,1597,114)]:d.ellipse((x-r,y-r,x+r,y+r),outline=rust,width=max(9,r//4))
 p=archive(267314 if k%2==0 else 264863)
 b=tone(fit(p,783,453,(.42,.33)),'#251f17','#edd4b0','#987f67')
 place(a,torn(b,k+5,5),522,411,-1,3)
 g=stock(525,265,forest).copy()
 word(g,'96','Rockwell:2',238,187,592,432,ochre)
 place(a,g,379,1326,-83,4)
 g=stock(624,280,'#e9dfc5').copy()
 word(g,'A U','Futura:2',360,100,723,315,'#24395c')
 place(a,torn(g,21,6),705,616,-3,4)
 place(a,torn(stock(700,65,'#d8c9ac'),30,12),602,887,-26,3)
 g=stock(116,230,'#221d1a').copy()
 word(g,'0'+str(k+1),'Arial Black',58,115,92,186,ivory)
 place(a,g,742,291,90,2)
 place(a,torn(stock(205,63,'#976447'),14,10),488,157,-3,3)
 return a
@lru_cache(128)
def clipping(c,i,k,m):
 faces=['Bodoni 72:2','Impact','Futura:2','Baskerville:3','Rockwell:2','Arial Narrow Bold','Didot:1']
 palette=[('#24201a','#f3ead3'),('#e1b944','#123830'),('#ddd1b6','#1a1718'),('#c6331f','#1e1918'),('#f0e8d8','#25477b')]
 p=(i+k*3)%len(faces);bc,fg=palette[(i+2*k)%5]
 w=round(min(191,794/m)*(1.02 if c not in 'IL' else .72));h=round(w*(1.37+.31*sin(i*2+k)))
 b=stock(w,h,bc).copy();word(b,c,faces[p],w//2,h//2,int(w*.85),int(h*.79),fg)
 return torn(b,11+i,4)
def cut(im,n):
 j,t,s=step(n);k=bisect_right([58,109,158],n);a=book(k).copy()
 s=s.upper().replace(' ','')
 if j in (3,6,8):s=['CAN’T','CHOOSE','THAT'][[3,6,8].index(j)]
 if j==0:s='THEY'
 b=tone(fit(crop(im,0),715,725,(.5,.72)),'#181814','#e3dbcd')
 b=C.add(b,scuff(715,720),1,-125)
 place(a,torn(b,16,6),541,738,-2 if k%2 else 2,5)
 z=crop(footage(14+48*k),5 if k!=2 else 1)
 if k==3:z=archive(266437).crop((53,93,1465,487))
 place(a,torn(tone(fit(z,570,312),'#161513','#d7ccb2'),19,6),665,1436,2,5)
 if k==2:
  w=archive(199408);w=fit(w.crop((432,165,1434,1538)),319,406)
  place(a,torn(w,37,10),804,1427,-9,5)
 tag(a,'IAMAURA     •     STUDIO RECORDINGS',81,1830,24)
 tag(a,'( 0'+str(k+1)+' )',983,1830,22,anchor='rm')
 if layer=='back':return a
 if layer=='type':a=I.new('RGBA',a.size)
 paper=stock(402,80,'#ede3cd').copy()
 sub=['IF','ON SET','OFF','THEY','NEW TAKE','ROLL','I','WE SET','THIS','DEEP CUT','SLOW'][j]
 word(paper,sub,mono,201,39,min(len(sub)*36,370),45)
 place(a,torn(paper,40,7),270,992,5,5)
 count=len(s);dx=min(168,807/count)
 for i,c in enumerate(s):
  if i>t*2:continue
  b=clipping(c,i,j,count)
  place(a,b,532+(i-(count-1)/2)*dx,1171+30*sin(i*5+j)-i*6,11*sin(i*1.9+4*j+1),4)
 return a
# 04. Flash-lit campaign proofs, cropped type and double-keyline jersey print
@lru_cache(5)
def wall(k):
 a=tone(fit(archive('denim_fabric'),W,H),'#080907','#585d5e')
 grid=[(0,0,310,432,2),(310,-60,438,376,3),(748,0,360,508,4),(-60,432,468,504,1),(408,295,338,401,5),(680,512,443,410,2),(0,946,327,650,0),(353,950,391,476,5),(726,898,385,669,3),(-28,1600,366,378,5),(332,1426,453,516,4),(785,1560,334,450,1)]
 for q,(x,y,w,h,l) in enumerate(grid):
  b=fit(crop(footage((17*q+41*k)%194),l),w,h)
  if q in [0,4,8,10]:b=tone(b,'#171015','#f9ba86','#bb2e23')
  elif q%3==0:b=tone(b,'#101218','#c9cbd3','#393844')
  else:b=E.Contrast(E.Color(b).enhance(.76)).enhance(1.54)
  a.paste(b,(x,y));tag(a,' A%02d'%(q+1),x+10,y+24,19,'#e8dac3')
 for i in range(3):
  v=fit(crop(footage(22+26*k+i*8),[1,0,5][i]),235,303)
  if i==2:v=E.Brightness(v).enhance(1.5)
  place(a,v,[(254,457),(857,1404),(278,1559)][i][0],[(254,457),(857,1404),(278,1559)][i][1],0,4)
 return a
@lru_cache(30)
def arch(s):
 ob=I.new('RGBA',(1060,420));b=glyph(s,'Rockwell:2',952,228,'#f0e8d4',13,'#161417')
 back=glyph(s,'Rockwell:2',973,246,'#f2ede2',13,'#f2ede2')
 place(ob,back,530,243);place(ob,b,530,243)
 src=np.asarray(ob);y,x=np.mgrid[0:420,0:1060];offset=(100*(1-((x-530)/530)**2)).astype(int)
 return I.fromarray(src[np.minimum(419,y+offset),x])
def wear(im,n):
 j,t,s=step(n);k=bisect_right([59,113,166],n);a=wall(k).copy()
 b=fit(crop(im,0),655,965,(.5,.94))
 b=E.Contrast(E.Color(b).enhance(.69)).enhance(1.26)
 place(a,b,535,635,0,12)
 if j in [0,3,6,8]:s=['NEW','TAKE','CHOOSE','THAT'][[0,3,6,8].index(j)]
 word(a,'IAMAURA','Arial Black',540,1785,368,57,ivory)
 if layer=='back':return a
 if layer=='type':a=I.new('RGBA',a.size)
 mast=arch(s.upper())
 if t<3:mast=size(mast,1060,420*[.46,.75,.95][t])
 place(a,mast,540,1146)
 sub=['IF','ON SET','OFF','THEY','NEW TAKE','ROLL','I','WE SET','THIS','DEEP CUT','SLOW'][j]
 tab=I.new('RGB',(460,76),'#e7e1d1');word(tab,sub,'Arial Black',230,38,min(429,48*len(sub)),48,K)
 place(a,tab,539,1227)
 return a
# 05. The negative space in the photograph sets the letter widths
@lru_cache(18)
def stencil(s):
 return glyph(s,'Futura:4',960,804,'white').getchannel(3)
def mask(im,n):
 j,t,s=step(n);a=I.new('RGB',(W,H),'#10100f')
 k=bisect_right([60,113,166],n);alternate=k%2
 p=tone(im,'#080809','#fbf7ec','#9e9995')
 y=142 if alternate else 1023;top=997 if alternate else 134
 z=fit(p.crop((0,339,978,1106)),1080,847)
 if j%3==1:z=fit(p.crop((0,489,700,1038)),1080,847)
 a.paste(z,(0,top))
 if j in [0,3,6,8]:s=['NEW','TAKE','CHOOSE','THAT'][[0,3,6,8].index(j)]
 mask=stencil(s.upper());bg=fit(crop(im,1 if k%2 else 4),960,804,(.34,.5))
 bg=O.colorize(O.autocontrast(bg.convert('L'),1),'#b42411','#ffefc4','#f24919')
 reveal=[.21,.53,.88,1][min(t,3)];rw=int(reveal*960)
 a.paste(bg.crop((0,0,rw,804)),(60,y),mask.crop((0,0,rw,804)))
 stripY=939
 b=archive(266441) if k!=3 else archive(266437)
 strip=b.crop((52,157,1826,402)) if k!=3 else b.crop((59,117,1518,508))
 strip=tone(size(strip,1350,132),'#181816','#e9e2d4')
 a.paste(strip,(-((n//3)*45)%270-270,stripY))
 tag(a,'AURA    /    MOTION STUDY',41,69,22,ivory)
 tag(a,'%03d   /   198'%(n+1),1036,69,22,ivory,'rm')
 return a

layer="all"

from shift import *
from PIL import ImageEnhance
W0,H0=1920,816
ink='#152e2a';gr='#215946';cream='#eee7d4';copper='#ad6737'
def filigree(a,x,y,w,h,color,n=39,bands=12):
 d=D.Draw(a);t=np.linspace(0,2*pi,1200)
 for j in range(bands):
  rad=.875+.125*np.sin(t*n+j*2*pi/bands)
  d.line(list(zip(x+w*np.cos(t)*rad,y+h*np.sin(t)*rad)),color,1)
def label(a,s,x,y,w,h,col=ink,face='Times New Roman Bold'):
 word(a,s,face,x,y,w,h,col)
def bank():
 y,x=np.indices((H0,W0),dtype='f')
 fibers=np.asarray(O.autocontrast(fit(archive('paper'),W0,H0).convert('L'),2),'f')-128
 rng=np.random.default_rng(23)
 mix=np.stack([221+17*np.sin(x*.006),224+5*np.sin(x*.005),205+9*np.cos(.003*x)],2)
 mix+=(fibers*.135+rng.normal(0,3,x.shape))[:,:,None]
 a=I.fromarray(np.uint8(np.clip(mix,0,255)));d=D.Draw(a)
 for i in range(1700):
  cx,cy=random.randrange(W0),random.randrange(H0)
  d.line((cx,cy,cx+random.randint(-9,9),cy+random.randint(-4,4)),random.choice(['#a8b9af','#c0cbc6','#e8ddcd']),1)
 for j in range(186):
  xs=np.arange(58,1860,2)
  ys=74+j*3.6+10*np.sin(xs/35+j*.23)+4*np.sin(xs/13+j*.09)
  d.line(list(zip(xs,ys)),['#acbfb5','#c8b59d','#b0c7be'][j%3])
 # The engraved background derives from a public-domain architectural plate.
 sample=O.autocontrast(fit(archive(264863),815,456).convert('L'))
 scan=O.colorize(sample,'#6c9180','#e0e0ce')
 matte=I.new('L',scan.size,0);D.Draw(matte).ellipse((40,45,781,412),187);matte=matte.filter(B.GaussianBlur(26))
 a.paste(scan,(973,170),matte)
 for y0 in [42,774]:
  for j in range(14):
   X=np.arange(52,1869);Y=y0+12*np.sin(X*.112+2*pi*j/14)
   d.line(list(zip(X,Y)),gr)
 for q in [25,29,57,62,74]:
  d.rounded_rectangle((q,q,1919-q,815-q),radius=6,outline=ink,width=2 if q!=62 else 5)
 for x0 in [47,1871]:
  for j in range(11):
   Y=np.arange(45,772);X=x0+9*np.sin(Y*.16+2*pi*j/11)
   d.line(list(zip(X,Y)),gr)
 for i in range(6):
  d.ellipse((395+i*6,87+i*6,1014-i*6,745-i*6),outline=ink,width=2)
 filigree(a,704,416,329,343,gr,86,10)
 for i in [381,1035]:
  for k in range(3):d.line((i+4*k,179,i+4*k,641),gr,2)
 # Blue woven ribbon with an original A monogram.
 d.rectangle((989,21,1042,795),'#455f87')
 for i in range(989,1041,4):d.line((i,22,i,793),'#9aacb5')
 for j in range(11):
  label(a,'A' if j%2==0 else '100',1016,52+71*j,35,33,'#d2e1da' if j%2 else '#283f62')
 for cx,cy,w,h in [(181,131,131,92),(181,681,127,91),(1744,130,134,92)]:
  d.ellipse((cx-w,cy-h,cx+w,cy+h),ink)
  filigree(a,cx,cy,w+14,h+12,cream,41,8)
  label(a,'100',cx+3,cy+4,190,101,gr)
  label(a,'100',cx,cy,190,101,cream)
 label(a,'100',1693,637,275,169,ink)
 label(a,'100',1689,633,275,169,copper)
 label(a,'A U R A   R E S E R V E   N O T E',675,109,568,39,cream)
 d.rectangle((336,70,977,135),fill=ink)
 label(a,'A U R A   R E S E R V E   N O T E',656,103,598,39,cream)
 label(a,'AURA RESERVE',1342,135,476,70)
 label(a,'T H E   C I T Y   O F   S O U N D',1342,216,472,30)
 for cx,cy,r,color in [(232,375,118,ink),(1420,411,118,gr)]:
  for j in range(4):d.ellipse((cx-r+j*5,cy-r+j*5,cx+r-j*5,cy+r-j*5),outline=color,width=3)
  filigree(a,cx,cy,r+12,r+12,color,66,9)
  label(a,'A',cx,cy,103,107,color,'Bodoni 72:2')
  for side in [1,-1]:
   for j in range(8):
    ang=pi*(.15+.7*j/7);label(a,'✦',cx+84*cos(ang),cy+side*84*sin(ang),11,11,color,'Arial Unicode')
 for x0,y0 in [(230,541),(1622,292)]:label(a,'AR 04295518 A',x0,y0,261,32,gr,'Courier New Bold')
 label(a,'A. Auraverse',1236,597,282,72,ink,'SnellRoundhand:1')
 label(a,'TREASURER  /  STUDIO SERIES',1236,653,270,21)
 label(a,'SERIES   1996',1195,329,163,22)
 label(a,'ONE HUNDRED',1310,709,401,42)
 d.rectangle((390,706,961,746),ink)
 label(a,'FOR MOTION PICTURE USE ONLY',675,726,505,24,cream)
 d.rectangle((550,654,849,702),ink)
 label(a,'IAMAURA',699,678,215,29,cream)
 for yy in [674]:
  for x0 in [347,1061,1307]:
   label(a,'AURA • AURA • AURA • AURA • AURA',x0+111,yy,212,9,gr)
 return a
random.seed(22)
if __name__=='__main__':bank().save('Cinema/Ice/Reserve.png')

from shift import *
base=Path('Cinema/Continuum')
def rip(seed,N):
 r=np.random.default_rng(seed)
 return sum(np.interp(np.arange(N),np.arange(0,N+step,step),r.normal(0,mag,len(np.arange(0,N+step,step)))) for step,mag in [(80,7),(16,4),(3,2),(1,1.2)])
def seam(a,b,seed,x,ang):
 ys=np.arange(H)
 line=(x+ang*(ys-960)+rip(seed,H)).astype(int)
 mask=I.new("L",a.size);D.Draw(mask).polygon([(int(i),int(j)) for i,j in zip(line,ys)]+[(1080,1920),(1080,0)],255)
 shade=C.offset(mask,-8,7).filter(B.GaussianBlur(12)).point(lambda p:p*.7)
 a.paste('#140d09',(0,0,W,H),shade)
 a.paste('#fff4df',(0,0,W,H),mask)
 a.paste(b,(0,0),mask.transform((W,H),I.Transform.AFFINE,(1,0,-6,0,1,0)))
 return a
cream='#fff1d8'
stock1=stock(1080,1920,cream)
texture=E.Contrast(O.autocontrast(fit(archive('paper'),W,H).convert('L'))).enhance(.195).convert('RGB')
texture=C.add(texture,grain(W,H,16,6).convert('RGB'),1,-128)
def spread(im,n):
 # Push beyond the crystal and pull back inside the jacket.
 k=ease((n-152)/10);m=ease((n-159)/12)
 scale=3.38-1.71*k+.09*m
 frame=zoom(im,scale,328+31*k,769+38*k)
 photo=tone(frame,'#100f10','#fff3dc','#a68d7f')
 a=I.blend(tone(frame,'#221914','#f1d7b9'),photo,k)
 x=round(1304-434*k-43*m)
 mic=zoom(im,2.1,796-41*m,805)
 side=tone(mic,'#280e0c','#fd5036','#b42113')
 a=seam(a,side,12,x,.114)
 # Press masthead, first line and tail in different stocks.
 yy=round(-520+516*k-6*m)
 strip=stock1.crop((0,0,1080,450))
 tag(strip,'THE AURA TIMES',46,54,27,K,'lm','Arial Bold')
 tag(strip,'IAMAURA     /     VOL. 01',1034,54,26,K,'rm')
 D.Draw(strip).line((45,84,1035,84),K,3)
 word(strip,'SLOW','Didot:1',540,254,974,308,K)
 edge=(449+np.arange(W)*-.038+rip(8,W)).astype(int)
 mask=I.new('L',strip.size);D.Draw(mask).polygon([(0,0),(1080,0)]+[(int(i),int(edge[i])) for i in range(W-1,-1,-1)],255)
 strip.putalpha(mask);place(a,strip,540,yy+225,0,12)
 if n>=159:
  dy=round(640*(1-ease((n-159)/6)))
  ob=stock1.crop((0,0,1080,640)).resize((1260,640))

  word(ob,'Dance','Bodoni 72:2',631,252,934,340,'#bf241b')
  d=D.Draw(ob);d.line((160,469,1120,469),K,3)
  tag(ob,'A U R A   P R E S S',165,501,25,K,'lm','Arial Bold')
  tag(ob,'Nº  001     /    33 ⅓ RPM',1110,501,23,K,'rm')
  place(a,torn(ob,3,15),540,1686+dy,6-2*m,16)
 a=C.add(a,texture,1,-128)
 if n<172:return a
 # The page buckles toward camera and splits along its spine.
 t=ease((n-172)/13)
 under=cell(im,n)
 out=under
 for sign in [-1,1]:
  s=uu if sign<0 else 1-uu
  cut=.565+.105*yy2+.0028*np.sin(vv*148)+.005*np.sin(vv*31)
  u=cut*s if sign<0 else 1-(1-cut)*s
  g=t*(.8+.36*(1-vv) if sign<0 else .84+.32*vv)
  bend=g*min(3.4,3.2*t+1)*s**3
  z=240*np.sin(np.minimum(3.1,bend))+100*g
  depth=2500/(2500-z)
  px=540+((u-.5)*1080+sign*(g*g*1260+s*s*127*(1-np.cos(bend))))*depth
  py=960+((vv-.5)*(1920+460*g)-sign*228*g)*depth
  shade=np.clip(128+48*np.sin(2*bend)-62*np.sin(bend),0,255)
  # Light is evaluated in page coordinates.
  vals=I.fromarray(shade.astype('uint8')).resize((int(1080*.56) if sign<0 else 490,H),2)
  l=I.new('L',(W,H),128);l.paste(vals if sign<0 else O.mirror(vals),(0 if sign<0 else W-490,0))
  out=mesh(out,C.add(a,l.convert('RGB'),1,-128),u,vv,px,py,z)
 return out
def press(n):
 return size(I.open(base/'cache'/('press%04d.jpg'%(n-197))),W,H)
def reel(im,n):
 if n<185:return spread(im,n)
 if n<193:return cell(im,n)
 if n<202:
  k=ease((n-193)/8)
  # The next cell pulled through the gate is the machine itself.
  f=cell(im,n);p=press(max(198,n))
  h=round(1082+838*k**2);w0=round(858+222*k**2)
  top=round(1548*(1-k))
  b=I.new('RGB',(W,H),'#100e0c')
  b.paste(f,(0,top-1548))
  for j in range(20):
   for x in [23,995]:D.Draw(b).rounded_rectangle((x,top+j*113,x+59,top+j*113+73),9,ivory)
  b.paste(fit(p,w0,h,center=(.5,.3)),((1080-w0)//2,top))
  return b
 if n<238:return press(n)
 # Match the eyes as the engraved portrait comes off the paper.
 k=1-ease((n-239)/11)
 b=zoom(im,1+1.65*k,540-215*k,960-214*k)
 if n==238:
  # Ink lifts first at the eye, then the note breaks into live color.
  g=matte(np.clip((43-np.hypot(X-42,Y-88)*.73)/18,0,1))
  g=C.add(g,grain(W,H,44,36),1,-128)
  return I.composite(b,press(n),g)
 return b
def build(name,lo,hi):
 p=sp.Popen(['ffmpeg','-v','error','-ss',str(lo/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v',str(hi-lo),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 o=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','13','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',str(base/f'plates/{name}.mp4')],stdin=sp.PIPE)
 for n in range(lo,hi):
  im=grade(I.frombytes('RGB',(W,H),p.stdout.read(W*H*3)),n)
  a=reel(im,n)
  o.stdin.write(a.tobytes())
  if n in [152,157,163,169,175,178,181,186,195,197,199,201,217,233,237,238,240,245]:size(a,270,480).save(base/f'proof/{n}.jpg',quality=94)
 o.stdin.close();assert o.wait()==0 and p.wait()==0
if __name__=='__main__':
 if 'cover' in sys.argv:build('SplitPress',152,198)
 if 'cash' in sys.argv:build('ReserveLift',198,252)

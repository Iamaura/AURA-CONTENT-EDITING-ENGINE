"""Run in StudioStudies with the local Focus and Continuum dependencies."""
from focus import *
import focus
root=Path('Cinema/Feed')
focus.p=root
dim=(165,170,179)
bold=font(40,1)
regular=font(40,0)
small=font(35,0)
like=icons['heart'].resize((36,35),1)
def text(d,xy,s,f=regular,color=white):
 d.text(xy,s,anchor='lm',font=f,fill=color)
def line(d,y,account,message):
 text(d,(32,y),account,bold)
 text(d,(int(d.textlength(account,font=bold))+51,y),message)
def heart(a,y,red):
 if red:
  shape=I.new('L',(144,140));d=D.Draw(shape)
  d.polygon([(72+round(60*sin(t)**3),round(61-3.78*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)))) for t in np.arange(0,2*pi,.03)],255)
  a.paste('#ff3040',(1010,y-18,1046,y+17),shape.resize((36,35),1))
 else:a.paste(like,(1010,y-18))
def section(n,avatar):
 b=I.new('RGB',(1080,488),black)
 b.paste(footer(n))
 d=D.Draw(b)
 line(d,141,'iamaura','Off Trends')
 text(d,(32,204),'View all '+stats(n)[1]+' comments',small,dim)
 for j,(handle,msg) in enumerate([('aura.fm','run it back'),('aura.archives','let it roll')]):
  y=272+66*j
  line(d,y,handle,msg);heart(b,y,j==1 and n>=53)
 circle(b,avatar,61,419,60)
 text(d,(110,417),'Add a comment…',small,dim)
 d.line((0,486,W,486),fill='#2b2e34',width=2)
 return b
def prepare(avatar):
 ui=overlay(avatar)
 top=ui.crop((0,0,W,330))
 lower=ui.crop((0,1680,W,1798))
 second=top.copy()
 second.paste((0,0,0,0),(127,12,511,112))
 second.paste(top.crop((531,12,915,112)),(127,12))
 d=D.Draw(second)
 text(d,(139,43),'aura.timepieces',font(35))
 text(d,(422,43),'· 2h',font(34,10))
 text(d,(139,85),'Original audio',font(29,10))
 return top,lower,second
def compose(im,n,ui,avatar,nextpost):
 # One rigid screen plane. The recording widens first and the post then slides up.
 k=ease((n-32)/10)
 scroll=round(263*ease((n-38)/13)+38*ease((n-47)/15))
 h=round(1798-448*k)
 scale=1.789-.60*k
 cx=331+129*k
 cy=809+91*k-192*ease((n-38)/13)
 # Match Focus's full-screen sampling at the join, including the 61 px bar offset.
 pic=im.transform((1080,h),I.Transform.AFFINE,(1/scale,0,cx-540/scale,0,1/scale,cy-(h/2+61*(1-k))/scale),2)
 pic.paste(ui[0],(0,0),ui[0]);pic.paste(ui[1],(0,h-ui[1].height),ui[1])
 a=I.new('RGB',(W,H),black)
 a.paste(pic,(0,-scroll))
 bottom=h-scroll
 a.paste(section(n,avatar),(0,bottom))
 y=bottom+488
 if y<H:
  # The following feed item previews the watch through its own live macro crop.
  card=nextpost.crop((0,0,W,470))
  card.paste(ui[2],(0,0),ui[2])
  a.paste(card,(0,y))
 return a
def decode(src,offset,count):
 return sp.Popen(['ffmpeg','-v','error','-ss',str(offset/30),'-i',src,'-frames:v',str(count),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
def render():
 src=decode('../AMGL-Vol1/Private/Studio-clean.mp4',18,56)
 watch=decode('Cinema/Ice/plates/IceTime.mp4',14,25)
 out=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','13','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',str(root/'plates/ScrollPost.mp4')],stdin=sp.PIPE)
 def read(p):return I.frombytes('RGB',(W,H),p.stdout.read(W*H*3))
 nextpost=None
 for n in range(18,74):
  im=grade(read(src),n)
  if n==18:avatar=head(im);ui=prepare(avatar)
  if n<31:continue
  if 39<=n<64:
   nxt=read(watch)
   if n==39:circle(ui[2],nxt.crop((236,601,844,1209)),72,65,78)
   nextpost=nxt.crop((0,round(360+9*(n-39)),1080,round(830+9*(n-39))))
  a=compose(im,n,ui,avatar,nextpost)
  if n>=60:
   size(a,720,1280).save(root/f'die/social{n-59:04d}.jpg',quality=98,subsampling=0)
   a=roll.cube(im,n)
  if n in (31,35,38,41,44,48,52,56,59,60,64,68):size(a,360,640).save(root/f'proof/{n}.jpg',quality=96)
  out.stdin.write(a.tobytes())
 out.stdin.close()
 assert src.wait()==watch.wait()==out.wait()==0
if __name__=='__main__':render()

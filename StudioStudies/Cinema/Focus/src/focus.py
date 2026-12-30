from shift import *
import cube as roll
from PIL import ImageFont
p=Path('Cinema/Focus')
# Localize just the changing die face, retaining the existing renderer and animation.
old=roll.project
class Files:
 def __truediv__(self,name):
  return (p if 'social' in name else old)/name
roll.project=Files()
def font(n,idx=1):
 return ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',n,index=idx)
black=(13,16,20)
white='#f5f5f5'
icons={f.stem:I.open(f).convert('RGB') for f in (p/'ui').glob('*.png')}
def metric(n):
 if n<1000:return str(n)
 val,unit=(n/1e6,'M') if n>=1e6 else (n/1000,'K')
 return ('%g'%round(val,1) if val<100 else str(int(val)))+unit
def stats(n):
 # Hold the first and last values. Use successive bursts for the middle.
 t=clamp((n-34)/21)
 return [metric(round(a+(b-a)*t**e)) for a,b,e in [(3500,3000000,2.45),(148,21800,2.1),(620,94500,2.8)]]
num=font(37)
def footer(n):
 bar=I.new('RGB',(W,122),black)
 d=D.Draw(bar)
 for name,x in [('heart',22),('comment',260),('repost',490),('send',718),('save',992)]:
  icon=icons[name];bar.paste(icon.resize((round(icon.width*1.22),64),1),(x,29))
 for x,s in zip([99,337,559],stats(n)):
  d.text((x,60),s,font=num,fill=white,anchor='lm')
 return bar
def overlay(avatar):
 ui=I.new('RGBA',(W,H))
 shade=I.fromarray(np.uint8(np.clip(158*(1-np.arange(330)/330)**2,0,255))[:,None]).resize((W,330))
 ui.paste((0,0,0,255),(0,0,W,330),shade)
 d=D.Draw(ui)
 yy,xx=np.mgrid[-96:96,-96:96]
 t=(xx-yy)*.00344+.5
 stops=[0,.29,.52,.74,1]
 ring=I.fromarray(np.uint8(np.stack([np.interp(t,stops,c) for c in zip((255,211,72),(255,137,13),(248,21,66),(206,6,155),(120,34,230))],-1)))
 dist=np.hypot(xx,yy)
 ring.putalpha(I.fromarray(np.uint8(((dist<95)&(dist>85))*255)))
 ui.alpha_composite(ring.resize((96,96),1),(24,17))
 circle(ui,avatar,72,65,78)
 d.text((139,43),'iamaura',font=font(35),anchor='lm',fill='white')
 d.text((284,43),'· 1h',font=font(34,10),anchor='lm',fill='white')
 d.text((139,85),'Original audio',font=font(29,10),anchor='lm',fill='white')
 for x in [1001,1016,1031]:d.ellipse((x-3,62,x+3,68),fill='white')
 for name,x in [('tag',60),('mute',1020)]:
  icon=icons[name].resize((66,66),1)
  mask=I.new('L',(66,66));D.Draw(mask).ellipse((1,1,64,64),240)
  ui.paste(icon,(x-33,1706),mask)
 return ui
def move(im,n):
 z=ease((n-18)/12)
 t=ease((n-30)/30)
 scale=1+.789*z+.086*t
 # Track left into the performance. Constrain all four edges to real video.
 x=max(540/scale+1,540-z*209+t*7)
 y=960-z*151+15*t
 if n<=18:return im
 return zoom(im,scale,x,y)
def render():
 decoder=sp.Popen(['ffmpeg','-v','error','-ss','0.6','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','56','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','13','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',str(p/'plates/FocusPost.mp4')],stdin=sp.PIPE)
 rec=['frame,likes,comments,reposts']
 for n in range(18,74):
  raw=decoder.stdout.read(W*H*3)
  im=grade(I.frombytes('RGB',(W,H),raw),n)
  if n==18:ui=overlay(head(im))
  a=move(im,n)
  if n>=31:
   a.paste(ui,mask=ui)
   a.paste(footer(n),(0,1798))
   rec.append(str(n)+','+','.join(stats(n)))
  if n>=60:
   size(a,720,1280).save(p/f'die/social{n-59:04d}.jpg',quality=98,subsampling=0)
   a=roll.cube(im,n)
  if n in (18,25,30,31,45,59,61,65,71):size(a,360,640).save(p/f'proof/{n}.jpg',quality=96)
  enc.stdin.write(a.tobytes())
 enc.stdin.close()
 assert enc.wait()==0 and decoder.wait()==0
 (p/'proof/counts.csv').write_text('\n'.join(rec)+'\n')
if __name__=='__main__':render()

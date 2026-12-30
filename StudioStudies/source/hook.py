from studies import *
from io import BytesIO
im=I.open(BytesIO(sp.check_output(['ffmpeg','-v','error','-ss','0.6','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-']))).convert('RGB')
m=I.new('L',(540,960))
D.Draw(m).polygon([(0,195),(30,191),(63,207),(98,220),(139,189),(176,172),(201,171),(215,181),(224,197),(225,228),(216,252),(199,276),(178,296),(196,328),(196,360),(218,380),(229,401),(229,410),(217,421),(210,430),(222,446),(225,457),(222,470),(226,484),(222,498),(214,510),(215,548),(209,565),(189,567),(161,564),(130,576),(116,580),(0,580)],255)
m=m.resize(im.size,1).filter(B.GaussianBlur(2))
for name,b in [('Scarlet',tone(im,'#1b0709','#ff4725')),('Silver',tone(im,'#151518','#fff4dc')),('Front',E.Contrast(im).enhance(1.08))]:
 alpha=m.copy()
 if name=="Front":
  D.Draw(alpha).polygon([(0,1000),(240,1055),(330,1121),(247,1176),(238,1260),(246,1317),(167,1310),(52,1267),(0,1234)],255)
 else:
  D.Draw(alpha).polygon([(0,0),(213,0),(213,437),(0,482)],0)
 b.putalpha(alpha.filter(B.GaussianBlur(1.6)));b.save("layers/Depth"+name+".png")
tone(im,'#060c1e','#9cf5ee','#15568e').save('layers/DepthBooth.png')

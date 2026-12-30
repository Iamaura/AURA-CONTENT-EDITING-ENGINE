from studies import *
def save(label,*objects):
 a=I.new('RGBA',(W,H))
 for ob,x,y,r in objects:place(a,ob,x,y,r,3)
 a.save('layers/Mix'+label+'.png',optimize=True)
def still(n):
 import io
 return I.open(io.BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(n/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-']))).convert('RGB')
p=stock(400,252).copy()
p.paste(tone(fit(archive(266437).crop((55,124,360,497)),176,227)),(13,12))
word(p,'MO','Arial Black',297,69,164,99)
word(p,'VE','Arial Black',297,181,164,100)
for x in range(182,218):
 col=p.crop((x,0,x+1,252));p.paste(E.Brightness(col).enhance(1-.4*math.exp(-abs(x-199)/6)),(x,0))
save('Folio',(p,658,1190,5))
for j in [3,6]:
 save('Paste' if j==3 else 'Up',*[(size(clipping(c,i,1,6),86,118+14*(i%2)),451+80*i,1234-11*i,[-9,7,0,5,-6,8][i]) for i,c in enumerate('TRENDS'[:j])])
for i,n in enumerate([60,72,85]):
 im=night(fit(still(n).crop((0,420,560,1060)),231,240))
 p=stock(250,298).copy();p.paste(im,(10,9))
 word(p,'take 0'+str(i+1),'SignPainter:0',126,271,149,35)
 save(['Blue','Flash','Print'][i],(p,860,248,[-6,4,-3][i]))
a=I.new('RGBA',(565,489))
place(a,prop('vintage_video_camera',300),295,193,-9)
place(a,size(arch('ROLL'),488,207),280,381,0)
save('Varsity',(a,562,1270,4))

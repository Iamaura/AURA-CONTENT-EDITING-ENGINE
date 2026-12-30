from shift import *
root=Path('Cinema/Continuum/die')
cap=sp.Popen(['ffmpeg','-v','error','-ss','2','-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v','53','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
p=I.open(root/'post.jpg').convert('RGB')
for i in range(53):
 im=grade(I.frombytes('RGB',(1080,1920),cap.stdout.read(1080*1920*3)),i+60)
 a=p.copy()
 a.paste(im.crop((0,138,1080,1640)),(0,138))
 if i<14:a.resize((720,1280),1).save(root/f'social{i+1:04d}.jpg',quality=95)
 b=tone(fit(head(im),480,480),'#190303','#fff5d3','#be2919')
 b.save(root/f'portrait{i+1:04d}.jpg',quality=95)

from studies import *
def blank():return I.new('RGBA',(W,H))
def save(n):a.save('layers/Ink'+n+'.png')
def strip(s,f,w,h,col,bg):
 p=stock(w,h,bg).copy()
 word(p,s,f,w//2,h//2,int(w*.89),int(h*.72),col)
 return torn(p,44,6)
v=fit(archive(266437),808,1080)
for k in range(4):
 a=blank()
 for l in range(1 if k<3 else 3):
  x=44+124*(k if k<3 else 2)
  pic=v.crop((x,68,x+118,255))
  place(a,photo(pic,117,190,5+l),560+129*l,1170-22*l,-7+l*5)
 if k<3:word(a,'move','SignPainter:1',755,1190,248,94,ivory,8)
 save(['Step','Stride','Walk','Crowd'][k])
a=blank()
place(a,prop('vintage_video_camera',315),286,1475,-15)
save('Roll')
a=blank()
place(a,prop('digital_wrist_watch',146),771,1554,-60)
word(a,'we set','SignPainter:1',695,1222,305,90,ivory,6)
save('Choose')
save('Pace')
a=blank()
place(a,torn(size(archive(428739),230,343),32,8),550,1414,8)
word(a,'slow','Didot:1',775,1340,274,109,ivory,-5)
save('Slow')
word(a,'dance','SignPainter:0',776,1455,369,146,'#f9cc80',7)
save('Dance')
for s,start,d,x,y,w,h in [('Trends',32,22,770,1308,450,175),('Roll',60,37,400,1600,352,197),('Pace',134,22,691,1370,448,215)]:
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-c:v','prores_ks','-profile:v','4','-pix_fmt','yuva444p10le','layers/Study'+s+'.mov']
 p=sp.Popen(cmd,stdin=sp.PIPE)
 b=sp.check_output(['ffmpeg','-loglevel','error','-ss',str(start/30),'-i','renders/design5.mp4','-frames:v',str(d),'-vf','crop=960:804:60:'+('142' if s=='Roll' else '1022')+',scale='+str(w)+':'+str(h),'-pix_fmt','rgb24','-f','rawvideo','-'])
 matte=glyph(s.upper(),'Futura:4',w,h,'white').getchannel(3)
 for i in range(d):
  a=blank()
  ob=I.frombytes('RGB',(w,h),b[i*w*h*3:(i+1)*w*h*3])
  ob.putalpha(matte)
  rw=round(w*[.21,.53,.88,1][min(3,i)])
  ob=ob.crop((0,0,rw,h))
  place(a,ob,x-(w-rw)/2,y,0,3)
  p.stdin.write(a.tobytes())
 p.stdin.close();assert p.wait()==0

import numpy as np, subprocess as sp
h,w=1920,1080
for name,start,d in [('Shift',8,9),('Splice',55,8)]:
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str((start-7)/30),'-i','../AMGL-Vol1/Private/Studio-clean.mp4','-frames:v',str(d+14),'-pix_fmt','rgb24','-f','rawvideo','-'])
 frames=np.frombuffer(raw,np.uint8).reshape((-1,h,w,3))
 out=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1080x1920','-r','30','-pix_fmt','rgb24','-i','-','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','layers/'+name+'.mp4'],stdin=sp.PIPE)
 for j in range(d):
  t=j+7
  a=frames[t].copy()
  if name=='Shift':
   # Offset the eyes and mouth on different beats. Keep most of the room locked.
   dx=[12,32,32,122,122,-46,27,11,4][j]
   for y,b,m,k in [(541,552,-.6,-3),(588,765,1,6),(765,780,1.3,-5),(838,1020,-.36,-6),(1028,1034,.7,4)]:
    a[y:b]=np.roll(frames[t+k,y:b],int(dx*m),axis=1)
   a[540:1035,:,0]=np.roll(a[540:1035,:,0],int(dx*.16),axis=1)
  else:
   # Transport the image through a moving frame boundary.
   y=[1870,1710,1270,628,194,64,20,3][j]
   a=np.concatenate([frames[t-4,-y:],frames[t+4,:h-y]])
   a[y-3:y]=[18,14,11]
   a[:,:,2]=np.roll(a[:,:,2], [1,3,7,14,8,4,1,0][j],axis=1)
  out.stdin.write(a.tobytes())
 assert out.stdin.close()==None and out.wait()==0

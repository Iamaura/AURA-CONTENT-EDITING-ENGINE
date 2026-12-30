exec(open('source/props.py').read().split('verts=')[0])
from mathutils import Euler
base=os.path.abspath('Cinema/Continuum')
s.frame_start=1;s.frame_end=41;s.render.fps=30
s.render.resolution_x=900;s.render.resolution_y=1600;s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98;s.render.film_transparent=False
s.world.color=(.043,.065,.083)
s.cycles.samples=8;s.cycles.max_bounces=3;s.cycles.use_denoising=True
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU'
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.24
b.context.preferences.filepaths.save_version=0
def light(x,y,z,tx,ty,w,h,pow,col):
 b.ops.object.light_add(type='AREA',location=(x,y,z));a=b.context.object;a.rotation_euler=Vector((tx-x,ty-y,-z)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=w;a.data.size_y=h;a.data.energy=pow;a.data.color=col
light(-4,1,6,0,0,3,8,490,(.82,.91,1))
light(5,1,2,0,-1,.6,9,280,(1,.77,.48))
light(0,-5,6,0,-2,6,1,220,(1,.94,.87))
light(0,2,.61,0,-1,5.4,.2,38,(1,.67,.37))
alu=mat('Black anodized alloy',(.055,.068,.082),.75,.31)
nickel=mat('Brushed nickel',(.49,.52,.53),.85,.21)
rubber=mat('Grip',(.018,.019,.022),0,.63)
abs1=mat('Tray',(.037,.046,.051),0,.38)
cream=mat('Enamel',(.65,.63,.54),.32,.25)
led=mat('Amber LED',(1,.25,.037),0,.2)
node=led.node_tree.nodes.get('Principled BSDF');node.inputs['Emission Color'].default_value=(1,.137,.013,1);node.inputs['Emission Strength'].default_value=4
def typeface(text,x,y,z,h,m):
 b.ops.object.text_add(location=(x,y,z));a=b.context.object;a.data.body=text;a.data.size=h;a.data.align_x='CENTER';a.data.align_y='CENTER';a.data.extrude=.003;a.data.materials.append(m)
def wheel(x,y,z,r,width,m):
 a=disk(x,y,z,r,width,m,.015);a.rotation_euler.y=pi/2;return a
box(0,0,-1.95,21,24,.72,alu)
box(0,-1,-1.38,8.1,10,.52,abs1,.16)
for i in range(-20,21):box(i*.18,-2,-1.117,.072,7,.028,alu,.012)
for sign in [-1,1]:
 box(sign*3.49,-.8,-.26,.5,9,2.12,alu,.12)
 box(sign*3.4,-1,.81,.14,8,.05,nickel,.021)
 box(sign*3.17,-1,-.12,.15,8,1.54,rubber,.064)
box(0,4.34,0,7.65,4.85,1.72,alu,.16)
box(0,4.29,.77,7.35,4.61,.39,steel,.11)
box(0,4.13,.963,7.09,4.11,.12,alu,.05)
box(0,2.47,1,6.69,.88,.146,ink,.058)
box(0,3.84,1.053,2.5,.85,.1,nickel,.04)
box(0,3.84,1.12,2.42,.79,.085,ink,.04)
typeface('A U R A    /    R E S E R V E',0,4.61,1.052,.251,cream)
for i in range(12):
 for sign in [-1,1]:box(sign*(1.52+i*.139),3.86,1.036,.066,1.1,.024,ink,.011)
for sign in [-1,1]:
 for yy in [2.22,4.74]:
  disk(3.37*sign,yy,1.04,.062,.044,nickel,.008);box(3.37*sign,yy,1.065,.087,.014,.01,ink,.003).rotation_euler.z=yy
for i in range(8):
 a=box(-.95+i*.27,3.83,1.17,.14,.38,.014,led,.005)
 for j in range(1,42):
  a.scale.y=.03 if min(8,1+j//3)<=i else 1
  a.keyframe_insert('scale',frame=j)
wheel(0,1.91,.35,.16,6.74,steel)
for i in range(7):
 x=(i-3)*.916
 a=wheel(x,1.91,.353,.348,.702,rubber);a.name='Transport %02d'%i
 for sign in [-1,1]:wheel(x+sign*.328,1.91,.353,.35,.048,nickel)
 for k in range(12):
  t=pi*k/6
  rib=box(0,.343*cos(t),.343*sin(t),.557,.024,.043,abs1,.008)
  rib.rotation_euler.x=t;rib.parent=a
 for j in (1,41):
  a.rotation_euler.x=-1.4*j;a.keyframe_insert('rotation_euler',frame=j)
for x in [-2.36,0,2.36]:box(x,1.93,.82,.11,.92,.09,steel,.038)
# A moving portrait on all sheets. Shape keys curve each individual note.
paper=mat('Portrait • ink on rag',(.9,.85,.76),0,.68)
nt=paper.node_tree;bs=nt.nodes.get('Principled BSDF')
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(base+'/print/bill0001.jpg')
tex.image.source='SEQUENCE';tex.image_user.frame_duration=41;tex.image_user.use_auto_refresh=True
nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=250
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.006
nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
def sat(t):return max(0,min(1,t))
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def key(a,j):
 for attr in ['location','rotation_euler']:a.keyframe_insert(attr,frame=j)
def note(i):
 nx,ny=22,24;pts=[];faces=[];uv=[]
 for r in range(ny+1):
  for c in range(nx+1):
   u=c/nx;v=r/ny;pts.append(((u-.5)*5.93,(v-.5)*2.52,.029*sin(10*u+i)*sin(3*v)));uv.append((u,v))
   k=r*(nx+1)+c
   if r and c:faces.append((k-nx-2,k-nx-1,k,k-1))
 m=b.data.meshes.new('Cotton paper');m.from_pydata(pts,[],faces);m.materials.append(paper)
 layer=m.uv_layers.new()
 for loop in m.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 a=b.data.objects.new('Reserve %02d'%i,m);s.collection.objects.link(a)
 for f in m.polygons:f.use_smooth=True
 a.shape_key_add(name='Flat')
 bend=a.shape_key_add(name='Feed tension')
 for k,(u,v) in enumerate(uv):
  bend.data[k].co.z+=.69*sin(pi*v)+.24*cos(6*u+i*.4)*(1-v)
  bend.data[k].co.y+=.14*cos(v*pi)
 for j in range(1,42):
  age=j-i*3-1
  travel=sat(age/11);f=smooth((age-2)/10)
  launch=sin(travel*pi)
  lift=smooth((j-26)/10) if i==6 else 0
  a.location=(sin(i*2.6)*.09*f*(1-lift),3.45-5.34*travel+.032*i,-.034-(.984-.032*i)*f+lift*1.39)
  a.rotation_euler=(-.1*launch-.11*lift,.094*launch*sin(i*3)+.04*lift,.05*f*cos(i*3)+.066*lift)
  bend.value=min(1,launch**2*.78+.18*lift);bend.keyframe_insert('value',frame=j)
  key(a,j)
for i in range(7):note(i)
b.ops.object.camera_add();c=b.context.object;s.camera=c;c.data.lens=47;c.data.clip_start=.03
c.data.dof.use_dof=True;c.data.dof.aperture_fstop=2.8
for j in range(1,42):
 k=smooth((j-1)/13);push=smooth((j-23)/18)
 target=Vector((-.8*push,1.75*(1-k)-1.72*push,.21+.3*push))
 off=Vector(((2.57-k*1.7)*(1-push),(-6.7+4.5*k)*(1-push),7.4+5.7*k-10.5*push))
 c.location=target+off;c.rotation_euler=Euler((math.atan2(-off.y,off.z),math.atan2(off.x,off.z),-.14+.22*k-.17*push))
 c.data.dof.focus_distance=off.length;c.data.dof.keyframe_insert('focus_distance',frame=j);key(c,j)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=base+'/Counter.blend',relative_remap=False)
tex.image.filepath='//print/bill0001.jpg';s.render.filepath='//cache/press'
b.ops.wm.save_as_mainfile(filepath=base+'/Counter.blend')
for j in [15,23,33,40,3]+[n for n in range(1,42) if n not in [15,23,33,40,3]]:
 s.frame_set(j);s.render.filepath=base+'/cache/press%04d.jpg'%j;b.ops.render.render(write_still=True)

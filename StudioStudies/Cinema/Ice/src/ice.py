exec(open('source/props.py').read().split('verts=')[0])
from math import radians as rad
from mathutils import Euler
root=os.path.abspath('Cinema/Ice')
s.world.color=(.09,.105,.145)
s.render.fps=30;s.frame_start=1;s.frame_end=42
s.render.resolution_x=900;s.render.resolution_y=1600
s.cycles.samples=6;s.cycles.max_bounces=6;s.render.use_persistent_data=True;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.render.image_settings.compression=10
s.view_settings.exposure=-.28
p=b.context.preferences.addons['cycles'].preferences
if 'cpu' not in sys.argv:
 p.compute_device_type='METAL';p.refresh_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
sil=mat('Platinum',(.85,.87,.91),1,.105);grey=mat('Satin',(.45,.48,.53),1,.25)
chrome=mat('Mirror shoulders',(.82,.86,.95),1,.04)
cobalt=mat('Blue spinel',(.012,.102,.52),.85,.08)
# Faceted brilliants, polished pavilions with alternating facet depths.
verts=[];faces=[];assign=[]
def gem(x,y,z,r):
 k=len(verts);a=random.random()*pi
 for h,w,n in [(-.61,.12,0),(-.06,1,.5),(0,1,.5),(.22,.82,0),(.335,.52,.5)]:
  for i in range(8):
   t=(i+n)*pi/4+a
   verts.append((x+r*w*cos(t),y+r*w*sin(t),z+r*(h+(.045 if i%2 else -.045)*(w<.9))))
 for j in range(4):
  for i in range(8):
   u=k+j*8+i;v=k+j*8+(i+1)%8
   faces.extend([(u,v,u+8),(u+8,v,v+8)])
   assign.extend([random.choice([0,1,1,2]),random.choice([0,1,2,2])])
 faces.append(tuple(range(k+32,k+40)));assign.append(0)
def octa(r,z,d,m,fillet):
 b.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,rotation=(0,0,pi/8),depth=d,location=(0,0,z));return obj(m,fillet)
# Articulated H-links and polished double bridge pins.
for sign in [-1,1]:
 for j in range(9):
  y=sign*(1.98+.414*j);f=1-.031*j;z=.18-j*j*.006
  box(0,y,z,2.56*f,.338,.4,grey,.045)
  for i in [-1,1]:
   box(i*.664*f,y-.204*sign,z+.09,.333*f,.24,.31,sil,.04)
  for i in range(-9,10):
   for l in [-1,1]:gem(i*.126*f,y+l*.073,z+.39,.061*f)
  for i in [-1,1]:
   for k in [-1,1]:gem((i*.664+k*.071)*f,y-.207*sign,z+.25,.065*f)
box(0,0,.202,2.78,3.79,.5,grey,.125)
octa(2.025,.32,.39,sil,.092);octa(1.993,.5,.14,ink,.042)
octa(1.982,.61,.18,chrome,.036);octa(1.932,.681,.076,grey,.025)
for i in range(8):
 t=i*pi/4
 for j in range(-6,7):
  for row in range(3):
   d=1.475+row*.115;off=j*.109
   if abs(off)>d*.414-.048 or math.hypot(off,d-1.601)<.166:continue
   gem(d*cos(t)-off*sin(t),d*sin(t)+off*cos(t),.737,.052)
 x=1.60*cos(t);y=1.60*sin(t)
 disk(x,y,.731,.15,.037,ink,.009)
 b.ops.mesh.primitive_cylinder_add(vertices=6,radius=.137,depth=.051,location=(x,y,.757),rotation=(0,0,t+pi/6));obj(sil,.011)
 box(x,y,.783,.208,.021,.007,ink,.002).rotation_euler.z=t+pi/2
for r,z,m in [(1.432,.716,sil),(1.392,.723,ink),(1.267,.724,sil)]:disk(0,0,z,r,.034,m,.009)
for i in range(120):
 t=i*pi/60;gem(1.325*sin(t),1.325*cos(t),.751,.034)
 if i%10==0:
  box(1.246*sin(t),1.246*cos(t),.78,.065,.224,.043,sil,.009).rotation_euler.z=-t
  box(1.246*sin(t),1.246*cos(t),.803,.032,.175,.006,cobalt,.002).rotation_euler.z=-t
for j in range(11):box(1.948,(j-5)*.044,.356,.24,.04,.29,sil,.012)
mesh=b.data.meshes.new('Pavé setting');mesh.from_pydata(verts,[],faces)
for m in [stone,chrome,sil]:mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',assign)
a=b.data.objects.new('Brilliant setting',mesh);s.collection.objects.link(a)
print('Stones',len(verts)//40,flush=True)
def light(x,y,z,w,h,p,col):
 b.ops.object.light_add(type='AREA',location=(x,y,z));a=b.context.object;a.rotation_euler=Vector((-x,-y,-z)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=w;a.data.size_y=h;a.data.energy=p;a.data.color=col
light(-4,2,4,1,8,440,(.8,.9,1));light(4,-3,3,.8,8,480,(1,.87,.74));light(1,6,2,6,.5,400,(1,1,1));light(4,0,1,.4,9,300,(.51,.71,1))
for i in range(7):
 t=i*2*pi/7;light(4*cos(t),4*sin(t),2.4,.23,.23,35,(1,.98,.94))
b.ops.object.camera_add(location=(0,0,10));s.camera=b.context.object
src=open('Cinema/src/time.py').read()
exec(src[src.index("m=mat('Portrait"):src.index('for j in range(1,43)')].replace("(.98,.68,.29)","(.87,.91,.99)").replace("(.94,.043,.012)","(.05,.25,.95)").replace('2.53,.001','2.21,.001').replace('3.47,.054','4.18,.05').replace("a.visible_shadow=False","a.visible_shadow=False;bs.inputs['IOR'].default_value=1.19"))
for j in range(1,43):
 t=(j-1)/41;u=max(0,(t-.72)/.28);k=min(1,t/.61);k=k*k*(3-2*k)
 r=21-7.2*k-1.83*t-8.74*u*u
 c.location=(r*.54*(1-t)**2,-r*.3*(1-t),.78+r)
 orient=(Vector((0,0,.78))-c.location).to_track_quat('-Z','Y').to_euler();orient.rotate_axis('Z',-math.atan2(c.location.x,-c.location.y or .001)+.43*(1-t));c.rotation_euler=orient
 c.data.dof.focus_distance=(Vector((0,0,.78))-c.location).length
 c.keyframe_insert('location',frame=j);c.keyframe_insert('rotation_euler',frame=j);c.data.dof.keyframe_insert('focus_distance',frame=j)
b.ops.object.light_add(type='AREA',location=(0,0,5));l=b.context.object;l.data.energy=73;l.data.shape='RECTANGLE';l.data.size=.41;l.data.size_y=6
for j,x in [(1,-5),(28,-1.65),(42,3.8)]:
 l.location.x=x;l.rotation_euler.y=.12*x;l.keyframe_insert('location',frame=j);l.keyframe_insert('rotation_euler',frame=j)
s.frame_set(1);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=root+'/Ice.blend',relative_remap=False)
tex.image.filepath='//../dial/art0001.jpg';s.render.filepath='//frames/ice'
b.ops.wm.save_as_mainfile(filepath=root+'/Ice.blend')
exec(open('Cinema/src/glass.py').read().replace('756','900').replace('1344','1600').replace('Cinema/src','Cinema/Ice/src'))
for j in [23,5,34,41]+[j for j in range(1,43) if j not in (23,5,34,41)]:
 s.frame_set(j);s.render.filepath=root+'/frames/ice%04d.png'%j;b.ops.render.render(write_still=True)

import bpy as b,math,sys,os,random
from math import sin,cos,pi
from mathutils import Vector
random.seed(2)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=6
s.render.film_transparent=True;s.render.resolution_percentage=100
s.world=b.data.worlds.new('Silver');s.world.color=(.32,.34,.38)
s.view_settings.look='AgX - Medium High Contrast'
def mat(n,c,m=1,r=.19):
 a=b.data.materials.new(n);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Metallic',m),('Roughness',r)]:p.inputs[k].default_value=v
 return a
silver=mat('Rhodium',(.8,.82,.86));gold=mat('Champagne',(.93,.59,.27));ink=mat('Onyx',(.005,.007,.009),.18,.32);steel=mat('Brushed',(.22,.23,.23),.8,.32)
stone=mat('Ice',(.98,.99,1),0,.018);p=stone.node_tree.nodes.get('Principled BSDF');p.inputs['IOR'].default_value=2.42;p.inputs['Transmission Weight'].default_value=1
def obj(m,e=0):
 a=b.context.object;a.data.materials.append(m)
 if e:
  v=a.modifiers.new('Fillet','BEVEL');v.width=e;v.segments=4;v.harden_normals=True
  a.modifiers.new('Normals','WEIGHTED_NORMAL')
 return a
def box(x,y,z,w,h,d,m,e=.04):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));a=b.context.object;a.dimensions=(w,h,d);b.ops.object.transform_apply(location=False,rotation=False,scale=True);return obj(m,e)
def disk(x,y,z,r,d,m,e=.02):
 b.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=d,location=(x,y,z));return obj(m,e)
verts=[(0,0,-.85)];faces=[]
for i,(r,z) in enumerate([(1,0),(.79,.31),(.53,.5)]):
 for j in range(12):
  t=(j+i*.5)*pi/6;verts.append((r*cos(t),r*sin(t),z))
  a=1+i*12+j;c=1+i*12+(j+1)%12
  faces.extend([(a-12,c-12,a),(a,c-12,c)] if i else [(0,c,a)])
faces.append(tuple(range(25,37)))
mesh=b.data.meshes.new('Brilliant');mesh.from_pydata(verts,[],faces);mesh.materials.append(stone)
def gem(x,y,z,r):
 a=b.data.objects.new('Pavé',mesh);s.collection.objects.link(a);a.location=(x,y,z);a.scale=(r,)*3;a.rotation_euler=(random.uniform(-.15,.15),0,random.random()*6)
def light(x,y,z,w,h,p,col):
 b.ops.object.light_add(type='AREA',location=(x,y,z));a=b.context.object;a.rotation_euler=Vector((-x,-y,-z)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=w;a.data.size_y=h;a.data.energy=p;a.data.color=col
light(-4,2,5,1,9,520,(.85,.92,1));light(3,-4,4,5,.6,410,(1,.82,.64));light(1,5,2,6,1,350,(1,1,1));light(5,0,1,.8,8,250,(.6,.78,1))
b.ops.object.camera_add(location=(0,0,10));s.camera=b.context.object;s.camera.data.type='ORTHO'
def render(name,w,h,span):
 s.camera.data.ortho_scale=span;s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=os.path.abspath('worlds/'+name+'.png');b.ops.wm.save_as_mainfile(filepath=os.path.abspath('worlds/'+name+'.blend'));b.ops.render.render(write_still=True)
if 'press' in sys.argv:
 box(0,0,0,6,2.5,.68,ink,.23);box(0,.03,.28,5.91,2.34,.36,silver,.16);box(0,.05,.46,5.76,2.19,.12,steel,.06)
 box(0,-.43,.56,5.53,.85,.16,ink,.075)
 for i in range(8):
  x=(i-3.5)*.665
  for y in [-.62,-.24]:
   a=disk(x,y,.65,.19,.54,ink);a.rotation_euler.y=pi/2
   for dx in [-.21,.21]:
    a=disk(x+dx,y,.65,.195,.048,silver,.008);a.rotation_euler.y=pi/2
 box(0,.57,.55,2.05,.68,.19,ink,.085)
 for i in [-1,1]:
  for j in range(11):box(i*(1.35+j*.125),.57,.55,.068,.53,.09,ink,.03)
 render('press',1320,572,6.2)
else:
 for sign in [-1,1]:
  for j in range(8):
   y=sign*(1.61+j*.43)
   for i in range(-1,2):
    x=i*.71;box(x,y,.02,.82 if not i else .56,.424,.36,silver if i else gold,.064)
    for k in range(5 if not i else 3):
     for u in [-.079,.079]:gem(x+(k-(1 if i else 2))*.149,y+u,.21,.073)
 box(0,0,.1,2.68,3.42,.45,silver,.22)
 disk(0,0,.33,1.85,.49,silver,.095)
 for r,z,m in [(1.78,.59,gold),(1.735,.61,steel),(1.48,.65,silver),(1.415,.68,gold),(1.375,.7,ink)]:disk(0,0,z,r,.07,m)
 for k in range(48):
  t=k*pi/24;gem(1.608*cos(t),1.608*sin(t),.733,.123)
 for k in range(60):
  t=k*pi/30;box(1.325*sin(t),1.325*cos(t),.766,.065 if k%5==0 else .014,.163 if k%5==0 else .046,.04,gold if k%5==0 else silver,.006).rotation_euler.z=-t
 for k in range(12):gem(1.29*sin(k*pi/6),1.29*cos(k*pi/6),.795,.049)
 for j in range(9):box(1.92,(j-4)*.052,.34,.225,.048,.29,gold,.019)
 render('watch',1040,2184,8.82)

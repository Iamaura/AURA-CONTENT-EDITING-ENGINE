import bpy as b,os,math
from mathutils import Vector
from math import sin,cos,pi
s=b.context.scene;s.render.fps=30;s.frame_start=1;s.frame_end=42
s.render.resolution_x=756;s.render.resolution_y=1344;s.cycles.samples=4;s.cycles.max_bounces=5;s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.render.image_settings.compression=15
s.render.filepath='//dial/time'
def mat(n,c,metal=1):
 m=b.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.14;return m
m=mat('Portrait • live',(0,0,0),0);nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage')
tex.image=b.data.images.load(os.path.abspath('Cinema/dial/art0001.jpg'));tex.image.source='SEQUENCE';tex.image_user.frame_duration=42;tex.image_user.use_auto_refresh=True
sh=nt.nodes.new('ShaderNodeEmission');sh.inputs[1].default_value=1.6;nt.links.new(tex.outputs[0],sh.inputs[0]);nt.links.new(sh.outputs[0],nt.nodes.get('Material Output').inputs[0])
b.ops.mesh.primitive_circle_add(vertices=192,radius=1.218,fill_type='NGON',location=(0,0,.745))
a=b.context.object;a.name='Live dial';a.data.materials.append(m)
uv=a.data.uv_layers.new()
for l in a.data.loops:
 v=a.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5+v.x/2.436,.5+v.y/2.436)
gold=mat('Needles',(.98,.68,.29));red=mat('Sweep',(.94,.043,.012),.35)
for i,(length,w,m,angle,speed) in enumerate([(.72,.048,gold,2.53,.001),(1.03,.026,gold,.94,.006),(1.24,.012,red,3.47,.054)]):
 b.ops.mesh.primitive_cube_add(size=1,location=(0,0,.816+.025*i));a=b.context.object;a.name=['Hour','Minute','Sweep'][i];a.data.materials.append(m)
 for v in a.data.vertices:v.co.x*=w;v.co.y=v.co.y*(length+.15)+(length-.15)/2;v.co.z*=.012
 for j in (1,42):a.rotation_euler.z=-angle-speed*j;a.keyframe_insert('rotation_euler',frame=j)
b.ops.mesh.primitive_cylinder_add(vertices=48,radius=.059,depth=.098,location=(0,0,.848));b.context.object.data.materials.append(gold)
glass=mat('Crystal',(.98,.99,1),0);bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=1;bs.inputs['Roughness'].default_value=.017;bs.inputs['IOR'].default_value=1.47
b.ops.mesh.primitive_cylinder_add(vertices=128,radius=1.39,depth=.036,location=(0,0,.94));a=b.context.object;a.name='Crystal';a.data.materials.append(glass)
a.visible_shadow=False
c=s.camera;c.data.type='PERSP';c.data.lens=66;c.data.clip_start=.01;c.data.dof.use_dof=True;c.data.dof.aperture_fstop=1.1
for j in range(1,43):
 t=(j-1)/41;u=max(0,(t-.74)/.26)
 v=min(1,t/.58);v=v*v*(3-2*v)
 r=19-7.35*v-1.4*t-6.65*u*u
 ang=.72*(1-t)**2
 c.location=(r*sin(ang),-r*.26*(1-t),.78+r*cos(ang))
 orient=(Vector((0,0,.78))-c.location).to_track_quat('-Z','Y').to_euler();orient.rotate_axis('Z',-.58*(1-t)**2);c.rotation_euler=orient
 c.data.dof.focus_distance=(Vector((0,0,.78))-c.location).length
 c.keyframe_insert('location',frame=j);c.keyframe_insert('rotation_euler',frame=j);c.data.dof.keyframe_insert('focus_distance',frame=j)
b.ops.object.light_add(type='AREA',location=(0,0,5));l=b.context.object;l.data.energy=110;l.data.shape='RECTANGLE';l.data.size=.46;l.data.size_y=6
for j,x in [(1,-6),(28,-1.45),(42,4.5)]:
 l.location.x=x;l.rotation_euler.y=.12*x;l.keyframe_insert('location',frame=j);l.keyframe_insert('rotation_euler',frame=j)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Cinema/Timepiece.blend'),relative_remap=False)
tex.image.filepath='//dial/art0001.jpg';s.render.filepath='//dial/time';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Cinema/Timepiece.blend'))
b.ops.render.render(animation=True)

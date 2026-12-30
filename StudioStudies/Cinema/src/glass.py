import bpy as b,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
frames=[]
for i in range(1,43):
 s.frame_set(i)
 def uv(x,y):
  a=world_to_camera_view(s,s.camera,Vector((x*1.218,y*1.218,.745)))
  return [a.x*756,(1-a.y)*1344]
 frames.append([uv(x,y) for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]])
json.dump(frames,open('Cinema/src/projection.json','w'))

import bpy, os, json, math, numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
# All cameras reference the one fit frame
v0='V0' in bpy.data.filepath
if v0:exec(open('work/stage.py').read())
sc=bpy.context.scene;rd=sc.render
assert not any(o.type=='MESH' and o.data.shape_keys for o in sc.objects)
pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.get_devices_for_type('METAL')
for d in pref.devices:d.use=d.type=='METAL'
sc.cycles.device='GPU';rd.film_transparent=True
root=Path('月影/核对')
clay=bpy.data.materials.new('Clay');clay.use_nodes=True;m=clay.node_tree.nodes['Principled BSDF'];m.inputs['Base Color'].default_value=(.46,.46,.47,1);m.inputs['Roughness'].default_value=.69
for view in (['v0'] if v0 else ['gray','final']):
 bpy.context.view_layer.material_override=None if view=='final' else clay
 for ob in sc.objects:
  if ob.type=='CURVES':ob.hide_render=view=='gray'
  if v0 and 'Fine hair' in ob.users_collection[0].name:ob.hide_render=True
 sc.cycles.samples=14 if view=='final' else 6
 rd.resolution_x=rd.resolution_y=560;rd.resolution_percentage=100
 for name in ['front','profile','angle_extra','upper','oblique']:
  data=json.load(open(root/(name+'.json')))['free']
  f=np.asarray(data['matrix']);s=data['scale'];r,d=f[:,:3]@np.array([[1,0,0],[0,0,1],[0,-1,0]])/s
  z=np.cross(d,r);pivot=np.array([0,-.03,1.49875])
  side=int(round(s*213));cx=int(round(f[0,3]));cy=int(round(f[1,3]+s*1.3))
  x1,y1=cx-side//2,cy-side//2
  pivot+=.00125/s*((x1+side/2-.5-f[0,3])*r+(y1+side/2-.5-f[1,3])*d)
  ob=bpy.data.objects.new(name,bpy.data.cameras.new(name));sc.collection.objects.link(ob)
  ob.data.type='ORTHO';ob.data.ortho_scale=.00125*side/s
  ob.location=Vector(pivot+3*z);ob.rotation_euler=Matrix([r,-d,z]).transposed().to_euler()
  sc.camera=ob;rd.filepath=os.path.abspath('work/'+name+'_'+view+'.png')
  bpy.ops.render.render(write_still=True)
  json.dump(dict(crop=[x1,y1,x1+side,y1+side],size=560,matrix_world=[list(r) for r in ob.matrix_world],span=ob.data.ortho_scale),open('work/'+name+'_camera.json','w'))

import bpy,os,numpy as np,json,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/head.py').read(),{})
exec(open('work/hair.py').read(),{})
s=bpy.data.objects.get('Yue • Head')
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
surf=BVHTree.FromObject(s,dg)
def geoattr(array,n=3):
 p=np.empty((len(array),n),dtype='f')
 array.foreach_get('vector',p.ravel())
 return p
def root(o):
 d=o.evaluated_get(dg).data
 p=geoattr(d.attributes['position'].data)
 return p.reshape(len(d.curves),-1,3)[:,0]
g=bpy.data.collections['Strands'].objects[:]
arrs=[root(o) for o in g]
report={"scalp":s.name,"scalp_uv":s.data.uv_layers.active.name,"strands":{},"meshes":{}}
for o,a in zip(g,arrs):
 dist=[surf.find_nearest(Vector(c))[3] for c in a]
 p=geoattr(o.data.attributes['position'].data).reshape(len(a),-1,3)
 w=geoattr(o.data.attributes['root_weights'].data)
 v=np.array([c.co[:] for c in s.data.vertices])
 ids=np.zeros((3,len(w)),dtype='i')
 for i in range(3):o.data.attributes['scalp_vertex_'+str(i)].data.foreach_get('value',ids[i])
 pos=(v[ids.T]*w[:,:,None]).sum(axis=1)
 d=np.linalg.norm(pos-p[:,0],axis=-1)
 row=report["strands"][o.name]={"count":len(a),"knots":p.shape[1],"root_error_mm":float(1000*np.max(d)),"mean_surface_gap_mm":float(1000*np.mean(dist)),"max_surface_gap_mm":float(1000*np.max(dist))}
 print(o.name,row)
for o in bpy.data.collections['Hair • Bob'].objects:
 bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
 row=report['meshes'][o.name]={'verts':len(bm.verts),'faces':len(bm.faces),'nonmanifold':sum(1 for e in bm.edges if not e.is_manifold),'inconsistent':sum(1 for e in bm.edges if not e.is_contiguous),'volume_cm3':bm.calc_volume(signed=True)*1e6,'degenerate':sum(1 for f in bm.faces if f.calc_area()<1.e-15),'finite':all(np.all(np.isfinite(v.co)) for v in bm.verts)}
 bm.free()
 print(o.name,row)
# Perturb the disposable scene only, no writes to the user's Blender project.
s.shape_key_add(name='Basis');move=s.shape_key_add(name='Move')
for v in move.data:v.co.x+=.0005
move.value=1.
s.data.update();bpy.context.view_layer.update()
for o,a in zip(g,arrs):
 b=root(o)
 offset=np.linalg.norm((b-a)-[.0005,0,0],axis=-1)
 row=report['strands'][o.name];row['max_translation_error_mm']=float(np.max(offset)*1000)
 print(o.name,"attachment",np.percentile(offset*1000,[0,50,95,100]))
with open("work/hair_qa.json",'w') as f:json.dump(report,f,indent=2,ensure_ascii=False)

import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
import itertools, collections
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/uniform.py').read(),{})
dg=bpy.context.evaluated_depsgraph_get()
obs=sorted(bpy.context.scene.objects,key=lambda o:o.name)
tree={}
faces={}
xyz={}
for o in obs:
    e=o.evaluated_get(dg)
    m=e.data
    vs=[v.co.copy() for v in m.vertices]
    fs=[tuple(p.vertices) for p in m.polygons]
    tree[o]=BVHTree.FromPolygons(vs,fs)
    faces[o]=fs
    pts=np.array(vs)/.00125
    pts[:,2]=1305-pts[:,2]
    xyz[o]=pts
    bm=bmesh.new();bm.from_mesh(m)
    print(o.name,len(m.vertices),len(m.polygons),'boundaries',sum(not ed.is_manifold for ed in bm.edges),'flips',sum(not ed.is_contiguous for ed in bm.edges))
    bm.free()
print('Total polygons',sum(len(fs) for fs in faces.values()))
for o,t in itertools.combinations_with_replacement(obs,2):
    pairs=tree[o].overlap(tree[t])
    if o==t:pairs=[(a,b) for a,b in pairs if a<b and not set(faces[o][a])&set(faces[t][b])]
    if not pairs:continue
    pp=np.array([xyz[o][list(faces[o][a])].mean(axis=0) for a,b in pairs])
    print(o.name,t.name,len(pairs),'extent',np.round(pp.min(axis=0),1),'..',np.round(pp.max(axis=0),1))
for v in range(625,726,5):
    arr=xyz[next(o for o in obs if o.name.startswith('09'))]
    pts=arr[(abs(arr[:,2]-v)<6)&(abs(arr[:,1])<33)]
    if len(pts):print('SKIRT WIDTH',v,round(abs(pts[:,0]).max(),2))

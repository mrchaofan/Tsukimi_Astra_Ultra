import bpy, numpy as np,json
from pathlib import Path
dg=bpy.context.evaluated_depsgraph_get()
dg.update();sc=bpy.context.scene
ob=bpy.data.objects['Yue • Head'].evaluated_get(dg);m=ob.data
coords=np.array([v.co[:] for v in m.vertices])/[.00125,.00125,-.00125]+[0,872,1305]
m.calc_loop_triangles();tris=coords[np.asarray([tuple(f.vertices) for f in m.loop_triangles])]
def section(t):
 out=[];seg=tris[(np.min(tris[:,:,2],axis=1)<=t)&(np.max(tris[:,:,2],axis=1)>t)]
 for l in seg:
  points=[]
  for a,b in zip(l,l[[1,2,0]]):
   if (a[2]>t)!=(b[2]>t):points.append((a+(t-a[2])/(b[2]-a[2])*(b-a))[:2].round(4).tolist())
  if len(points)==2:out.append(points)
 return out
landmarks=json.load(open('work/landmarks.json'))
record={}
for s in ['','_r']:
 upper,lower=landmarks['upper'+s],landmarks['lower'+s]
 record['L' if not s else 'R']=dict(upper=coords[upper].tolist(),lower=coords[lower].tolist(),gap=float(coords[lower[6],2]-coords[upper[5],2]))
record['mouth']=coords[[3102,3101,3083,3082]].tolist()
record['chin']=coords[[3071,3070,3069]].tolist()
record['sections']={x:section(x) for x in [94,107,125,135,140,153,158,162,168,173]}
record['area']='face and neck mesh, design pixels / front u - 292, profile u, v, before attachment'
record['frame']=sc.frame_current
record['shape_keys']=[o.name for o in sc.objects if o.type=='MESH' and o.data.shape_keys]
record['cameras']={o.name:{'ortho_scale':o.data.ortho_scale,'matrix':[list(r) for r in o.matrix_world]} for o in sc.objects if o.type=='CAMERA'}
Path('月影/核对/截面.json').write_text(json.dumps(record,ensure_ascii=False))
print('lid aperture',record['L']['gap'],record['R']['gap'])

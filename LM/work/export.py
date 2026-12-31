import bpy,os,json,sys,numpy as np, mathutils, hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
scene=bpy.context.scene
def verify():
 dg=bpy.context.evaluated_depsgraph_get()
 manifest={};human=[];curves=[]
 for o in scene.objects:
  if o.type=='MESH':
   m=o.evaluated_get(dg).data;pts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',pts)
   assert np.isfinite(pts).all() and len(pts)>0
   assert not o.data.shape_keys
   p=pts.reshape((-1,3));x=np.column_stack((p,np.ones(len(p))))@np.array(o.matrix_world).T
   human.append(x[:,:3]);manifest[o.name]=[len(p),len(m.polygons),hashlib.sha256(pts.tobytes()).hexdigest()]
  if o.type=='CURVES':
   h=o.data;co=np.empty(len(h.points)*3,dtype=np.float32);h.attributes['position'].data.foreach_get('vector',co)
   assert np.isfinite(co).all()
   curves.append(dict(name=o.name,curves=len(h.curves),points=len(h.points),surface=h.surface.name if h.surface else None,hash=hashlib.sha256(co.tobytes()).hexdigest()))
 p=np.vstack(human)
 head=bpy.data.objects['Yue • Head'].evaluated_get(dg)
 m=head.data; pts=np.array([(head.matrix_world@v.co)[:] for v in m.vertices])/[.00125,.00125,-.00125]+[0,872,1305]
 lmk=json.load(open('work/landmarks.json'));lm=pts[lmk['indices']]
 delta=lm-np.array(lmk['targets']);mask=lm[:,2]<187
 print('Verification',len(manifest),len(curves),'minmax',p.min(0),p.max(0))
 print('Landmark RMS',np.sqrt(np.mean(np.sum(delta[mask]**2,axis=1))),'max',np.linalg.norm(delta[mask],axis=1).max())
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromObject(head.original,dg);overlaps=tree.overlap(tree)
 print('Self contacts',len(overlaps),overlaps[:3])
 vis=[]
 for name in ['01  |  Pullover','01  |  Sailor collar']:
  ob=bpy.data.objects.get(name)
  if ob:vis.append((name,len(tree.overlap(BVHTree.FromObject(ob,dg)))))
 print('Head v uniform',vis)
 return dict(version=bpy.app.version_string,frame=scene.frame_current,mesh=manifest,hair=curves,minimum=p.min(0).tolist(),maximum=p.max(0).tolist(),head_overlap_count=len(overlaps),head_contacts=vis,landmarks=lm.tolist(),errors=delta.tolist())
stats=verify()
if os.getenv('EVAL'):
 json.dump(stats,open(os.getenv('EVAL'),'w'),ensure_ascii=False,indent=1)
if os.getenv('GLB'):
 bpy.ops.object.select_all(action='DESELECT')
 for o in scene.objects:
  if o.type in ['MESH','CURVE'] and not o.hide_render:
   o.hide_set(False);o.select_set(True)
   o['Part']=o.users_collection[0].name
 bpy.ops.export_scene.gltf(filepath=os.path.abspath(os.getenv('GLB')),use_selection=True,export_format='GLB',export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='MATERIAL',export_all_vertex_colors=False,export_yup=True)

"""Read-only GLB transfer check. Run in Blender background, --factory-startup.
GLB selects the file. EVAL optionally selects the source evaluation JSON.
GLBCHECK optionally changes the destination of this report.
"""
import bpy, os, json, math, struct, hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
path=Path(os.environ['GLB']).resolve() if os.getenv('GLB') else root/'test2.glb'
reportpath=Path(os.environ['GLBCHECK']).resolve() if os.getenv('GLBCHECK') else root/'glbcheck.json'
if os.getenv('EVAL'):
    src=Path(os.environ['EVAL']).resolve()
elif path.name=='test2.glb':
    src=root/'ev2.json'
else:
    src=path.parent/'核对'/'重开记录.json'
report={'file':path.name,'blender':bpy.app.version_string,'units':'metres','space':'Blender world (+Z up)','checks':{}}
def check(k,v):
    report['checks'][k]=bool(v)
def ls(a):return np.round(np.asarray(a,dtype=float),9).tolist()
raw=path.read_bytes()
report['sha256']=hashlib.sha256(raw).hexdigest()
report['length_bytes']=len(raw)
tag,ver,declared_size,chunk,typ=struct.unpack_from('<4sIII4s',raw,0)
check('glb2_header',tag==b'glTF' and ver==2 and declared_size==len(raw) and typ==b'JSON')
doc=json.loads(raw[20:20+chunk]);blen,btype=struct.unpack_from('<I4s',raw,20+chunk)
boff=28+chunk
check('bin_chunk',btype==b'BIN\0' and boff+blen==len(raw))
def acc(i):
    ac=doc['accessors'][i];bv=doc['bufferViews'][ac['bufferView']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[ac['type']]
    dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']])
    start=boff+bv.get('byteOffset',0)+ac.get('byteOffset',0)
    a=np.ndarray((ac['count'],n),dt,buffer=raw,offset=start,strides=(bv.get('byteStride',n*dt.itemsize),dt.itemsize))
    if ac.get('normalized') and a.dtype.kind=='u':return a.astype('f8')/np.iinfo(a.dtype).max
    return a
uris=[v['uri'] for group in ('buffers','images') for v in doc.get(group,[]) if 'uri' in v and not v['uri'].startswith('data:')]
check('self_contained',not uris)
names={n['name']:doc['meshes'][n['mesh']]['primitives'] for n in doc['nodes'] if 'mesh' in n}
prims=[p for group in names.values() for p in group]
mats={m['name'] for m in doc['materials']}
ntri=sum(len(acc(p['indices']))//3 for p in prims)
nverts=sum(len(acc(p['attributes']['POSITION'])) for p in prims)
check('triangle_primitives',all(p.get('mode',4)==4 and len(acc(p['indices']))%3==0 for p in prims))
check('all_indices_in_range',all(acc(p['indices']).max()<len(acc(p['attributes']['POSITION'])) for p in prims))
check('finite_geometry_and_attributes',all(np.isfinite(acc(i)).all() for p in prims for i in p['attributes'].values()))
bad_triangles={};worst_normal_error=0.
for node,group in names.items():
    for p in group:
        vertices=acc(p['attributes']['POSITION']).astype(np.float64)
        tri=vertices[acc(p['indices']).reshape(-1,3)]
        areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
        count=int((areas==0).sum())
        if count:bad_triangles[node]=bad_triangles.get(node,0)+count
        normals=acc(p['attributes']['NORMAL'])
        worst_normal_error=max(worst_normal_error,float(np.abs(np.linalg.norm(normals,axis=1)-1).max()))
report['precision']={'zero_area_triangles_by_mesh':bad_triangles,'worst_unit_normal_error':worst_normal_error}
check('nonzero_triangle_areas',not bad_triangles)
check('unit_normals',worst_normal_error<1.e-4)
report['container']={'meshes':len(doc['meshes']),'mesh_nodes':len(names),'primitives':len(prims),'materials':len(mats),'position_count':nverts,'triangles':ntri,'external_uris':uris,'images':len(doc.get('images',[])), 'extensions':doc.get('extensionsUsed',[]),'required':doc.get('extensionsRequired',[]),'animations':len(doc.get('animations',[])),'skins':len(doc.get('skins',[]))}
# Fresh scene with no objects, no inherited materials, and no mesh merging.
bpy.ops.wm.read_factory_settings(use_empty=True)
status=bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
bpy.context.view_layer.update()
check('blender_import','FINISHED' in status)
obs={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
mt={m.name for o in obs.values() for m in o.data.materials if m}
tc=sum(len(o.data.polygons) for o in obs.values())
vc=sum(len(o.data.vertices) for o in obs.values())
check('mesh_name_set',names.keys()==obs.keys())
check('material_name_set',mats==mt)
check('triangles_preserved',ntri==tc)
check('all_meshes_have_materials',all(len(o.data.materials)>0 and all(o.data.materials) for o in obs.values()))
pos={};delta=[]; counts=[]
for key,ob in obs.items():
    vs=np.empty((len(ob.data.vertices),3),np.float32);ob.data.vertices.foreach_get('co',vs.ravel())
    transform=np.asarray(ob.matrix_world,dtype=np.float64)
    pos[key]=p=vs@transform[:3,:3].T+transform[:3,3]
    q=np.concatenate([acc(prim['attributes']['POSITION']) for prim in names[key]])
    # This asset uses unparented, identity-transformed mesh nodes. glTF is Y-up.
    q=q[:,[0,2,1]]*[1,-1,1]
    e=float(max(abs(p.min(0)-q.min(0)).max(),abs(p.max(0)-q.max(0)).max()))
    delta.append((e,key))
    if len(q)!=len(p):counts.append(key)
check('per_mesh_bounds_1um',max(delta)[0]<1e-6)
check('vertex_counts_by_mesh',not counts)
points=np.concatenate(list(pos.values()))
mn,mx=points.min(0),points.max(0)
report['import']={'meshes':len(obs),'materials_in_use':len(mt),'vertices':vc,'triangles':tc,'bounds_min':ls(mn),'bounds_max':ls(mx),'size_xyz':ls(mx-mn),'mesh_count_changes':counts,'largest_mesh_bounds_difference_m':max(delta)[0],'missing_materials':sorted(mats-mt),'missing_meshes':sorted(names.keys()-obs.keys())}
if src.is_file():
    ev=json.loads(src.read_text())
    if all(k in ev for k in ('minimum','maximum','mesh')):
        e0=np.array(ev['minimum']);e1=np.array(ev['maximum'])
        diff=float(max(abs(e0-mn).max(),abs(e1-mx).max()))
        check('from_source_size_1um',diff<1.e-6)
        check('from_source_mesh_name_set',ev['mesh'].keys()==obs.keys())
        report['source']={'record':src.name,'mesh_count':len(ev['mesh']),'size_xyz':ls(e1-e0),'max_bounds_difference_m':diff,'mesh_vertices_before_export':sum(v[0] for v in ev['mesh'].values()),'source_polygons':sum(v[1] for v in ev['mesh'].values()),'omitted_native_hair_curve_objects':len(ev.get('hair',[])),'omitted_native_hair_strands':sum(h.get('curves',0) for h in ev.get('hair',[]))}
def keywith(s):return next(k for k in obs if s in k)
def centre(s):
    p=pos[keywith(s)];return .5*(p.min(0)+p.max(0))
def size(s):return ls(np.ptp(pos[keywith(s)],axis=0))
def wired_color(o):
    linked=[]
    for m in o.data.materials:
        queue=[n.inputs['Base Color'] for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        seen=set()
        while queue:
            for l in queue.pop().links:
                n=l.from_node
                if n in seen: continue
                seen.add(n)
                if n.type in ('VERTEX_COLOR','ATTRIBUTE'):
                    linked.append(getattr(n,'layer_name',getattr(n,'attribute_name','')))
                queue.extend(n.inputs)
    return linked
colors={}
for tag in ('• Head','Iris.L','Iris.R'):
    key=keywith(tag);o=obs[key]
    layers=o.data.color_attributes
    ids=[p['attributes']['COLOR_0'] for p in names[key] if 'COLOR_0' in p['attributes']]
    check('tint_presence_'+tag,len(layers)>0 and bool(ids))
    if not layers or not ids:continue
    attr=layers.active_color or layers[0]
    rgba=np.empty((len(attr.data),4),'f4');attr.data.foreach_get('color',rgba.ravel())
    rgb=rgba[:,:3]
    wire=np.concatenate([acc(i)[:,:3] for i in ids])
    if attr.domain=='CORNER':
        wire=np.vstack([acc(p['attributes']['COLOR_0'])[acc(p['indices']).ravel(),:3] for p in names[key]])
    links=wired_color(o)
    matched=attr.name in links or ('' in links and attr==layers.active_color)
    check('tint_shader_link_'+tag,matched)
    check('tint_nonuniform_'+tag,rgb.std(axis=0).max()>.005)
    check('tint_finite_'+tag,np.isfinite(rgb).all())
    err=srgb_units=None
    if len(rgb)==len(wire):
        err=float(np.abs(rgb-wire).max())
        # Blender imports to BYTE_COLOR in its default configuration. Quantisation
        # occurs in sRGB even though glTF stores linear floats. A one-code limit
        # accounts for rounding and tiny transform errors. Validate the glTF range
        # separately so clipping can never hide negative/out-of-range colors.
        def to_srgb(v):
            v=np.clip(v.astype(np.float64),0,1)
            return np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
        srgb_units=float(np.abs(to_srgb(rgb)-to_srgb(wire)).max()*255)
    check('tint_data_preserved_'+tag,err is not None and (srgb_units<=1.001 if attr.data_type=='BYTE_COLOR' else err<1.e-5))
    check('gltf_color_range_'+tag,wire.min()>=0 and wire.max()<=1)
    colors[key]={'layer':attr.name,'domain':attr.domain,'type':attr.data_type,'samples':len(rgb),'layers_connected_to_base_color':links,'rgb_linear_min':ls(rgb.min(0)),'rgb_linear_max':ls(rgb.max(0)),'alpha_min':float(rgba[:,3].min()),'max_rgb_difference':err,'wire_rgb_linear_min':ls(wire.min(0)),'wire_rgb_linear_max':ls(wire.max(0)),'out_of_range_vertices':sum(int(np.any((acc(i)<0)|(acc(i)>1),axis=1).sum()) for i in ids),'max_srgb8_units_after_clip':srgb_units}
report['tints']=colors
report['critical_dimensions_xyz']={s:size(s) for s in ['• Head','Iris.R','Iris.L','Pullover','Knife-pleat skirt','Hand | relaxed.R','Sole | forepart.R','Sole | forepart.L']}
eyes=(centre('Iris.R')+centre('Iris.L'))*.5
head=centre('• Head')
moon=centre('Embroidered crescent')
keeper=centre('Silk keeper')
heels=np.mean([centre('Sole | heel cap.'+d) for d in 'LR'],axis=0)
# Use both physical toe tips so the two toe-out angles cancel.
toes=[]
for d in 'LR':
    p=pos[keywith('Sole | forepart.'+d)]
    toe=p[p[:,1]>p[:,1].max()-.004].mean(0)
    toes.append(toe)
    check('toe_ahead_of_heel_'+d,toe[1]-centre('Sole | heel cap.'+d)[1]>.12)
toes=np.mean(toes,axis=0)
def angle(a,b):
    a,b=a[:2],b[:2]
    return float(np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
af=angle(eyes-head,toes-heels)
ab=angle(eyes-head,keeper-moon)
check('eyes_negative_y_from_head',eyes[1]<head[1]-.04)
check('scarf_positive_y_crescent_negative_y',keeper[1]>.05 and moon[1]<-.05)
check('face_opposes_shoes_in_xy',af>170.)
check('face_opposes_torso_in_xy',ab>170.)
report['orientation']={'method':'Horizontal anatomical proxies measured from re-imported vertices, no rig angles. Face = head bounds centre to paired eye centres. Torso = collar crescent to scarf keeper. Shoes = paired heel centres to paired toe tips.','head_center':ls(head),'eye_midpoint':ls(eyes),'crescent_center':ls(moon),'scarf_keeper_center':ls(keeper),'heel_midpoint':ls(heels),'toe_midpoint':ls(toes),'angle_face_to_torso_degrees':round(ab,4),'angle_face_to_shoes_degrees':round(af,4)}
report['transfer_notes']=['The GLB is a static triangle asset. Vertex counts can increase at UV seams, hard normals and material splits.','Color-aware renderers must apply COLOR_0 to the face and eyes.','Native Blender hair-curve editing, procedural bump maps and the Cycles skin shader are specific to the blend. The GLB uses the exported hair geometry and PBR materials.']
report['failed']=[k for k,v in report['checks'].items() if not v]
report['ok']=not report['failed']
reportpath.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('GLB check',reportpath,report['ok'],report['failed'])

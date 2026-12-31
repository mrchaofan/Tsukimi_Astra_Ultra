import bpy, numpy as np,json
with bpy.data.libraries.load('work/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend') as (a,b):
 print(a.objects)
 b.objects=['GEO-head_animation_realistic']
o=b.objects[0];bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
print(o.matrix_world,o.modifiers[:],o.data.uv_layers.keys())
vs=np.array([v.co[:] for v in o.data.vertices]);print(vs.min(0),vs.max(0))
polys=[list(f.vertices) for f in o.data.polygons]
json.dump(polys,open('work/f.json','w'))
np.save('work/v.npy',vs)

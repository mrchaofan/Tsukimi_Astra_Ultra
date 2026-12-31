import os, sys, json, bpy, numpy as np, math
from mathutils import Vector,Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='月影   •   Backward'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;sc.frame_set(1)
sc['Notes']='反身是角色设定。正视图可同时看到脸、背领月牙与鞋跟。身体、红领巾及鞋尖面向 +Y。'
sc['Scale']='参考无标尺。每 800 个工作像素按 1 m 处理。'
bpy.context.preferences.filepaths.save_version=0
def add(part):
 exec(compile(open('work/'+part+'.py').read(),part,'exec'),{})
 print('Loaded',part,flush=True)
add('head')
if os.getenv('V0'):
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/steps/V0.blend'),compress=True)
add('hair');add('uniform');add('limbs')
exec(open('work/stage.py').read())
c0=cam('01   •   正面  /  Face',0,1000,2100,1.733,(0,0,.809))
c1=cam('02   •   侧面  /  Profile',90,1000,2100,1.733,(0,0,.809))
c2=cam('03   •   背面  /  Scarf',180,1000,2100,1.733,(0,0,.809))
c3=cam('04   •   斜侧  /  Three quarters',42,1000,2100,1.733,(0,0,.809))
c4=cam('05   •   近景  /  Portrait',11,1350,1680,.50,(0,-.042,1.407),2)
c5=cam('06   •   头部  /  Orthographic',0,1100,1100,.272,(0,-.042,1.495))
c6=cam('07   •   头部侧面  /  Orthographic',90,1100,1100,.272,(0,-.042,1.495))
c7=cam('08   •   头部高位  /  Oblique',45,1100,1100,.272,(0,-.041,1.495),25)
c8=cam('09   •   头部斜面  /  Oblique',45,1100,1100,.272,(0,-.041,1.495))
activate(c0)
sc.cycles.samples=40
for o in studio.objects:o.hide_set(True)
for o in sc.objects:o.select_set(False)
bpy.context.view_layer.objects.active=None
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.overlay.show_overlays=False;s.clip_start=.005;s.clip_end=500
  sh=s.shading;sh.type='SOLID';sh.light='STUDIO';sh.color_type='MATERIAL';sh.studio_light='paint.sl';sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.15;sh.cavity_valley_factor=1.25;sh.show_specular_highlight=True
  r=s.region_3d;r.view_rotation=Quaternion((1,0,0),math.radians(90));r.view_location=Vector((0,0,.81));r.view_distance=1.55;r.view_perspective='ORTHO'
bpy.context.view_layer.update()
assert not any(o.type=='MESH' and o.data.shape_keys for o in sc.objects)
if os.getenv('SAVE'):
 name=os.path.abspath(os.getenv('SAVE'))
 bpy.ops.wm.save_as_mainfile(filepath=name,compress=True)
if os.getenv('DRAFT'):
 for i,c in enumerate([c0,c1,c2,c3]):
  c['Resolution']=[512,1075]
  render(c,f'work/body{i}.png',6)

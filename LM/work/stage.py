import bpy,math,os,numpy as np
from mathutils import Vector
from math import sin,cos,pi
sc=bpy.context.scene;rd=sc.render
sc.world=bpy.data.worlds.new('Studio   /   Pearl');sc.world.use_nodes=True;wh=sc.world.node_tree.nodes['Background'];wh.inputs[0].default_value=(.72,.76,.84,1);wh.inputs[1].default_value=.235
studio=bpy.data.collections.new('STUDIO  /  灯光与镜头');sc.collection.children.link(studio)
def light(name,p,w,size,c,aim=(0,0,1.1)):
 d=bpy.data.lights.new(name,'AREA');d.shape='DISK';d.energy=w;d.size=size;d.color=c;o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=p;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
light('01  •  Softbox',(-1.18,-1.56,2.55),63,1.3,(1,.93,.865))
light('02  •  Window',(1.35,-1.08,1.95),31,1.65,(.885,.94,1))
light('03  •  Rim',(-.53,1.75,2.6),81,1.34,(.91,.92,1))
light('04  •  Bounce',(1.85,1.62,1.15),42,1.67,(1,.895,.849))
light('05  •  Catchlight',(.31,-1.11,1.77),5,.27,(1,1,1),(0,-.1,1.5))
light('06  •  Low fill',(-.32,-1.34,.36),17,1.2,(1,.96,.89),(0,0,.59))
def cam(name,angle,w,h,span,target=(0,0,.81),tilt=0):
 a=math.radians(angle);t=math.radians(tilt)
 d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=span
 o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=Vector(target)+Vector((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*4
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o['Resolution']=[w,h];return o
def activate(o):
 sc.camera=o;rd.resolution_x,rd.resolution_y=o['Resolution'];rd.resolution_percentage=100
rd.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.025
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.74
rd.film_transparent=True;rd.image_settings.file_format='PNG';rd.image_settings.color_mode='RGBA'
rd.image_settings.color_depth='8'
def gpu():
 try:
  p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices_for_type('METAL')
  for d in p.devices:d.use=d.type=='METAL'
  sc.cycles.device='GPU'
 except Exception as e:print(e)
if os.getenv('CPU')!='1':gpu()
def render(c,path,samp=8):
 activate(c);sc.cycles.samples=samp;rd.filepath=os.path.abspath(path);bpy.ops.render.render(write_still=True)

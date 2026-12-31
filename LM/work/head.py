import bpy, os, numpy as np, math, json, random, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,sqrt,exp,pi
random.seed(67)
scene=bpy.context.scene
def group(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
face=group('01   •   面部  /  Portrait')
eyes=group('02   •   双眼  /  Gaze')
detail=group('03   •   眉睫  /  Fine hair')
O=np.array([0,872,1305]); S=np.array([.00125,.00125,-.00125])
def pos(q):return (np.asarray(q)-O)*S
def rgb(col):
 return np.clip(((np.array(bytes_to_tuple(col))/255+.055)/1.055)**2.4,0,1)
def bytes_to_tuple(s):return tuple(bytes.fromhex(s)) if isinstance(s,str) else s
def mat(name,col,rough=.48,spec=.3,attr=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb(col),1);m.roughness=rough
 n=m.node_tree.nodes;p=n['Principled BSDF'];l=m.node_tree.links.new
 p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec
 if attr:
  a=n.new('ShaderNodeVertexColor');a.layer_name='Tint';a.location=(-450,240);l(a.outputs[0],p.inputs['Base Color'])
 return m
def colors(o,arr):
 mm=o.data;a=mm.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.column_stack((np.clip(arr,0,1),np.ones(len(arr)))).astype('f').ravel());mm.color_attributes.active_color=a
def geo(name,co,poly,material,collection):
 mm=bpy.data.meshes.new(name);mm.from_pydata(pos(co).tolist(),[],poly);mm.update()
 o=bpy.data.objects.new(name,mm);collection.objects.link(o);mm.materials.append(material)
 mm.polygons.foreach_set('use_smooth',np.ones(len(mm.polygons),dtype=bool))
 return o
def skinmat():
 m=mat('陶色  •  Porcelain','edc4b2',.49,.325,True);n=m.node_tree.nodes;p=n['Principled BSDF'];l=m.node_tree.links.new
 p.inputs['Subsurface Weight'].default_value=.083;p.inputs['Subsurface Radius'].default_value=(1,.42,.28);p.inputs['Subsurface Scale'].default_value=.0025
 uv=n.new('ShaderNodeTexCoord');uv.location=(-960,-190)
 ns=n.new('ShaderNodeTexNoise');ns.location=(-730,-150);ns.inputs['Scale'].default_value=2480;ns.inputs['Detail'].default_value=2;l(uv.outputs['Object'],ns.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.location=(-300,-110);b.inputs['Strength'].default_value=.13;b.inputs['Distance'].default_value=.000108;l(ns.outputs['Fac'],b.inputs['Height']);l(b.outputs[0],p.inputs['Normal'])
 return m
def paint(points):
 a,y,z=points.T;x=abs(a)
 col=np.tile(rgb('edc4b2'),(len(points),1))
 def mix(c,w):
  w=np.clip(w,0,1)[:,None];col[:]=col*(1-w)+rgb(c)*w
 def g(u,d,r,s):return np.exp(-((x-u)/r)**2-((z-d)/s)**2)*np.clip((828-y)/30,0,1)
 mix('e29383',.51*g(34,127,16,12)+.21*g(4,134,12,7))
 mix('d99583',.28*g(11,136,6,10))
 mix('c36a59',.33*np.clip((x-51)/9,0,1)*np.clip((y-824)/8,0,1))
 mix('a36458',.53*g(24,109,18,10)+.16*g(15,109,10,14))
 mix('8f4843',.53*g(25,102.4,16,5.75))
 mix('783d3f',.43*g(23,110,13,3.8))
 mix('512e28',.58*g(26,94,15,2.8))
 mix('975549',.39*g(18,100,9.7,4.4)+.25*g(23,113.8,13.8,2.2))
 mix('8f524d',.58*g(9,140,4.7,2.1))
 mix('db927d',.23*g(13,107,5,18))
 mix('895043',.16*g(4,166,8,2.6)+.3*g(16,158,3,1.6))
 mix('5a3329',.89*g(7,140.3,3.2,1.1)*np.clip((y-766)/4,0,1))
 t=np.clip(x/16.9,0,1)
 middle=157.85-.55*np.exp(-((x-6)/4)**2)
 top=middle-(5.3+1.45*np.exp(-((x-3.8)/2.7)**2))*(1-t**1.65)
 bottom=middle+7.1*(1-t**2.05)
 w=np.clip((np.minimum(z-top,bottom-z)+1.35)/2.4,0,1)*np.clip((17.6-x)/2.4,0,1)*np.clip((788-y)/5,0,1)
 mix('bd6866',w*.90);mix('994c49',w*.51*np.clip(middle-z+.4,0,1));mix('ea9e91',w*g(4,161.9,9,1.7)*.52)
 mix('592023',.79*np.exp(-((z-middle)/.83)**2)*np.clip((17.7-x)/3.6,0,1)*np.clip((788-y)/5,0,1))
 mix('522a27',.97*np.clip((y-771)/6,0,1)*g(0,157,10,7))
 return col
with bpy.data.libraries.load('work/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend') as (src,dst):dst.objects=['GEO-head_animation_realistic']
o=dst.objects[0];o.name='Yue • Head';o.modifiers.clear();o.parent=None;o.matrix_world=Matrix.Identity(4);face.objects.link(o)
q=np.load('work/fitted.npy');o.data.vertices.foreach_set('co',pos(q).astype('f').ravel());o.data.update();o.data.materials.clear()
o.data.materials.append(skinmat());o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool));o['Source']='Blender Studio • Human Base Meshes 1.4.1 • CC0 • Head (Animation) – Realistic';o['Pose']='面向 –Y。躯干朝 +Y。'
bpy.context.view_layer.objects.active=o
def sub(o,level):
 m=o.modifiers.new('细分  •  Surface','SUBSURF');m.levels=level;m.render_levels=level;m.uv_smooth='NONE';return m
# Refine the paint domain, preserve shared continuous face and neck
bpy.ops.object.modifier_apply(modifier=sub(o,1).name)
pts=np.array([u.co[:] for u in o.data.vertices])/S+O
colors(o,paint(pts));sub(o,1)
bpy.context.view_layer.update()
tree=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def depth(x,z):
 hit=tree.ray_cast(pos((x,724,z)),(0,1,0))[0]
 return hit.y/.00125+872 if hit else 785
sclera=mat('茶墨  •  Iris & sclera','e3d5cc',.18,.38,True)
def eye(s):
 # cornea and limbal ring with radial iris striae
 fc=[];vc=[];cc=[];N=128;r=13.5
 rr=[.25,1.2,2.3,2.51,2.65,2.81,3,3.35,3.65,4.1,4.4,4.72,4.99,5.15,5.32,5.46,5.63,5.85,6.3,7.5,8.5,9.5,10,10.5,11,11.5,12,12.5,12.9,13.2,13.4,13.48,13.5]
 angles=[math.asin(rad/r) for rad in rr]+list(np.linspace(pi/2+.065,pi-.021,19))
 for i,t in enumerate(angles):
  h=r*sin(t)
  for j in range(N):
   ang=2*pi*j/N
   dx=h*cos(ang);dz=h*sin(ang)
   x=s*(23.56+dx+.13*max(0,1-h/9))
   z=106.75+dz
   y=792.72-r*cos(t)-.79*max(0,1-(h/5.6)**2)**2
   vc.append((x,y,z)); u=i*N+j; k=i*N+(j+1)%N
   if i:fc.append((u-N,k-N,k,u) if s<0 else (u,k,k-N,u-N))
   if h<=2.5:c=rgb('0d0b11')
   elif h<5.48:
    fl=.54+.22*sin(ang*47+sin(h*2+ang))+.12*cos(ang*28+h)+.17*sin(ang*19)+.11*random.random()
    weight=fl*(.62+.38*sin(ang))*(min(1,max(0,(5.21-h)/.58),max(0,(h-2.5)/.62)))
    c=rgb('231a20')+weight*rgb('654536')
   else:
    base=rgb('d8c9c0');c=base*(1-.45*min(1,max(0,(h-6)/7))-.39*max(0,-dz/5)-.18*min(1,(abs(dx)/8)**2)) + rgb('a95c51')*max(0,(h-7)/8)
   cc.append(c)
 # Polar caps, one explicit fan per pole for reliable triangulation
 end=(len(angles)-1)*N
 for start,cy in [(0,792.72-r-.79),(end,792.72+r)]:
  center=len(vc);cc.append(cc[start])
  vc.append((s*23.69,cy,106.75))
  for j in range(N):fc.append((center,start+j,start+(j+1)%N))
 eye=geo('左眼  •  Iris.L' if s>0 else '右眼  •  Iris.R',vc,fc,sclera,eyes)
 bm=bmesh.new();bm.from_mesh(eye.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(eye.data);bm.free();colors(eye,cc)
for s in (-1,1):eye(s)
# Tapered three-dimensional fibers on the brow ridge and the lid margin
def fabric(name,paths,material,sidecount=4):
 vertices=[];polys=[]
 for path,rad in paths:
  path=np.asarray(path);a=len(vertices);tan=np.gradient(path,axis=0)
  tan/=np.maximum(.00001,np.linalg.norm(tan,axis=1,keepdims=True))
  axis=np.cross(tan,[0,1,.001]);axis/=np.maximum(.00001,np.linalg.norm(axis,axis=1,keepdims=True))
  axis2=np.cross(axis,tan)
  for h in range(len(path)):
   for k in range(sidecount):
    theta=2*pi*k/sidecount
    vertices.append(path[h]+rad[h]*(cos(theta)*axis[h]+sin(theta)*axis2[h]))
    if h:
     j=a+h*sidecount+k;l=a+h*sidecount+(k+1)%sidecount
     polys.append((j-sidecount,l-sidecount,l,j))
  polys.append(tuple(a+i for i in range(sidecount-1,-1,-1)))
  polys.append(tuple(len(vertices)-sidecount+i for i in range(sidecount)))
 ob=geo(name,vertices,polys,material,detail)
 return ob
rng=random.Random(376);u=rng.uniform
browmat=mat('眉  •  Sepia','3a2827',.6,.16);kohl=mat('睫  •  Carbon','221c21',.5,.23);edge=mat('眼线  •  Kohl','382124',.54,.19)
fold=mat('睑褶  •  Burnt sienna','965e51',.64,.12)
def brow(x):
 return 95.4-3.55*math.sin(min(1.1,(x-10)/33)*2.77)+2*max(0,(x-37)/6)**1.5
for s,tag in [(-1,'R'),(1,'L')]:
 ps=[]
 for i in range(340):
  x0=u(10.6,39.7);f=(x0-10.6)/29.1
  wid=(1-f**2)**.7
  z0=brow(x0)+u(-1.4,1.7)*wid
  length=u(2,5.2)*min(1,.34+f*5)
  dy=u(-1.7,-1.0)*(1-f)**1.7+u(-.7,.7)
  pts=[];rd=[]
  for t in [0,.25,.57,.82,1.]:
   x=x0+t*length;z=z0+brow(x)-brow(x0)+t*dy-.26*math.sin(t*pi)
   pts.append((s*x,depth(s*x,z)-.015-.09*sin(pi*t),z))
   rd.append((.062+.03*wid)*(.53+.5*math.sin(t*pi))*(1-.95*t**3))
  ps.append((pts,rd))
 fabric('眉  •  Brow.'+tag,ps,browmat)
 data=json.load(open('work/guide.json'))
 table={i:pt for i,pt in zip(data['indices'],data['targets'])}
 for which in ['upper','lower']:
  isup=which=='upper'
  arr=np.array([table[i] for i in data[which]])
  a=arr[:,0]
  def lid(x):
   z=np.interp(x,a,arr[:,2]);y=np.interp(x,a,arr[:,1]);return y,z
  ps=[]
  pts=[];rs=[]
  for x in np.linspace(12.86,36.18,53):
   t=(x-12.6)/23.65;y,z=lid(x)
   r=(.15+.66*t+.28*math.sin(t*pi))*(min(1,t*6))*(1-.83*t**15)
   if not isup:r*=.28
   z+=(-.24 if isup else 0);zz=z+(-.73 if isup else .58)
   yf=depth(s*x,zz)
   y=min(y,yf+.04)
   pts.append((s*x,y-.005,z));rs.append(r)
  fabric(('上睑  •  Liner.' if isup else '下睑  •  Waterline.')+tag,[(pts,rs)],edge,8)
  if isup:
   pts2=[];rs2=[]
   for t in np.linspace(0.01,0.99,41):
    xp=14.4+23*t
    _,zp=lid(xp-.96)
    zp-=2.7+1.1*sin(t*pi)
    yp=depth(s*xp,zp)
    pts2.append((s*xp,yp+.02,zp));rs2.append(.17*sin(t*pi)**.65)
   fabric('眼褶  •  Fold.'+tag,[(pts2,rs2)],fold,6)
  for j in range(102 if isup else 49):
   t=(j+u(.05,.95))/(102 if isup else 49)
   x=14.0+22.01*t; y,z=lid(x)
   z+=(-.36 if isup else .16)
   y=min(y,depth(s*x,z+(-.56 if isup else .57))+.04)
   length=(u(3.5,5.5) if isup else u(1.5,3.2))*min(1,.22+2.0*t)*(1-.52*t**12)
   outward=u(-.34,-.14)+1.02*t
   rr=u(.082,.14) if isup else u(.043,.079)
   pts=[];rs=[]
   for ft in [0,.22,.44,.66,.84,1]:
    pts.append((s*(x+length*outward*ft),y+.10-length*(.85*ft-.21*ft**3),z+length*((-.08*ft-.44*ft**2) if isup else (.64*ft+.10*ft**2))*(1-.66*t**3)))
    rs.append(rr*(1-.958*ft**1.2))
   ps.append((pts,rs))
  fabric(('上睫  •  Lash.' if isup else '下睫  •  Lash.')+tag,ps,kohl if isup else browmat)

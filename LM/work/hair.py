"""Quiet night. Centre-part lob, wispy fringe, double hairslides.
    Camera axis -Y. Curves are normalized Catmull-Rom sculpt guides in
    front/profile reference-pixel space, converted once to SI on write.
"""
import bpy, math, numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
rand=np.random.default_rng(253408)
PI=math.pi
seq=lambda n:np.linspace(0.,1.,n)
offset=np.array([0.,872.,1305.])
scl=np.array([.00125,.00125,-.00125])
world=lambda a:(a-offset)*scl
pixel=lambda a:a/scl+offset
norm=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-10)
def collection(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
body=collection("Hair • Bob")
groom=collection("Strands")
def mat(n,c,rough,spec=.26,metal=0.,aniso=0.,fibers=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);m.roughness=rough;m.metallic=metal
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    p=nodes['Principled BSDF']
    for k,v in [('Base Color',(*c,1)),('Roughness',rough),('Specular IOR Level',spec),('Metallic',metal),('Anisotropic',aniso)]:p.inputs[k].default_value=v
    if fibers:
        tex=nodes.new('ShaderNodeTexCoord');tex.location=(-1080,-180)
        v=nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(2.,133.,1.);v.location=(-860,-180)
        link(tex.outputs['UV'],v.inputs[0])
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-680,-180)
        noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=2.4;noise.inputs['Roughness'].default_value=.58
        link(v.outputs[0],noise.inputs['Vector'])
        bump=nodes.new('ShaderNodeBump');bump.location=(-390,-190);bump.inputs['Strength'].default_value=.44;bump.inputs['Distance'].default_value=.000069
        link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
        tg=nodes.new('ShaderNodeTangent');tg.direction_type='UV_MAP';tg.uv_map='Fiber';tg.location=(-420,-470)
        link(tg.outputs['Tangent'],p.inputs['Tangent']);p.inputs['Anisotropic Rotation'].default_value=.25
    return m
mats=[mat('墨 • '+name,np.array([.0115,.0101,.0116])*q,r-.017,s*1.34,0.,.65,True) for name,q,r,s in [('Velvet',.74,.46,.18),('Deep',1.,.455,.203),('Gloss',1.21,.44,.22),('Smoke',1.44,.46,.236)]]
wisps=[mat('Silk • '+name,np.array([.012,.0103,.0117])*q,r-.027,s*1.27) for name,q,r,s in [('Raven',.75,.48,.21),('Graphite',1.18,.47,.225),('Heather',1.60,.455,.24)]]
fiber_mats=[]
for name,q,r in [('Raven',.80,.36),('Graphite',1.15,.38),('Heather',1.8,.395)]:
    c=np.array([.0128,.0105,.0115])*q
    m=bpy.data.materials.new('毛流 • '+name);m.use_nodes=True;m.diffuse_color=(*c,1)
    nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    bs=nt.nodes.new('ShaderNodeBsdfHairPrincipled');bs.model='CHIANG';bs.parametrization='COLOR'
    bs.inputs['Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=r;bs.inputs['Radial Roughness'].default_value=.38
    bs.inputs['Random Roughness'].default_value=.075;bs.inputs['Coat'].default_value=.04
    nt.links.new(bs.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    info=nt.nodes.new('ShaderNodeHairInfo');info.location=(-720,0)
    color=nt.nodes.new('ShaderNodeValToRGB');color.location=(-455,0)
    ramp=color.color_ramp
    ramp.interpolation='EASE'
    ramp.elements[0].position=.33;ramp.elements[0].color=(*c*.98,1.)
    ramp.elements[1].position=.87;ramp.elements[1].color=(*c*2.42,1.)
    nt.links.new(info.outputs['Intercept'],color.inputs['Fac']);nt.links.new(color.outputs[0],bs.inputs['Color'])
    fiber_mats.append(m)
gold=mat('Hair slides • champagne gold',(.93,.721,.399),.266,.46,.64)
gold.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1.,.71,.327,1)
gold.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.128
bronze=mat('Hair slides • lower tine',(.28,.159,.073),.36,.47,.8)
def cat(A,t):
    """Sample along penultimate dimension of (..., knot, xyz)."""
    i=np.floor(t).astype(int);r=(t-i)[...,None];N=A.shape[-2]-1
    a,b,c,d=(np.take(A,np.clip(i+k,0,N),axis=-2) for k in (-1,0,1,2))
    return b+r*.5*(c-a+r*(2*a-5*b+4*c-d+r*(3*(b-c)+d-a)))
def interp(a,t,n): return cat(cat(a.transpose(1,0,2),t).transpose(1,0,2),seq(n)*(a.shape[1]-1))
def outward(p):
    x,y,v=p.transpose(2,0,1)
    raw=np.stack([x/66.,(y-850.)/84.,np.minimum(0.,(v-104.)/88.)],axis=-1)
    T=norm(np.gradient(p,axis=1))
    return norm(raw-T*(raw*T).sum(axis=-1,keepdims=True))
# Main regions, from swept temporal perimeter across the part to the nape.
guide=np.array([
[[1,789,36],[10,786,43],[24,785,58],[38,789,73],[48,803,86],[54,825,95],[56,845,93],[56,860,106],[55,864,131],[52,861,156],[44,854,174],[29,842,181]],
[[1,794,30],[12,789,35],[27,790,47],[42,797,65],[52,814,80],[57,834,90],[59,853,95],[61,862,109],[61,866,136],[56,865,160],[46,859,177],[31,846,185]],
[[1,801,25],[13,797,27],[30,798,37],[45,810,53],[56,827,72],[61,843,86],[63,857,97],[66,866,114],[67,870,138],[62,869,161],[52,864,178],[34,850,187]],
[[1,810,19],[14,805,20],[32,806,30],[48,818,47],[59,834,66],[66,849,83],[69,860,96],[72,870,115],[73,875,139],[68,875,162],[56,871,178],[37,857,190]],
[[1,821,14],[15,817,14],[34,820,24],[51,828,42],[63,843,64],[70,855,81],[74,866,98],[77,877,117],[78,883,140],[72,882,164],[60,879,179],[40,866,191]],
[[1,834,11],[16,832,10],[35,832,21],[53,841,40],[64,854,60],[71,867,81],[75,877,99],[78,886,118],[79,895,141],[73,895,164],[61,890,181],[41,877,192]],
[[1,846,10],[16,845,9],[35,847,20],[53,854,39],[62,865,59],[68,879,80],[72,890,99],[74,900,118],[75,907,142],[68,907,165],[58,900,181],[39,887,193]],
[[1,856,10],[15,858,9],[34,861,20],[48,870,37],[55,882,57],[60,895,79],[63,905,97],[67,914,117],[67,919,142],[61,919,164],[50,913,182],[33,894,194]],
[[1,864,11],[13,871,12],[28,879,21],[37,889,36],[46,900,56],[50,910,77],[51,918,95],[54,924,117],[54,929,142],[49,927,164],[40,922,182],[26,903,194]],
[[.4,868,11],[8,881,14],[15,895,23],[22,906,37],[27,914,55],[32,922,76],[34,928,95],[34,932,116],[34,935,141],[31,934,164],[26,925,182],[15,909,194]],
[[.1,869,11],[0,884,14],[0,901,24],[0,913,38],[0,922,56],[0,928,77],[0,932,96],[0,935,116],[0,937,141],[0,935,164],[0,927,182],[0,912,194]]
],float)
# Opposite side falls loosely across the ear.
# The crown swells and parts in a subtly winding line.
guide[:8,0,2]+=[3,4,5,5,6,6,6,5]
guide[:8,1,0]-=[2,2,3,4,4,4,3,2]
guide[:8,1,2]+=1.
guide[:6,0,1]+=1.
loose=guide.copy()
loose[:4,3:]=np.array([
[[37,788,73],[44,793,89],[48,797,101],[50,803,113],[51,812,126],[51,820,140],[47,827,159],[41,830,174],[31,829,182]],
[[40,796,63],[48,803,82],[53,810,96],[55,816,108],[57,822,122],[56,827,140],[52,832,158],[44,837,176],[30,838,184]],
[[44,802,54],[54,811,76],[59,822,90],[62,830,105],[64,834,119],[63,839,139],[59,844,160],[48,849,178],[32,844,187]],
[[47,811,49],[58,822,68],[64,837,86],[67,845,100],[70,853,118],[70,857,139],[65,861,161],[54,858,179],[35,850,189]]
])
loose[:,:,0]*=-1.
parting=[1.,2.,1.2,1.7,1.8,1.,1.65,.8,.4]
for partguide in (loose,guide):
    partguide[:9,0,0]+=parting
    partguide[:9,1,0]+=np.multiply(.77,parting)
    partguide[:9,2,0]+=np.multiply(.35,parting)
# Fine see-through bangs and temple locks, deliberately in separate groups.
fringe=np.array([
[[.0,790,35],[-3.,780,45],[-8,772,57],[-12,766,73],[-13.5,765,91],[-13,770,100]],
[[.0,790,35],[-1.5,779,44],[-3.5,769,58],[-4.8,764,76],[-6.,764,92],[-9.,769,100]],
[[.0,790,35],[.4,778,45],[.7,768,57],[1.5,762,76],[.65,763,92],[-5.,770,102]],
[[.0,790,35],[1.,779,44],[2.,768,59],[3.8,763,76],[3.4,765,92],[-.1,770,99]],
[[.0,790,35],[2.,779,44],[6.,769,57],[9.3,765,75],[9.,765,93],[6.,770,101]],
[[.0,790,35],[3.9,779,44],[9.5,772,58],[13.,768,76],[14.,768,92],[11.,772,99]]
])
fringe[:,:,1]+=np.array([0.,1.45,2.55,3.25,3.35,2.5])[None,:]
fringe[:,:,2]-=np.array([0.,0.,0.,.15,.55,1.25])[None,:]
sidelock=np.array([
[[1,789,36],[7,781,44],[15,778,55],[20,775,68],[24,774,80],[30,776,92],[38,785,102],[46,796,111],[51,810,118]],
[[1,790,34],[8,782,42],[16,778,53],[23,776,67],[30,777,80],[37,781,92],[44,790,102],[50,804,113],[53,819,123]],
[[1,790,34],[9,782,42],[18,780,54],[27,779,68],[35,781,81],[42,787,92],[48,795,103],[52,810,115],[54,822,129]],
[[1,791,33],[10,784,42],[21,782,54],[31,782,68],[40,786,82],[46,794,96],[51,805,109],[54,817,121],[54,825,137]],
[[1,792,33],[11,785,42],[23,783,55],[35,786,70],[44,794,85],[49,802,97],[53,813,110],[55,821,124],[54,826,145]],
],float)
temple=np.array([
[[46,802,85],[49,807,94],[51,814,108],[52.5,820,127],[51,824,144],[48,824,156],[43,819,170]],
[[48,809,85],[52,816,98],[54,821,112],[54,826,127],[53,829,140],[50,831,149],[47,832,157]],
[[51,817,87],[53,822,101],[54,827,112],[55,831,125],[54,833,134],[52,835,143],[49,838,149]]
],float)
def paths(a,t,n,offset,phase,scatter=1.,wave=1.,tip=1.):
    ps=interp(a,t,n)
    U=seq(n)[None,:,None]
    N=outward(ps)
    ph=phase[:,None,None]
    flow=np.cross(N,norm(np.gradient(ps,axis=1)))
    w=np.sin(U*PI*3.8+ph)+.30*np.sin(U*PI*7.1+2*ph)
    tail=U**6
    ps+= N*(offset[:,None,None]+(.45*wave*w)+tail*np.cos(3*ph)*1.9*tip)+flow*(w*wave*.74+tail*np.sin(3*ph)*1.6*tip)
    ps[:,:,2]+=tail[:,:,0]*(rand.normal(0,1.8,len(t))[:,None]+1.6*np.sin(ph[:,:,0]*2.7))*tip
    ps+=rand.normal(0,1,(len(t),1,3))*scatter*(U*.55+.38)
    return ps
def makeobj(name,m,c):
    o=bpy.data.objects.new(name,m);c.objects.link(o);return o
# Tapered 3D lock geometry carries the hairstyle in GLB. UV follows each fiber.
def locks(name,ps,W,H,rings,materials,color=None,N=None):
    count,n=ps.shape[:2]; T=norm(np.gradient(ps,axis=1))
    if N is None: N=outward(ps)
    Q=norm(np.cross(N,T))
    N=norm(np.cross(T,Q))
    angle=seq(rings+1)[:-1]*2*PI
    pts=ps[:,:,None,:]+(np.cos(angle)[None,None,:,None]*W[:,:,None,None])*Q[:,:,None,:]+(np.sin(angle)[None,None,:,None]*H[:,:,None,None])*N[:,:,None,:]
    # XYZ pixel frame is left-handed. Reverse winding on conversion.
    pts=world(pts).reshape(-1,3).astype('f')
    faces=np.arange(len(pts)).reshape(count,n,rings)
    lo=faces[:,:-1];hi=faces[:,1:]
    q=np.stack([lo,hi,np.roll(hi,-1,axis=2),np.roll(lo,-1,axis=2)],axis=3).reshape(-1,4)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(pts.tolist(),[],q.tolist()+faces[:,0].tolist()+faces[:,-1,::-1].tolist())
    for m in materials: mesh.materials.append(m)
    if len(materials)>1:
        if color is None: color=rand.choice(len(materials),size=count)
        mesh.polygons.foreach_set('material_index',np.r_[np.repeat(color,(n-1)*rings),color,color].astype(np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    if materials is mats:
        uv=mesh.uv_layers.new(name="Fiber")
        uvbuf=np.zeros((len(mesh.loops),2),dtype='f')
        uvbuf[:len(q)*4,0]=((q.ravel()//rings)%n)/(n-1.)
        uvbuf[:len(q)*4,1]=(np.tile(np.arange(rings).repeat(4),(n-1)*count)+np.tile([0,0,1,1],len(q)))/rings
        uv.data.foreach_set('uv',uvbuf.ravel())
    mesh.update()
    return makeobj(name,mesh,body)
# Attach the animated groom to the bare control mesh, taking UV and barycentric
# coordinates from its actual loop-triangles. Keep the geometry in world space.
scalp=bpy.data.objects.get('Yue • Head')
anchor=None
if scalp and scalp.type=='MESH':
    d=scalp.data; d.calc_loop_triangles()
    vert=np.array([scalp.matrix_world@v.co for v in d.vertices])
    tri=np.array([t.vertices[:] for t in d.loop_triangles])
    anchor=BVHTree.FromPolygons(vert,tri,all_triangles=True)
    uv=d.uv_layers.get('UVMap') or d.uv_layers.active
    skin_bind=None
    if uv:
        scalp.add_rest_position_attribute=True
        skin_bind=bpy.data.node_groups.new('Follow scalp  •  UV','GeometryNodeTree')
        skin_bind.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        skin_bind.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        input1=skin_bind.nodes.new('NodeGroupInput');input1.location=(-280,0)
        deform=skin_bind.nodes.new('GeometryNodeDeformCurvesOnSurface')
        output1=skin_bind.nodes.new('NodeGroupOutput');output1.location=(280,0)
        skin_bind.links.new(input1.outputs[0],deform.inputs[0]);skin_bind.links.new(deform.outputs[0],output1.inputs[0])
    if uv: uvtri=np.array([v.uv[:] for v in uv.data])[np.array([t.loops[:] for t in d.loop_triangles])]
def roots(seed):
    if anchor is None:
        radius=np.array([59.,73.,78.]); mid=np.array([0.,850.,100.])
        return mid+radius*norm((seed-mid)/radius),{}
    p,normal,idx,_=zip(*(anchor.find_nearest(Vector(c)) for c in world(seed)))
    idx=np.array(idx);pos=np.array(p)
    pts=vert[tri[idx]]
    V=pts[:,0,:];A=pts[:,1,:]-V;B=pts[:,2,:]-V;D=pos-V
    cross=np.cross(A,B)
    dot=lambda a,b:np.sum(a*b,axis=-1)
    a=dot(np.cross(D,B),cross)/dot(cross,cross)
    b=dot(np.cross(A,D),cross)/dot(cross,cross)
    bary=np.stack((1-a-b,a,b),axis=-1)
    # Stay strictly inside each UV triangle to keep the attachment solver
    # independent of which face wins a seam-edge tie after subdivision.
    bary=np.maximum(bary,.001);bary/=bary.sum(axis=1,keepdims=True)
    pos=(pts*bary[:,:,None]).sum(axis=1)
    attrs={'source_triangle':('INT',idx),'root_weights':('FLOAT_VECTOR',bary),'root_normal':('FLOAT_VECTOR',np.array(normal))}
    for k in range(3): attrs['scalp_vertex_'+str(k)]=('INT',tri[idx,k])
    if uv: attrs['surface_uv_coordinate']=('FLOAT2',(uvtri[idx]*bary[:,:,None]).sum(axis=1))
    return pixel(pos),attrs
def withroot(ps,native=False):
    p=ps[:,0].copy()
    if native: p+=rand.normal(0,[.62,1.1,.5],p.shape)
    start,attrs=roots(p)
    mid=ps[:,0]*.71+start*.29
    mid[:,0]=mid[:,0]*.65+start[:,0]*.35
    if not native:
        start=(start-[0,850,95])*.985+[0,850,95]
    return np.concatenate((start[:,None],mid[:,None],ps),axis=1),attrs
def strands(name,ps,r=.038):
    ps,attrs=withroot(ps,True)
    count,n=ps.shape[:2]
    h=bpy.data.hair_curves.new(name)
    h.add_curves([n]*count)
    h.set_types(type='CATMULL_ROM')
    if anchor is not None:
        h.surface=scalp
        if uv: h.surface_uv_map=uv.name
    h.attributes['position'].data.foreach_set('vector',world(ps).ravel().astype('f'))
    radius=(1.-.96*seq(n)**6)[None,:]*rand.uniform(.73,1.27,(count,1))*r*.00125
    h.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',radius.ravel().astype('f'))
    for m in fiber_mats: h.materials.append(m)
    attrs['material_index']=('INT',rand.choice(3,count,p=(.54,.32,.14)))
    attrs['id']=('INT',np.arange(count))
    for k,(ty,val) in attrs.items():
        prop='value' if ty=='INT' else 'vector'
        attr=h.attributes.get(k) or h.attributes.new(k,ty,'CURVE')
        attr.data.foreach_set(prop,val.ravel().astype('i' if ty=='INT' else 'f'))
    o=makeobj(name,h,groom)
    if anchor is not None and skin_bind: o.modifiers.new('Scalp  •  Attach','NODES').node_group=skin_bind
    o['seed']=253408;o['guide']=name;o['source_reference']='参考图.png'
    return o
def wrapnormal(ps,guide,t):
    # Following the soft surface of the parting also aligns the UV tangents.
    a=interp(guide,t+.012,ps.shape[1]);b=interp(guide,t-.012,ps.shape[1])
    T=norm(np.gradient(ps,axis=1))
    ls=1. if guide[1,5,0]<0 else -1.
    N=norm(np.cross(T,a-b))*ls
    R=outward(ps)
    w=np.clip(np.sum(N*R,axis=-1,keepdims=True)*1.65,0,.97)
    N=norm(N*w+R*(1.-w))
    return N
def rootcap(p,N,w,h):
    ps,attrs=withroot(p)
    T=norm(np.gradient(ps,axis=1))
    Q=np.cross(N[:,0],T[:,2])
    X=norm(np.cross(T[:,:2],Q[:,None]))
    N=np.concatenate((X,N),axis=1)
    return ps,N,np.c_[w[:,:1]*.32,w[:,:1]*.59,w],np.c_[h[:,:1]*.4,h[:,:1]*.67,h]
base=[]
for guide1,label in ((guide,'L · Tucked'),(loose,'R · Loose')):
    # Inward overlapping 3D locks preserve depth at the nape and protect the
    # silhouette even when Hair Curves are omitted by interchange formats.
    for j in range(2):
        count=[50,72][j];n=[33,26][j]
        t=(np.arange(count)+rand.uniform(.31,.69,count))*(10/count)
        t[-1]=9.973
        ph=rand.uniform(-PI,PI,count)
        p=paths(guide1,t,n,rand.uniform(-.15,.15,count),ph,.38 if j else .16,.51 if j else .32,1.2 if j else .74)
        N=wrapnormal(p,guide1,t)
        U=seq(n)[None,:]
        depth=rand.uniform(1.15,1.8,(count,1))+(1.7 if j else 6.6)*np.sin(U*PI*.82)**1.4
        if j: depth*=rand.uniform(.43,.72,(count,1))
        a=interp(guide1,np.clip(t+.05,0.,10.),n)-interp(guide1,np.clip(t-.05,0.,10.),n)
        Q=np.cross(N,norm(np.gradient(p,axis=1)))
        wid=np.abs((a*Q).sum(axis=-1))*(100./count)
        if not j:
            W=(1.2+wid*.93)*(1.-.91*U**13)
            H=depth*(1.-.92*U**12)
            p-=N*(depth-.23)[:,:,None]
        else:
            W=(.42+wid*.51)*(1.-.976*U**7.4)*rand.uniform(.48,1.1,(count,1))
            H=depth*(1.-.976*U**9)
            p-=N*(depth-rand.uniform(.24,1.32,(count,1)))[:,:,None]
        p,N,W,H=rootcap(p,N,W,H)
        obj=locks(label+(' • Silhouette' if not j else ' • Contours'),p,W,H,10 if not j else 7,mats,rand.choice(4,count,p=(.18,.48,.23,.11)),N)
        base.append(obj)
    # Fine mesh ends and loose individual hairs for the interactive model.
    n=20;count=115
    t=rand.uniform(.03,10,count)
    p=paths(guide1,t,n,rand.uniform(.3,1.37,count),rand.uniform(-PI,PI,count),.7,.96,1.9)
    N=wrapnormal(p,guide1,t)
    W=rand.uniform(.041,.188,(count,1))*(1.-.98*seq(n)[None,:]**5)
    p,N,W,H=rootcap(p,N,W,W*.81)
    locks(label+' • Whispers',p,W,H,4,wisps,N=N)
    count=3580
    t=rand.uniform(.008,9.99,count)
    d=rand.normal(.45,.92,count)+4.9*rand.random(count)**24
    p=paths(guide1,t,29,d,rand.uniform(-PI,PI,count),.69,.89,1.5)
    # Break the hard edge of the part with sparse individually lifted hairs.
    p[:,0,0]+=rand.normal(0,.69,count)
    p[:,1:6,2]-=(rand.random((count,1))**7)*np.array([2.7,2.1,1.7,.9,.5])
    strands(label+' • Outer satin',p,.040)
    # Lower bunch of hairs turns inward under the bob.
    count=1850
    t=rand.uniform(.05,9.98,count)
    p=paths(guide1,t,25,rand.uniform(-1.,.52,count),rand.uniform(-PI,PI,count),.8,.95,1.27)
    N=wrapnormal(p,guide1,t)
    f=seq(25)[None,:]
    p-=N*((.5+.5*np.sin(f*PI))*f*rand.uniform(9.,24.,(count,1)))[:,:,None]
    strands(label+' • Undercurl',p,.042)
def fringe_group(name,a,centers,nmesh,ncurves,meshwidth,r=.036,density=.15,drape=.45):
    for isfiber,count in ((False,nmesh),(True,ncurves)):
        t=np.clip(rand.choice(centers,count)+rand.normal(0,density,count),0,len(a)-1)
        n=17
        ps=paths(a,t,n,rand.normal(0,.65,count),rand.uniform(-PI,PI,count),.65,drape,.70)
        if isfiber: strands(name+' • Fine',ps,r)
        else:
            width=rand.uniform(.066,meshwidth,(count,1))
            W=width*(1.-.98*seq(n)[None,:]**2.67)
            ps,N,W,H=rootcap(ps,outward(ps),W,.81*W)
            locks(name+' • Filaments',ps,W,H,5,wisps,N=N)
fringe_group('Lace fringe',fringe,[.12,.12,1.1,1.55,2.2,2.4,3.,4.,4.1,4.8],72,259,.209,.036,.29,.48)
connect=np.array([
[[22,786,55],[34,785,70],[42,791,83],[49,803,95],[52,816,107],[54,825,116],[54,829,128]],
[[23,786,55],[35,787,70],[44,795,83],[51,807,95],[54,819,104],[55,829,112],[54,833,126]],
[[24,786,55],[36,788,70],[45,798,82],[52,812,94],[54,826,101],[55,836,105],[54,843,109]],
[[24,786,55],[36,788,70],[46,799,83],[52,814,93],[55,828,99],[55,842,101],[54,847,102]]
],float)
fringe_group('L • Sweep',connect,[.21,.58,.9,1.45,2.16,2.64,2.92],45,193,.196,.031,.3,.44)
for side,label in ((1.,'L'),(-1.,'R')):
    a=sidelock*[side,1.,1.]
    if side<0: a[:,:,0]*=1.052
    fringe_group(label+' • Curtain',a,[.55,1.2,1.8,2.2,2.95,3.35,3.8],85,298,.305,.033,.3,.60)
    fringe_group(label+' • Temple',temple*[side,1.,1.],[.21,.64,1.05,1.4,1.75],26,92,.165,.031,.26,.72)
# Gold barrettes are formed to the individual lock surface, then placed just 
# above its crest. The darker second tine penetrates the fibers for support.
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
films=[BVHTree.FromObject(ob,dg) for ob in base[:2]]
def shell(y,z):
    origin=Vector(world(np.array([95.,y,z])))
    hits=[bvh.ray_cast(origin,Vector((-1.,0.,0.)))[0] for bvh in films]
    ext=[pt.x/.00125 for pt in hits if pt is not None]
    return max(ext) if ext else 55.
for k,(y0,y1,z0,z1) in enumerate(((815.,843.,74.,61.),(821.,847.,83.5,71.))):
    t=seq(29);y=y0+(y1-y0)*t;z=z0+(z1-z0)*t-.5*np.sin(t*PI)
    x=np.array([shell(u,v) for u,v in zip(y,z)])
    x=np.polyval(np.polyfit(t,x,2),t)
    P=np.stack((x+1.11,y,z),axis=-1)[None,:,:]
    N=outward(P)
    for deep in (False,True):
        pt=P.copy()
        if deep: pt-=N*(1.9+1.4*np.sin(t*PI))[None,:,None]
        W=(.76 if deep else 1.045)*np.minimum(1.,np.sqrt(np.maximum(.055,1.-np.maximum(0.,1.-np.minimum(t,1-t)*32.)**2)))[None,:]
        locks('Hairpin '+str(k+1)+(' • Clasp' if deep else ' • Gilt'),pt,W,W*.67,12,[bronze if deep else gold],N=N)
    print('Hairpin',k+1,'x range',x[0],x[-1])
print('Bob:',len(body.objects),'meshes,',sum(len(o.data.vertices) for o in body.objects),'verts;',sum(len(o.data.curves) for o in groom.objects),'strands')

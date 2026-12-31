"""Bilateral relaxed hands, shaped legs, knitted socks and oxblood loafers.
The hands derive from the CC0 Blender Human Base Meshes 1.4.1 Hand - Realistic.
All other parts are made here from measured silhouette sections."""
import bpy, bmesh, math, json, numpy as np
from math import pi, sin, cos, exp, sqrt, atan2, copysign
from mathutils import Vector
scl=.00125
def c_linear(s):
    a=[int(s[j:j+2],16)/255 for j in (0,2,4)]
    return (*[(t/12.92 if t<0.04045 else ((t+.055)/1.055)**2.4) for t in a],1)
def mat(n,col,rough=.5,bump=.0,freq=1300,sheen=0.,coat=0.,sss=0.):
    m=bpy.data.materials.new(n)
    m.use_nodes=True
    m.diffuse_color=c_linear(col);m.roughness=rough
    nt=m.node_tree
    bs=next(o for o in nt.nodes if o.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Sheen Weight'].default_value=sheen
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=rough*.75
    if sss:
        bs.inputs['Subsurface Weight'].default_value=sss
        bs.inputs['Subsurface Scale'].default_value=.002
    if bump:
        n1=nt.nodes.new('ShaderNodeTexCoord');n1.location=(-800,-30)
        n2=nt.nodes.new('ShaderNodeTexNoise');n2.location=(-590,-30)
        n2.inputs['Scale'].default_value=freq
        n2.inputs['Detail'].default_value=2
        n3=nt.nodes.new('ShaderNodeBump');n3.location=(-340,-30)
        n3.inputs['Strength'].default_value=bump;n3.inputs['Distance'].default_value=.00018
        nt.links.new(n1.outputs['Object'],n2.inputs['Vector'])
        nt.links.new(n2.outputs['Fac'],n3.inputs['Height'])
        nt.links.new(n3.outputs['Normal'],bs.inputs['Normal'])
    return m
def coll(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
hands=coll('Hands • 手')
legs=coll('Legs • 腿与长袜')
shoes=coll('Shoes • 乐福鞋')
skin=mat('Skin • limbs','edc4b2',.51,.15,1570,sss=.075)
nail=mat('Rose • fingernail','dda79d',.38,.04,700,coat=.11)
sock=mat('Knit • midnight','1f2131',.8,.56,1200,.12)
welt=mat('Knit • cuff','212231',.78,.50,1450,.10)
leather=mat('Leather • cordovan','482f31',.315,.175,710,coat=.20)
edge=mat('Leather • bound edge','59393b',.35,.11,900,coat=.17)
lining=mat('Leather • dark piping','2e1b1a',.39,.14,1010,coat=.12)
thread=mat('Waxed linen • shoe seam','a28170',.6,.12,780)
sole=mat('Outsole • black rubber','191719',.50,.23,560)
heelmat=mat('Stacked heel • walnut','261e1e',.475,.16,540)
def interp(table):
    data=np.array(table,float)
    xs=data[:,0];ys=data[:,1:]
    ds=(ys[1:]-ys[:-1])/(xs[1:]-xs[:-1])[:,None]
    deriv=np.zeros_like(ys)
    deriv[0]=ds[0];deriv[-1]=ds[-1]
    a,b=ds[1:],ds[:-1];deriv[1:-1]=np.where(a*b<=0,0.,2*a*b/np.where(a*b<=0,1,a+b))
    def get(t):
        if t<=xs[0]:return ys[0]
        if t>=xs[-1]:return ys[-1]
        i=int(np.searchsorted(xs,t))-1
        dt=xs[i+1]-xs[i];mu=(t-xs[i])/dt;mv=1-mu
        return ((1+2*mu)*mv**2*ys[i]+(1+2*mv)*mu**2*ys[i+1]+dt*mu*mv*(mv*deriv[i]-mu*deriv[i+1]))
    return get
def sat(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def G(t):return exp(-t*t)
def mesh(n,co,fs,m,cl,sub=0,mats=None):
    me=bpy.data.meshes.new(n+suffix); me.from_pydata([(side*x*scl,(u-872)*scl,(1305-v)*scl) for x,u,v in co],[],fs)
    me.materials.append(m)
    if mats:
        for mt,fin in mats:
            me.materials.append(mt)
            for i in fin: me.polygons[i].material_index=len(me.materials)-1
    bm=bmesh.new()
    bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=np.bool_))
    ob=bpy.data.objects.new(n+suffix,me);cl.objects.link(ob)
    if sub:
        su=ob.modifiers.new('Tailored curvature','SUBSURF')
        su.levels=sub;su.render_levels=sub
    return ob
def loft(n,rails,m,cl,sub=0,closed=False,strip=False):
    k=len(rails);h=len(rails[0]);fs=[]
    for r in range(k if closed else k-1):
        j=r*h
        nj=(r+1)%k*h
        fs.extend([(j+a,j+(a+1)%h,nj+(a+1)%h,nj+a) for a in range(h)])
    if strip:
        for r in (0,k-1):
            base=r*h
            for i in range(h//2-1):
                fs.append((base+i,base+i+1,base+h-2-i,base+h-1-i))
    elif not closed:
        fs.extend([tuple(reversed(range(h))),tuple(range((k-1)*h,k*h))])
    return mesh(n,[v for ring in rails for v in ring],fs,m,cl,sub)
# Hand shape measured from CC0 realistic hand, relaxed with three smooth longitudinal bends.
hc,hf=json.load(open('work/limbs_hand.json'))
def make_hand():
    out=[]
    bend=interp([[-80,155,879],[-35,155,879],[-6,155,879],[17,157,879],[48,164,881],[86,170,883],[102,170,883],[131,167,883],[154,164,883],[183,159.9,883],[207,151.7,883]])
    for xx,yy,zz in hc:
        x,y,d=xx*1000,yy*1000,-zz*1000
        cx,cy=bend(d); q=sat((d-106)/62)
        # Rotate the thumb about its basal joint.
        f=sat((x-42)/16)*sat((d-31)/26)*(1-sat((d-113)/11))
        a=.345*f; xx=(x-45)*cos(a)-(d-44)*sin(a)+45; dd=(x-45)*sin(a)+(d-44)*cos(a)+44
        # Keep full phalanx widths while bringing the four fingers together.
        u=sat((d-108)/26);k=sat((d-119)/56);i=0 if x<-27 else 1 if x<0 else 2 if x<28 else 3
        offsets=(4.2+5.25*k, -.45-.3*k, -.45-4.1*k, -4.9-5.9*k)
        du=xx*(.507+.079*u)+u*offsets[i]-.5*q-.42*f
        dv=.493*(dd+6)+3.25*sat((d-73)/46)*sat((x-25)/20)*(1-f)+4.1*f
        # The hidden forearm tapers inside the ribbed sleeve.
        if dv<0:dv=max(-20,dv*.50)
        radial=1-.15*sat((-dv-1)/8)
        shift=(.61*(y+3*sat(-dv/8))+.04*x+f*1.85)
        out.append((cx-radial*shift,cy+du*radial,625+dv))
    ob=mesh('Hand | relaxed',out,hf,skin,hands,2,[(nail,[j for j,face in enumerate(hf) if max(face)<45])])
    ob['Base']='Blender Studio Human Base Meshes 1.4.1 • Hand - Realistic / CC0'
# Cross-sections use v, medial bound, lateral bound, posterior bound, patellar bound.
thigh=interp([[645,4,122,810,926],[683,4,122,809,927],[714,4,122,808,929],[736,5.4,115.4,809,925.6],[770,7.7,106,812.7,919.2],[804,8.5,96,817,912],[829,7.4,91.9,819,908.5],[845,6.7,89.7,819.4,906],[861,6.25,88.3,818.6,903.7],[874,7.6,88,817.4,900.5],[887,10.7,87.5,815.8,895],[901,13.75,86,812,889.1],[914,15.8,87.3,809,886.8],[928,15.8,89.6,806.2,885.9],[950,14.6,92.2,803.5,884.6],[958,15.2,92.45,804,884],[969,16.9,91.8,805,882.5],[995,18,91,806.8,880]])
def make_leg():
    rails=[]
    for v in np.linspace(645,995,74):
        x0,x1,y0,y1=thigh(v);ring=[]
        for h in range(64):
            a=h*pi/32;c=cos(a);s=sin(a)
            # Distinguish the medial head, popliteal fascia, patella and tendon.
            d=(2.5*G((c+.7)/.33)*G((v-822)/29)*sat(s/.7)
               +1.45*G((c-.69)/.29)*G((v-786)/67)*sat(s/.5)
               +2.6*G((c+.06)/.45)*G((v-854)/22)*sat(s/.55)
               -.78*G((v-880)/7)*sat(s/.5)
               +1.35*G((v-892)/18)*G((c-.085)/.23)*sat(s/.4)
               +(1.4*G((c-.53)/.18)+1.95*G((c+.51)/.21)-1.2*G(c/.38))*G((v-864)/46)*sat(-s/.6)
               -1.2*G((v-871+5*c)/5)*sat(-s/.7)*G(c/.5)
               +1.6*G((c+.52)/.44)*G((v-942)/35)*sat(-s/.5))
            ring.append(((x0+x1)*.5+((x1-x0)*.5+d)*c,(y0+y1)*.5+((y1-y0)*.5+d)*s,v))
        rails.append(ring)
    loft('Leg | knee and thigh',rails,skin,legs)
sockprofile=interp([[957,14,94,802,887],[962,13.7,94.2,801.9,886.9],[975,12.7,94,800.5,885.7],[996,11.4,93.5,798.6,884.2],[1018,11.1,91.6,798.7,882.5],[1047,12.5,86,801.7,880],[1076,14.1,79,805.4,878.4],[1117,14.4,68.7,812,875.8],[1150,13.25,61,816.5,875.1],[1168,11.5,58.2,817.6,876.8],[1188,7.7,58.4,817,881.2],[1202,5.9,59.5,814.5,888],[1211,5.7,59.8,811.6,895],[1228,7.3,59.3,809.1,900.5],[1243,10.4,59.1,810.5,907.4],[1255,11,58,817.9,914.5],[1265,12,57,827,928]])
def sockrail(v,expand=0,phase=0):
    x0,x1,y0,y1=sockprofile(v);ring=[]
    for j in range(224):
        a=2*pi*j/224;c=cos(a);s=sin(a)
        # 32 ribs, thinning as they approach the instep.
        knit=cos(32*a+.3*sin((v-971)/72)+phase)
        d=(expand+(.26+.16*max(0,1-(v-980)/241))*(knit-.235*(2*knit*knit-1))
           -.95*G((v-982)/4.5)
           +.95*G((v-1197-6*c)/9)*G((s+.23)/.39)
           -.86*G((v-1202-8*c)/4)*sat(s/.7)
           +.96*G((v-1209-7*c)/4.6)*sat(s/.78)
           -.52*G((v-1214-6*c)/3.4)*sat(s/.87)
           +1.0*G((v-1009)/68)*sat(-s/.45)*(G((c+.48)/.37)+.72*G((c-.55)/.26)-G((c-.01)/.2)))
        ring.append(((x0+x1)*.5+((x1-x0)*.5+d)*c,(y0+y1)*.5+((y1-y0)*.5+d)*s,v+(1-sat((v-966)/65))*(2*s-.65*c)+(side-1)*.35))
    return ring
def make_sock():
    vv=[966,972,975,977,979,981,983,986,990]+list(range(995,1186,6))+list(range(1190,1224,2))+[1227,1231,1237,1244,1253,1260,1265]
    loft('Stocking | ribbed knit',[sockrail(v) for v in vv],sock,legs)
    loft('Stocking | turned welt',[sockrail(v,dr,.06) for v,dr in [(959,-2.3),(957.7,-1.7),(957.4,-.86),(957.67,-.15),(958.8,.45),(964,.7),(970,.85),(974,.76),(975,.64),(976,.21),(976.25,-.17),(976,-1.6),(973,-2.6)]],welt,legs,closed=True)
# Loafers • in profile +Y is the direction of travel.
_last=interp([[805,1,1272,1218,1218],[805.55,7.2,1272,1218.8,1219],[807,15,1272,1219,1219.9],[810,21.7,1272,1220.5,1221.4],[816,26.7,1272.1,1221.5,1223.5],[824,29.1,1272.5,1223.7,1226.8],[833,30.3,1273,1226,1230],[847,30.4,1274,1230,1235.1],[860,29.25,1275.8,1233.5,1240.5],[876,28.6,1280.8,1233.6,1246.7],[891,29.2,1286,1230,1252.3],[904,31.2,1289.5,1228.5,1257.25],[920,34.8,1291.5,1238.8,1261.8],[939,36.7,1291.4,1248.25,1265],[954,34.8,1290,1253.8,1265.7],[967,29.6,1288.7,1256.2,1265.8],[976,22.5,1287,1257.4,1266],[982,16.3,1285.6,1259.4,1267.4],[986,9.6,1284.5,1263.8,1269.5],[987.75,4,1284,1268.7,1270.8],[988,1,1283.65,1272,1272.3]])
def last(y):
    w,b,c,e=_last(y)
    return w, b+3.80*G((y-929)/43), c,e
def center(y):
    return 33.55+8.1*sat((y-819)/139)-2.2*sat((y-941)/50)
def roof(y,p):
    w,b,c,e=last(y)
    # Crown runs across the forefoot, near flat at the rear.
    shape=abs(p)**(2.2+1.05*sat((y-904)/38.))
    return (center(y)+w*.915*p,y,c+(e-c)*shape)
def shoerail(y):
    w,b,c,e=last(y)
    r=[roof(y,p) for p in np.linspace(-1,1,25)]
    for s in (1,-1):
        sec=[(.943,e+.52),(.972,e+1.65),(.998,e+3.75),(1.016,e+(b-e)*.47),(1.01,b-5.5),(.993,b-2),(.941,b+.21),(.87,b+.93)]
        if s==-1:sec.reverse()
        for p,z in sec: r.append((center(y)+w*s*p,y,z))
    return r
def cordrings(path,radius,ns=7,closed=False):
    rays=[]
    for j,pt in enumerate(path):
        a=Vector(path[(j-1)%len(path) if closed else max(j-1,0)])
        b=Vector(path[(j+1)%len(path) if closed else min(j+1,len(path)-1)])
        n=(b-a).normalized()
        if j==0:ref=Vector((0,0,1)) if abs(n.z)<.96 else Vector((0,1,0))
        t=n.cross(ref).normalized();ref=t.cross(n).normalized()
        rays.append([Vector(pt)+radius*(cos(2*pi*k/ns)*t+sin(2*pi*k/ns)*ref) for k in range(ns)])
    return rays
def binding(n,path,r,mt,closed=False):
    loft(n,cordrings(path,r,8,closed),mt,shoes,closed=closed)
def stitches(n,paths,mt,r=.19,step=2.7,portion=.61):
    co=[];fs=[]
    for path in paths:
        pts=np.asarray(path,dtype=float)
        dists=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        step0=dists[-1]/max(1,round(dists[-1]/step))
        for j in np.arange(0,dists[-1]-.1,step0):
            sub=np.array([np.interp([j+.08*step0,j+(.08+portion)*step0],dists,p) for p in pts.T]).T
            k=len(co)
            co.extend([v for g in cordrings(sub,r,5) for v in g])
            fs.extend([(k+i,k+(i+1)%5,k+(i+1)%5+5,k+i+5) for i in range(5)])
            fs.extend([tuple(range(k,k+5)),tuple(range(k+5,k+10))])
    if fs:mesh(n,co,fs,mt,shoes)
def striprails(uv,depth):
    # Rails are closed cross-sections of folded leather.
    return [row+[(x,y,z+depth) for x,y,z in reversed(row)] for row in uv]
def shoe_bottom():
    # Outsole and welt wrap heel to toe. A small toe spring leaves the toe clear of the floor.
    def outline(theta,offs,dv,heel):
        p=cos(theta);pos=(1+sin(theta))/2;sgn=1 if p>=0 else -1
        if heel:
            # rounded heel with squared breast corners
            t=copysign(abs(sin(theta))**.62,sin(theta));u=831.1+25.2*t
            span=27.4*abs(p)**.52*(.80+.2*sat(pos/.255))
            return (center(u)+sgn*span*(1+offs/29),831.1+(u-831.1)*(1+offs/26),dv)
        u=805.+183.*pos
        w,b,a,edgez=last(u); w=w*min(1.,abs(p)/.075)
        return (center(u)+sgn*w*(1+offs/32),896.5+(u-896.5)*(1+offs/91),b+dv)
    def layer(name,ds,mt,heel=False):
        rings=[[outline(pi*2*i/112,off,dv,heel) for i in range(112)] for off,dv in ds]
        # Fill the sole with bridged top/bottom surfaces so arch stays concave.
        if heel:
            loft(name,rings,mt,shoes);return
        k=len(rings);ns=len(rings[0]);fs=[]
        for j in range(k-1):
            for i in range(ns):
                a,b=i,(i+1)%ns;fs.append((j*ns+a,j*ns+b,(j+1)*ns+b,(j+1)*ns+a))
        for r in (0,k-1):
            def nxt(i):return r*ns+((i-28)%112)
            fs.append((nxt(-1),nxt(0),nxt(1)))
            for i in range(1,55):
                fs.append((nxt(-i),nxt(i),nxt(i+1),nxt(-i-1)))
            fs.append((nxt(-55),nxt(55),nxt(56)))
        mesh(name,[v for g in rings for v in g],fs,mt,shoes)
    layer('Sole | bevelled welt',[(-1.4,-1.18),(.65,-.83),(1.4,-.35),(1.7,.45),(1.6,1.8),(.87,2.35),(-.3,2.5)],lining)
    layer('Sole | forepart',[(.15,1.7),(1.55,1.96),(2.05,2.55),(2.15,3.3),(2.23,6.9),(1.74,8.25),(.76,8.97),(-1.5,9.55)],sole)
    layer('Sole | stacked heel',[(.6,1278.8),(1.32,1279.8),(1.45,1282),(1.35,1286.),(1.12,1287),(1.38,1287.75),(1.16,1293),(1.05,1298),(.4,1301)],heelmat,True)
    layer('Sole | heel cap',[(.5,1299),(.97,1299.4),(1,1300.5),(.84,1303.3),(.12,1304.3),(-1,1304.98)],sole,True)
def loafer():
    yy=[805,805.25,805.5,806,807,808,810,812,814,817,820]+list(range(823,976,3))+[976,978,980,982,984,985,986,987,987.5,988]
    loft('Loafer | quarter and vamp',[shoerail(y) for y in yy],leather,shoes,1)
    shoe_bottom()
    # The tongue under the saddle.
    def tongue(p,t):
        u=896.2+3.6*p*p+(929-896.2-3.6*p*p)*t
        x,y,z=roof(u,p*(.78+.14*t))
        z-=(20.2-6.9*abs(p)**2)*(1-t)**2.1+.72
        return (x,y,z)
    ts=[0,.025,.08,.16,.25,.38,.49,.6,.75,.89,.98,1]
    ps=np.r_[-1,-.982,np.linspace(-.92,.92,19),.982,1]
    loft('Loafer | tongue',striprails([[tongue(p,t) for p in ps] for t in ts],2),leather,shoes,1,strip=True)
    binding('Tongue | edge',[tongue(p,0) for p in ps],.79,lining)
    stitches('Tongue | stitching',[[tongue(p,.065) for p in ps]],thread,.175,2.8)
    # The hand-rolled moc seam follows the crown, tightening over the toe.
    def apron(s,pad):
        path=[]
        for y in np.arange(904.,954.,2.):
            p=.80-.05*sat((y-921)/34)-pad/31
            x,u,z=roof(y,s*p)
            path.append((x,u,z-.13))
        # Parameterize the toe arch by its angle.
        for a in np.linspace(0,pi*.5,24):
            y=954.+(24-pad)*sin(a)
            x,u,z=roof(y,s*(.75-pad/31)*cos(a)**.74)
            path.append((x,u,z-.16))
        return path
    apaths=[apron(1,pad)+apron(-1,pad)[-2::-1] for pad in (0,1.65)]
    binding('Apron | rolled seam',apaths[0],.98,edge)
    stitches('Apron | topstitch',apaths[1:],thread,.24,3.1,.61)
    # Saddle, curved around the instep, with a central penny slot.
    def saddle(p,t):
        q=abs(p)
        ya=905.5-10.15*q**2;yb=924.-10.4*q**2
        u=ya+t*(yb-ya)
        x,y,z=roof(u,min(1,q*1.083)*copysign(1,p))
        tu=sat((u-895)/34)
        offset=(18*(1-tu)**2.1+1.35)*(1-sat((q-.62)/.31))
        x=center(u)+p*last(u)[0]*1.041
        z-=offset+1.48
        z+=(7.2+1.5*t)*sat((q-.865)/.135)
        return (x,y,z)
    ps=np.r_[-1,-.99,np.linspace(-.96,.96,39),.99,1]
    ts=[0,.045,.14,.25,.42,.59,.77,.92,.98,1]
    loft('Loafer | saddle',striprails([[saddle(p,t) for p in ps] for t in ts],1.92),leather,shoes,1,strip=True)
    for t in (0,1):
        binding('Saddle | binding',[saddle(p,t) for p in np.linspace(-1,1,42)],.52,edge)
    stitches('Saddle | thread',[[saddle(p,t) for p in ps] for t in (.095,.905)],thread,.165,2.92)
    rails=[]
    for p in np.linspace(-.43,.43,31):
        d=.055+.064*G((abs(p)-.355)/.058)+.045*G(p/.19)
        row=[]
        for t in (.52-d,.52,.52+d):
            x,u,z=saddle(p,t)
            row.append((x,u,z-.27))
        rails.append(row)
    loft('Saddle | penny slot',striprails(rails,.52),lining,shoes,1,strip=True)
    # Double collar running to the heel, with rear vertical counterstay.
    def rim(s,dv=0):
        path=[]
        for y in yy:
            if y>900:break
            w,b,c,e=last(y);w=w*min(1.,(y-805.)*1.85)
            path.append((center(y)+w*s*(.93+.081*sat(dv/8.8)),y,e+dv))
        return path
    for dv,r,material in ((.4,1.2,edge),(9,.76,lining)):
        binding('Counter | piping',rim(1,dv)[::-1]+rim(-1,dv)[1:],r,material)
    stitches('Counter | thread',[rim(s,7.25) for s in (-1,1)],thread,.183,2.95)
    def stay(v,x):
        y=804.55+.0127*x*x
        return (center(y)+x,y,v)
    rails=[]
    for v in (1219,1220.5,1224,1232,1242,1255,1268.4,1271.7):
        row=[stay(v,x) for x in (-3.36,-3.2,-2.6,0,2.6,3.2,3.36)]
        rails.append(row+[(x,u+1.15,z) for x,u,z in reversed(row)])
    loft('Counter | backstay',rails,leather,shoes,1,strip=True)
    stitches('Counter | back seam',[[stay(v,x) for v in range(1220,1272,3)] for x in (-2.2,2.2)],thread,.167,2.75)
for side,suffix in [(1,'.R'),(-1,'.L')]:
    make_hand();make_leg();make_sock();loafer()

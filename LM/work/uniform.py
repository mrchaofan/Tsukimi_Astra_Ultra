"""Sailor separates. Patterns are dimensioned in the 1168 x 1320 registration of the original reference."""
import bpy, bmesh
from math import sin, cos, pi, exp, sqrt, hypot, atan2, acos
from mathutils import Vector
S=.00125
TAU=pi*2
scene=bpy.context.scene
group=bpy.data.collections.new('制服  |  Midnight sailor')
scene.collection.children.link(group)
def sub(name):
    c=bpy.data.collections.new(name);group.children.link(c);return c
blouse=sub('上衣  •  Jumper')
collar=sub('水手领  •  Sailor collar')
skirt=sub('百褶裙  •  Knife pleats')
tie=sub('领巾  •  Silk neckerchief')

def color(rgb):
    return tuple(v/3294.6 if v<10.315 else ((v/255+.055)/1.055)**2.4 for v in rgb)+(1.,)
def mat(name,rgb,rough=.78,sheen=.045,metal=0.,grain=.17):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=color(rgb);m.roughness=rough;m.metallic=metal
    nn=m.node_tree.nodes;ll=m.node_tree.links; bs=nn.get('Principled BSDF')
    for key,val in [('Base Color',color(rgb)),('Roughness',rough),('Specular IOR Level',.23),('Metallic',metal),('Sheen Weight',sheen),('Sheen Roughness',.72),('Sheen Tint',color((160,166,190)))]:
        if key in bs.inputs: bs.inputs[key].default_value=val
    if grain:
        uv=nn.new('ShaderNodeTexCoord');uv.location=(-870,30)
        ns=nn.new('ShaderNodeTexNoise'); ns.location=(-650,10)
        ns.inputs['Scale'].default_value=1870;ns.inputs['Detail'].default_value=1.3
        ll.new(uv.outputs['Object'],ns.inputs['Vector'])
        bump=nn.new('ShaderNodeBump');bump.location=(-280,45)
        bump.inputs['Strength'].default_value=grain; bump.inputs['Distance'].default_value=.00018
        ll.new(ns.outputs['Fac'],bump.inputs['Height']);ll.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
serge=mat('制服  |  Ink navy serge',(35,35,47))
sea=mat('制服  |  Sailor twill',(33,33,46))
stripe=mat('制服  |  Ivory braid',(226,215,191),.69,.035)
brass=mat('制服  |  Crescent embroidery',(210,174,111),.42,.025,.46,.21)
red=mat('制服  |  Claret silk',(132,43,49),.48,.14,0.,.1)
percal=mat('制服  |  Inner lining',(19,19,27),.8,.012)
edge=mat('制服  |  Midnight thread',(39,40,55),.70,.04)
def p3(q):return (q[0]*S,q[1]*S,(1305-q[2])*S)
def smoothstep(x):
    t=max(0.,min(1.,x));return t*t*(3-2*t)
def bell(x): return exp(-x*x)
def lerp(a,b,t): return a*(1-t)+b*t
def interp(A,fn,steps=1):
    out=[]
    for k in range(len(A)-1):
        a=A[max(0,k-1)];b=A[k];c=A[k+1];d=A[min(k+2,len(A)-1)]
        for j in range(steps):
            t=j/steps
            r=[u+0.5*t*((v-p)+t*((2*p-5*u+4*v-q)+t*(-p+3*u-3*v+q))) for p,u,v,q in zip(a,b,c,d)]
            out.append(fn(*r))
    out.append(fn(*A[-1]))
    return out
def obj(col,name,verts,faces,mats,idx=None,sd=0,th=0,off=-1,weld=False):
    m=bpy.data.meshes.new(name);m.from_pydata(list(map(p3,verts)),[],faces);m.update()
    for mat0 in mats:m.materials.append(mat0)
    if idx: m.polygons.foreach_set('material_index',idx)
    if weld:
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.e-7)
        bm.to_mesh(m);bm.free();m.update()
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    ob=bpy.data.objects.new(name,m);col.objects.link(ob)
    if sd:
        q=ob.modifiers.new('整形  •  Tailoring','SUBSURF'); q.levels=sd;q.render_levels=sd
    if th:
        q=ob.modifiers.new('布厚  •  Gauge','SOLIDIFY');q.thickness=th*S;q.offset=off;q.use_even_offset=False
    return ob
def patch(col,name,rows,mats,mi=None,loop=False,flip=False,sd=0,th=0,off=-1,weld=False):
    n=len(rows[0]);faces=[];idx=[]
    for r in range(len(rows)-1):
        for j in range(n if loop else n-1):
            a=r*n+j;b=r*n+((j+1)%n)
            faces.append((a,a+n,b+n,b) if flip else (a,b,b+n,a+n))
            if mi:idx.append(mi(r,j))
    return obj(col,name,[v for row in rows for v in row],faces,mats,idx,sd,th,off,weld)
def tube(col,name,points,rad,material,sides=7,closed=False,sd=0):
    rings=[];prev=None
    pp=[Vector(p) for p in points]
    for k,c in enumerate(pp):
        axis=(pp[(k+1)%len(pp) if closed else min(k+1,len(pp)-1)]-pp[k-1 if closed else max(0,k-1)]).normalized()
        if prev is None:
            prev=Vector((0.,0.,1.)) if abs(axis.z)<.85 else Vector((1.,0.,0.))
        b=axis.cross(prev).normalized();a=b.cross(axis).normalized()
        prev=a
        rings.append([tuple(c+rad*(cos(TAU*j/sides)*a+sin(TAU*j/sides)*b)) for j in range(sides)])
    if closed:rings.append(rings[0])
    return patch(col,name,rings,[material],loop=True,flip=True,sd=sd,weld=closed)

# Neck facing, eased shoulder, chest and bloused waist. The garment front faces +Y.
bodice=[
(192,36.6,-61,13),(193.3,38.3,-62,14),(198.5,45,-62,15),(205,56,-61,17),
(211,69,-61.5,19),(218,92,-63,21),(223,102,-64,24),(230,114,-66,27),
(241,117,-69,33),(256,114,-71,41),(276,109,-73,54),(294,105,-74,67),
(319,103,-76,82),(338,101,-76,91),(355,98,-74,95),(374,95,-72,96),
(393,92,-70,94),(408,89,-67,92),(420,87,-65,89),(432,87,-63,87),
(444,87,-61.5,86),(452,89,-62,85),(462,93,-63,85),(471,94,-63.5,85.5),
(479,94.5,-63,86),(485.5,94,-62,85),(488.8,93.5,-61,84),(490,93,-60,83),
(490.7,91,-58,81)]
nb=64
def body(v,rx,back,front):
    ring=[]
    for i in range(nb):
        t=i*TAU/nb;ct=cos(t);st=sin(t)
        dr=0.
        # Shallow tension pleats, angled underarm darts, and compression at the lower elastic.
        for side in [-1,1]:
            a=atan2(sin(t-side*1.14),cos(t-side*1.14))
            b=atan2(sin(t-side*2.25),cos(t-side*2.25))
            dr+=(-3.0*bell((a+side*.0022*(v-364))/.114)+1.35*bell((a+.19*side+side*.0022*(v-364))/.16))*bell((v-365)/64)
            dr+=(-2.5*bell((b+side*.005*(v-378))/.108)+1.55*bell((b-.19*side+side*.005*(v-378))/.181))*bell((v-395)/53)
            dr-=1.85*bell((b-.12*side)/.075)*bell((v-434)/50)
        h0=456+5*sin(2*t+.8)-6*sin(4*t-.5)
        dr+=(3.64*bell((v-h0+8)/11)-3.42*bell((v-h0-2)/8))*(.8+.15*sin(t*7))
        dr+=.7*bell((v-477)/22)*sin(t*9+.085*v)
        dr+=1.1*bell((v-454)/12)*sin(t*5+.028*v)
        dr+=.6*bell((v-367)/95)*sin(t*11-.011*v)
        x=(rx+dr)*st
        y=(back+front)*.5-((front-back)*.5+dr)*ct
        y+=3.1*bell((abs(x)-42)/26)*bell((v-350)/45)*max(0,-ct)
        z=v+smoothstep((v-391)/99)*(-4*st**2+.9*sin(3*t+.7)+.58*sin(7*t+.21))
        ring.append((x,y,z))
    return ring
bodyrows=interp(bodice,body,1)
patch(blouse,'01  |  Pullover',bodyrows,[serge],loop=True,flip=True,sd=1,th=.86,off=0)
# Sloped set-in sleeves and measured cuffs
sleeve=[
(229,113,-6,6,8),(231,115,-6,13,15),(236,117,-6,18,21),
(245,118,-6,22,26),(259,119,-5,25.3,30),(276,120,-5.5,27.7,32.8),
(295,121,-6,30,34.6),(318,121,-6.5,31.4,35.7),(342,122,-5.6,31.8,36),
(362,122,-5,31.3,35.8),(386,123,-4.6,31.8,35.6),(404,125,-3.8,32,36),
(421,127,-2.5,33.2,36.2),(436,129,-1,34,36.7),(456,132,.2,35,37.6),
(475,135,1.3,36,38),(500,140,2.4,37.3,39),(523,144,3,39.5,40.2),
(540,146,3,40,40.4),(552,146.7,3.3,39,39.4),(564,148,3.6,35.2,36.7),
(575,149,4,31,32),(584,150,4.5,26.3,27.7),(589,150.7,4.9,22,23),
(593,151,5,19,19.5),(598,151.5,5.2,16.4,17.1)]
nc=56
def arm(v,cx,cy,rx,ry):
    ring=[]
    for i in range(nc):
        t=i*TAU/nc;f=sin(t);g=cos(t)
        j=smoothstep((v-485)/100)
        twist=t+.0008*v+.04*sin(2*t)+.12*sin(4*t+v*.021)+sign*.063
        dr=-1.24*bell((v-352)/66)*cos(t*7+v*.006)
        dr+=2.17*bell((v-344)/80)*sin(t*4+.008*v)
        dr+=1.10*bell((v-276)/53)*cos(t*10-.006*v+.17*sign)
        dr+=j*(3.9*sin(twist*9+.4)+2.02*sin(twist*13-.5)+.93*cos(twist*6))*(1-.87*smoothstep((v-580)/15))
        dr+=bell((v-453)/75)*sin(t*5-.019*v)
        ve=454+15*cos(t+.35)+6*sin(3*t)
        dr+=(-1.82*bell((v-ve)/9)+1.25*bell((v-ve-12)/10))*(.65-.47*g)
        dr+=-1.65*bell((v-531-16*cos(t-.38))/17)*(.65+.42*g)
        dr+=(-3.6*bell((v-458+22*sin(t+.34))/11)+2.53*bell((v-443+22*sin(t+.34))/16))*max(.0,g)
        dr+=(-2.8*bell((v-491+18*sin(t-.64))/12)+1.18*bell((v-476+18*sin(t-.64))/16))*max(.0,-g)
        dr+=.48*bell((v-395)/57)
        dr*=1.-.97*smoothstep((v-584)/10)
        sleeve_extra=(3.2*bell((v-447)/49)+4.5*bell((v-556)/40))*(1-smoothstep((v-580)/11))
        sleeve_extra-=2.5*bell((v-260)/38)*(.68+.32*f)
        sleeve_extra+=1.96*bell((v-390)/35)*max(f,0.)
        sleeve_extra-=4.6*bell((v-549)/39)*max(f,0.)
        dz=-.14*rx*f*smoothstep((v-475)/105)
        ring.append((sign*(cx+(rx+dr+sleeve_extra)*f),cy-(ry+dr)*g,v+dz))
    return ring
for sign,label in ((1,'R'),(-1,'L')):
    ar=interp(sleeve,arm,1)
    patch(blouse,'02  |  Set-in sleeve  ·  '+label,ar,[serge],loop=True,flip=sign==1,sd=1,th=.86,off=0)
    cf=[(592,20.45),(592.75,21),(594.5,21.1),(599.45,21.1),(600.35,21.38),(604.25,21.38),(605.1,21.1),(609.3,21.1),(610.2,21.38),(614.1,21.38),(615,21.1),(623,21.1),(624.65,21),(625.5,20.55)]
    def cuff(v,r):
        t=(v-592)/33;cx=lerp(151,155,t);cy=lerp(5,7,t)
        return [(sign*(cx+r*sin(i*TAU/56)),cy-r*cos(i*TAU/56),v-.14*r*sin(i*TAU/56)) for i in range(56)]
    patch(blouse,'03  |  Double braid cuff  ·  '+label,[cuff(*k) for k in cf],[sea,stripe],lambda r,j:int(r in (4,8)),loop=True,flip=sign==1,sd=0,th=1.6)
    for j,vv in enumerate((594,623)):
        tube(blouse,'Cuff piping  '+label+' · '+str(j+1),cuff(vv,21.02),.28,edge,6,True)

# The trim follows the same pattern grid as the collar and changes direction on a mitred corner.
# Both sides are sewn together at the centre back (x=0).
stripe_d=[0,1.25,5,6.0,10.45,11.4,14.45,15.4,19.85,20.9,23.6]
def braid(t):return (6<=t<=10.45 or 15.4<=t<=19.85)
def rail(d):
    return (0,-86+.036*d,327-d,109+.17*d,-47.5+.08*d,326-d)
cape=[rail(d) for d in stripe_d]+[
 (0,-83.9,289,115.5,-44.8,291),(0,-82,270,119,-44.6,275),
 (0,-79,251,121.8,-43,261),(0,-74,230,123.4,-40,250),
 (0,-69,211,124.6,-35,242),(0,-66,201,125,-30,236),
 (0,-64.3,195,125,-24,231),(0,-63,192,125,-19,228.6),
 (10,-62,190.6,125,-13,227.1),(22,-57,190.3,125,-7,226.4),
 (33,-48,190.9,125,0,226.8),(39,-34,191.6,124,8,228.4),
 (40,-20,192.6,122,15,231.2),(38,-7,195.1,118,21,236.3),
 (34,5,200,111,27,242),(31,13,205,103,32,248),
 (28,18,213,93,37,253),(26,23.5,222,84,42,259),
 (23,30.5,233,75,47,264),(20,37.5,245,66,53,270),
 (18,45,256,56,60,277),(15,55,269,46,67,284),
 (12,66,284,36,74,290),(9,75.6,298,26,80,297),(6,85,309,16,87,307)]
def capepoint(r,w,sign=1):
    a,b,c,x,y,v=cape[r]
    e=smoothstep((r-16)/6)
    centre=1-w
    f=lerp(w*w,w,e)
    elev=lerp(c,v,w)
    x0=lerp(a,x,w)
    y0=lerp(b,y,f)
    # The collar descends over the shoulder instead of stretching flat between the neckline and the arms.
    bias=sin(w*pi)
    y0+=bias*lerp(-.8,1.42,e)
    y0+=smoothstep((r-23)/3)*lerp(8.6-smoothstep((r-30)/4),1.5,w)*(.3+.7*smoothstep((35-r)/3))
    elev-=.96*bell((r-20)/4)*bias
    elev+=bias*lerp(1.3,.7-3*smoothstep((r-30)/4),e)
    # tiny off-centre crimp from pressing
    elev+=.56*sin(3*w+sign*.33)*bell(r/14)*w
    y0+=.52*sin(8*w-.2+r*.11)*bell((r-7)/11)*w
    return (sign*x0,y0,elev)
dist=list(reversed(stripe_d))
def capew(r):
    a,b,c,x,y,v=cape[r]
    width=sqrt((x-a)**2+(y-b)**2+(v-c)**2)
    scale=min(.018,1./width)
    start=1.-dist[0]*scale
    return [start*t for t in (0,.025,.09,.17,.26,.36,.46,.56,.66,.76,.86,.951)]+[1-d*scale for d in dist]
def capemi(r,j):
    d=.5*(dist[j-12]+dist[j-11]) if j>=12 else 100
    b=.5*(stripe_d[r]+stripe_d[r+1]) if r<len(stripe_d)-1 else 100
    return int(braid(min(d,b)))
allv=[];ids=[];allf=[]
for sign in (1,-1):
    for r in range(len(cape)):
        start=len(allv)
        for j,w in enumerate(capew(r)):
            allv.append(capepoint(r,w,sign))
            if r and j:
                n=len(capew(r));ii=start+j
                face=(ii-1-n,ii-n,ii,ii-1)
                allf.append(face if sign==1 else face[::-1]);ids.append(capemi(r-1,j-1))
obj(collar,'04  |  Sailor flap · mitred braid',allv,allf,[sea,stripe],ids,1,1.65,-.5,True)
# Embroidered stylised crescent. Both arcs terminate at the two real circle intersections.
def moon():
    R,ri=9.58,8.1
    dx,dv=3.24,-3.57
    offset=hypot(dx,dv);alpha=atan2(dv,dx)
    u=acos((R*R+offset*offset-ri*ri)/(2*R*offset))
    w=acos((R*R-offset*offset-ri*ri)/(2*ri*offset))
    rows=[]
    for j in range(31):
        t=j/30
        a=alpha+u+(TAU-2*u)*t
        b=alpha+w+(TAU-2*w)*t
        line=[]
        for q in (0.,.17,.49,.83,1.):
            x=4.+lerp(R*cos(a),dx+ri*cos(b),q)
            v=289.+lerp(R*sin(a),dv+ri*sin(b),q)
            # table at v=270..303 interpolates centre depth
            y=-84.47-.086*(v-289)+.0028*x*x-.50*sin(q*pi)*sin(pi*t)
            line.append((x,y,v))
        rows.append(line)
    return rows
patch(collar,'05  |  Embroidered crescent',moon(),[brass],flip=False,th=.53,off=0,weld=True)

# A silk neckerchief feeds under the V, is pulled through a rolled loop and separates in two pointed tails.
for sign,lab in ((1,'R'),(-1,'L')):
    necker=[
       (217,29,23,3,1.6),(225,25.95,26,6,1.98),(237,22,32.5,8,2.9),
       (249,20,40.5,9,3.7),(262,18,48.2,10,4.1),(274,16,56,10,4.2),
       (286,13.9,65,10,4.3),(297,11.3,74.3,9.1,4.6),
       (305,8.3,83,7.6,4.9),(313,6.6,90.9,6.3,5.1),(319,5.4,93,5.15,4.5)]
    def sroll(v,x,y,rx,ry):
        row=[]
        for j in range(24):
            t=j*TAU/24;f=sin(t);g=cos(t)
            amp=1+.09*sin(3*t+v*.048)+.038*sin(6*t-v*.021)
            row.append((sign*(x+rx*f*amp),y+1.58*bell((v-264)/43)+.52*bell((v-283)/12)-ry*g*amp-rx*f*.155,v-rx*f*.135))
        return row
    patch(tie,'06  |  Kerchief fold  ·  '+lab,interp(necker,sroll,1),[red],loop=True,flip=sign==1,sd=1,th=.52,off=0)
    tail=[
       (316,5.5,93,4.8,1),(325,6.5,97,6,2.9),(334,9,102,8,4),
       (346,11.2,108,11.2,5.4),(364,14.7,113.8,14,6),
       (384,16,115.2,15.5,6.6),(400,17,114.2,13.6,5),
       (413,17.7,113.1,9.1,3.5),(425,18.5,112.3,4.8,1.9),(435,20.5,111.3,1.1,.35),(437.2,21.4,111,.36,.03)]
    def scallop(v,x,y,w,d):
        f=smoothstep((v-318)/36)
        if sign>0:
            y+=4.3*f
            v+=1.65*f
        else:
            y-=3.55*f
            v-=1.8*f
        row=[]
        for j in range(18):
            t=2*j/17-1
            fold=(.47*cos(3.8*t-.016*(v-343))+.143*sin(6*t+.03*v)+.42*sin(t*2.5+.032*v))
            xx=x+w*t
            yy=y+d*fold*smoothstep((438-v+sign*2)/16)-(.38-.12*sign)*t*w
            vv=v-(.25+.1*sign)*w*t
            row.append((sign*xx,yy,vv))
        return row
    patch(tie,'07  |  Bias cut tail  ·  '+lab,interp(tail,scallop,1),[red],flip=sign<0,sd=1,th=.28,off=0)
def knot(v,rx,ry,rot):
    out=[]
    for j in range(32):
        t=TAU*j/32
        a=sin(t);b=cos(t)
        x=rx*(1 if a>0 else -1)*abs(a)**.78
        y=-ry*(1 if b>0 else -1)*abs(b)**.79
        y+=.38*sin(t*4+rot)
        out.append((x+.48*v/11,93.8+y*.918+v*.397,316.6-y*.397+v*.918+.11*x))
    return out
loop=[(-11,12.2,7.8,.1),(-10.8,14.6,9,.1),(-9.5,15.6,9.5,.1),(-6,16,9.8,.3),(-4,15,9,.5),(-1,15,9.9,.65),(4.6,16,10.1,.81),(8,15.8,9,.92),(10,15.5,9.8,.96),(11.5,14,9.5,1),(11.7,12.9,8,1)]
patch(tie,'08  |  Silk keeper',interp(loop,knot,1),[red],loop=True,flip=True,sd=1,th=.64,off=0)

# Twenty pressed knife pleats. Each section doubles back into the skirt before lying over the next.
# Knife depth increases from the waistband to the hem and each pleat is given a different fall.
pleat=[(.108,-2.8),(.155,-1.2),(.226,-.49),(.44,.10),(.64,.25),(.838,.08),(.961,-.13),
       (.99,-.39),(1,-1.05),(.972,-1.51),(.82,-2.8),(.786,-3.55),(.799,-4.53),(.885,-5.10),(1.015,-4.72)]
drape=[
 (467,81,-47,72),(472,84,-49,73.5),(480,88,-52,75),(488,92,-56,77),
 (496,96,-61,80),(505,100,-65,83),(516,104,-70,86),(530,109,-76,89.5),
 (543,113,-81,92.5),(555,115.8,-85,94.7),(567,118,-88.5,96.8),
 (581,121,-93,99),(599,125,-97.5,101.5),(621,129.5,-102,104),
 (645,134.6,-106.5,107),(665,139,-110,109.5),(683,143,-112.7,111.8),
 (698,146,-114.6,113.8),(707,148,-115.6,114.8),(709.9,148.63,-115.9,115.1),
 (711,148.89,-116.15,115.3)]
def kilt(v,rx,back,front):
    h=(v-467)/244; sc=smoothstep(h)
    row=[]
    for j in range(20):
        for k,(p,d) in enumerate(pleat):
            a=TAU*(j+p-.49)/20
            t=a+.008*cos(a*6+1.4)*sc+.006*sin(a*4+.027*v)+.006*sin(a*2+v*.021)
            sn,cs=sin(t),cos(t)
            d=d*(1.03+.42*sc)*(.99+.043*sin(j*1.4))
            dr=.67*sin(7*a+.02*v)+.33*sin(4*a-.016*v)+d
            y=(back+front)/2-((front-back)/2+dr)*cs
            # Compression under the hanging sleeves, yielding below each hand.
            pinch=(15.6*bell((v-554)/41)+2.4*bell((v-565)/22)+1.35*bell((v-518)/30)+8.3*bell((v-719)/42))
            x=(rx+dr-pinch*bell((y-3)/31))*sn
            z=v+sc*(7.75*cs**2+.94*sin(5*a+1.5)+.76*cos(8*a)-.58*sin(3*a)+.31*d)
            row.append((x,y,z))
    return row
pleated=patch(skirt,'09  |  Knife-pleat skirt  ·  20 folds',[kilt(*k) for k in drape],[serge],loop=True,flip=True,sd=1,th=.32,off=0)
# Dark inner lining / fitted shorts, continuous cover below the waistband.
def fitted(v,x,y,rx,ry):
    return [(sign*(x+rx*sin(i*TAU/32)),y-ry*cos(i*TAU/32),v-2.8*sin(i*TAU/32)) for i in range(32)]
pant=[(513,36,4,36,47),(552,43,2,43,51),(584,48,-1,48,54),(612,54,-3,54,57),(637,60,-4,60,61),(647,62,-4,60.8,61),(661,63,-4,61,61),(664,63,-4,61.5,61.6),(666,63,-4,61,61),(666.3,63,-4,59.5,59.5)]
for sign,lab in ((1,'R'),(-1,'L')):
    patch(skirt,'10  |  Inner shorts  ·  '+lab,[fitted(*r) for r in pant],[percal],loop=True,flip=sign==1,sd=1,th=.95)
# Close the lining above the thighs.
cap=[[ (78*sin(i*TAU/52),3-56*cos(i*TAU/52),516) for i in range(52) ],[(0.,3.,516.)]*52]
patch(skirt,'11  |  Lining',cap,[percal],loop=True,flip=True,weld=True,th=.56)

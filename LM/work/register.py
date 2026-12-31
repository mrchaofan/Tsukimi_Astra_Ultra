from pathlib import Path
import sys,json,numpy as np,hashlib
sys.path.insert(0,'.agents/skills/blender-portrait-fit/scripts')
import fit_view,check_references
from PIL import Image
out=Path('月影/核对')
read=lambda path:json.loads(Path(path).read_text())
wr=lambda p,x:Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=1))
j=read('work/ev2.json')
l=read('work/landmarks.json')
allv=dict(zip(l['indices'],j['landmarks']))
def pt(i):
 x,y,z=allv[abs(i)];return [float(np.sign(i)*x),106-z,848-y]
# Input is the pixel center coordinate on work/ref.png (first two) or work/a.jpg (supplemental views).
# Mouth and chin reserved for review of oblique reconstructions.
imagepts={
 'front':[(3055,304,110),(-3055,279,110),(1820,328,107),(-1820,255,107),(2404,315,102.3),(-2404,268,102.6),(3111,291.5,135),(1872,303,139),(-1872,280,139),(3101,292,157.9),(2490,308.4,157.8),(-2490,275.4,157.8),(2852,353,98),(-2852,231,99),(2816,346,136),(3069,292,184.6)],
 'profile':[(1820,791,111),(2404,780,107),(3118,775,107),(3111,758,141),(1872,776,144),(3107,769,147),(3104,766,158),(2490,782,163),(3081,768,167),(3076,775.6,173),(3069,788,192.4),(2852,849,103),(2845,860,108),(2816,848.5,145.5)],
 'oblique':[(3055,201,242),(-3055,156,241),(1820,250,235),(-1820,123,234),(2404,219,223),(-2404,135,224),(3118,163,225),(3111,149,296),(1872,194,305),(3107,171,311),(3104,154,336),(2490,210,345),(3081,161,354),(3069,197,405),(2852,360,219),(2816,352,304),(2845,384,222)],
 'upper':[(3055,697,290),(-3055,652,278),(1820,744,290),(-1820,619,260),(2404,718,279),(-2404,632,261),(3118,667,277),(3111,646,344),(1872,692,350),(3107,670,357),(3104,657,378),(2490,708,386),(3081,662,393),(3069,692,430),(2852,866,248),(2816,850,327),(2845,883,253)]}
imagepts["angle_extra"]=[(3055,207,252),(-3055,162,254),(1820,259,245),(-1820,130,244),(2404,227,232),(-2404,145,234),(3118,169,239),(3111,151,310),(1872,203,320),(3107,179,329),(3104,161,356),(2490,220,363),(3081,164,373),(3069,204,431),(2852,388,233),(2816,375,324),(2845,416,231)]
angles=[(0,0),(90,0),(45,0),(45,25),(45,0)]
files=[]
for fn,region in [('参考图.png',['front','profile']),('work/angles.png',['oblique','upper']),('work/oblique.png',['angle_extra'])]:
 files.append(dict(id=region[0]+'source',path='../../'+fn,size=list(Image.open(fn).size),digest=hashlib.sha256(Path(fn).read_bytes()).hexdigest(),regions=region))
registry=dict(scope='full',files=files,required_parts=['eye','nose','mouth','chin'],views=[])
for n,(name,coords) in enumerate(imagepts.items()):
 orig=n<2
 wt,ht=files[n//2]['size'];W,H=(1168,1320) if orig else (1000,498) if n<4 else (570,570)
 req=dict(yaw=angles[n][0],elevation=angles[n][1])
 rows=[]
 for i,u,v in coords:
  group='eye' if abs(i) in [3055,1820,2404] else 'nose' if i in [3111,3118,3107,1872,-1872] else 'ear' if i in [2852,-2852,2845,2816] else 'chin' if i in [3069,3076] else 'mouth'
  rows.append(dict(id=str(i),xyz=pt(i),uv=[(u+.5)*wt/W-.5,(v+.5)*ht/H-.5],group=group,sigma=(2.1 if orig else 5.5)*(1.5 if group=='ear' else 1)*wt/W,role='check' if group=='chin' or (group=='mouth' and n>=2) else 'fit'))
 rec=dict(view=name,points=rows,requested=req)
 r=fit_view.fit_view(rec);a=r['free'];print(name,r['status'],[round(a[k],2) if a[k]!=None else None for k in ['yaw','elevation','roll','fit_rms_px','check_rms_px']])
 print('omissions',[(k,[round(b[x],1) for x in ['yaw','elevation']]) for k,b in r['leave_out'].items() if b and b['yaw'] is not None])
 wr(out/(name+'.json'),dict(input=rec,**r))
 cam=dict(yaw=a['yaw'],elevation=a['elevation'],roll=a['roll'],proof=name+'.json',stable=r['status']=='ESTIMATE')
 for k in ['yaw','elevation']:
  samples=[v[k] for v in [a,*r['leave_out'].values()] if v and v[k] is not None];cam[k+'_range']=[min(samples)-.5,max(samples)+.5]
 registry['views'].append(dict(id=name,kind='ai',pixels='pixel-'+name,mirrored=False,crop=[0 if n%2==0 else wt//2,0,wt//2 if n%2==0 and n<4 else wt,ht],baseline_visible=True,requested=req,camera=cam,parts=dict(eye='DESIGN',nose='DESIGN',mouth='DESIGN',chin='DESIGN')))
wr(out/'registry.json',registry)
r=check_references.audit(registry);wr(out/'coverage.json',r);print(str(r)[:650])

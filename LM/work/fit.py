import numpy as np, json
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from collections import defaultdict
v=np.load("work/v.npy")*1000; f=json.load(open("work/f.json"))
nt=len(v)
nb=[set() for i in v];di=[[] for i in v]
for face in f:
 for j,i in enumerate(face):
  nb[i].update([face[j-1],face[(j+1)%len(face)]])
  di[i].append(face[(j+2)%len(face)])
co=np.zeros((nt,nt))
for i in range(nt):
 n=len(nb[i]); co[i,i]=n*n
 for j in nb[i]:co[i,j]+=4
 for j in di[i]:co[i,j]+=1
L=csr_matrix(co/co.sum(1,keepdims=True)); p=L@v
mir=cKDTree(p).query(p*[-1,1,1])[1]
targets={}
def setpt(i,a,b,c):
 targets[i]=[a,b,c]
 if a!=0: targets[int(mir[i])]=[-a,b,c]
for i,y,z in [(3136,891,36),(3137,909,58),(3138,915,81),(3139,909,107),(3140,900,123),(3135,877,27),(3134,843,21),(3132,816,27),(3130,794,40),(3127,781,59),(3124,775,75),(3121,772.2,89.5),(3120,772.4,94),(3118,774.3,103.2),(3117,774.2,107.3),(3116,771.7,114),(3114,766.7,122.5),(3112,760.3,131),(3111,758.9,135),(3110,760,138),(3109,762.7,139.8),(3107,769,141.8),(3106,770.1,144.3),(3105,769.3,148.4),(3104,766.9,152.5),(3103,766.8,156),(3102,768.9,157.55),(3101,770.4,157.8),(3083,770.7,158.1),(3082,768.75,159.4),(3081,768.4,161.5),(3080,769.2,163.2),(3078,773.0,165.7),(3076,775.35,168.1),(3074,775.35,172.4),(3072,776.45,178),(3071,779.5,182.3),(3070,784.1,184.55),(3069,789.3,185.1),(3064,798,183.6),(3067,808.7,181.1),(3141,814.2,185.2),(3145,816.6,193.3),(3146,814.0,207),(3147,817.3,222)]:setpt(i,0,y,z)
for q in [(2736,32,855,31.9),(2198,39,877,44),(2190,47,882,72),(2236,43,817,53),(2271,21.6,788,58),(2249,50,813,98),(2741,43.5,795,91),(1942,24,779.3,92.6),(2026,25.2,778,89),(2352,9.6,773.7,92),
 (2247,51.4,816.3,113),(2167,50.35,809.3,126),(2151,46.9,800.7,134),(2245,47,817,140),(2157,44,810,149.6),(2160,40.2,812.8,158.5),(2161,40.1,824,158.7),(2009,45.6,834,143.5),(2531,41.3,846,153.7),(2798,35.4,846,169.6),(2604,33.8,853,179.5),(2786,33.5,845,184.2),(2534,31,871,140.4),(2816,60.7,848.7,137),(2852,60,843.7,99),(2845,63,858.6,105.4),(2836,62.9,855,113.1),(2877,51,835,137),
 (1980,9.4,778.4,172.6),(1922,12.2,780.7,174.7),(2381,17.9,785.4,174),(2152,27.5,793,165.4),(2712,43.7,793,126),
 (1899,15.2,780.6,116.6),(1872,12.0,774.3,139.3),(1995,10,774.6,131.4),(1902,11.3,776.2,140.9),
 (1887,3.7,766.9,151.8),(2482,3.4,767.1,155.7),(2030,3,768.8,157.35),(2137,3,769.2,159.15),(1953,3.9,769.9,163),(1883,4,771.7,164.34),
 (2490,16.45,780,157.55),(2486,12.85,773.25,155.9),(2493,13.05,775.25,159.5),(1952,9.8,772,161.85),(1917,19.5,780.3,157.8),(2045,13.2,774.4,149.9)]:setpt(*q)
top=[3055,1849,2505,1819,1813,2404,1818,1814,1815,1816,2746,1820]
bot=[3055,1817,1821,2502,1809,2406,1810,1811,2408,1812,3004,1847,3025,1820]
for indices,xs,zs in [(top,[12.6,13.15,14.4,16.25,19.1,22.95,27.1,30.9,33.9,35.5,36,36.25],[109.96,109.15,107.3,105.4,103.65,102.57,102.4,103,104.24,105.5,106.2,106.95]),(bot,[12.6,12.8,13.85,15.5,17.9,20.6,23.7,26.9,30,32.4,34,35.25,35.9,36.25],[109.96,110.26,110.3,110.6,111.4,111.92,112.16,112.0,111.45,110.57,109.61,108.62,107.6,106.95])]:
 for i,x,z in zip(indices,xs,zs):
  y=792.7-np.sqrt(max(6,13.5**2-(x-23.0)**2-(z-107.25)**2))-.35
  if x<16:y-=np.interp(x,[12.6,16],[1.5,0])
  setpt(i,x,y,z)
T=np.array(list(targets.values()));idx=np.array(list(targets.keys()))
base=v*[.649,.65,-.64]+[0,864,299]
def solve(sm,pt=idx,tgt=T):
 # Reference target is the Catmull-Clark limit of the surface, not a cage vertex.
 delta=tgt-(L@base)[pt]
 scale=1
 new=base.copy()
 for step in range(2):
  mod=RBFInterpolator(p[pt],delta,smoothing=sm,kernel='thin_plate_spline',degree=1)
  new+=mod(v)
  delta=tgt-(L@new)[pt]
 return new
def check(q):
 vv=L@q
 e=np.linalg.norm(vv[idx]-T,axis=1)
 tri=np.array([t for l in f for t in [[l[0],l[k],l[k+1]] for k in range(1,len(l)-1)]])
 def norm(v):
  w=v[tri];d=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]);return d/np.linalg.norm(d,axis=1)[:,None]
 flip=np.sum(norm(base)*norm(q),axis=1)<0
 return dict(rms=float(np.sqrt(np.mean(e**2))),maximum=float(e.max()),flips=tri[flip].tolist(),zones={str(i):round(float(u),3) for i,u in zip(idx,e)})
def neck(q):
 # reduce shoulder extension within the sailor blouse
 x,y,z=q.T.copy()
 t=np.clip((z-180)/21,0,1);t=t*t*(3-2*t)
 rad=np.sqrt(x*x+(y-848)**2)
 rf=np.clip(.96+.004*(z-195),.90,1.16)
 rn=np.interp(z,[180,192,198,209,236,282],[34,34.6,37,44,54,68])
 w=(1-t)+t*np.minimum(rf,rn/np.maximum(rad,1))
 q[:,0]=x*w
 q[:,1]=848+(y-848)*w
 return q
if __name__=='__main__':
 log={}
 for sm in [0.1,3.,10.,35.,85.,200.]:
  q=neck(solve(sm)); res=check(q);log[sm]=res
  print(sm,round(res['rms'],3),round(res['maximum'],2),len(res['flips']),res['flips'][:2])
 json.dump(log,open('work/fitlog.json','w'))
 q=neck(solve(10.))
 np.save('work/fitted.npy',q)
 json.dump(dict(indices=idx.tolist(),targets=T.tolist(),upper=top,lower=bot,upper_r=mir[top].tolist(),lower_r=mir[bot].tolist()),open('work/landmarks.json','w'))
 print('ranges')
 for h in range(20,210,10):
  section=(L@q); a=section[abs(section[:,2]-h)<5]
  if len(a):print(h,*a.min(0)[:2].round(1),*a.max(0)[:2].round(1))

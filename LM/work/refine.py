from fit import *
from scipy.ndimage import gaussian_filter1d
# Keep shoulder support completely within the jumper without collapsing neck loops.
def refine(q):
 x,y,z=q.T.copy()
 t=np.clip((z-181)/23,0,1);t=t*t*(3-2*t)
 c=np.interp(z,[180,193,211,233,278],[848,848,850,853,863])
 cap=np.interp(z,[180,192,198,211,235,280],[35.5,34,34,34.6,38.7,52.2])
 q[:,1]=(1-t)*y+t*(c+(y-848)*np.minimum(.92,cap/(np.maximum(abs(y-848),1))) )
 # tiny amount of individual variation
 q[:,2]+=.29*np.tanh(x/23)*np.exp(-((z-110)/28)**2)
 return q
# Tilt the lid folds and narrow palpebral aperture, maintain canthi.
def alter(q):
 x,y,z=q.T.copy();r=abs(x)
 blend=np.exp(-((r-23.7)/10.)**4-((z-107.3)/8.5)**2-((y-781)/15)**4)
 q[:,2]-=(z-106.0)*.165*blend
 a=np.exp(-((r-30)/9)**2-((z-109)/9)**2-((y-783)/12)**4)
 q[:,2]-=.38*a
 # soften lower lip and labiomental sulcus profile
 q[:,1]-=np.exp(-(x/12.)**2-((z-168)/4.4)**2-((y-774)/8)**2)*1.25
 return q

q0=solve(10.)
np.save('work/pre_neck.npy',q0)
q=alter(refine(neck(q0.copy())))
# Exclude chin from shoulder corrections, recenter the nape inside the back neck opening
w=np.clip((815-q0[:,1])/16,0,1)*np.clip((205-q0[:,2])/12,0,1)
q[:,1]+=(q0[:,1]-q[:,1])*w
x,y,z=q.T.copy()
w=np.exp(-((z-192)/16)**2)*np.clip((y-848)/16,0,1)
q[:,0]*=1-.099*w
q[:,1]-=w*3.6

print('refine',check(q)['rms'],len(check(q)['flips']))
ind=json.load(open("work/landmarks.json"))
ind['targets']=(L@q)[idx].tolist()
np.save("work/fitted.npy",q);json.dump(ind,open('work/guide.json','w'))

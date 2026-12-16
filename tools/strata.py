"""Seamless weathered bedrock for the sloping faces.

All joints, strata, iron staining and surface displacement are generated
in local metres. Fine grain uses the same Poly Haven CC0 rock samples
listed in Surfaces.txt. No photograph provides the shape of a hill.
"""
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as blur,zoom,map_coordinates
from texturec import sat,ss,sample,img,nor,normal_or_height
from pathlib import Path
import io,struct,numpy as np
N=1024

def make():
 rng=np.random.default_rng(160458)
 def fb(nx,ny,layers,decay=.61):
  result=0.
  for k in range(layers):
   n,m=int(nx*2**k),int(ny*2**k)
   seed=rng.standard_normal((m,n)).astype('f')
   result=result+decay**k*zoom(seed,(N/m,N/n),order=3,mode='grid-wrap',grid_mode=True)
  return (result-result.mean())/result.std()
 def soft(n,x):return blur(x,n,mode='wrap')
 v,u=np.indices((N,N),dtype='f')/float(N)
 # Resistant beds become shallow ledges, split by two sets of joints.
 warp=fb(7,9,6,.68);mottle=fb(16,26,5,.677);chips=fb(74,98,4,.809);grain=fb(216,273,3,.713)
 bed=fb(4,20,5,.542)
 x=u+.04*fb(3,4,6,.551)+.0126*warp+.0061*mottle+.00247*chips
 y=v+.032*fb(2,3,7,.504)+.00532*warp+.00514*mottle+.00168*chips
 def cells(b,dx,dy,count):
  box=np.array([dx,dy])
  rng2=np.random.default_rng(b)
  pts=rng2.random((count,2))*box
  tree=cKDTree(pts,boxsize=box)
  q=np.stack([x%1.,y%1.],axis=-1)*box
  d,idx=tree.query(q,k=2,workers=1)
  dx0=(q-pts[idx[:,:,0]]+box*.5)%box-box*.5
  normal=rng2.uniform(-1.,1.,(count,2))
  lift=(dx0*normal[idx[:,:,0]]).sum(axis=2)
  shade=rng2.normal(size=count)[idx[:,:,0]]
  return (d[:,:,1]-d[:,:,0]).astype('f'),shade.astype('f'),lift.astype('f')
 main,tone,planes=cells(43,8.,14.,117)
 joint,edge,angle=cells(41,19.,23.,384)
 seam=1.-ss(.0,.181,main)
 fracture=(1.-ss(.0,.131,joint))*ss(-.98,.61,warp+.25*mottle)
 line=np.abs(map_coordinates(bed,[y*N,x*N],order=1,mode='grid-wrap'))
 fold=(1.-ss(.0,.54,line))*ss(-1.21,.46,-warp+.6*bed)
 iron=ss(.21,1.664,bed+.65*warp+.364*mottle+.33*tone)
 field=.91*fb(5,5,6,.548)+.611*bed+.344*tone+.162*edge+.43*planes
 slab=soft(1.32,field)-.296*soft(2.27,seam)-.513*soft(.616,seam)
 height=slab-.74*soft(.991,fold)-.27*soft(.58,fracture)+.173*mottle+.089*chips+.034*grain+.13*angle
 z=soft(.728,height)
 gradient=nor(z,2.14)
 depth=ss(-2.022,1.153,z)
 cavity=np.minimum(0.,soft(.7,height)-soft(5.31,height))
 AO=.94+.06*depth+.341*cavity-.13*seam-.113*fracture-.121*fold
 coat=np.array([126.,119.,101.])[None,None,:]+iron[...,None]*[16.,2.,-8.]
 coat*=np.maximum(.41,AO+.121*tone+.073*edge+.041*warp+.046*mottle+.028*chips+.043*grain+.089)[...,None]
 mineral=sample('rock_08')
 dust=sample('rock_face_04')
 albedo=coat/255.+.519*(mineral-mineral.mean(axis=(0,1)))+.337*(dust-dust.mean(axis=(0,1)))
 norm=normal_or_height(np.dstack([gradient,ss(-2.5,2.2,height)]))
 return img(albedo),img(norm)
def save(dst=Path('game/data/strata.dat')):
 fres=make()
 buf=io.BytesIO()
 for i,p in enumerate(fres):
  p.save(Path('cache')/('strata%d.png'%i))
  tmp=io.BytesIO();p.save(tmp,format='JPEG',quality=94 if i==0 else 96,subsampling=0)
  buf.write(struct.pack('<I',tmp.tell()));buf.write(tmp.getvalue())
 path=dst.with_suffix('.build')
 path.write_bytes(buf.getvalue())
 path.replace(dst)
 print('Strata',buf.tell())
if __name__=='__main__':save()

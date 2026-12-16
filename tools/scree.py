"""Tileable fields at the scale of crags, grit and vegetation patches."""
from weather import wrapnoise
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
def make():
 rng=np.random.default_rng(1638)
 def fb(seed,n,count,decay=.645):
  m=sum(decay**i*wrapnoise(seed+i,n*2**i) for i in range(count))
  return m/m.std()
 def smooth(a,b,x):
  t=np.clip((x-a)/(b-a),0.,1.)
  return t*t*(3.-2.*t)
 def shift(signal,dx,dy):
  j,k=np.indices((1024,1024))
  return ndi.map_coordinates(signal,[j+dy,k+dx],mode='grid-wrap',order=1)
 def pack(a):return np.uint8(np.clip(127.5+53.*(a-a.mean())/a.std(),0.,255.))
 def blur(a,s):return ndi.gaussian_filter(a,s,mode='wrap')
 column=fb(477,19,6,.777);inset=fb(151,97,4,.732)
 warp=fb(128,32,5,.676);mottling=fb(61,159,3,.683)
 x=shift(column,warp*5.61,inset*2.15)
 split=1.-np.minimum(1.,np.abs(x))
 cracks=np.power(split,2.37)
 bed=blur(x*.85+1.02*split-.483*cracks+.25*inset+.149*mottling,.627)
 gradient=np.array([(np.roll(bed,-1,axis)-np.roll(bed,1,axis))*.5 for axis in (1,0)])
 light=bed-blur(bed,3.524)
 particles=blur(rng.normal(0.,1.,x.shape),.633)
 soil=fb(83,41,5,.821)
 shrub=smooth(.657,1.39,.143*x+.861*soil+.52*inset+.321*particles)
 vegetation=.232*soil+.293*mottling+.111*warp+.299*particles-1.48*shrub+.216*light
 chips=.376*light+.272*inset+.267*particles-.62*cracks+.185*mottling
 out=np.stack([pack(-gradient[0]),pack(-gradient[1]),pack(vegetation),pack(chips)],axis=-1)
 print('Scree',out.mean(axis=(0,1)),out.std(axis=(0,1)))
 Path('game/data/scree.dat').write_bytes(out.tobytes())
if __name__=='__main__':make()

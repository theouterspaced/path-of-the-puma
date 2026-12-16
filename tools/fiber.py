"""Generate a seamless, band-limited coat texture in the direction of growth.
The fine and coarse grains share a gently varying comb direction."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from pathlib import Path
N=1024
def make():
 r=np.random.default_rng(1335)
 def grain(along,across,tilt=0):
  x=r.standard_normal((N,N)).astype('f')
  h=gaussian_filter(x,(along,across),mode='wrap')
  return h/h.std()
 y,x=np.indices((N,N),dtype='f')
 bend=grain(26.,24.)*1.32+grain(11.,7.)*.59
 first=grain(6.,.53)
 layer=grain(14.3,1.61)
 y2=y+grain(24.,18.)*1.69+grain(7.,5.)*.51
 def warp(a,k):return map_coordinates(a,[y2,x+bend*k],order=1,mode='grid-wrap')
 groom=warp(first,1.)*.766+warp(layer,.76)*.294+warp(grain(4.,.37),.57)*.54+grain(.83,.44)*.174
 # Down the shaft, the guard hairs are darker just under the pale tips.
 edge=np.maximum(.0,warp(grain(8.73,.49),.84)-1.05)
 groom+=.612*edge-.37*np.roll(edge,5,axis=0)
 h=np.uint8(np.clip(.5+groom/groom.std()*.187,0.,1.)*255.)
 Path('game/data/fibers.dat').write_bytes(h.tobytes())
if __name__=='__main__':make()

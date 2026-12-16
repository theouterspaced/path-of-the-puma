"""Tile of crimped fibres, generated with periodic strokes and height gradients.
R and G carry the tangent slopes, B the soft occlusion and fibre colour."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, zoom
from pathlib import Path
from math import pi
def tile(n=512):
 rng=np.random.default_rng(6241)
 def field(count):
  u=rng.standard_normal((count,count))
  f=zoom(u,n/count,order=3,grid_mode=True,mode='grid-wrap')
  return f/f.std()
 rand=rng.uniform
 a=Image.new('L',(n*2,n*2),99)
 ink=ImageDraw.Draw(a)
 guides=field(7)
 k=np.linspace(-1,1,41)
 def stroke(p,t,v):
  x=p.real*2;y=p.imag*2
  for i in range(int(np.floor((x.min()-t)/n/2)),int(np.floor((x.max()+t)/n/2))+1):
   for j in range(int(np.floor((y.min()-t)/n/2)),int(np.floor((y.max()+t)/n/2))+1):
    ink.line(list(zip(x-i*n*2,y-j*n*2)),int(v),t,joint='curve')
 for i in range(2764):
  x,y=rng.integers(n,size=2)
  th=guides[y,x]*2.15+rand(-1.1,1.1)
  phase=k*rand(3.,7.5)+rand(-pi,pi)
  wave=np.exp(1j*phase)
  scale=rand(.48,1.65)
  strand=(k*rand(8.2,19.3)+wave*rand(2.,4.9))*np.exp(1j*th)
  p=x+1j*y+scale*strand
  hue=rand(126.,184.)
  stroke(p,int(scale*9)+3,hue*.562)
  stroke(p,int(scale*8),hue)
  for j in range(7):
   xy=p+rand(-2.18,2.18)*scale*wave+rand(-1.2,1.2)*np.exp(1j*th)
   stroke(xy,1 if j<5 else 2,hue+rand(-42,42.))
 u=np.array(a.resize((n,n),Image.Resampling.LANCZOS),float)/255.
 u=(u-u.mean())/u.std()
 noise=rng.standard_normal((n,n))
 texture=field(9)*.33+field(31)*.335+field(51)*.24+u*.79+noise*.122
 h=blur(texture,.693,mode='wrap')
 def slope(k):
  g=(np.roll(h,1,k)-np.roll(h,-1,k))*.282
  return g+.5
 return np.uint8(np.clip(np.dstack([slope(1),slope(0),.676+.137*texture]),0.,1.)*255+.5)
def write():
 Path('game/data/locks.dat').write_bytes(tile().tobytes())
if __name__=='__main__':write()

"""Periodic signed erosion field for low cloud. One byte per voxel."""
from pathlib import Path
import numpy as np, scipy.ndimage as nd, scipy.spatial as spatial
from struct import pack
import zstandard
def build(side=128):
 rng=np.random.default_rng(145019)
 grid=(np.arange(side,dtype='f')+.5)/side
 points=np.stack(np.meshgrid(grid,grid,grid,indexing='ij'),axis=-1)
 def cell(width):
  origin=np.indices((width,width,width),dtype='f').transpose(1,2,3,0)
  seeds=origin+rng.uniform(.053,.947,origin.shape).astype('f')
  space=spatial.cKDTree(seeds.reshape((-1,3)),boxsize=width)
  near,_=space.query(points*width,workers=3)
  print('Cumulus kernels',width,flush=True)
  return np.clip(1.-near.astype('f'),0.,1.)
 def shape(width):
  v=rng.standard_normal((width,)*3,dtype='f')
  return nd.zoom(v,side/width,order=3,grid_mode=True,mode='grid-wrap')
 vapour=shape(4)+.424*shape(8)+.245*shape(16)
 # Positive billows separated by incised grooves, with smaller features
 # appearing along the base edge as the larger masses drift overhead.
 tuft=.822*cell(5)+.436*cell(10)+.245*cell(21)+.136*cell(42)
 val=tuft+.156*vapour
 values=np.clip((val-val.mean())*(.167/val.std())+.5,0,1)
 raw=np.uint8(values*255.+.5).tobytes()
 comp=zstandard.ZstdCompressor(level=16).compress(raw)
 (Path('game/data')/'cumulus.dat').write_bytes(pack('<III',side,len(raw),len(comp))+comp)
 print('Cumulus texture',len(comp))
if __name__=='__main__':build()

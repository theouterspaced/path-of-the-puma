"""Adapted exposed groups of the MakeHuman HM08 base mesh and CC0 adult
shape targets. See game/legal/Figures.txt for contributors and license."""
from pathlib import Path
import numpy as np,functools
from collections import defaultdict
from math import *
@functools.lru_cache(None)
def read():
 coords=[]
 faces=defaultdict(list)
 for line in Path('research/mhbase.obj').read_text().splitlines():
  if line.startswith('v '):coords.append([float(x) for x in line.split()[1:4]])
  if line.startswith('g '):group=line.split()[1]
  if line.startswith('f '):
   indices=[int(x.split('/')[0])-1 for x in line.split()[1:]]
   for i in range(1,len(indices)-1):faces[group].append([indices[0],indices[i],indices[i+1]])
 f={k:np.asarray(v) for k,v in faces.items()}
 return np.asarray(coords),f
@functools.lru_cache(None)
def frame(sex,age):
 h,groups=read()
 v=h.copy()
 shape=list(Path('research').glob('mh_*-'+sex+'-'+age+'.target'))
 assert len(shape)==3
 for name in sorted(shape):
  assert 'CC0' in name.read_text()[:150]
  delta=np.loadtxt(name)
  v[delta[:,0].astype(int)]+=delta[:,1:4]/3.
 return v
def human(female=False,age=.19):
 name='female' if female else 'male'
 v=frame(name,'young')*(1.-age)+frame(name,'old')*age
 groups=read()[1]
 # Local +Z facing, meters
 v=v*.1
 v[:,1]-=v[groups['joint-ground'].ravel(),1].mean()
 b=groups['body']
 k=np.unique(b)
 v[:,1]-=v[k,1].min()-.01
 joints={name[6:]:np.mean(v[np.unique(tris)],axis=0) for name,tris in groups.items() if name.startswith('joint-')}
 return v,b,joints
if __name__=='__main__':
 for sex in (False,True):
  v,b,j=human(sex)
  print(sex,len(b),v[np.unique(b)].min(axis=0),v[np.unique(b)].max(axis=0))
  for k,val in j.items():
   if 'finger' in k or 'toe' in k or k.startswith('r-') or 'tongue-' in k:continue
   print(k,np.round(val,4))

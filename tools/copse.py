"""Locate alisos on moist soil and margins of tended fields.
These are landscape hypotheses based on regional pollen data. The
function only reassigns existing trees, preserving paths and clearances.
"""
from math import *
from collections import defaultdict
import numpy as np
from scipy import ndimage as ndi

def alders(W):
 from meshpack import RANGE
 rng=np.random.default_rng(10473)
 field=ndi.distance_transform_edt(W.field<.23)
 water=ndi.distance_transform_edt(W.wet<.15)
 updated={}
 tally=[0,0]
 for (cell,lod,kind),batch in sorted(W.nature.props.items()):
  if lod!=1 or not 1<=kind<=6:continue
  for row in batch:
   x,h,z=row[3],row[7],row[11]
   j,i=round(z)+RANGE,round(x)+RANGE
   if hypot(x-45,z-12)<163. or h>136. or abs(z)<247. and -295.<x<324.:continue
   stream=water[j,i]
   cultivated=field[j,i]
   chance=.0
   if stream<32.:
    # Clusters strongest in the floodplain and taper up cooler slopes.
    chance=.831*exp(-max(.0,stream-6.)*.083)
    chance*=.933+.252*cos(z*.063+x*.011)
   if cultivated<13.:
    chance=max(chance,.421*exp(-max(.0,cultivated-2.)*.158))
   if h>64.:chance*=.371
   if rng.random()>chance:continue
   form=int(rng.integers(7,10))
   updated[x,z]=form
   tally[0 if stream<15. else 1]+=1
 for (cell,lod,k),items in list(W.nature.props.items()):
  key=k%10
  if not (1<=key<=6 and k in [key,key+10,key+20]):continue
  unchanged=[]
  for row in items:
   species=updated.get((row[3],row[11]))
   if species is None:unchanged.append(row)
   else:W.nature.props[cell,lod,species+k-key].append(row)
  if unchanged:W.nature.props[cell,lod,k]=unchanged
  else:del W.nature.props[cell,lod,k]
 W.quantity('alder',len(updated))
 W.log('aliso trees, water %d, other field edges %d'%tuple(tally))
 return updated

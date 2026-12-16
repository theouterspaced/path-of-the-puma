"""One possible plot below the upper Qolqanpata andenes.

Seven pairs after Garcilaso V.2. Approximate position, season, appearance
and duration. Preserve the order of the permanent household assignments.
"""
from plan import q_at,Q_AXIS
from population import rot,row
from wayside import samples
import numpy as np

def sow(data,height):
 count=7
 s0,t0=68.82,15.926
 u=-1j*Q_AXIS
 center=q_at(s0,t0)
 data['plough']=row(center.real,center.imag,u.real,u.imag)
 # Each pair faces across one sod. Give each worker a different pose,
 # cloth and scale while both grips arrive at the common plot.
 a=[.969,.933,1.031,.958,.991,1.008,.946]
 b=[.911,.969,.936,.891,.953,.921,.924]
 dyes=[72,69,96,92,65,86,80,83,79,87,71,78,74,67]
 for i in range(count):
  q=center+Q_AXIS*((i-3)*1.685+[-.084,.043,.126,.0,-.1,.067,.102][i])
  delta=[-.012,-.008,.008,.0,.011,-.009,.003][i]
  for j,(model,act,scale,at) in enumerate([('p15','dig',a[i],q-.638*a[i]*u),
                                           ('p16','invert',b[i],q+.681*b[i]*u)]):
   direction=u*(1-2*j)
   y=float(samples(height,np.array([at]))[0])
   data['idle'].append(row(model,act,dyes[i*2+j],scale,.171+.624*((i*.731+j*.54)%1.),
                           at.real,y,at.imag,rot(direction),delta,q.real,q.imag))
 data['counts']['people']+=count*2
 return count*2

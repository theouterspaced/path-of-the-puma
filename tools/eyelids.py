"""Build the paired lids, a still cornea and a dark wet margin.

The two shared joints on the head translate in opposite directions.
The weights describe the distance to the line where the two lids meet.
"""
from math import pi
import numpy as np

def build(skin,eye,side,detail):
 count=40 if detail else 24
 x=np.sin(np.linspace(-pi/2,pi/2,count+1))
 arch=np.maximum(.0001,1.-x*x)**.726*(1.-.123*x*x)
 forward=np.array([.371*side,0.,-.928])
 right=np.array([.928*side,0.,.371])
 vertical=np.array([.0,1.,.0])
 def points(w,y,z):
  return eye+right*np.expand_dims(w,1)+vertical*np.expand_dims(y+w*.159,1)+forward*np.expand_dims(z,1)
 def grid(shape,col,weights=4,kind=0):
  surface=np.asarray(shape);m,n=surface.shape[:2]
  base=np.arange(m*n).reshape(m,n)
  i=base[:-1,:-1].ravel()
  triangles=np.column_stack((i,i+1,i+n,i+n,i+1,i+n+1)).reshape(-1,3)
  a,b=np.gradient(surface,axis=(0,1))
  normal=np.cross(b,a)
  if normal[m//2,n//2]@forward<0:
   normal=-normal
   triangles=triangles[:,::-1]
  skin.add(surface.reshape(-1,3),normal.reshape(-1,3),weights,triangles,col,kind)
 def a_bulge(u):
  return .00913-.00543*u*u
 line=-.00142*arch+.00073*arch*x
 # A tipped almond. The upper lid meets the iris closer to its centre.
 globe=[]
 for t in np.linspace(-1.,1.,17 if detail else 9):
  behind=.00384*t*t*arch
  globe.append(points(.0209*x,line+t*.0121*arch,a_bulge(x)-behind))
 grid(globe,(.156,.11,.083),4,2)
 for top in (True,False):
  surface=[];tones=[];w=[];m=[]
  sy=1. if top else -1.
  # spread at rest, forward distance, lid joint, hair and colour
  rim=(.01084 if top else .00978)
  rows=[(-.00031,.00171,1.,1,(.086,.055,.041)),
        ( .00047,.00205,1.,1,(.035,.022,.018)),
        ( .00125,.00229,.989,1,(.061,.038,.026)),
        ( .00183,.00189,.94,1,(.124,.079,.062)),
        ( .00268,.00112,.887,0,(.255,.184,.133) if top else (.301,.215,.149)),
        ( .00366,.00005,.774,0,(.41,.318,.232) if top else (.507,.414,.298)),
        ( .00584,-.00187,.65,0,(.457,.352,.265) if top else (.616,.535,.433)),
        ( .00891,-.00501,.367,0,(.561,.421,.302) if top else (.684,.599,.479)),
        ( .01216,-.00884,.0,0,(.623,.481,.347) if top else (.752,.661,.549)),
        ( .0157,-.015,.0,0,(.621,.498,.368))]
  for k,(width,out,weight,kind,color) in enumerate(rows):
   r=.0209+max(0.,width)*.533
   y=line+sy*((rim+width*.62)*arch+width*.38)
   z=a_bulge(x)+out-.00161*arch-.00234*x*x
   surface.append(points(r*x,y,z))
   weight=weight*arch
   wg=np.zeros((count+1,skin.bones),'f')
   wg[:,4]=1.-weight
   wg[:,7 if top else 8]=weight
   w.append(wg)
   tones.append(np.asarray(color)[None,:]*(1.-.138*x*x)[:,None])
   m.extend([kind]*(count+1))
  grid(surface,np.concatenate(tones),np.concatenate(w),np.asarray(m))
 # Taper the dark outer corner into the pale whiskery cheek ruff.
 for sign in [-1.,1.]:
  p=eye+right*sign*.0203+vertical*sign*.00331+forward*.00331
  skin.ellip(p,(.00345,.00182,.00341),(.129,.085,.063),4,1,None,1)

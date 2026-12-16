"""Lead travellers onto the deck between the two piers.

The roads sometimes meet the river obliquely. The side of a timber
bridge's sloping approach can stand well above the bank. Turn before
reaching it and keep the two lanes on the paving. Durations and people
on the road are independent of these local bends.
"""
from relief import RIVERS,BRIDGES,river_at,deck,ss,sample_terrain
import numpy as np

def adjust(cast,terrain):
 # river, station, type of movement. These five directions are among
 # the steeper turns just upstream or downstream of an abutment.
 alignments=((0,-515,False),(0,755,True),(0,958,False),(1,-175,False),(1,660,False))
 spans=[]
 for i,crossings in enumerate(BRIDGES):
  for station,d,_ in crossings:
   p,_,w,tangent=river_at(RIVERS[i],station)
   spans.append((p,1j*tangent,w*.5+1.38,d*.5,deck(i,station,d)+.036))
 def height(point):
  soil=sample_terrain(terrain,point)
  for p,u,h,r,level in spans:
   if abs(point-p)>h+r+3.:continue
   q=(point-p)/u
   if abs(q.imag)>r+.36:continue
   factor=ss(h+2.62,h-.059,abs(q.real))
   if factor>0.:return (1.-factor)*soil+factor*level
  return soil
 for rid,z,along_bank in alignments:
  center,_,stream_width,bearing=river_at(RIVERS[rid],z)
  axis=1j*bearing
  width=next(d for station,d,_ in BRIDGES[rid] if station==z)
  half=.5*stream_width+1.38
  for duration,points,party in cast['paths']:
   p=np.asarray(points)
   x=p[:,0]+1j*p[:,2]
   if min(abs(x-center))>half+3.65:continue
   local=(x-center)/axis
   head=local.real
   edge=local.imag
   if along_bank:
    # Here one path ends beside the approach. Go around the foot
    # of its sloping apron and allow space to turn on the bank.
    if not (0.<edge[-1]<width*.5 and -half-3.<head[-1]<-half):continue
    if abs(edge[-5]-edge[-1])<4.:continue
    f=ss(width*.5+9.1,width*.5+.177,edge)*ss(-half-4.25,-half-2.22,head)
    revised=np.minimum(head,-half-3.85)
    change=f*(revised-head)
   else:
    on_deck=(np.abs(head)<half)&(np.abs(edge)<.5*width)
    if np.sum(on_deck)<2 or np.ptp(head[on_deck])<half:continue
    # Preserve the direction of arrival. Give up only the amount
    # of lateral offset necessary at the narrowest cross-section.
    f=ss(10.741,2.02,np.abs(head)-half)
    if z==958:f=ss(6.4,1.57,np.abs(head)-half)
    if rid==0 and z==-515:
     # The uphill side fans out obliquely into a separate stone landing.
     # Retain this approach, ending on the landing below its first step.
     f[head>.0]=.0
    limit=.5*width-1.63
    change=1j*f*np.clip(np.clip(edge,-limit,limit)-edge,-1.764,1.764)
   target=x+change*axis
   for i in np.where(abs(change)>.00002)[0]:
    at=target[i]
    y=height(at)
    points[i]=[round(float(a),4)for a in [at.real,y,at.imag]]
   if rid==0 and z==-515 and abs(x[-1]-complex(-606.708,-510.8))<.5:
    aim=x[-1]-x[-2]
    aim/=abs(aim)
    for j in range(5):
     f=ss(5.,0.,float(j))
     at=x[-1-j]-.76*f*aim
     y=points[-j-1][1]
     if 0<j<4:y-=f*.068
     points[-j-1]=[round(float(a),4)for a in [at.real,y,at.imag]]
 # A group approaching the bottom of a flight turns to go home. Turn
 # on the landing so neither foot rests on the first riser in a pivot.
 for _,points,_ in cast['paths']:
  end=complex(*points[-1][::2])
  if abs(end-complex(451.853,-318.577))>.3:continue
  axis=end-complex(*points[-2][::2])
  axis/=abs(axis)
  for k in range(10):
   pt=points[-k-1]
   p=complex(*pt[::2])-1.241*ss(10.,0.,float(k))*axis
   points[-k-1]=[round(float(a),4)for a in [p.real,sample_terrain(terrain,p),p.imag]]

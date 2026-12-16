"""People of different generations. Studio models in the common relaxed
bind pose, with proportions marked for the same change across all LODs.
Guaman Poma, Nueva corónica, pp. 198–232, informs selected roles and
garments. Scenes, numbers, hairstyles and ages are interpretations."""
import random
from people import *
from distant import person
from collections import Counter

# Age is encoded above the six material bits. Head proportions are
# applied after eyelid, jaw and hair motion on the shared facial rig.
ELDER, YOUTH, CHILD = 1,2,3
APPEARANCES = {
 'p9': (ELDER,False,1), 'p10': (ELDER,True,3),
 'p11': (YOUTH,False,0), 'p12': (YOUTH,True,0),
 'p13': (CHILD,False,0), 'p14': (CHILD,True,3)}

def portrait_target(v,j,female,stage):
 if stage==ELDER:return v
 # Blend the face in local coordinates around the eye midpoint. Limit
 # the age targets to the exposed face above the collar. Keep the same
 # eyeball centres, lip detail and cloth attachment.
 form=hm.frame('female' if female else 'male','child')*.1
 groups=hm.read()[1]
 eye=form[np.unique(groups['joint-l-eye'])].mean(0)
 pivot=j['l-eye']*[.0,1.,1.]
 delta=form-eye*[.0,1.,1.]
 scale=np.array([j['l-eye'][0]/eye[0],1.059,1.081])
 relative=v-pivot
 mask=ss(-.131,-.075,relative[:,1])*ss(.133,.084,np.abs(relative[:,0]))
 mask*=ss(-.102,-.046,relative[:,2])
 # Preserve the existing close fit between the lids and the eye.
 mask*=1.-.88*np.exp(-((np.abs(relative[:,0])-.029)/.024)**2-(relative[:,1]/.015)**2)
 amount=(.432 if stage==YOUTH else .725)*mask[:,None]
 return mix(v,pivot+scale*delta,amount)

def heads(m,stage,female,cut):
 # Adult shoulders and hairlines differ from the two younger groups.
 # All three share the same joint sockets with the rest of the population.
 physical={ELDER:.975,YOUTH:.067,CHILD:.0}[stage]
 version={ELDER:.313,YOUTH:.42,CHILD:.19}[stage]
 v,f,j=hm.human(female,physical)
 first=len(m.pieces)
 face_setup(m,portrait_target(v,j,female,stage),f,j,female,version,[0.,1.,.081,.0][stage])
 arms(m,v,f,j,female,cut==1 or female and cut!=3,False)
 legs(m,v,f,j,female)
 dress(m,female,cut)
 if stage==ELDER:
  if female:dress_pins(m)
  headwear(m,female,0,EYE_Y,style='gather' if female else 'mature')
 else:
  headwear(m,female,0,EYE_Y,style='crop' if stage==YOUTH else 'play')
 for buffer,indices in m.pieces[first:]:
  p=buffer[:,:3]
  ink=np.rint(buffer[:,13]*255.).astype(int)
  if np.all(ink==SKIN) and p[:,1].max()>1.49:
   # Add depth to the folds on the cheeks, and soften the lower
   # facial profile for the youngest age group.
   x,y,z=p.T.copy()
   # Set the scalp below the combed hairline, including the
   # transition from the forehead to the temple.
   top=ss(1.566,1.59,y)
   high=ss(1.563,1.601,y)
   p[:,2]-=(z-.003)*(.118*top*ss(.031,.071,z)+.03*high)
   p[:,0]-=x*high*.047
   side=abs(x)
   front=ss(.038,.079,z)
   if stage==ELDER:
    fold=front*ss(1.47,1.486,y)*ss(1.526,1.504,y)
    seam=side-.023-.429*(1.49-y)
    cut0=fold*np.exp(-(seam/.0039)**2)
    pad=fold*np.exp(-((seam-.012)/.012)**2)
    p[:,2]+=.0019*pad-.0015*cut0
    slip=ss(1.54,1.477,y)*ss(1.423,1.48,y)*front
    p[:,1]-=.0033*slip*ss(.012,.033,side)
    p[:,2]+=.0011*slip*np.cos(x*66.)
    buffer[:,10:13]*=(1.-.145*cut0[:,None])
   else:
    amount=.58 if stage==YOUTH else 1.
    # The neck of a child meets the jaw higher, the cheek is
    # rounder and slightly closer to the mouth.
    throat=ss(1.395,1.432,y)*ss(1.497,1.451,y)
    p[:,0]*=1.-.116*amount*throat
    p[:,2]*=1.-.094*amount*throat

    width=ss(1.548,1.502,y)*ss(1.427,1.488,y)
    jaw=width*ss(.031,.076,z)*ss(.056,.022,side)
    p[:,0]*=1.+.041*amount*width*ss(1.529,1.454,y)
    p[:,2]+=.0026*jaw*amount
    p[:,0]*=1.-.031*amount*ss(1.464,1.521,y)*ss(1.563,1.533,y)*ss(.044,.057,side)
    dye=np.exp(-((side-.041)/.023)**2-((y-1.505)/.018)**2)*ss(.029,.071,z)
    buffer[:,10:13]*=(1.+amount*dye[:,None]*np.array([.053,-.062,-.036]))
    under=np.exp(-((side-.008)/.010)**2-((y-1.51)/.008)**2)*ss(.081,.101,z)
    buffer[:,10:13]=.035+.965*buffer[:,10:13]
    buffer[:,10:13]+=(.148*amount*under)[:,None]
    # Smooth resolved cheek planes under the eye without moving
    # the eyelids, lips or their geometry.
    if m.quality:
     from scipy.sparse import coo_matrix
     idx=indices-indices.min()
     i,j=np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]).T
     edge=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(p),len(p))).tocsr()
     edge=edge+edge.T
     count=np.maximum(1.,np.asarray(edge.sum(axis=1)))
     w=ss(.018,.043,side)*ss(.075,.066,side)*ss(1.556,1.514,y)*ss(1.435,1.477,y)*ss(.013,.033,z)
     weight=.681*w[:,None]
     for _ in range(m.q(0,2,7)):
      p[:]=mix(p,edge@p/count,weight)
      buffer[:,3:6]=unit(mix(buffer[:,3:6],edge@buffer[:,3:6]/count,weight))
    zone=np.exp(-((side-.046)/.022)**2-((y-1.513)/.025)**2)*ss(.022,.071,z)
    p[:,2]+=.0036*amount*zone
    p[:,0]+=.0014*amount*zone*np.sign(x)
    p[:,2]-=.0032*amount*np.exp(-((y-1.517)/.017)**2-(x/.013)**2)*ss(.094,.111,z)
  if stage in (YOUTH,CHILD) and female:
   # A shorter but still fully overlapping wrap above the ankle.
   if np.any(ink>=3) and not np.any(ink==LEATHER) and p[:,1].min()>.117:
    p[:,1]+=ss(.487,.138,p[:,1])*(.069 if stage==YOUTH else .039)
  if stage==ELDER and np.all(ink==SKIN) and p[:,1].max()<1.45:
   buffer[:,10:13]*=np.array([.932,.946,.949])

def age_code(m,stage):
 for buffer,indices in m.pieces:
  assert np.all((buffer[:,13]*255.)<63.1)
  buffer[:,13]+=(stage*64.)/255.

def build():
 from usuta import PeopleAtlas
 ar=PeopleAtlas('ages')
 for name,(stage,female,cut) in APPEARANCES.items():
  def put(m):
   heads(m,stage,female,cut)
   age_code(m,stage)
  ar.models(name,put)
  m=Model(0)
  person(m,cut*2+int(female))
  age_code(m,stage)
  ar.add(name+'3',m.encode())
 ar.finish({})
if __name__=='__main__':build()

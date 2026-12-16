"""Field garments, implements and the small patch of worked soil.
Colours, bindings and individual details are interpretive. Compare
Garcilaso V.2 and Cobo XIV.8 for two different accounts of a taclla.
"""
from people import *
import distant
from chakra import BLADE,PEG,EARTH,CLUMP
WOOD=38
def stick(m,tiny=False):
 # A broad hard point with flat front and rounded back. The narrower
 # shaft has a bent upper end, reached by the right hand.
 seg=m.q(6,10,18)
 if tiny:
  m.tube([[0,0,0],[0,1.48,0],[0,1.61,-.057]],[.034,.029,.022],col('b59172'),0,BLADE,4)
  m.tube([[0,PEG,0],[.254,PEG,0]],.023,col('bf915f'),0,BLADE,4)
  return
 def flatten(p,t):
  z=p[:,:,2]
  p[:,:,2]=np.where(z>.009,.009+.159*(z-.009),z)
  return p
 blade=[(.0,.024,.002),(.015,.036,.009),(.063,.043,.017),(.206,.043,.021),
        (.314,.041,.022),(.394,.033,.021),(.533,.026,.014),(.59,.005,.011)]
 m.ring(blade,seg,col('72401d'),WOOD,BLADE,shape=.483,warp=flatten)
 cane=[(0,.327,.006),(0,.45,.006),(0,.523,.004),(0,.601,0),(0,.94,0),
       (0,1.367,0),(0,1.465,-.005),(.0,1.547,-.025),(.0,1.591,-.058),(.0,1.599,-.104)]
 m.tube(cane,[.021,.026,.028,.025,.021,.0203,.021,.023,.024,.019],
        np.stack([col(q)for q in ('7d4021','85491f','8c522c','9b5e35','996039','ab7046','995f3a','844822','8f5633','ad7649')]),
        WOOD,BLADE,seg,True)
 # A pair of tightly bound bars leave a broad bearing for the sandal.
 for side in [-1,1]:
  z=.033*side
  m.tube([[-.069,PEG,z],[-.044,PEG,z],[.044,PEG,z],[.209,PEG,z],[.258,PEG+.003,z]],
         [.014,.021,.023,.02,.016],col('975932'),WOOD,BLADE,seg,True,.916)
 if not m.quality:return
 # Cross the turns behind the blade. Upper bindings overlap the splice.
 cord=['976640','d59d61','dbae7a']
 for i in range(m.q(0,4,7)):
  y=.423+.009*i
  a=np.linspace(0,tau,m.q(6,11,17))
  knot=np.array([.032*np.sin(a),y+.0016*np.cos(2*a+i*.51),.029*np.cos(a)+.004]).T
  m.tube(knot,.0051,col(cord[i%3]),0,BLADE,m.q(3,4,6))
 for i,x in enumerate([-.042,.049,.058,.067,.211,.221,.23]):
  a=np.linspace(.0,tau,m.q(6,14,23))
  knot=np.array([x+.0014*np.sin(2*a),PEG+.0227*np.sign(np.sin(a))*abs(np.sin(a))**.65,.0512*np.cos(a)]).T
  m.tube(knot,.00516,col(cord[(i+1)%3]),0,BLADE,m.q(3,4,6))
 for side in [-1.,1.]:
  for j in range(m.q(1,1,3)):
   x=.045+j*.007
   points=[[x,PEG+.005,.048*side],[x,PEG+.023,.034*side],[.016,.427,.023*side],
     [-.021,.422,.025*side],[-.049,.389,.052*side],[-.048,.36,.052*side],
     [-.029,.329,.024*side],[.018,.328,.023*side],[x,PEG-.013,.057*side],[x,PEG+.006,.049*side]]
   m.tube(points,.0038,col(cord[j]),0,BLADE,m.q(3,4,6))
 if m.quality==2:
  for i in range(15):
   y=.008+(i*.0177)%.047;x=-.034+.068*(i*.768%1)
   m.tube([[x,y,.009],[x+.0008,.065,.0105],[x-.001,.176,.0106]],[.0005,.001,.0001],col('ae7950'),0,BLADE,3)

def crest(m,tiny=False):
 # Upright feathers tucked in a wrapped band. This is a reading of
 # the clothing in Guaman Poma's August drawing, not a named ruler.
 if tiny:
  m.tube([[.0,1.592,.064],[.0,1.809,.033]],[.033,.011],.898,TRIM,HEAD,3)
  return
 # Round ear ornaments and a pair of different-height plumes.
 for side in (-1,1):
  p=arr(.087*side,EYE_Y-.042,-.002)
  m.ellip(p,(.011,.028,.029),.96,JEWEL,HEAD,m.q(0,1,2))
  if m.quality:
   a=np.linspace(.0,tau,m.q(10,16,24))
   rim=p+np.array([np.zeros_like(a)+.009*side,.024*np.cos(a),.024*np.sin(a)]).T
   m.tube(rim,.00233,.802,JEWEL,HEAD,5)
   m.ellip(p+arr(.0105*side,.0,.0),(.003,.014,.014),.873,JEWEL,HEAD,1)
 for index,(side,y,lean) in enumerate([(-1,.215,-.396),(1,.261,-.204)]):
  count=m.q(6,12,22)
  line=np.linspace(.0,1.,count)
  x=side*(.009+line*.017+.022*line**2)
  pt=np.column_stack([x,1.584+y*line,.077+lean*y*line**2])
  width=.022*np.sin(pi*line**1.526)**.566
  width[:1]=.001;width[-1]=.0019
  pos=np.repeat(pt[:,None,:],3,1)
  pos[:,0,0]-=width
  pos[:,2,0]+=width
  pos[:,::2,1]-=width[:,None]*.52
  pos[:,::2,2]-=width[:,None]*.37
  color=[col('aa3825'),col('f0a73d')][index]
  tint=np.broadcast_to(color,(count,3,3)).copy()
  tint*=.82+.185*line[:,None,None]
  tint[line>.761]*=arr(.48,.41,.463)
  tint[(line>.593)&(line<.702)]=col('f2d68e')
  m.add(pos.reshape(-1,3),grid(3,count),tint.reshape(-1,3),0,HEAD,two=True)
  if m.quality:m.tube(pt+.0002,[.0018*(1.12-.942*t)for t in line],col('d39964'),0,HEAD,4)
def lead(m):
 inhabitant(m,False,1,True,True)
 from chakra import SEAM,RIBS
 for vv,_ in m.pieces:
  active=(vv[:,1]<.9)&np.isin(np.rint(vv[:,13]*255),[7,28])
  if not np.any(active):continue
  angle=np.rad2deg(np.arctan2(vv[active,0]/.201,(vv[active,2]-.016)/.17))
  position=np.interp(angle,np.r_[SEAM,180.],np.arange(len(SEAM)+1))
  k=np.floor(position).astype(int)
  vv[active,8]=RIBS[k%len(SEAM)]+32*RIBS[(k+1)%len(SEAM)]
  vv[active,9]=position-k
 crest(m)
 stick(m)
def partner(m):
 inhabitant(m,True,1,False)
def soil(m):
 rng=np.random.default_rng(6150)
 # Cut sod and detached corners, lifted and turned by the two workers.
 for j,(x,z,rx,rz) in enumerate([(0,0,.127,.114),(-.103,.009,.054,.073),(.083,-.058,.062,.071),(.093,.057,.053,.055)]):
  bone=EARTH+j
  y=.008 if j else .0
  m.ellip((x,y,z),(rx,.055 if not j else .047,rz),col('694833' if not j else '775038'),0,bone,m.q(1,1,2),bump=.129)
  for i in range(m.q(0,3,9)):
   rnd=rng.uniform
   a=rnd(.0,tau)
   r=rnd(.46,.949)
   root=arr(x+rx*r*cos(a),-.026,z+rz*r*sin(a))
   m.ellip(root,(.016,.019,.017),col(str(rng.choice(['9b7051','79573a','4b3022']))),0,bone,1,bump=.224)
   # Fibrous roots hang from the underside of the sod.
   end=root+arr(rnd(-.016,.016),-rnd(.019,.043),rnd(-.017,.018))
   m.tube([root,.5*(root+end)+arr(.008,-.003,.0),end],[.0029,.002,.00071],col('b2935d'),0,bone,3)
def ridges(m):
 # A short section of a furrow assigned to each pair, kept fixed even
 # as a worker stands and steps aside. The actor origin is at the pole.
 r=np.random.default_rng(931)
 for j in range(m.q(9,21,38)):
  x=r.uniform(-.764,.764)
  z=CLUMP+r.uniform(-.21,.323)
  h=r.uniform(.01,.065)
  if abs(x)<.19 and abs(z-CLUMP)<.248:h*=.215
  m.ellip((x,-.017,z),(r.uniform(.043,.139),h,r.uniform(.049,.118)),col(str(r.choice(['845c41','765137','64412b','957054']))),0,0,1,bump=.19)
 for j in [-1,1]:
  for k in range(m.q(1,2,5)):
   q=arr(j*(.37+.037*k),.011,CLUMP+.183)
   m.tube([q,q+arr(.048,.005,.035),q+arr(.129,-.005,.076)],[.007,.005,.002],col('ac884b'),0,0,4)
def models(ar):
 ar.models('p15',lead)
 ar.models('p16',partner)
 for k in [15,16]:
  m=Model(0);distant.person(m,2 if k==15 else 3)
  if k==15:crest(m,True);stick(m,True)
  ar.add('p%d3'%k,m.encode())
 for name,fn in [('clod',soil),('worked',ridges)]:
  for i in [1,2]:
   m=Model(i);fn(m);ar.add(name+str(i),m.encode())

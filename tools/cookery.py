"""A carved stirring paddle. Neither its form nor the particular contents
of a hearth can be established from the plans. Both are artistic choices."""
from actor_mesh import *
# Right hand anchor, in the bind pose.
GRIP=arr(.031,-.093,.037)

def pose(A,lift=0.):
 # The thumb lies on the upper end of the shaft. The wrist comes from
 # the outer side of the vessel. Shift the weight back before standing.
 a=2.*A
 target=mix(arr(-.167+.045*cos(a),.813+.026*sin(a+.523)+.019*cos(A),.617+.044*sin(a)),arr(-.236,.944,.511),lift)
 normal=unit(mix(arr(-.13,.74,-.664),arr(-.15,.922,-.43),lift))
 rear=arr(-.877,-.282,-.391)
 inward=unit(np.cross(rear,normal))
 palm=np.stack([inward,np.cross(normal,inward),normal],1)
 return target-palm@GRIP,palm

def paddle(m):
 # Thin down the sides and flatten the blade. The origin is in
 # the bowl. Positive Y follows the shaft towards the hand.
 near=m.quality==2
 path=[(-.043,.004,.003),(-.038,.018,.004),(-.019,.028,.006),(.007,.027,.007),(.032,.019,.009),(.049,.012,.01),(.104,.009,.009),(.256,.0087,.0087),(.521,.011,.011),(.625,.012,.012),(.632,.006,.006),(.633,.001,.001)]
 n=14 if near else 7
 p=[];ink=[]
 for j,(y,rx,d) in enumerate(path):
  for k in range(n):
   a=(k+.5)*tau/n
   x=rx*cos(a)
   z=d*sin(a)
   # A shallow concavity on the wider face.
   z+=.009*(x/.028)**2*ss(.055,.013,y)
   p.append([x,y,z])
   tone=.737+.21*ss(-.012,.056,y)+.104*cos(a*4.)
   ink.append(col('bd8750')*tone)
 m.add(np.array(p),grid(n,len(path),True,True),np.array(ink))

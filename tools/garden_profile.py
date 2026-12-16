"""Reconstruction of the agricultural shelves beside the Saphi.

Three buried changes of level along Pampa del Castillo above Avenida
El Sol are described by Beltrán-Caballero (2013), pp. 128–129. No
surviving elevations for an entire terrace are assumed. A graded platform
under the compound removes modern roof heights from the radar model.
"""
from meshpack import *
from plan import *
u=SUN_U
T=sun_at
P=(202+294j,city_at(26,151))
B=(144.47651+337j,236.57831+446.39118j)
AX=U(P[1]-P[0])
DN=AX*1j
AL=[U(b-a) for a,b in zip(P,B)]
D=abs(P[1]-P[0])
BD=abs(B[1]-B[0])
def row(s,d):
 # Distance s along Pampa del Castillo, distance d toward the river.
 # Both transverse streets are preserved as their directions diverge.
 f=s/D
 return mix(P[0]+AL[0]*d,P[1]+AL[1]*d,f)
def height(s):
 return -3.039-5.348*s/D
def coords(x,z):
 # Analytic inverse across each of the slightly oblique terraces.
 q=x+z*1j
 along0=-((q-P[0])/AL[0]).imag
 along1=-((q-P[1])/AL[1]).imag
 along=D*along0/np.maximum(65.,along0-along1)
 d=((q-P[0])/AX).imag
 scale=det(AX,AL[0])+(det(AX,AL[1])-det(AX,AL[0]))*(along/D)
 return along,d/np.maximum(.8,scale)
# Front edge of each revetment. The height is a little lower at the lip
# than on the main street. Last column is the drop to the next shelf.
FACES=[(4.12,.0,1.494),(9.77,1.494,4.731),(29.817,6.225,2.712),(51.57,8.937,.87)]
def levels(g,water_distance):
 from relief import ss,rect,layout,grade
 s=rect(12,85,508,512)
 X,Z=layout(s)
 a,x=coords(X,Z)
 # Restore the broad platform in the compound. Lower the surface a
 # little towards the far side on the crest of the Tullumayu terraces.
 slope=height(a)-.835*ss(41.,148.,-x)
 alpha=ss(-185.,-123.,x)*ss(-205.,-34.,a)*(1.-ss(D-8.,D+19.,a))
 alpha*=(1.-ss(4.,51.,x))*ss(3.11,8.6,water_distance[s])
 grade(g,s,slope,alpha)
 # Returns beneath the river-side block on the north of the first stairs.
 s0=height(a)
 upper=s0
 for d,h,drop in FACES:
  upper=upper-drop*ss(d-2.344,d-1.331,x)
 # Leave the open channel and the shoulder of the apron intact.
 blend=ss(2.63,8.03,water_distance[s])*ss(-2.,1.47,x)
 blend*=1.-ss(55.,70.,x)
 blend*=ss(-65.,-7.,a)*(1.-ss(D+3.,D+27.,a))
 grade(g,s,upper,blend)

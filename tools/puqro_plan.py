"""Alignment of the Puqro reach of the Tullumayu.

Station measurements on sheet 06 (Torres and Guevara, 2006, as
reproduced in Sánchez Pari and Pérez Gil, 2026). See also mollo.py.
The waterway in plan runs SW when the deflections of the adjacent
road and earthworks are fitted. Bank spacings taper to less than
two metres at the lower end. Allow some uncertainty in the two
independently drawn sides and the amount subsequently lost.
Interpolate onto the valley surface at either end. The two bridges,
occupation of the site and degree of completion c.1450 are inferred.
"""
from math import sqrt
# (X east, Z south, upper bank, water width) in metres
PROFILE=[
 (100.29,-1355,184.29,3.25),
 (99.61288,-1339,181.362,3.255),
 (103.714,-1323,179.717,3.257),
 (114.63,-1304,176.741,3.301),
 (130.39,-1287,174.111,3.329),
 (138.271,-1275,172.674,3.37),
 (141.441,-1267.32,171.619,3.489),
 (139.61,-1258.12,170.184,3.778),
 (123.21,-1234.,166.569,3.932),
 (96.58,-1194.,163.471,4.81),
 (86.69,-1179.,162.983,5.326),
 (78.748,-1166.774,162.638,5.678),
 (64.91,-1149.,162.071,4.195),
 (48.832,-1125.,161.117,4.037),
 (26.46,-1091.92,159.063,4.567),
 (-6.813,-1045.71,155.213,4.391),
 (-46.841,-990.,151.872,3.837),
 (-75.566,-950.,149.484,3.257),
 (-97.623,-918.714,146.792,2.918),
 (-105.874,-906.,146.156,2.966),
 (-110.22785,-892.,145.476,3.337),
 (-117.,-882.,145.,3.7)]
SPANS=[(-1157.36,4.086,1),(-1022.,4.3,1)]
def station(z):
 for a,b in zip(PROFILE,PROFILE[1:]):
  if a[1]<=z<=b[1]:
   t=(z-a[1])/(b[1]-a[1])
   u=complex(b[0]-a[0],b[1]-a[1])
   return complex(a[0]+t*(b[0]-a[0]),z),u/abs(u),a[3]+t*(b[3]-a[3])
 raise ValueError(z)
def cross(z,span,ascend=True):
 p,u,w=station(z)
 left=u*1j*(1 if ascend else -1)
 return [p+left*span,p,p-left*span]
FIRST=cross(SPANS[1][0],10.746)
SECOND=cross(SPANS[0][0],10.874,False)
START=SECOND[-1]
BASE=FIRST[0]
ROAD=[-200-882j,-132-978j,-76.384-1005.823j,-45.101-1023.176j,
      *FIRST,3.537-1023.669j,30.121-1048.334j,59.-1076j,
      74.121-1092.535j,90.93-1122.342j,86.113-1143.791j,
      *SECOND,57.736-1176.971j,64.87-1202.341j,67.229-1234.144j,65-1288j]
def trace():
 return [(v.real,v.imag)for v in ROAD]
def itinerary():
 path=list(trace()[:-1])
 a,b=ROAD[-2:]
 p=a+(b-a)*((-1250.-a.imag)/(b.imag-a.imag))
 path.append((p.real,p.imag))
 return path
def routes():
 result={'Crossing north':itinerary()}
 for z,width,k in SPANS:
  a,d,w=station(z)
  q=w*.5+5.39
  pts=[(p.real,p.imag)for p in cross(z,q,False)[::2]]
  result['Bridge1.'+format(z,'g')]=pts
 return result

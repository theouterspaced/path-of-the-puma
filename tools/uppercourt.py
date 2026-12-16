"""An early state for the triangular corner north of Hawkaypata.

The high limestone work and a monumental doorway near Calle Suecia are
recorded. The shape of the upper buildings, terrace levels, portal dimensions
and how much existed by the middle of the century remain uncertain. No late
palace attribution is intended here. See Zecenarro 2017, p.152 n.36, and
Beltrán-Caballero 2013, pp.163–164.
"""
from precincts import *
from coursing import monumental
from shapely.geometry import LineString

def build(W,shape,corners):
 state=r.getstate();r.seed(93172)
 a,b,c,d,e,f,g=corners
 u=U(b-a);n=u*1j
 L=abs(b-a)
 def P(x,y):return a+u*complex(x,y)
 def seat(s):
  return np.interp(s,[-68.,-21.,1.,16.,39.,67.,91.,118.],[5.14,5.92,6.36,7.19,9.31,10.79,11.97,12.77])
 # A cut in the hillside, carried on the heavy masonry of the southwest
 # side. Approaches at the high edges retain the grade of the existing lanes.
 s,X,Z,D=patch(shape,2.)
 east=(X-a.real)*u.real+(Z-a.imag)*u.imag
 north=(X-a.real)*n.real+(Z-a.imag)*n.imag
 inside=shapely.contains_xy(shape,X,Z)
 margin=shapely.distance(shapely.points(X,Z),LineString([xz(q) for q in (b,c,d,e,f,g)]))
 t=seat(east)+.029*np.maximum(north,0.)
 # Keep intact the first 1.4 metres behind the inclined face. A
 # height sample on the inside edge can influence a whole grid diagonal.
 front=shapely.distance(shapely.points(X,Z),LineString([xz(g),xz(a),xz(b)]))
 alpha=inside*ss(.0,8.44,margin)*(1.-ss(13.44,45.,north))*ss(1.31,2.43,front)
 grade(W.height,s,t,alpha)
 # Courtyard houses and store rooms, leaving the first flights open.
 # The front and the cross-axis align to the triangular retaining wall.
 def chamber(x,y,axis,w,depth,style,count=1,phase=1.):
  p=P(x,y)
  model=rectpoly(p,axis,w+1.,depth+1.)
  if not shape.contains(model):raise ValueError(('upper court',x,y))
  hall(W,p,axis,w,depth,style,doors=count,phase=phase)
 chamber(-31.7,1.31,u,35.2,6.9,'court',3)
 chamber(-47.4,16.9,-n,20.34,6.05,'work',2)
 chamber(-27.81,30.04,-u,27.,6.14,'court',2)
 chamber(8.54,10.67,u,29.75,7.59,'court',3)
 chamber(29.97,21.4,n,23.74,6.26,'court',2)
 chamber(6.7,36.87,-u,35.12,7.1,'work',3)
 chamber(52.2,9.4,u,29.87,7.67,'court',3)
 chamber(44.34,26.4,-n,15.23,5.71,'store',2)
 chamber(60.22,37.12,-u,21.19,6.04,'court',2)
 chamber(99.08,9.31,u,23.094,6.31,'work',2,.63)
 chamber(105.3,26.6,n,19.6,5.92,'court',2)
 chamber(91.19,41.43,-u,22.17,6.23,'court',2)
 # Align the high side with the pre-existing eastern slope.
 back=U(e-d)
 for i,step in enumerate([21.4,51.,91.,121.]):
  q=d+back*step+1j*back*6.8
  place=rectpoly(q,back,26.,8.8)
  if shape.contains(place):
   hall(W,q,back,22.93,6.64,'work' if i==2 else 'court',2)
 for x,t in [(-17.,18.),(11.,23.),(59.,24.),(90.,25.),(88.,55.)]:
  W.daily.append(['court',*xz(P(x,t)),*xz(u),4.51])
 # Keep two approaches on the high side, plus the major street portal.
 for j in (1,2,3,4,5):
  q=corners[j];z=corners[j+1]
  if j not in (2,4):
   edge(W,q,z,2.85,.824,POLY,.892)
   continue
  k=U(z-q);inside=k*1j
  t={2:.665,4:.497}[j];mid=mix(q,z,t)
  gateway(W,mid,-k,5.97,3.944,2.45,ASHLAR,2)
  edge(W,q,mid-k*2.921,2.86,.79,POLY,.914)
  edge(W,mid+k*2.921,z,2.86,.79,POLY,.914)
  W.track(mid,mid+inside*11.5,2.68,True)
 # Cyclopean limestone at the two public faces, sweeping uphill along
 # Calle Suecia. The front of the blocks inclines back into the fill.
 offset=.697*L
 gate=P(offset,0)
 h=W.y(gate-n*1.58)+.049
 rise=seat(offset)+.299
 level=h+5.062
 def bigwall(q,z,breaks,deep=1.86):
  k=U(z-q)
  chain=[mix(q,z,t) for t in breaks]
  base=[W.y(k0-1.81j*k)-.78 for k0 in chain]
  top=[max(seat(((p-a)/u).real)+1.312,y+4.716) for p,y in zip(chain,base)]
  for i,(x0,x1) in enumerate(zip(chain,chain[1:])):
   y0,y1=base[i:i+2];t0,t1=top[i:i+2]
   monumental(W,x0,x1,y0,y1,t0,t1,3,2.236,deep,k*1j,interior=True)
   shift=k*1.163j
   W.visibility.add((x0+x1)*.5,[v(x0+shift,y0),v(x1+shift,y1),v(x1+shift,t1),v(x0+shift,t0)])
 bigwall(g-.32*U(a-g),a+.16*U(a-g),[.0,.28,.58,.81,1.],1.54)
 bigwall(a,gate-u*4.028,[.0,.19,.36,.49,.735,1.])
 bigwall(gate+u*4.028,b+u*.236,[.0,.493,1.])
 # A shallow pavement runs from the street through a deliberately deep
 # double jamb, with the first tread inside the shadow of its lintel.
 W.flatten(rectpoly(gate+n*.6,u,8.16,3.52),h,.21,1.72)
 M=W.batch.M(gate);F=W.batch.M(gate,FAR);C=W.batch.C(gate);details=W.batch.M(gate,DETAIL)
 portal_wall(W,M,details,C,gate-n*.131,-u,8.224,h-.086,level-h+.086,2.459,ASHLAR,.863,
             [(0,3.195,3.518)],None,2,batter=.067)
 M.box(gate+n*1.022,u,8.39,2.69,level-.125,level+.169,STONE,.927,True)
 M.box(gate+n*.73,u,4.094,1.84,h+3.772,h+4.274,STONE,.782,True)
 for j in (-1,1):
  F.box(gate+u*2.78*j+n*1.118,u,2.66,2.41,h-.84,level+.075,SOLID,(.44,.436,.412))
  W.record_wall(gate+u*j*1.996,gate+u*j*3.9,.758)
  wall_a=gate+u*j*1.943+n*2.246
  wall_b=wall_a+n*7.691
  slab(W,wall_a,wall_b,level-.16,rise+.376,h-.41,h-.13,.736,POLY,.924)
 F.box(gate+n*1.12,u,8.41,2.523,h+3.41,level+.123,SOLID,(.461,.451,.431))
 foot=gate+n*2.27;finish=foot+n*7.317
 sel,X,Z,D,t0=segment(foot,finish,4.)
 grade(W.height,sel,mix(h,rise,t0)-.173,1.-ss(1.52,2.586,D))
 steps(W,foot,-u,3.17,h+.007,rise+.01,17,7.317/17,STONE,.882)
 M.box(gate+n*1.299,u,3.39,2.84,h-.189,h+.039,STONE,.81)
 M.box(finish+n*.81,u,3.179,1.689,rise-.194,rise+.021,STONE,.837)
 C.box(finish+n*.81,u,3.177,1.688,rise-.185,rise+.001)
 W.map_land.append(['stairs',[xz(z) for z in plane((foot+finish)*.5,u,3.21,7.317)]])
 W.track(gate-n*2.,gate+n*19.,3.42,True)
 W.track(gate+n*19.,gate+n*34.,2.735,False)
 W.points.append(gate)
 W.quantity('gateways');W.quantity('grand_gateways')
 W.quantity('walled_precincts')
 W.monuments.append(('uppercourt',shape,corners))
 W.log('upper retaining terrace')
 r.setstate(state)

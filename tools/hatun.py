"""The twelve-cornered stone and 21 fitted neighbours at Hatunrumiyoq.

This is a model of the masonry before the documented recent damage. The
perimeter and visible projections come from the photograph linked in C4.
Neither depth nor scale can be recovered exactly from a single photograph.
"""
import shapely as sh
from scipy.spatial import Delaunay
from meshpack import *
from projections import SALIENTS

def complete(j,source,project):
 # A longer side is split where two neighbouring corner points meet it.
 # The first outline itself has twelve salient corners.
 inserted={4:(1,(182,94)),7:(7,(423,134)),8:(5,(459,356)),10:(1,(512,27))}
 border=source[:]
 if j in inserted:
  i,p=inserted[j]
  border.insert(i,p)
 return sh.Polygon([xz(project(p)) for p in border])

def limits(polys):
 all0=sh.union_all(polys)
 assert all(p.is_valid for p in polys)
 assert sh.box(*all0.bounds).symmetric_difference(all0).area<1.e-8
 assert abs(all0.area-sum(q.area for q in polys))<1.e-8
 return np.unique(np.round(sh.get_coordinates(polys),9),axis=0)

def edge_points(shape,all_points):
 # Share even the intermediate samples on both sides of every joint.
 raw=np.asarray(shape.exterior.coords)
 pts=[]
 for a,b in zip(raw,raw[1:]):
  length=np.linalg.norm(b-a)
  u=(b-a)/length
  t=(all_points-a)@u
  d=(all_points[:,1]-a[1])*u[0]-(all_points[:,0]-a[0])*u[1]
  order=np.argsort(t)
  knots=all_points[order[(abs(d[order])<1.e-7)&(t[order]>=-1.e-7)&(t[order]<=length+1.e-7)]]
  for left,right in zip(knots,knots[1:]):
   x,y=sorted([tuple(left),tuple(right)])
   r=np.linspace(x,y,max(3,ceil(dist(x,y)/.065)+1))
   pts.extend(r[:-1] if x==tuple(left) else r[:0:-1])
 return np.round(pts,9)

def mesh(shape,all_points,features):
 border=edge_points(shape,all_points)
 loops=[border]
 # Constrain the bevel triangles to a single pair of adjacent contours.
 # A triangle spanning several contours would introduce a sharp peak at
 # an arbitrary place on an otherwise smooth shoulder.
 for d in [.0047,.014,.0325]:
  inner=shape.buffer(-d,quad_segs=3).segmentize(.063)
  assert inner.geom_type=='Polygon' and not inner.is_empty
  loops.append(np.asarray(inner.exterior.coords)[:-1])
 pts=[]
 for d,step in [(.064,.088),(.116,.132),(.197,.151),(.334,.154),(.482,.172),(.64,.188),(.823,.198)]:
  zone=shape.buffer(-d,quad_segs=3)
  if not zone.is_empty:pts.extend(sh.get_coordinates(zone.segmentize(step)))
 for p,w,h,reach in features:
  pts.append(xz(p))
  for radius,count in [(.34,9),(.56,13),(.76,16),(1.,18),(1.3,20)]:
   for k in range(count):
    t=tau*k/count+radius*.317
    pts.append((p.real+.5*w*radius*cos(t),p.imag+.5*h*radius*sin(t)))
 if pts:
  extra=np.unique(np.round(pts,6),axis=0)
  points=sh.points(extra)
  extra=extra[(sh.distance(points,inner.exterior)>.00152)&sh.contains(inner,points)]
  # Exclude near-duplicates around the ends of tighter notches.
  from scipy.spatial import cKDTree
  small=cKDTree(extra).query_pairs(.00167,output_type='ndarray')
  extra=np.delete(extra,np.unique(small[:,1]),axis=0)
 else:extra=np.empty((0,2))
 # Recover every constraint, including the concave shoulders, by inserting
 # a midpoint only where an unconstrained triangulation bridged a corner.
 outline=loops[-1]
 for attempt in range(10):
  vertex=np.vstack((outline,extra))
  n=len(outline)
  tri=Delaunay(vertex).simplices
  links=np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
  links=links[(links[:,0]<n)&(links[:,1]<n)]
  exist=set(map(tuple,np.sort(links,axis=1)))
  need=[i for i in range(n) if tuple(sorted((i,(i+1)%n))) not in exist]
  if not need:break
  middle=(outline[need]+outline[(np.array(need)+1)%n])*.5
  outline=np.insert(outline,np.array(need)+1,middle,axis=0)
 else:raise ArithmeticError('Failed to close stone')
 loops[-1]=outline
 centroid=vertex[tri].mean(axis=1)
 clip=sh.contains_xy(inner,centroid[:,0],centroid[:,1])
 shift=sum(len(x) for x in loops[:-1])
 vertex=np.vstack(loops+[extra])
 ids={tuple(p):i for i,p in enumerate(vertex)}
 assert len(ids)==len(vertex)
 faces=[tri[clip]+shift]
 for a,b in zip(loops,loops[1:]):
  band=sh.Polygon(a,[b])
  assert band.is_valid
  f=sh.constrained_delaunay_triangles(band)
  keys=sh.get_coordinates(f).reshape(-1,4,2)[:,:3].reshape(-1,2)
  faces.append(np.asarray([ids[tuple(k)] for k in keys]).reshape(-1,3))
 triangles=np.vstack(faces)
 a,b,c=vertex[triangles].transpose(1,0,2)
 area=np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))*.5
 # Ignore only zero-area triangles between consecutive collinear points.
 triangles=triangles[area>1.e-8]
 assert abs(area[area>1.e-8].sum()-shape.area)<1.e-7,(shape.area,area.sum())
 assert len(triangles)==len(vertex)*2-len(border)-2,(len(triangles),len(vertex),len(border))
 return vertex,triangles,len(border)

def strength(t):
 return np.square(np.maximum(0.,1.-np.maximum(0.,t)))

def dress(M,shape,all_points,key,project,P,face,c,variant,seed,scale):
 features=[(project((x,y)),w,h,r) for x,y,w,h,r in SALIENTS.get(key,[])]
 vertex,T,n=mesh(shape,all_points,features)
 distance=sh.distance(sh.points(vertex),shape.exterior)
 distance[:n]=.0
 x,y=vertex.T
 q=x+1j*y
 f=(.637*np.sin(13.9*x+8.24*y+seed)+.484*np.cos(3.1*x-17.6*y+3.97*seed)
    +.183*np.cos(24.3*x+21.38*y))
 # Every block has the same seat. The depth changes with the radial
 # distance to its nearest side, including at re-entrant angles.
 roll=(.0285+.0027*f)*(.922+min(.191,variant*1.6))
 blend=np.sqrt(1.-strength(distance/roll))
 convex=1.-strength(distance/.511)
 relief=.016+(.0236+variant*.124)*blend+(.012+variant*.092)*convex
 relief+=.0014*blend*f+.005*convex*np.sin(3.12*x+4.17*y)
 value=.49+.261*blend+.187*(1.-strength(distance/.042))+.062*convex
 for i,(p,w,h,reach) in enumerate(features):
  X=2.*(x-p.real)/w;Y=2.*(y-p.imag)/h
  a=np.arctan2(Y,X)
  ang=3.*seed+9.679*i
  R=(abs(X+Y*sin(ang)*.11)**2.66+abs(Y)**2.66)**(1./2.66)
  R=R*(1.+.059*np.sin(3.*a+ang)+.039*np.cos(5.*a-ang))
  taper=np.clip((1.176-R)/.754,.0,1.)
  form=taper*taper*(3.-2.*taper)
  relief+=reach*(form*.82+.18*strength(R/1.376))*(1.-strength(distance/.037))*(.934+.059*f)
  value*=1.-.097*np.exp(-((R-.976)/.49)**2)*np.clip(-Y,.0,1.)
 # Fine mineral variation. A few natural patches in the large face are
 # duller, as in the field reference. Preserve the slope of the street.
 patch=.021*f
 grain=np.zeros(len(q))
 if key==0:
  for X,Y,a,b,r in [(340,278,77,44,.75),(270,187,45,25,.4),(192,287,39,43,.32)]:
   p=project((X,Y))
   d=np.hypot((x-p.real)/(a*.00679),(y-p.imag)/(b*.00679))
   grain+=r*strength(np.clip(d+.187*f,.0,1.))
  patch-=grain*.069
 coords=np.asarray(P(q)).T+np.outer(relief,v(face))
 faces=coords[T]
 n0=np.cross(faces[:,2]-faces[:,0],faces[:,1]-faces[:,0])
 flip=n0@v(face)<0
 T[flip]=T[flip,::-1]
 n0[flip]*=-1.
 weights=np.linalg.norm(n0,axis=1)
 keep=weights>1.e-9
 T=T[keep]
 n0=n0[keep]
 n0/=np.maximum(1.e-12,weights[keep,None])**.773
 ns=np.zeros_like(coords)
 for corner in range(3):np.add.at(ns,T[:,corner],n0)
 ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1.e-9)
 # Tint for the diorite is based on the dry shaded face. Alpha encodes
 # variation in the degree of dressing for the stone shader.
 value=np.clip(value+patch,.405,1.083)
 tint=np.outer(value,c)
 tint[:,0]*=(.979+.018*f)
 tint[:,1]*=(1.008+.01*f)
 hint=.34+np.maximum(.0,np.minimum(.57,grain))
 vv=np.column_stack([coords,ns,x/scale+seed,-y/scale+seed*.7,
          np.full(len(q),STONE),np.full(len(q),-11.),tint,hint])
 M.extend(vv,T)

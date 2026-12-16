"""Orchards and irrigation terraces between the city and the Saphi.

The excavated reservoir is evidence for planting in this area. Its size,
rectangular plan, channels, position and stone spouts are suggestions.
The changing height of the walls follows the topography. Close parallels
in masonry and stairways are used where individual stones do not survive.
"""
from precincts import *
from garden_profile import *
from hillside import bank,refine
from eastern import garden
from waterworks import pool,spill
# Landings extend onto the planted shelves. Flights increase in height
# as the stone path crosses the large middle retaining wall.
FALLS=[.0,.0,1.494,1.494,6.225,6.225,8.937,8.937,9.731,9.731]
XPOS=[0.,3.43,7.076,8.433,19.988,25.176,32.722,47.975,51.347,56.415]
NSTEP=[8,25,15,5]
def descent(W,i):
 # Inclined collision surfaces follow the rise of the treads. Small
 # overlaps at the landings cover every joint without a vertical lip.
 a=P[i];lane=AL[i];b=a+lane*XPOS[-1]
 width=3.692 if i==0 else 3.596
 h=height(i*D)
 s,X,Z,d,k=segment(a,b,6.33)
 target=h-np.interp(k*XPOS[-1],XPOS,FALLS)-.142*ss(1.42,2.71,k*XPOS[-1])*(1.-ss(50.11,52.29,k*XPOS[-1]))-.012
 grade(W.height,s,target,1.-ss(2.051,4.619,d))
 W.nogutter.append((a+lane*3.12,b-lane*2.73))
 W.track(a,b,width+.22,True)
 W.map_land.append(['stairs',[xz(q) for q in plane(.5*(a+b),lane,abs(a-b)-4.72,width)]])
 for j,n in enumerate(NSTEP):
  x,bx=XPOS[1+2*j:3+2*j]
  lo=h-FALLS[2+2*j];hi=h-FALLS[1+2*j]
  steps(W,a+lane*bx,-lane*1j,width,lo,hi,n,(bx-x)/n,PAVING,.897)
 for j in range(5):
  x,bx=XPOS[2*j:2*j+2]
  if j==0:x=1.87
  if j==4:bx-=3.746
  y=h-FALLS[2*j]
  q=a+lane*(x+bx)*.5
  M=W.batch.M(q);C=W.batch.C(q)
  M.box(q,lane,bx-x+.191,width+.073,y-1.268,y+.009,PAVING,.937)
  C.box(q,lane,bx-x+.187,width+.074,y-1.269,y+.011)
  W.batch.M(q,FAR).box(q,lane,bx-x+.18,width+.07,y-.988,y+.01,SOLID,(.421,.423,.39))
 for sign in (-1,1):
  out=lane*1j*sign
  # The north shoulder follows an enclosure, the southern one faces
  # the curve of the temple. The openings lead out onto the terraces.
  off=out*(width*.5+.154)
  if i==0 and sign==1:continue
  pieces=[(3.3,7.15),(8.33,20.81),(24.893,33.1),(47.87,51.41)]
  for x,bx in pieces:
   for u0,v0 in zip(np.linspace(x,bx,5)[:-1],np.linspace(x,bx,5)[1:]):
    p=a+off+lane*u0;q=a+off+lane*v0
    y=h-float(np.interp(u0,XPOS,FALLS))
    z=h-float(np.interp(v0,XPOS,FALLS))
    slab(W,p,q,y+.19,z+.19,y-3.62,z-3.62,.391,STONE,.817,batter=.029)
  for x in (22.872,40.212):
   p=a+lane*x
   W.track(p,p+out*9.,2.53,False,.954)

def tank(W,p,axis,h):
 n=axis*1j
 # Low stone sill, near-level water and two access steps. The water
 # plane has a matching collision floor and wet pawprint response.
 yt=h-.112
 lo=yt-.461
 d=5.7;w=8.944
 land=rectpoly(p,axis,w+4.23,d+3.63)
 hole=rectpoly(p,axis,w,d)
 W.flatten(land,h,.781,2.431)
 W.flatten(hole,lo-.219,.313,.867)
 W.paint(land,'road',.973,1.33)
 W.avoid(land)
 s,x,z,dist=patch(hole,.841)
 W.wet[s]=np.maximum(W.wet[s],1.-ss(.0,.624,dist))
 box=W.stream.M(p);C=W.stream.C(p);F=W.stream.M(p,FAR)
 # Level stone paving extends beneath the sill to meet the earthen path.
 for sign in (-1,1):
  for k,x,depth in [(axis,w,d),(n,d,w)]:
   start=p+k*sign*(x*.5+.851)
   box.box(start,k,1.751,depth+3.447,h-.998,h-.042,PAVING,.884)
   C.box(start,k,1.751,depth+3.447,h-.999,h-.041)
 box.box(p,axis,w+.56,d+.56,lo-.74,lo,PEBBLE,.86)
 C.box(p,axis,w+.56,d+.56,lo-.74,lo)
 def wall(a,b,t,depth=.647):
  slab(W,p+a*axis,p+b*axis,t,t,lo-.862,lo-.862,depth,ASHLAR,.811,stream=W.stream)
 for a in [-1,1]:
  wall(a*(w*.5+.273)-1j*d*.5,a*(w*.5+.273)+1j*d*.5,h+.227)
  wall(a*(w*.5+.517)+1j*(d*.5+.261),a*1.118+1j*(d*.5+.261),h+.223)
 wall(-w*.5-1j*(d*.5+.263),w*.5-1j*(d*.5+.263),h+.211)
 for j in range(4):
  q=p+n*(d*.5-.876+.437*j)
  top=h-.497+j*.175
  box.box(q,axis,2.313,.467,lo-.653,top,STONE,.887,tip=.023)
  C.box(q,axis,2.31,.473,lo-.658,top)
 # Worn dark stone spout carried on a broader block. The inlet runs
 # from the foot of the tall wall, out over the pan and through a lip.
 top=h+1.14
 back=p-1.635*axis
 a=back-6.239*n;b=back-2.462*n
 q=(a+b)*.5;span=abs(b-a)
 for j in [-1.,1.]:
  c=q+axis*.311*j
  box.box(c-n*.328,n,span-.626,.313,h-.56,top+.073,POLY,.875,tip=.032)
  box.box(c+n*(span-.824)*.5,n,.845,.376,top-.324,top+.119,STONE,.792,tip=.032)
  C.box(c-n*.328,n,span-.618,.313,h-.56,top+.105)
  C.box(c+n*(span-.824)*.5,n,.845,.372,top-.334,top+.113)
 box.box(q,n,span,.367,top-.347,top-.058,STONE,.681)
 C.box(q,n,span,.352,top-.347,top-.065)
 box.box(q-n*.376,axis,.923,span-.751,lo-.501,top-.324,CELLULAR,.829)
 box.box(b-n*1.011,axis,1.227,1.219,lo-.436,top-.29,ASHLAR,.924,tip=.078)
 box.box(b-n*.674,axis,1.113,1.517,top-.484,top-.299,STONE,.771,tip=.022)
 W.shade(q,b,1.46,.424,.82)
 W.shade(a,b,.72,.48,1.04)
 C.box(b-n*1.011,axis,1.221,1.212,lo-.468,top-.29)
 pool(W.stream,q,top,n,span,.33)
 impact=spill(W,W.stream,b-n*.034,n,top,yt-.04,.893,.093)
 pool(W.stream,p,yt,axis,w+.227,d+.236,impact)
 F.face([v(c,yt) for c in plane(p,axis,w+.51,d+.54)],SOLID,(.254,.343,.334),hint=UP)
 W.water_rectangle(p,axis,yt,w,d)
 W.map_land.append(['pool',[xz(c) for c in plane(p,axis,w+.42,d+.42)]])
 W.quantity('stone_basins')
 W.quantity('irrigation_spouts')
def plots(W):
 # Keep the entire garden continuous. No speculative residential fill.
 site=outline([P[0],P[1],B[1],B[0]])
 W.avoid(site)
 W.zones.append(('garden',site))
 W.paint(site,'road',.292,1.29)
 # The four longitudinal retaining faces. Follow the gentle fall of
 # the land without imposing a false perfectly level geometric grid.
 for i,(d,y,drop) in enumerate(FACES):
  a=row(2.228,d);b=row(D-2.39,d)
  line=refine([a,b],6.245)
  high=[height(mix(2.228,D-2.39,j/(len(line)-1)))-y+.18 for j in range(len(line))]
  low=[h-drop-1.46 for h in high]
  bank(W,line,high,low,2.691,min(.486,drop*.093),[ASHLAR,POLY,CELLULAR,PIRKA][i],fill=PAVING if i==0 else DIRT)
  W.quantity('saphi_terraces')
 def bed(z0,z1,d0,d1,plant):
  p=row((z0+z1)*.5,(d0+d1)*.5)
  axis=U(row(z1,(d0+d1)*.5)-row(z0,(d0+d1)*.5))
  w=abs(row(z1,(d0+d1)*.5)-row(z0,(d0+d1)*.5))
  garden(W,p,axis,w,d1-d0,plant)
 def walkway(d,ax,bx):
  W.track(row(ax,d),row(bx,d),1.85,False,.875)
 def divider(s,d,top):
  edge(W,row(s,d),row(s,top),.484,.534,CELLULAR,.879,smooth=True)
 for i,(a,b,k) in enumerate([(7.,28.,'quinoa'),(31.,52.,'stubble'),(55.,83.,'maize'),(86.,100.,'maize'),(123.,144.,'potato')]):
  bed(a,b,12.195,23.935,k)
  if i!=3:divider(b+1.368,10.217,23.313)
 for i,(a,b,k) in enumerate([(7.,29.,'maize'),(33.,57.,'maize'),(60.,85.,'quinoa'),(87.,101.,'potato'),(107.,128.,'stubble'),(132.,145.,'quinoa')]):
  bed(a,b,34.615,46.743,k)
  if i==1 or i==4:divider(b+1.32,33.94,47.837)
 for d in [5.956,25.482,32.342,54.419]:walkway(d,1.462,D-1.38)
 s=111.23
 p=row(s,15.754)
 tank(W,p,U(row(s+5.71,14.688)-row(s-5.71,14.688)),height(s)-6.2)
 W.track(row(s,18.54),row(s,26.43),2.45,True)
 for i in (0,1):descent(W,i)

def make(W):
 state=r.getstate()
 r.seed(165281)
 plots(W)
 r.setstate(state)
 W.log('cultivated stair and reservoir beside the Saphi')

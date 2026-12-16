"""The hillside between Qolqanpata and Saqsaywaman.

The two approaches and the turn of the upper terraces follow Mar and
Beltrán-Caballero (2014), figs. 1 and 2. Widths, riser heights, crops,
construction state, side tracks and tread counts are our interpretation.
All elevations are relative to the same city datum.
"""
from precincts import *
import contourpy
# The outer face runs clockwise across the view from the valley.
# The sequence begins nearest the crown. Positions are rounded in metres.
BENDS=[
 [-309-689.6j,-248.4-658.3j,-228.9-641.1j,-191.-613.3j,-183.3-610.9j,
  -174.4-612.1j,-166.1-615.6j,-160.8-621.j,-161.4-626.3j,-169.1-651.2j,-186.3-684.9j],
 [-215.9-615.1j,-191.6-603.2j,-179.8-599.1j,-165.5-597.9j,-156.1-600.2j,
  -150.2-604.4j,-148.4-610.3j,-151.3-624.5j,-159.6-657.1j,-176.2-714.5j],
 [-234.2-618.j,-217.1-608.5j,-201.7-600.2j,-195.7-597.3j,-180.9-592.6j,
  -170.3-591.4j,-155.5-594.3j,-145.4-597.9j],
 [-257.9-618.j,-194.-587.8j,-181.5-586.j,-159.-585.5j,-140.7-587.8j,
  -136.5-589.6j,-133.-596.7j,-132.4-605.6j,-135.4-631.6j],
 [-259.1-607.9j,-192.2-578.3j,-185.1-576.6j,-175.6-576.j,-134.2-580.1j,
  -128.8-581.3j,-122.9-585.5j,-120.-594.3j,-119.4-599.1j,-122.3-615.6j]]
RISES=[155.637,151.731,148.366,144.85,140.634,136.719]

def refine(pts,length=6.64):
 # Retain the turns, subdividing long stretches instead of smoothing them.
 result=[pts[0]]
 for a,b in zip(pts,pts[1:]):
  count=max(1,ceil(abs(b-a)/length))
  result.extend(mix(a,b,(j+1)/count) for j in range(count))
 return result

def normal_at(pts):
 dirs=[U(b-a)*1j for a,b in zip(pts,pts[1:])]
 side=[dirs[0]]
 for a,b in zip(dirs,dirs[1:]):
  m=U(a+b)
  side.append(m/max(.63,dot(a,m)))
 side.append(dirs[-1])
 return side

def steps_on_road(W,a,b,width,lo,hi,count,flights,landing=1.55,at_water=False):
 # A stone flight uses the same sloping walkable surface as the small
 # stairs in the city. The flat breaks let the cat stand on level stone.
 u=U(b-a);right=u*1j
 total=abs(b-a);length=(total-(flights-1)*landing)/flights
 h=(hi-lo)/flights;travel=length+landing
 fp=rectpoly((a+b)*.5,u,total+4.,width+3.42)
 W.avoid(fp)
 W.track(a,b,width+.52,True)
 W.paint(fp,'road',.683,2.23)
 W.map_land.append(['stairs',[xz(q) for q in plane((a+b)*.5,u,total,width)]])
 s,X,Z,D,t=segment(a,b,width+9.55)
 where=t*total
 cuts=np.minimum(flights-1,np.floor(where/travel))
 v0=(where-cuts*travel)/length
 bench=lo+(cuts+np.minimum(1.,v0))*h
 side=np.abs(-(X-a.real)*u.imag+(Z-a.imag)*u.real)
 edge=ss(width*.529,width*1.39+4.75,side)
 profile=bench-.125+.102*edge
 amount=1.-ss(width*.54,width*1.3+5.15,D)
 if at_water:
  # Leave the bridge, its apron, and the underlying streambed intact.
  lead=(X-a.real)*u.real+(Z-a.imag)*u.imag
  amount*=ss(-3.94,-.66,lead)
  amount*=1.-ss(.0,.078,W.wet[s])
 grade(W.height,s,profile,amount)
 # Stone cheeks along the stairs are low enough to jump across.
 for j in range(flights):
  feet=a+j*travel*u;head=feet+u*length
  bottom=lo+j*h;top=bottom+h
  steps(W,feet,right,width,bottom,top,count,length/count,PAVING,.813)
  for sign in [-1,1]:
   d=right*(width*.5+.157)*sign
   slab(W,feet+d,head+d,bottom+.253,top+.26,bottom-1.731,top-1.731,.402,PIRKA,.882,batter=.03)
  if j<flights-1:
   p=head+u*landing*.5
   W.batch.M(p).box(p,right,width+.29,landing+.052,top-.443,top+.013,STONE,.849)
   W.batch.C(p).box(p,right,width+.29,landing+.052,top-.443,top+.013)
   W.batch.M(p,FAR).box(p,right,width+.29,landing+.052,top-.463,top,SOLID,(.438,.448,.407))
 for point,start,level in [(a,-u,lo),(b,u,hi)]:
  entry_paving(W,point,start,width+.12,1.488,level,.149,.844)

def approaches(W):
 # First flight arrives at the high cross street. A track then turns
 # along the western end of the Qolqanpata complex.
 a=-241-309j;b=q_at(-10,-7.6);u=U(b-a)
 steps_on_road(W,a+u*2.95,b-u*3.12,3.736,34.121,59.157,24,5,1.546)
 a,b,c=map(pt,HILL_ROUTE[6:9]);u=U(b-a);v0=U(c-b)
 steps_on_road(W,a+u*1.95,b-u*2.354,3.357,142.13,160.47,22,4,1.81)
 steps_on_road(W,b+v0*2.256,c-v0*3.124,3.357,160.48,177.14,20,4,1.771)
 W.flatten(rectpoly(b,u,6.31,5.85),160.231,.08,1.182)
 W.batch.M(b).box(b,u,5.328,5.28,159.1,160.486,STONE,.789)
 W.batch.C(b).box(b,u,5.328,5.28,159.1,160.486)
 W.track(b-u*2.88,b+v0*2.88,5.824,True)
 # The eastern road to the wall front and the steep climbs above the
 # two river crossings are interrupted by small level landings.
 a=-134-865j;b=-183-894j;u=U(b-a)
 steps_on_road(W,a+u*1.69,a+u*34.71,3.66,154.821,171.456,20,4,1.42)
 a=-73-736j;b=-40-777j;u=U(b-a)
 steps_on_road(W,a+u*.285,b-u*1.031,3.642,125.079,157.11,24,6,1.36,True)
 a=-606.79-510.851j;b=-665.45-497.08j
 # The Qarmenqa route crosses on a level landing. Keep the stone
 # side curbs clear of the crossing in both directions.
 u=U(b-a)
 turn=a+u*18.06643
 steps_on_road(W,a,turn-u*3.416,3.19,26.58,39.21,27,2,.981,True)
 steps_on_road(W,turn+u*3.416,b,3.19,39.21,69.37,27,5,1.078)
 pad=rectpoly(turn,u,6.84,6.26)
 s,X,Z,D=patch(pad,7.)
 along=(X-turn.real)*u.real+(Z-turn.imag)*u.imag
 across=(Z-turn.imag)*u.real-(X-turn.real)*u.imag
 along-=across*.636*ss(1.806,4.012,np.abs(across))
 # Feather only across the approach. A broad rectangular fill would
 # protrude through the flight below the landing.
 grade(W.height,s,39.021,ss(3.49,3.064,np.abs(along))*ss(6.82,3.251,np.abs(across)))
 W.batch.M(turn).box(turn,u,6.896,6.24,38.41,39.229,PAVING,.812)
 W.batch.C(turn).box(turn,u,6.896,6.24,38.41,39.229)
 W.avoid(pad.buffer(1.31))
 W.track(turn+u*4.16j,turn-u*4.16j,5.53,True)
 # At road level cut a stable shelf into the old outer bank. Let the
 # grade flatten into the crossing, keeping both stair flights intact.
 head=-605-491j;axis=U(turn-head)
 grade_path=[(head-U(-58-59j)*36.,27.707),(head,36.47),
             (turn-axis*11.,38.746),(turn-axis*3.,39.056),(turn+axis*3.,39.056),
             (turn+axis*13.,40.563),(turn+axis*23.,40.61)]
 for i,((p,h),(q,k)) in enumerate(zip(grade_path,grade_path[1:])):
  sel,X,Z,D,f=segment(p,q,6.78)
  aa=(X-turn.real)*u.real+(Z-turn.imag)*u.imag
  bb=(Z-turn.imag)*u.real-(X-turn.real)*u.imag
  factor=ss(2.31,3.56,np.abs(bb))*ss(5.84,1.88,D)
  if i==0:factor*=ss(.0,.4,f)
  if q==grade_path[-1][0]:factor*=ss(1.,.37,f)
  grade(W.height,sel,mix(h,k,f),factor)
  W.avoid(LineString([xz(p),xz(q)]).buffer(3.2))

def bank(W,pts,high,low,depth=3.31,tilt=.448,material=PIRKA,zone='bench',fitted=False,fill=DRY,return_drop=.09):
 """Close each angle with an exact mitre on both sides and a walking
 surface behind the coping. The fill lies under the inward half."""
 normals=normal_at(pts)
 chain=LineString([xz(p) for p in pts])
 W.avoid(chain.buffer(3.022))
 W.map_land.append([zone,[xz(q) for q in pts]])
 running=0.
 for j,(a,b) in enumerate(zip(pts,pts[1:])):
  axis=U(b-a);p=(a+b)*.5;length=abs(b-a)
  n=axis*1j
  ta,tb=high[j:j+2];ba,bb=low[j:j+2]
  na,nb=normals[j:j+2]
  M=W.batch.M(p);C=W.batch.C(p);F=W.batch.M(p,FAR)
  # Continuous UVs carry the same course across turns.
  foot=[v(a,ba),v(b,bb)]
  lip=[v(a-na*tilt,ta),v(b-nb*tilt,tb)]
  seam=[v(a-na*(tilt+.71),ta-.035),v(b-nb*(tilt+.71),tb-.035)]
  tie=[v(a-na*depth,ta-return_drop),v(b-nb*depth,tb-return_drop)]
  back=[v(a-na*depth,ba),v(b-nb*depth,bb)]
  cells=[foot,lip,seam,tie,back]
  sx,sy=TEX_SCALE[material]
  dx=running+length
  texture=[(running/sx,(ta-ba)/sy),(dx/sx,(tb-bb)/sy),(dx/sx,0.),(running/sx,.0)]
  tint=(.883,.895,.884) if material==PIRKA else (.87,.879,.89)
  if material==CELLULAR:
   texture=[(running/sx,-ba/sy),(dx/sx,-bb/sy),(dx/sx,-tb/sy),(running/sx,-ta/sy)]
   tint=(.946,.954,.956)
  c=vertex_tint(tint,.684,.976)
  front=[*foot,*lip[::-1]]
  M.face(front,material,tint,texture,v(n),cs=c)
  C.face(front)
  F.face(front,SOLID,shade(material,tint,.877),hint=v(n))
  for k,mat in [(1,STONE),(2,fill),(3,PIRKA)]:
   points=[*cells[k],*cells[k+1][::-1]]
   hint=UP if k<3 else v(-n)
   if k==2 and fill in (DRY,FIELD,DIRT):
    import fieldedge
    fieldedge.surface(W,p,points)
   else:C.face(points)
   if k==2 and fill in (DRY,FIELD,DIRT):
    W.batch.M(p,GROUND).face(points,mat,hint=UP,mask=[1.,1.,0.,0.])
   else:M.face(points,mat,.84 if k!=2 else .898,hint=hint)
   if k==2:
    F.face([*lip,*tie[::-1]],SOLID,shade(STONE,.909),hint=UP)
   elif k==3:
    F.face(points,SOLID,shade(PIRKA,.82),hint=hint)
  for k,idx in [(0,0),(len(pts)-2,1)]:
   if j!=k:continue
   face=[foot[idx],lip[idx],tie[idx],back[idx]]
   C.face(face)
   M.face(face,material,tint,hint=v(axis*(idx*2-1)))
   F.face(face,SOLID,shade(material,tint),hint=v(axis*(idx*2-1)))
  W.walls.append([xz(a-na*.5*depth),xz(b-nb*.5*depth),depth])
  W.obstacles.append(outline([a,b,b-nb*depth,a-na*depth]))
  W.shade(a,b,.49,.337,1.17)
  W.visibility.add(p,[v(a-na*.858,ba),v(b-nb*.858,bb),v(b-nb*.858,tb-.071),v(a-na*.858,ta-.071)])
  if fitted:
   from coursing import local_shapes,rock
   height=(ta+tb-ba-bb)*.5
   def P(z):
    s=z.real/length;k=z.imag/height
    return v(mix(a,b,s)-mix(na,nb,s)*(tilt*k),mix(mix(ba,bb,s),mix(ta,tb,s),k))
   for poly,row in local_shapes(length,height,4,[1.86,1.61,1.344,1.12],.114):
    rock(M,poly,P,axis,n,.089,STONE,color((.839,.881,.901),rnd(.814,1.067)),tight=.625)
    W.quantity('fitted_blocks')
  running+=length
 W.quantity('hillside_walls_m',round(running))

def perpendicular(pts,X,Z):
 # The nearest distance and the side of an angular retaining face.
 d=np.full(X.shape,1.e5,dtype='f')
 side=X*0.
 along=X*0.;s=0.
 for a,b in zip(pts,pts[1:]):
  u=U(b-a);vx=X-a.real;vz=Z-a.imag;l=abs(b-a)
  t=np.clip(vx*u.real+vz*u.imag,.0,l)
  r2=(vx-u.real*t)**2+(vz-u.imag*t)**2
  sel=r2<d;d[sel]=r2[sel]
  side[sel]=(vx*u.imag-vz*u.real)[sel]
  along[sel]=s+t[sel];s+=l
 return np.sqrt(d),side,along,s

def terraces(W):
 def adjustment(x,z):
  # Very gentle land falls between and along the surveyed arcs.
  return np.maximum(-198.-x,.0)*.073-np.maximum(x+176.,.0)*.12+np.maximum(-630.-z,.0)*.043
 s=rect(-341,-747,-71,-555,6)
 X,Z=layout(s)
 heights=adjustment(X,Z);weight=0;fill=0;blend=0
 for i,pts in enumerate(BENDS):
  d,k,along,total=perpendicular(pts,X,Z)
  # The main southern run drops away from the much higher summit.
  # Lateral slopes meet the terrace gently instead of a cut visible
  # just above the projecting end of the wall.
  count=(1.-ss(2.77,14.86,d))
  y=mix(RISES[i+1],RISES[i],ss(1.198,2.463,k))+heights-.19
  m=ss(-.1,1.3,along)*ss(total+.1,total-1.32,along)
  f=(.068+.932*m)/(d**4+1.125)*count
  fill=fill+f*y
  weight=weight+f
  blend=np.maximum(blend,count)
  W.field[s]=np.maximum(W.field[s],count*.201*ss(2.38,4.,k))
 grade(W.height,s,fill/np.maximum(1.e-9,weight),blend)
 for j,points in enumerate(BENDS):
  pts=refine(points)
  up=[RISES[j]+adjustment(p.real,p.imag)+.043 for p in pts]
  lo=[RISES[j+1]+adjustment(p.real,p.imag)-.866 for p in pts]
  bank(W,pts,up,lo,3.443,.486,POLY if j==0 else PIRKA,fitted=(j==0))
 # A small rectangular foundation at the turn of the upper terrace.
 o=-169.38-619.33j;u=U(6.-4.76j)
 y=W.y(o);q=plane(o,u,5.84,4.31)
 W.flatten(outline(q),y,.28,1.45)
 for j,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
  if not j:
   slab(W,a,mix(a,b,.385),y+.547,y+.624,y-.413,y-.47,.63,POLY,.82)
   a=mix(a,b,.67)
  slab(W,a,b,y+.575,y+.582,y-.412,y-.375,.67,POLY,.886)
 W.avoid(outline(q).buffer(1.53))

def make(W):
 state=r.getstate();r.seed(14488)
 approaches(W)
 terraces(W)
 skirt(W)
 upper_fields(W)
 r.setstate(state)
 W.log('high roads and terraces')

def skirt(W):
 # The isolated western lines are more fragmentary. Continue their
 # grades as terrace retaining walls on the flank below the foundations.
 for path,rise in [([-490.-757.1j,-422.5-742.3j,-398.8-729.3j,-407.7-713.3j,-346.7-637.5j],3.178),
                   ([-474.-710.4j,-367.4-640.5j],2.898)]:
  pts=refine(path,4.63)
  heights=[W.y(p) for p in pts]
  H=np.round(ndi.gaussian_filter1d(heights,.906,mode='nearest'),2)
  # Seat the risers at the estimated local ground height. In a few
  # stretches they do more to define the field than retain the hill.
  upper=H+rise*.51;lower=H-rise*.49
  chain=LineString([xz(p) for p in pts])
  s=rect(*chain.bounds,7)
  X,Z=layout(s)
  d,k,along,total=perpendicular(pts,X,Z)
  y=np.interp(along,np.cumsum([.0]+[abs(p-q) for p,q in zip(pts,pts[1:])]),H)
  goal=y+rise*(ss(1.24,2.31,k)-.49)-.162
  grade(W.height,s,goal,1.-ss(2.8,6.26,d))
  bank(W,pts,upper,lower-.994,3.11,.38,PIRKA)

def upper_fields(W):
 # Further farming terraces are conjectural. The plots follow local
 # contours between the two surviving approaches. Avoid cutting across
 # the projected southern terraces or blocking the road at their ends.
 shape=outline([-251-485j,-323-544j,-403-596j,-471-689j,-484-735j,-416-719j,
                -348-692j,-282-664j,-221-625j,-110-583j,-75-552j,-137-515j,-208-481j])
 for path in BENDS:
  shape=shape.difference(LineString([xz(p) for p in path]).buffer(11.79))
 for name,_,_,coords in ROADS:
  if name not in ['High traverse','Hill gardens','Saqsay road','Wall path','Hill ring']:continue
  shape=shape.difference(LineString(coords).buffer(7.27))
 for path in [[-490.-757.1j,-422.5-742.3j,-398.8-729.3j,-407.7-713.3j,-346.7-637.5j],
              [-474.-710.4j,-367.4-640.5j]]:
  shape=shape.difference(LineString([xz(p) for p in path]).buffer(9.807))
 shape=shape.buffer(-3.71).buffer(3.71)
 if shape.is_empty:return
 s=rect(*shape.bounds,14)
 X,Z=layout(s);smooth=ndi.gaussian_filter(W.height[s],4.17)
 gz,gx=np.gradient(smooth);slope=np.hypot(gx,gz)
 contours=contourpy.contour_generator(x=X[0,::2],y=Z[::2,0],z=smooth[::2,::2],corner_mask=True)
 patches=[]
 traces=[]
 rise=3.694
 for i in range(17):
  level=100.7+i*rise
  for part in contours.lines(level):
   if len(part)<4:continue
   clipped=LineString(part).intersection(shape)
   for geom in shapely.get_parts(clipped):
    if geom.geom_type!='LineString' or geom.length<31.:continue
    # Dominant cross-slope orientation at half length. Trim corners
    # and ensure the outward face is downhill.
    c=geom.length*.5;p0=pt(geom.interpolate(c).coords[0])
    axis=U(pt(geom.interpolate(c+1.).coords[0])-p0)
    row=round(p0.imag-Z[0,0]);col=round(p0.real-X[0,0])
    climb=complex(gx[row,col],gz[row,col])
    if abs(climb)<.134 or abs(climb)>.657:continue
    knots=[pt(q) for q in geom.simplify(.639).coords]
    if dot(axis*1j,climb)>.0:knots.reverse()
    knots=refine(knots,6.728)
    if len(knots)<3:continue
    # Limit sharp reversals at erosion gullies.
    d=np.diff(knots);d=d/np.abs(d)
    if np.min((d[1:]/d[:-1]).real)<.53:continue
    traces.append((knots,level,geom))
    if i%5==4 or i>=12:continue
    crop=choose('potato','maize','quinoa','stubble','quinoa')
    for a,b in zip(knots,knots[1:]):
     p=(a+b)*.5;u=U(b-a);n=-u*1j
     row=round(p.imag-Z[0,0]);col=round(p.real-X[0,0])
     wide=min(10.4,rise/max(.1,slope[row,col])-4.84)
     if wide<2.171 or abs(b-a)<2.3:continue
     patches.append((p+n*(3.66+wide*.5),u,abs(b-a)*.988,wide,crop))
 weight=X*0.;blend=weight.copy();fill=weight.copy()
 for knots,level,geom in traces:
  d,k,along,total=perpendicular(knots,X,Z)
  strength=1.-ss(2.91,8.41,d)
  # Smooth ramps at the ends preserve access from adjacent tracks.
  f=strength/(d**4+1.14)
  y=level+rise*(ss(1.16,2.344,k)-.5)-.112
  fill+=f*y;weight+=f;blend=np.maximum(blend,strength)
  W.field[s]=np.maximum(W.field[s],strength*.266*ss(2.76,4.07,k))
  bank(W,knots,[level+rise*.5+.093]*len(knots),[level-rise*.5-.915]*len(knots),3.084,.413,PIRKA)
 grade(W.height,s,fill/np.maximum(weight,1.e-9),blend)
 from shapely import STRtree
 tree=STRtree(W.obstacles)
 for data in patches:
  p,u,w,d,kind=data
  bed=rectpoly(p,u,w+.138,d+.48)
  if not shape.contains(bed) or len(tree.query(bed,predicate='intersects')):continue
  if max(abs(W.y(q)-W.y(p)) for q in plane(p,u,w,d))>1.08:continue
  W.avoid(bed);W.paint(bed,'field',.863,.921)
  W.patches.append(data)
 W.avoid(shape)
 W.log('terraces below the work site: '+str(len(traces)))

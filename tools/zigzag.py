"""Three retaining lines at Saqsaywaman above Chukipampa.

Horizontal control from the survey in Mar & Beltrán-Caballero (2014),
figs. 1–4. Its 100 m bar calibrates the hill plan. The ring centre at
Muyuqmarka registers this with the local survey grid. The extant courses
and present footpaths (© OpenStreetMap contributors, ODbL) are additional
checks on the main corners and turns through the terraces. Lost heads,
heights, internal steps and the state of work are hypotheses.

The three independent lines do not share a repeating sawtooth module.
Some returns double back past the easting of the start of the next face.
The short breaks are the three western passages, a central sequence of
passages, and two at the less complete eastern end.
"""
from city import *
from precincts import steps
from coursing import local_shapes,rock

# Coordinates are east and south in metres from the same origin as the city.
# Positions describe the feet of the walls. Lower and upper run in different
# directions at the corners. Never interpolate a single height line in x.
LOWER=[
 [(-555.2,-868.1),(-554.3,-880.4),(-547.1,-878.6),(-547.4,-886.2),(-540.7,-887.5),
  (-530.2,-899.4),(-526.1,-895.7),(-517.2,-907.1),(-513.7,-903.5),(-501.8,-913.2),
  (-499,-907.9),(-485.6,-914.35),(-485.8,-909.72),(-470.2,-912.55),(-470.6,-907.2),
  (-454,-908.17),(-455.4,-902.33),(-439.2,-897.61),(-439.41,-895.48)],
 [(-439.9,-891.12),(-440.23,-888.62),(-420.9,-888.83),(-421.92,-882.71),(-403.24,-883.83),
  (-404.6,-877.12),(-386.1,-879.85),(-386.43,-875.58),(-366.24,-879.),(-363.54,-871.04),
  (-346.9,-876.4),(-343.85,-870.27),(-329.76,-877.44),(-326.81,-870.58),(-307.13,-871.27),
  (-307.18,-871.99)],
 [(-308.07,-876.40),(-308.51,-879.32),(-300.28,-878.71),(-298.95,-884.44),(-291.31,-878.2),
  (-281.19,-883.65),(-278.4,-877.65),(-265.93,-882.08),(-264.13,-875.78),(-249.72,-880.13),
  (-249.53,-876.36),(-235.13,-876.46),(-234.6,-874.59)],
 [(-236.48,-869.13),(-231.96,-870.26),(-230.69,-869.13),(-221.32,-878.22),(-217.9,-872.78),
  (-201.46,-883.32),(-197.21,-877.66),(-189.56,-882.83)]]
MIDDLE=[
 [(-549,-841.31),(-541,-842.36),(-533.58,-880.05),(-528.09,-888.91),(-524.86,-885.94),
  (-514.12,-893.63),(-511.45,-888.57),(-501.04,-897.6),(-497.9,-891.97),(-487.6,-900.71),
  (-486.48,-895.04),(-474.29,-899.04),(-473.61,-893.7),(-460.9,-894.35),(-461.2,-889.36),
  (-451.84,-888.53),(-451.81,-882.91)],
 [(-447.58,-882.6),(-429.45,-879.58),(-430.26,-873.61),(-411.93,-873.61),
  (-412.19,-868.68),(-393.67,-869.47),(-393.79,-863.15),(-375.6,-864.56),(-374.2,-857.89),
  (-353.26,-861.88),(-351.62,-856.83),(-334.41,-861.65),(-333.24,-856.87),(-317.3,-861.13),
  (-316.6,-856.78),(-305.94,-861.01),(-305.81,-864.45),(-304.11,-864.56)],
 [(-300.06,-865.53),(-293.39,-864.64),(-285.53,-867.2),(-283.26,-863.1),(-271.14,-867.82),
  (-269.63,-862.74),(-256.85,-865.62),(-255.07,-860.21),(-244.75,-863.38)],
 [(-238.37,-859.46),(-237.28,-856.87),(-230.05,-862.89),(-225.58,-859.05),(-208.47,-868.42),
  (-205.15,-864.47),(-191.05,-873.88)]]
UPPER=[
 [(-531.51,-855.1),(-527.07,-870.71),(-521.35,-876.88),(-517.33,-875.06),(-507.8,-881.15),
  (-502.67,-887.34),(-499.3,-884.04),(-491.3,-891.9),(-489.9,-886.55),(-479.52,-891.77),
  (-478.2,-887.34),(-468.67,-887.72),(-468.6,-883.83),(-456.36,-882.6),(-456.62,-873.29),
  (-442.36,-872.12),(-442.18,-869.93)],
 [(-435.42,-872.76),(-435.38,-869.18),(-419.24,-869.36),(-419.59,-862.59),(-399.7,-862.44),
  (-399.13,-856.45),(-378.8,-856.8),(-376.78,-851.76),(-358.76,-855.23),(-356.49,-850.77),
  (-338.82,-854.99),(-336.55,-850.57),(-320.85,-853.8),(-318.65,-849.36),(-300.88,-854.71)],
 [(-296.55,-853.31),(-293.18,-852.17),(-288.75,-855.74),(-286.97,-853.22),(-275.73,-857.48),
  (-273.53,-854.42),(-262.26,-857.61),(-258.98,-851.92),(-247.54,-854.43),(-242.11,-848.56),
  (-226.36,-856.57),(-222.71,-851.95),(-206.94,-859.14)]]
LINES=[[[complex(x,z) for x,z in path] for path in line] for line in [LOWER,MIDDLE,UPPER]]
def terraces(x):
 # A total of 13.76 m in the centre. The exposed work tapers to both ends.
 f=ss(-550.,-475.,x)*ss(-174.,-238.,x)
 return 2.69+3.15*f,1.91+2.36*f,1.35+2.3*f
def elevation(x,level):
 return hill_base(x)+sum(terraces(x)[:level])
def dressed(x,k):
 return ((-526.9<x<-196.4) if k==0 else (-490<x<-223.5) if k==1 else (-454<x<-379 or -331<x<-292))
def wall(x,k):
 return k==0 or k==1 and -530<x<-199 or k==2 and (-485<x<-396 or -371<x<-260)
def grade_hill(W):
 s=rect(-577,-943,-158,-767)
 x,z=layout(s)
 surface=hill_base(x)
 pts=shapely.points(x,z)
 for k,rows in enumerate(LINES):
  path=sum(rows,[])
  start=path[0];end=path[-1]
  # Extend each cut laterally beyond the grading window. A polygon
  # closed at the wall ends changes the sign of its distance again
  # *behind* the work as soon as a shorter row runs out.
  west=(-550.,-833.) if k==2 else (-558.,start.imag)
  edges=[(-590.,west[1]),west,*[xz(v) for v in path],(-146.,end.imag)]
  crest=Polygon([*edges,(-146.,-742.),(-590.,-742.)])
  assert crest.is_valid
  inside=shapely.contains_xy(crest,x,z)
  d=shapely.distance(pts,LineString(edges))
  d=np.where(inside,d,-d)
  if not k:
   foot=d
   approach=shapely.distance(pts,LineString(edges[2:-1]))
  if k==2:top=d
  mask=1. if k==0 else (ss(-524.,-508.,x)*ss(-205.,-222.,x) if k==1 else ss(-482.,-452.,x)*ss(-263.,-297.,x))
  transition=ss(.23,1.595,d)
  rough=ss(-1.67,5.17,d)
  surface+=terraces(x)[k]*(mask*transition+(1.-mask)*rough)
 # The walls stop at the two work fronts. Blend down to the
 # level of the forecourt beyond those ends. Follow the actual foot
 # of the lower course around its end blocks, leaving the adjacent
 # high road on the west and grass on the east at their own levels.
 outside=ss(-570.,-550.,x)*ss(-174.,-195.,x)
 between=ss(-559.25,-555.,x)*ss(-185.9,-190.,x)
 terraced=between*ss(-13.5,-3.38,foot)*ss(31.,12.,top)
 margin=(1.-between)*ss(13.5,3.38,approach)
 weight=outside*(terraced+margin)
 assert not np.any(weight[[0,-1],:]) and not np.any(weight[:,[0,-1]])
 W.height[s]+=outside*(terraced*(surface-W.height[s])+margin*(hill_base(x)-W.height[s]))
 return s,weight

def miters(row):
 # Shared edges in the sloping masonry. Keep returns wide enough for
 # overlying stones and avoid a fold at tight inside corners.
 normals=[1j*U(b-a) for a,b in zip(row,row[1:])]
 out=[]
 for n,m in zip([normals[0]]+normals,normals+[normals[-1]]):
  step=(n+m)/max(.269,1.+(n*m.conjugate()).real)
  out.append(U(step)*min(abs(step),2.14))
 for _ in range(3):
  for i,(a,b) in enumerate(zip(row,row[1:])):
   d=U(b-a)
   shift=((out[i]-out[i+1])*d.conjugate()).real
   if shift>abs(b-a)*.74/2.3:
    ratio=abs(b-a)*.74/(shift*2.3)
    out[i]*=ratio;out[i+1]*=ratio
 return out

# Leading faces, expressed as fractions of a panel. Adjacent stones share
# every change in the line of a joint. The long western face has tall middle
# blocks on a low course. In the central run large stones bridge two levels.
def panel(L,H,edges,divisions,flip=False):
 def nodes(curve,left,right):
  def at(x):
   for (a,y),(b,z) in zip(curve,curve[1:]):
    if a-.00001<=x<=b+.00001:return complex(x,mix(y,z,(x-a)/(b-a)))
   raise ValueError(x)
  return [at(left),*(complex(x,y) for x,y in curve if left+.0005<x<right-.0005),at(right)]
 curves=[[(0,0),(1,0)],*edges,[(0,1),(1,1)]]
 assert len(curves)==len(divisions)+1
 for row,splits in enumerate(divisions):
  pieces=[(0.,0.),*splits,(1.,1.)]
  for (a,b),(c,d) in zip(pieces,pieces[1:]):
   lower=nodes(curves[row],a,c)
   upper=nodes(curves[row+1],b,d)
   points=lower+upper[::-1]
   if flip:points=[complex(1.-v.real,v.imag) for v in points[::-1]]
   yield [complex(q.real*L,q.imag*H) for q in points],row

def western(L,H):
 seams=[[(0,.206),(.213,.211),(.257,.231),(.269,.272),(.342,.287),(.385,.261),
         (.469,.26),(.479,.217),(.556,.219),(.565,.205),(.647,.193),(.706,.168),(.805,.169),(.818,.211),(1,.21)],
        [(0,.538),(.125,.56),(.237,.545),(.304,.56),(.332,.713),(.415,.692),(.436,.669),
         (.522,.635),(.613,.654),(.707,.651),(.733,.596),(.764,.564),(.781,.677),(.899,.672),(.92,.722),(1,.72)]]
 rows=[[(.216,.219),(.391,.387),(.504,.5),(.64,.647),(.75,.75)],
       [(.128,.143),(.21,.206),(.265,.276),(.336,.362),(.474,.472),(.561,.564),
        (.66,.671),(.792,.764),(.912,.89)],
       [(.118,.132),(.226,.241),(.331,.342),(.426,.441),(.523,.503),(.617,.618),(.722,.73),(.781,.79),(.915,.892)]]
 yield from panel(L,H,seams,rows,True)

def giant(L,H):
 # Exposed ends of massive limestone slabs, with the bottom of nearby
 # smaller blocks following the rise and fall of the working bench.
 edge=[(0.,.56),(.168,.521),(.194,.361),(.309,.393),(.32,.07),(.472,.063),
       (.488,.443),(.604,.496),(.628,.361),(.747,.462),(.852,.531),(.866,.854),(1.,.833)]
 yield from panel(L,H,[edge],[[(.177,.194),(.328,.32),(.471,.472),(.634,.628),(.779,.747),(.869,.852)],
                  [(.102,.123),(.309,.326),(.488,.491),(.604,.591),(.747,.731),(.866,.88)]])

def blocks(L,H,key,k,part):
 if key==(0,0,14):return western(L,H)
 if key in ((0,1,13),(0,1,11)):return giant(L,H)
 if L<1.45:
  return local_shapes(L,H,2 if H>4.65 else 1,[L,L],.04)
 if k==0:
  rows=3 if (key[2]+part)%4 in (0,1) else 2
  if L<6.7 and (key[2]+part)%5==2:rows=1
  span=min(L,rnd(2.28,3.15) if rows==3 else rnd(2.8,4.71))
 else:
  rows=3 if key[2]%3!=1 else 2
  span=min(L,rnd(1.93,2.68))
 return local_shapes(L,H,rows,[span*1.12,span,.86*span],.167 if rows==3 else .213)
def limestone(M,border,P,u,N,bulge,tint,scale):
 # Rounded interlocking limestone. Dress each shoulder back from the shared
 # joint. The bowed face is much shallower than the bevel at the edge.
 mid=sum(border)/len(border)
 radius=min(.244,min(abs(mid-z) for z in border)*.279)
 roll=rnd(.75,1.16)
 rim=[]
 for i,p in enumerate(border):
  left=border[i-1]-p;right=border[(i+1)%len(border)]-p
  d=min(.32*abs(left),.32*abs(right),radius*rnd(.627,1.26))
  if d<.054:rim.append(p);continue
  a=p+U(left)*d
  b=p+U(right)*d
  rim.extend([a,.241*a+.518*p+.241*b,b])
 variation=rnd(.21,2.55)
 drift=angle(rnd(.0,tau))
 span=max(abs(z-mid) for z in rim)
 depth=bulge*roll
 face=unit3(add(v(N),(0.,.124,0.)))
 def uv(z):return (z.real/scale+variation,-z.imag/scale+variation*.713)
 def surface(z,amount):
  irregular=sin(2.67*z.real+.533*z.imag+variation)+cos(.8*z.real-2.22*z.imag+.364*variation)
  deform=.088*dot(z-mid,drift)/span+.043*irregular
  return add(P(z),mul(v(N),depth*amount*(1.+deform)))
 prev=None
 for inset,stretch,grey,blend in [(.005,.025,.389,.968),(.052,.78,.85,.664),(.186,1.14,1.,.267)]:
  ring=[]
  for k,p in enumerate(rim):
   vector=U(mid-p)
   edge=U(rim[(k+1)%len(rim)]-rim[k-1]) * -1j
   if dot(edge,vector)>0:edge=-edge
   slide=inset*(.941+.121*cos(variation+1.9*p.imag+1.17*p.real))
   q=p+vector*min(slide,abs(mid-p)*.321)
   normal=unit3(add(face,mul(v(u*edge.real,edge.imag),blend)))
   ring.append((surface(q,stretch),uv(q),normal))
  if prev:
   for j in range(len(prev)):
    l=(j+1)%len(prev)
    pts,us,ns=zip(prev[j],prev[l],ring[l],ring[j])
    M.face(pts,STONE,tint,us,v(N),cs=vertex_tint(tint,tone,grey),ns=ns)
  prev=ring;tone=grey
 center=surface(mid,1.496)
 for j,A in enumerate(prev):
  B=prev[(j+1)%len(prev)]
  M.face([A[0],B[0],center],STONE,tint,[A[1],B[1],uv(mid)],v(N),ns=[A[2],B[2],face])

def courses_above(M,front,end,back,far,hi0,hi1,split,L,fill):
 # Carry each upper block over the thickness of the wall. The slopes of
 # both return faces meet on the very same corner points.
 def ledge(s,t,d):
  return v(mix(mix(front,back,t),mix(end,far,t),s),mix(hi0,hi1,s)+d)
 prev=.0
 for s in sorted(split):
  if s<prev+.09 or (s<L and L-s<.09):continue
  a=prev/L;b=s/L
  prev=s
  inset=.012/max(.23,s-a*L)
  q=mix(a,b,inset)
  r0=mix(b,a,inset)
  color0=color((.92,.907,.897),fill*(.963+.061*sin(a*189.)))
  height=.023+.019*sin(32.8*(s+L))
  around=[ledge(a,0.,-.006),ledge(b,0.,-.006),ledge(b,1.,-.006),ledge(a,1.,-.006)]
  top=[ledge(q,.033,height),ledge(r0,.033,height),ledge(r0,.974,height),ledge(q,.974,height)]
  M.face(top,STONE,color0,hint=UP)
  for j in range(4):
   k=(j+1)%4
   M.face([around[j],around[k],top[k],top[j]],STONE,color0,hint=UP,cs=vertex_tint(color0,.53,1.))
def distant_joint(F,M,offset):
 # Keep the fitted joints when seen across the esplanade. Weld the
 # duplicated corners of each contour. Use a single shoulder from the
 # two inner profiles, preserving colour, grain, bulge and winding.
 raw=np.frombuffer(M.v,'<f4',offset=offset*4).reshape(-1,14)
 n=len(raw)//11
 assert len(raw)==11*n and n>=3
 a=raw[:4*n].reshape(n,4,14)
 b=raw[4*n:8*n].reshape(n,4,14)
 c=raw[8*n:].reshape(n,3,14)
 assert np.array_equal(a[:,3],b[:,0]) and np.array_equal(b[:,3,:10],c[:,0,:10])
 rim=a[:,0]
 shoulder=.36*b[:,0]+.64*c[:,0]
 shoulder[:,3:6]/=np.linalg.norm(shoulder[:,3:6],axis=1,keepdims=True).clip(min=1.e-5)
 vertices=np.vstack((rim,shoulder,c[0,2]))
 vertices[:,9]=-19. # Remove the individual stones in the final skyline.
 ids=np.arange(n)
 next_id=(ids+1)%n
 outer=np.stack([ids,n+next_id,next_id],axis=1)
 inner=np.stack([ids,n+ids,n+next_id],axis=1)
 fan=np.stack([n+ids,np.full(n,n*2),n+next_id],axis=1)
 edges=np.frombuffer(M.i,'<u4',offset=(len(M.i)-15*n)*4)
 normal=edges[:6*n].reshape(n,6)[:,1] == edges[:6*n].reshape(n,6)[:,0]+2
 crown=edges[12*n:].reshape(n,3)[:,1] == edges[12*n:].reshape(n,3)[:,0]+2
 for t,forward in [(outer,normal),(inner,normal),(fan,crown)]:
  t[~forward]=t[~forward][:,[0,2,1]]
 F.extend(vertices,np.concatenate([outer,inner,fan]))

def course(W,k,path,index,a,b,da,db,complete,start,finish):
 u=U(b-a)
 normal=-1j*u
 center=(a+b)*.5
 mat=STONE
 M=W.batch.M(center);C=W.batch.C(center);F=W.batch.M(center,FAR)
 def cuts(pt):
  lo=elevation(pt.real,k)-.59;hi=elevation(pt.real,k+1)
  hi+=(.11+.09*sin(.307*pt.real+pt.imag)) if complete else (.054+.092*cos(.98*pt.real))
  return float(lo),float(hi)
 lo0,hi0=cuts(a);lo1,hi1=cuts(b)
 L=abs(b-a)
 H=(hi0+hi1-lo0-lo1)*.5
 tilt=min(.873,H*.137)
 front=a+da*tilt;end=b+db*tilt
 back=a+da*2.04;far=b+db*2.04
 def plane_at(q):
  t=q.real/L;s=q.imag/H
  base=mix(a,b,t);crown=mix(front,end,t)
  return v(mix(base,crown,s),mix(mix(lo0,lo1,t),mix(hi0,hi1,t),s))
 pts=[plane_at(0j),plane_at(L),plane_at(L+1j*H),plane_at(1j*H)]
 C.face(pts)
 top=[v(front,hi0),v(end,hi1),v(far,hi1),v(back,hi0)]
 M.face(top,STONE,(.525,.527,.524) if complete else (.784,.737,.698),hint=UP)
 C.face(top)
 F.face(top,STONE,(.861,.861,.86) if complete else (.784,.737,.698),hint=UP)
 rear=[v(back,lo0-.08),v(far,lo1-.08),v(far,hi1),v(back,hi0)]
 M.face(rear,CRAG,.952,hint=v(-normal))
 F.face(rear,CRAG,.952,hint=v(-normal))
 C.face(rear)
 for enabled,p,t,q,lower,upper,side in [(start,a,front,back,lo0,hi0,-1),(finish,b,end,far,lo1,hi1,1)]:
  if not enabled:continue
  cap=[v(p,lower),v(t,upper),v(q,upper),v(q,lower)]
  M.face(cap,STONE,.94,hint=v(side*u))
  C.face(cap);F.face(cap,STONE,.94,hint=v(side*u))
 shadow=(.367,.365,.37)
 M.face(pts,mat if complete else CRAG,shadow if complete else (.951,.913,.878),
        wuv(L/3.59,H/3.5),v(normal))
 F.face(pts,mat if complete else CRAG,shadow if complete else (.951,.913,.878),
        wuv(L/3.59,H/3.5),v(normal),t=-18. if complete else .0)
 # Keep the obstacle footprint behind the actual wall face.
 Q=outline([a,b,far,back])
 if not Q.is_valid:Q=Q.buffer(0)
 W.obstacles.append(Q)
 W.walls.append([xz(a+.61*da),xz(b+.61*db),1.764])
 W.shade(a,b,.59,.358,1.59)
 W.quantity('zigzag_faces')
 if not complete:return
 points=blocks(L,H,(k,path,index),k,path)
 split={L}
 for border,j in points:
  for p in border:
   if p.imag>=H-.0001:split.add(p.real)
  shade=rnd(.78,1.048)
  tone=choose((.948,.944,.917),(.908,.91,.901),(.903,.871,.824),(.865,.872,.892))
  bulk=.189 if k==0 else .113
  tight=.991 if not k else .826
  offset=len(M.v)
  if k==0:
   limestone(M,border,plane_at,u,normal,.219,color(tone,shade),rnd(2.69,4.04))
  else:rock(M,border,plane_at,u,normal,bulk,STONE,color(tone,shade),tight=tight,scale=rnd(2.33,3.592))
  distant_joint(F,M,offset)
  W.quantity('fitted_blocks')
 courses_above(M,front,end,back,far,hi0,hi1,split,L,.997)

def build_faces(W):
 for k,paths in enumerate(LINES):
  for path,q in enumerate(paths):
   m=miters(q)
   visible=[wall((a+b).real*.5,k) for a,b in zip(q,q[1:])]
   for i,(a,b) in enumerate(zip(q,q[1:])):
    if not visible[i]:continue
    first=i==0 or not visible[i-1]
    last=i==len(q)-2 or not visible[i+1]
    course(W,k,path,i,a,b,m[i],m[i+1],dressed((a+b).real*.5,k),first,last)

# Passages are stairways crossing a retaining wall and turning on a level
# tread. A side entrance on the first shelf is offset from those above.
# Each tuple specifies a start, end, clear width, fractions of a level,
# number of steps and position of a spanning lintel if one has been laid.
ROUTES=[
 ('West',-444.,[
 (-437.41-893.32j,-443.02-893.32j,3.21,.0,.586,16,None),
 (-445.14-891.49j,-445.14-887.64j,3.19,.586,1.,11,None),
 (-449.82-884.01j,-449.82-876.95j,2.94,1.,2.,20,.813),
 (-439.87-873.03j,-439.87-866.41j,3.23,2.,3.,17,None)]),
 ('Centre',-303.,[
 (-310.08-874.13j,-300.08-874.13j,3.55,0.,1.,27,2.41),
 (-302.09-867.06j,-302.09-859.27j,3.24,1.,2.,21,1.85),
 (-298.74-856.48j,-298.74-849.86j,3.16,2.,3.,17,None)]),
 ('East',-242.,[
 (-235.63-872.04j,-245.6-872.04j,3.41,0.,1.,27,None),
 (-242.43-864.1j,-242.43-856.78j,3.06,1.,2.,20,None)])]
def height_at(x,tier):
 level=floor(tier)
 y=elevation(x,level)
 if tier>level:y+=terraces(x)[level]*(tier-level)
 return float(y)

def processions():
 # Landings on which the walking line changes direction. Also returned for
 # the guide map and the automated gait and head clearance tests.
 return {
 'West':[-433.38-903.75j,-433.38-893.32j,-445.14-893.32j,-445.14-885.83j,-449.82-885.83j,
         -449.82-875.03j,-439.87-875.03j,-439.87-864.43j,-434-863.31j],
 'Centre':[-314-889j,-314-874.13j,-298.18-874.13j,-298.18-869.18j,-302.09-869.18j,
           -302.09-857.82j,-298.74-857.82j,-298.74-846.97j,-306.07-838.1j],
 'East':[-228.3-884.32j,-228.6-878.33j,-231.48-873.26j,-233.41-872.04j,
         -247.54-872.04j,-247.54-866.37j,-242.43-866.37j,-242.43-853.54j,-238.92-852.6j]}

def plaza(W,a,b,y,width,stone=True):
 s,x,z,d,f=segment(a,b,width+1.)
 grade(W.height,s,y,1.-ss(width*.5,width*.5+.86,d))
 W.track(a,b,width,stone)
def walkways(W):
 routes=processions()
 for name,x,flights in ROUTES:
  path=routes[name]
  first=flights[0]
  final=flights[-1]
  # Level the landings before cutting out the flights.
  if name=='West':
   links=[(0,1,0),(1,1,0),(2,2,.586),(3,4,1),(5,6,2),(7,8,3)]
  elif name=='Centre':
   links=[(0,1,0),(2,3,1),(3,4,1),(5,6,2),(7,7,3)]
  else:links=[(1,2,0),(2,3,0),(4,5,1),(5,6,1),(7,8,2)]
  for start,end,level in links:
   a=path[start];b=path[end]
   if a==b:b=a+.02j
   plaza(W,a,b,height_at(x,level),3.83 if level else 4.22,level>0.)
  for a,b,w,l,h,n,arch in flights:
   lo=height_at(x,l)
   hi=height_at(x,h)
   direction=U(b-a)
   plaza(W,a-direction*1.04,a,lo,w+.52)
   plaza(W,b,b+direction*1.08,hi,w+.52)
  for a,b,w,l,h,n,arch in flights:
   lo=height_at(x,l)
   hi=height_at(x,h)
   direction=U(b-a)
   u=direction*1j
   span=abs(b-a)
   s,xs,zs,d,f=segment(a,b,w+2.6)
   t=(xs-a.real)*direction.real+(zs-a.imag)*direction.imag
   across=np.abs((xs-a.real)*u.real+(zs-a.imag)*u.imag)
   grade(W.height,s,lo+f*(hi-lo)-.127,(1.-ss(w*.5+.34,w*.5+1.15,across))*ss(-.66,.0,t)*ss(span+.69,span,t))
   steps(W,a,u,w,lo+.023,hi+.023,n,span/n,STONE,.946,side=False)
   curbs(W,a,b,u,w,lo,hi,n,span/n)
   W.map_land.append(['stairs',[xz(p) for p in plane((a+b)*.5,u,w,span)]])
   W.track(a-.51*direction,b+.54*direction,w-.05,True)
   W.avoid(rectpoly((a+b)*.5,u,w+1.,span))
   if arch is not None:threshold(W,a+direction*arch,u,w,lo+arch/span*(hi-lo),l==0.)
  W.quantity('hill_passages')
 W.track(routes['Centre'][-2],routes['Centre'][-1],3.17)
 W.track(routes['Centre'][-1],-342-812j,3.37)

def capstone(m,p,u,length,width,lo,hi,color0,tip=0.,lean=0j,soft=.085,slope=0.):
 # Four bevels and a small outward change of the side faces. A single
 # block, including its soffit, rather than a rectangle on a backing wall.
 span=hi-lo
 if span<=.008:return
 cut=min(soft,span*.216,length*.145,width*.18)
 sidepoints=[(-1,-1,1,0),(1,-1,-1,0),(1,-1,0,1),(1,1,0,-1),
             (1,1,-1,0),(-1,1,1,0),(-1,1,0,-1),(-1,-1,0,1)]
 previous=None
 # side directions rotate around the outline
 offsets=[-.5j,.47-.47j,.5,.47+.47j,.5j,-.47+.47j,-.5,-.47-.47j]
 for h,inset,shade,edge in [(0.,.94,.827,-.77),(cut,.1,.972,-.11),(span-cut,.0,1.,.11),(span,.74,1.,.77)]:
  t=h/span
  hw=length*.5-cut*inset-tip*t
  hd=width*.5-cut*inset-tip*t*.71
  ring=[];ns=[];uv=[]
  uv0=.171
  for j,(dx,dz,sx,sz) in enumerate(sidepoints):
   a=dx*hw+sx*cut
   b=dz*hd+sz*cut
   v0=h+lo+a*slope
   ring.append(v(p+u*complex(a,b)+lean*t,v0))
   ns.append(unit3(v(u*U(offsets[j-1]+offsets[j]),edge)))
   if j>0:
    prev=ring[j-1]
    uv0+=hypot(ring[-1][0]-prev[0],ring[-1][2]-prev[2])*.426
   uv.append((uv0,v0*-.426))
  if previous is not None:
   for j in range(8):
    k=(j+1)%8
    hint=v(u*offsets[j])
    colors=vertex_tint(color(color0),last,shade)
    def right(uvs,vertices):
     if k:return uvs[k]
     return uvs[j][0]+hypot(vertices[j][0]-vertices[k][0],vertices[j][2]-vertices[k][2])*.426,uvs[0][1]
    m.face([previous[j],previous[k],ring[k],ring[j]],STONE,color0,
           [prevuv[j],right(prevuv,previous),right(uv,ring),uv[j]],hint,ns=[prevns[j],prevns[k],ns[k],ns[j]],cs=colors)
  else:m.face(ring,STONE,color0,hint=DOWN)
  previous=ring;last=shade;prevns=ns;prevuv=uv
 m.face(ring,STONE,color0,hint=UP)
def threshold(W,p,u,wide,y,first):
 # Single stones span pairs of inward leaning jambs in the zigzag.
 # The head is above the highest tread below it, allowing a clear view in.
 c=W.batch.C(p);m=W.batch.M(p);f=W.batch.M(p,FAR)
 h=3.62 if first else 3.17
 rise=1.01 if first else .861
 b=y-1.19
 hi=y+h
 span=wide+2.41
 for sign in (-1.,1.):
  q=p+u*sign*(wide*.5+.553)
  lean=-u*sign*(.494 if first else .38)
  inner=1.249
  deep=1.74
  # Match the tilted visible supports with tilted collision faces.
  foot=plane(q,u,inner-.03,deep-.034)
  crown=plane(q+lean,u,inner-.072,deep-.08)
  for k in range(4):
   j=(k+1)%4
   c.face([v(foot[k],b),v(foot[j],b),v(crown[j],hi),v(crown[k],hi)])
  f.box(q+lean*.32,u,1.249,deep,b,hi,SOLID,(.483,.468,.452))
  shade=(.927,.93,.924) if sign>0. else (.921,.893,.861)
  capstone(m,q,u,inner,deep,b,hi+.014,shade,.044,lean,.126)
  W.obstacles.append(rectpoly(q+lean*.34,u,1.14,1.63))
  W.walls.append([xz(q-.51*u+lean*.34),xz(q+.51*u+lean*.34),1.4])
  W.shade(q-.51j*u,q+.51j*u,.63,.31)
 capstone(m,p,u,span,1.762,hi-.034,hi+rise,(.93,.898,.864),.076,.032j*u,.143)
 c.box(p,u,span,1.74,hi,hi+rise)
 f.box(p,u,span,1.74,hi,hi+rise,SOLID,(.456,.453,.449),True)
 W.quantity('gateways')
 W.points.append(p)

def curbs(W,a,b,u,w,lo,hi,k,step):
 # Continuous side support cut into blocks. Lift the coping where the
 # stair passes into the bank. Its top follows the sequence of landings.
 axis=U(b-a)
 m=W.batch.M(a)
 f=W.batch.M(a,FAR)
 c=W.batch.C(a)
 rise=(hi-lo)/k
 slope=rise/step
 for sign in [-1.,1.]:
  side=sign*u
  p=a+side*(w*.5+.397)
  n=k//5
  for i in range(n):
   s=round(k*i/n);t=round(k*(i+1)/n)
   x=p+axis*step*s
   z=p+axis*step*t
   q=(x+z)*.5
   d=abs(x-z)
   base=lo+s*rise-.603
   y=lo+rise*(s+t)*.5
   ground=W.y(q+side*.962)
   height=min(1.81,max(.327,ground-y+.032))
   if i in (0,n-1):height=min(height,.521)
   crest=y+height
   cuts=1 if height<.64 else 2
   capbase=crest-.531 if cuts==2 else y-.754
   if cuts==2:
    capstone(m,q,axis,d-.003,.791,y-.754,capbase+.013,(.868,.862,.871),.006,.0,.069,slope)
   col=(.879,.871,.852) if i%2 else (.93,.921,.91)
   capstone(m,q,axis,d-.004,.792,capbase,crest,col,.006,.0,.058,slope)
   pts=plane(q,axis,d,.782)
   top=[v(pt,crest+dot(pt-q,axis)*slope) for pt in pts]
   back=[v(pt,base) for pt in pts]
   c.face(top)
   f.face(top,0,(.518,.518,.517),hint=UP)
   for j in range(4):
    l=(j+1)%4
    panel=[back[j],back[l],top[l],top[j]]
    c.face(panel)
    f.face(panel,0,(.46,.454,.434),hint=v(pts[j]+pts[l]-2*q))
def build(W):
 grade_hill(W)
 build_faces(W)
 walkways(W)

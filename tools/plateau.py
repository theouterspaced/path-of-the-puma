"""Hanan Hurin Pacha, survey 12-7 (N2).

The irregular cultivated terraces are described but not mapped in this
entry. The outlines, retaining heights, crops and gaps proposed here follow
the surrounding relief. Leave a clear stretch of ground before the stone.
"""
from city import *
from wayside import samples
from architecture import slab

# Each line is viewed from the lower field. The filled side lies to
# the right of the line, and the ends feather into the slope.
LINES=[
 (239.384,237.785,[(1168,-1267.46),(1176.316,-1265.117),(1182.17,-1264.983),
  (1186.392,-1264.116),(1192.01,-1263.884),(1198.385,-1264.229),
  (1204.324,-1263.115),(1210.43,-1263.84),(1215.851,-1266.504),(1222.278,-1267.928)]),
 (237.791,236.083,[(1173,-1262.43),(1172.251,-1256.441),(1172.371,-1246.311),
  (1172.71,-1240.318),(1174.62,-1236.924),(1178.981,-1234.137),
  (1184.469,-1233.447),(1190.896,-1233.537),(1197.92,-1234.589),
  (1203.675,-1237.362),(1208.325,-1242.706),(1213.38,-1249.85),
  (1218.211,-1255.016),(1222.99,-1257.88)]),
 (236.159,234.48,[(1164.634,-1250.021),(1164.122,-1243.744),(1165.362,-1236.41),
  (1168.343,-1231.508),(1172.288,-1229.142),(1179.587,-1226.883),
  (1186.496,-1226.481),(1196.718,-1226.752),(1200.928,-1227.573),
  (1205.881,-1229.673),(1209.032,-1232.985),(1214.136,-1238.034),
  (1218.613,-1242.147),(1222.718,-1247.872),(1225.415,-1253.305)]),
 (234.524,232.982,[(1176.234,-1219.936),(1182.648,-1219.381),(1190.243,-1218.738),
  (1196.328,-1219.134),(1202.506,-1220.831),(1207.554,-1223.026),
  (1212.486,-1226.717),(1217.035,-1231.665),(1221.227,-1236.345),
  (1226.33,-1242.682),(1230.137,-1248.148),(1233.407,-1255.716)])]
def splitline(line):
 p=np.array([complex(x,z) for x,z in line])
 t=np.r_[.0,np.cumsum(abs(np.diff(p)))]
 return p,t

def profile(points,curve):
 p,t=splitline(curve)
 line=LineString(curve)
 s=shapely.line_locate_point(line,shapely.points(points.real,points.imag))
 a=np.interp(s,t,p);n=1j*np.interp(s+.218,t,p)-1j*np.interp(s-.218,t,p)
 side=(points-a)/n*abs(n)
 return np.copysign(abs(points-a),side.real),np.minimum(s,line.length-s)

def ground(W,rocks):
 s=rect(1146,-1279,1241,-1208)
 X,Z=layout(s);grid=X+1j*Z
 # Fixed boulders keep their original footing.
 spare=np.ones_like(X)
 for p,r0 in rocks:
  spare=np.minimum(spare,ss(r0*.971,r0+1.37,abs(grid-p)))
 spare*=ss(7.71,10.641,abs(grid-(1188-1248j)))
 spare*=ss(-1273.,-1269.1,Z)
 spare*=ss(1.867,4.336,abs(grid-(1201-1242j)))
 # Cut across the height grid, retaining a narrow rise within each
 # wall. Shade the edges and leave the working margins bare.
 cells=np.zeros_like(X)
 for high,low,curve in LINES:
  d,end=profile(grid,curve)
  value=mix(high-.043,low,ss(.104,.91,d))
  reach=spare*ss(6.098,2.712,abs(d))*ss(-.671,3.781,end)
  W.height[s]=mix(W.height[s],value,reach)
  cells=np.maximum(cells,ss(.544,1.632,abs(d))*ss(5.798,4.558,abs(d))*ss(.61,6.21,end))
 W.field[s]=np.maximum(W.field[s],cells*.752*spare)
 W.sand[s]=np.maximum(W.sand[s],ss(6.71,9.184,abs(grid-(1188-1248j)))*ss(13.5,9.23,abs(grid-(1188-1248j)))*.183)

def wall(W,d,y,curve):
 p,t=splitline(curve)
 W.map_land.append(['bench',curve])
 W.quantity('andén_runs')
 W.quantity('andén_metres',round(t[-1]))
 u=np.diff(p)/abs(np.diff(p))
 n=-1j*(u[1:]+u[:-1])*.5
 above=np.r_[-1j*u[0],n/abs(n)**2,-1j*u[-1]]
 back=p+above*1.547
 height=d+.017*np.cos(t*.594)
 slope=samples(W.height,back)
 for j,(a,b) in enumerate(zip(p,p[1:])):
  ha,hb=height[j:j+2]
  # Overlap adjacent segments through the turn of the wall.
  over=min(.263,max(.086,.586*max(abs(above[j]+1j*u[j]),abs(above[j+1]+1j*u[j]))))
  slab(W,a-u[j]*over,b+u[j]*over,ha,hb,y-1.26,y-1.26,.822,PIRKA,(.877,.884,.849),batter=.091)
  c=(a+b)*.5
  shelf=[v(a+above[j]*.27,ha-.029),v(b+above[j+1]*.27,hb-.029),
         v(back[j+1],slope[j+1]-.028),v(back[j],slope[j]-.028)]
  import fieldedge
  fieldedge.edge(W,shelf)
  fieldedge.surface(W,c,shelf)
  # Small capstones over a coarse retaining face.
  m=W.batch.M(c,DETAIL)
  parts=round(abs(b-a)/.537)
  for i in range(parts):
   f=(i+.5)/parts
   point=mix(a,b,f)
   crown=mix(ha,hb,f)
   m.box(point,u[j],abs(a-b)/parts-.009,.649,crown-.146,crown+rnd(.006,.033),
         STONE,color((.907,.894,.857),rnd(.739,1.034)),True,tip=.017)

def existing(W):
 for key,grp in W.nature.props.items():
  (x,z),level,k=key
  if x<10 or z>=-2:continue
  a=np.asarray(grp)
  if not len(a):continue
  p=a[:,3]+1j*a[:,11]
  if not ((abs(p-1188+1248j)<67)|(abs(p-1048+1130j)<19)|(abs(p-1191+373j)<18)).any():continue
  yield key,a,p

def trim(W,old):
 groups={40:'shrubs',41:'shrubs',42:'shrubs',43:'shrubs',190:'hillside_plants',194:'scree'}
 for i in range(64,72):groups[i]='wild_grass'
 carved=unary_union(W.works)
 for key,a,p in list(existing(W)):
  k=key[-1]
  if 31<=k<=36 and key[1]==2:
   dy=samples(W.height,p)-samples(old,p)
   if np.any(dy):a[:,7]+=dy
   continue
  if k not in groups:continue
  xy=shapely.points(p.real,p.imag)
  y=samples(W.height,p)-samples(old,p)
  near=abs(p-1188+1248j)<66.
  keep=shapely.distance(carved,xy)>.42
  if near.any():
   keep&=~near|(samples(W.field,p)<.173)
   for h,b,curve in LINES:keep&=shapely.distance(LineString(curve),xy)>1.262
  if keep.all() and not np.any(y):continue
  W.quantity(groups[k],-int((~keep).sum()))
  v0=a[keep]
  if len(v0):
   v0[:,7]+=y[keep]
   W.nature.props[key]=v0
  else:del W.nature.props[key]

def farm(W,rocks):
 from botany import mass
 # Short rows, interrupted at the paths between the irregular fields.
 barriers=unary_union([LineString(line)for _,_,line in LINES]+W.works)
 for i,(high,low,curve) in enumerate(LINES):
  p,t=splitline(curve)
  for crop in (51,52):
   fields=[];yaw=[]
   for k in range(4):
    distance=np.arange(3.+rnd(.0,.34),t[-1]-3.,1.268)
    for f in distance:
     if i==1 and 36.<f<45. or i==0 and f<15. or i==3 and 23.<f<31.:continue
     if (52 if (int(f*.037)+i)%3 else 51)!=crop:continue
     a=np.interp(f-1.32,t,p);b=np.interp(f+1.32,t,p)
     u=U(b-a)
     loc=np.interp(f,t,p)-u*1j*(1.86+1.013*k+rnd(-.081,.086))
     if min(abs(loc-o)-rad for o,rad in rocks)<1.21:continue
     if abs(loc-(1201-1242j))<4. or abs(loc-(1188-1248j))<10.3:continue
     if abs(loc.imag)>1270.71 or barriers.distance(Point(*xz(loc)))<1.59:continue
     if abs(W.y(loc)-high)>.473 or sample_terrain(W.field,loc)<.417:continue
     fields.append(loc)
     yaw.append(atan2(u.imag,u.real)+rnd(-.127,.127))
   if not fields:continue
   count=len(fields)
   rng=np.random.default_rng(3609+i*123+crop)
   size=rng.uniform(.677,1.006,count)
   tint=rng.uniform(.794,1.118,(count,3))
   far=rng.random(count)>.588
   for level,which in [(1,far),(2,~far)]:
    mass(W,crop,np.array(fields)[which],size[which],tint[which],np.array(yaw)[which],level)
   W.quantity('crop_clumps',count)

def build(W):
 state=r.getstate()
 r.seed(143184)
 old=W.height.copy()
 rocks=[]
 for key,a,p in existing(W):
  if key[1]!=1 or key[2]>=40:continue
  for q,scale in zip(p,a[:,5]):
   if abs(q-1188+1248j)<68:rocks.append((q,max(1.1,1.37*scale)))
 ground(W,rocks)
 for args in LINES:wall(W,*args)
 if W.nature.props:
  trim(W,old)
  farm(W,rocks)
 r.setstate(state)
 W.log('Hanan Hurin Pacha, contours and worked stones')

"""Domestic guinea pig. Dimensions of one short-coated adult in mm.

Cobo IX.46 names the colours and describes feet, tail, hair and voice.
Contemporary landraces inform proportions only. Details of the coat,
numbers in the houses, movements and the sounds are reconstructions.
Local forward +z. Negative z at the rump. Convert to metres at export.
"""
from actor_mesh import *
from scipy.interpolate import PchipInterpolator

# rump to muzzle, half width, lower edge, upper edge
OUTLINE=np.array([
 (-118.6,.19,55.9,56.3),(-117.,10.,42.,72.),(-113.,21.,31.,89.),
 (-106.,33.7,23.2,100.),(-97.,41.,19.,106.7),(-83.,46.5,15.4,112.),
 (-68.,48.6,13.,113.4),(-43.,47.9,12.4,110.5),(-14.,45.,13.2,105.),
 (9.,41.2,13.1,102.2),(29.,38.8,13.7,100.3),(44.,36.7,16.6,101.7),
 (53.,35.5,18.8,104.2),(65.,36.,20.,106.1),(78.,35.6,23.,104.5),
 (86.,34.3,25.,100.5),(95.,31.,27.5,93.1),(103.,26.,29.,83.8),
 (111.,20.1,30.9,75.2),(118.,15.,35.,68.4),(122.,10.9,41.2,63.),
 (124.,6.3,46.,59.),(125.,.6,51.,54.)])
FORM=PchipInterpolator(OUTLINE[:,0],OUTLINE[:,1:])
# Keep tags independent of the human animation palette. The four
# legs have different phases. Their distal joints flex separately.
FUR,HAIR,EAR,EYE,LINING,IRIS,PIN,LIP,WHISKER,SKIN,CLAW,FORE,REAR,FRONT_TOE,BACK_TOE,NOSE,LID,CHIN=range(18)
def glow(x):return np.exp(-x*x)
def hide(z,a):
 w,lo,hi=FORM(z).T
 dx=np.cos(a);dy=np.sin(a)
 # A fuller ventral surface and narrow, arched crown.
 x=w*dx*(1.-(.059+.039*ss(36,82,z))*dy)
 y=(lo+hi)*.5+(hi-lo)*.5*dy
 t=np.sign(x)
 # Uneven swells of the haunch and shoulder.
 x+=t*glow((y-46)/36)*(2.17*glow((z+77)/23)+1.98*glow((z-32)/15))
 x-=t*1.21*glow((y-38)/21)*glow((z-52)/9.6)
 # Hollow around the eye and two fat whisker pads.
 x-=t*1.29*glow((y-75)/9.3)*glow((z-90)/9.5)
 x+=t*3.06*glow((y-48)/11.5)*glow((z-108)/12.2)
 y-=1.4*glow(x/4.4)*glow((y-41.)/12.)*glow((z-117)/9.9)
 z=z-1.654*glow(x/2.06)*glow((y-46.)/6.4)*ss(114.,124.,z)
 z+=2.37*glow((abs(x)-8.14)/5.4)*glow((y-46.1)/5.97)*ss(109.,119.,z)
 z-=1.461*glow(x/6.92)*glow((y-39.47)/1.91)*ss(112.,118.,z)
 return np.stack([x,y,z],-1)

def pelt(m):
 n=m.q(14,25,56)
 rings=m.q(19,33,69)
 # Denser rings around nose and hindquarters.
 a,z=np.meshgrid(np.arange(n)*tau/n,3.2-121.8*np.cos(np.linspace(.0,pi,rings)))
 p=hide(z.ravel(),a.ravel())
 x,y,z=p.T
 shade=(.638+.35*ss(2.,61.,y))*(1.-.294*glow((abs(x)-32)/7.3)*glow((z-62.)/16.4)*glow((y-82)/10.))
 shade*=1.-.383*glow((z-90.)/11.)*glow((y-75.)/9.)
 shade*=1.-.18*glow((y-43.)/8.)*glow((z-124)/5.)
 f=grid(n,rings,False,True)
 e=np.arange(1,n-1)
 end=np.column_stack((np.zeros_like(e),e,e+1))
 f=np.concatenate([f,end[:,::-1],end+(rings-1)*n])
 normal=normals(p,f)
 m.add(p,f,shade[:,None],0,FUR,normal)
 if m.quality<2:return
 # Individual guard hairs, combed from the forehead to the rump.
 # No alpha sorting. Each slim wedge lies slightly above the denser
 # undercoat, which has its own much finer scale of detail.
 rng=np.random.default_rng(573166)
 area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)
 number=5078
 hit=rng.choice(f.shape[0],number,p=area/area.sum())
 weights=rng.dirichlet([1.,1.,1.],number)
 def blend(v):return (v[f[hit]]*weights[...,None]).sum(1)
 root=blend(p)
 up=unit(blend(normal))
 x,y,z=root.T
 live=(y>20.)&(z<116.)&((np.hypot(y-75.,z-90.)>9.)|(abs(x)<18.))
 root=root[live];up=up[live]
 c=blend(shade[:,None])[live]
 rng=np.random.default_rng(18353)
 n=len(root)
 x,y,z=root.T
 brush=unit(np.stack([.28*np.sign(x)-.0019*x,-.46+ss(39,119,y)*.52-.47*glow((z+109)/26.),-.829+.047*np.sin(y*.32)],1)+rng.normal(0,.099,(n,3)))
 edge=unit(np.cross(up,brush))
 along=unit(np.cross(edge,up))
 width=rng.uniform(.063,.216,(n,1))
 length=rng.uniform(2.14,5.99,(n,1))*(1.-.338*ss(51,118,z)[:,None])
 tuft=root+up*.138
 end=tuft+length*(along+up*rng.uniform(.094,.271,(n,1)))
 col0=c*rng.uniform(.501,1.115,(n,1))
 coords=np.stack([tuft+edge*width,tuft-edge*width,end],1)
 f=np.arange(3*n).reshape(-1,3)
 if np.cross(coords[0,1]-coords[0,0],coords[0,2]-coords[0,0])@up[0]<0:f=f[:,::-1]
 m.add(coords,f,np.repeat(col0,3,axis=0),0,HAIR,np.repeat(up,3,axis=0))

def feet(m,side):
 # The forearm tucks back at the elbow, the hock projects well
 # behind the hind foot. The three hind toes are the longer set.
 k=m.q(0,1,2);S=m.q(5,7,13)
 for rear in (True,False):
  if rear:
   bone=REAR;toe=BACK_TOE
   z=-61.;x=27.*side
   centers=[(x,57.,-68.),(x,38.,-54.),(x,23.,-66.),(x,11.,-80.),(x,5.,-78.)]
   radii=[19.,18.,13.71,8.37,4.7]
   digits=3
  else:
   bone=FORE;toe=FRONT_TOE
   z=50.;x=20.*side
   centers=[(x,56.,30.),(x,37.,21.),(x,22.,27.),(x,13.,33.),(x,6.,37.)]
   radii=[16.3,15.6,10.841,6.9,5.]
   digits=4
  # Mesh overlap at the shoulder and hairline hides the bend.
  m.tube(centers,radii,np.array([[.79],[.74],[.693],[.653],[.412]]),0,bone,S,True)
  mid=z-(8.6 if rear else 9.6)
  m.ellip((x,4.8,mid),(7.71,4.5,14.1 if rear else 10.9),'976e5e',0,toe,k,sy(side*.125))
  m.ellip((x,6.4,mid-3.7),(6.,3.8,9.1),.591,0,bone,k)
  if k==0:continue
  for j in range(digits):
   a=j-.5*(digits-1)
   palm=(x+side*a*3.18,4.38,z-5.8)
   along=1.-.142*a*a
   base=x+side*(a*4.7+.64)
   length=(13.2 if rear else 9.1)*along
   tip=(base+side*a*1.98,2.31,z+length)
   foot=[palm,(base,4.01,z+length*.388),tip]
   m.tube(foot,[2.46,2.37,1.66],'b98069',0,toe,m.q(4,5,8),True)
   if k>1:
    s0=side*(.653+.927*a)
    nail=[(tip[0],3.383,tip[2]-.932),(tip[0]+s0,2.74,tip[2]+1.563),(tip[0]+1.53*s0,.511,tip[2]+3.411)]
    m.tube(nail,[1.145,.984,.181],'d9bb97',0,toe,5,True)

def eyes(m,side):
 k=m.q(0,1,2)
 # Curved eyelids follow a shallow black cornea.
 out=unit(arr(.858*side,.372,.456))
 right=unit(np.cross(arr(0.,1.,0.),out))
 up=unit(np.cross(out,right))
 axis=np.column_stack([right,up,out])
 center=arr(28.26*side,74.5,88.93)
 def pt(x,y,z):return center+axis@arr(x,y,z)
 m.ellip(pt(0.,.22,-1.176),(7.153,6.561,4.58),'4e3024',0,LINING,k+1,axis)
 m.ellip(pt(0.,.21,-.413),(6.14,5.7,4.1),'1b1510',0,EYE,k+1,axis)
 if k:
  m.ellip(pt(-.14*side,.25,2.59),(4.37,4.154,1.49),'0c0907',0,IRIS,k,axis)
  # Two small reflections of the door, only visible up close.
  m.ellip(pt(-1.216*side,2.37,3.72),(.921,.644,.32),'e3ddcb',0,PIN,k,axis)
  m.ellip(pt(2.94*side,.62,3.27),(.343,.371,.21),'968574',0,PIN,1,axis)
  for sign in [-1,1]:
   a=np.linspace(.05,pi-.05,m.q(5,8,15))
   line=[pt(6.38*cos(t),sign*5.791*sin(t)-.78*side*cos(t),.483+1.24*sin(t)) for t in a]
   m.tube(line,.357+(.414 if sign==1 else .29)*np.sin(a)**.559,'4c3228',0,LINING,m.q(4,5,7),True)
   # Cream guard hairs on the lower cheek.
   ridge=[pt(7.275*cos(t),sign*8.15*sin(t)-.92*side*cos(t),-1.88+1.26*sin(t)) for t in a]
   m.tube(ridge,.669+(1.34 if sign==1 else 1.314)*np.sin(a)**.644,.835,0,LID,m.q(4,5,8),True)

def ears(m,s):
 # A soft rim curls down behind each cheek. Both sides are drawn.
 # The anchored portion sits a few millimetres under the coat.
 n=m.q(9,19,37)
 radii=[.006,.65,1.] if m.quality<1 else [.006,.29,.58,.774,.864,.958,1.]
 t,r=np.meshgrid(tau*np.arange(n)/n,radii)
 a=r*np.cos(t);b=r*np.sin(t)
 x=s*(31.86+7.63*r*r+4.1*a+.413*b-3.28*b*b+2.08*np.sin(2.*t-.2)*r+2.09*glow((r-.878)/.114))
 y=86.6+14.34*b-4.112*a-7.964*a*a+1.23*r*r*np.sin(3.*t-.48)+3.22*np.maximum(-a,0.)*b
 z=61.3-14.63*a+1.64*b+1.515*r*np.sin(2.*t+1.1)
 p=np.stack([x,y,z],2).reshape(-1,3)
 f=grid(n,len(radii),s<0,True)
 light=(.575+.37*r+.13*glow((r-.917)/.126)+.025*b).reshape(-1,1)
 cl=col('ae7661')*light
 m.add(p,f,cl,0,EAR,two=True)
 if m.quality>0:
  loop=p[-n:]
  m.tube(np.vstack([loop,loop[0]]),.723,'856051',0,EAR,m.q(3,4,6))
  m.tube([(31.*s,81.61,71.6),(32.7*s,84.,69.8),(33.74*s,89.,65.),(31.31*s,91.,61.)],[1.42,2.32,1.52,.211],'ad7461',0,EAR,m.q(3,5,7))
  if m.quality==2:
   for j in range(4):
    a=(j-1)*.37
    m.tube([(s*34.2,84.,65.),(s*35.3,87.+a,62.),(s*36.1,90.+a*3.,58.9),(s*37.16,91.+a*5.,57.4)],[.174,.128,.093,.029],'8b514c',0,EAR,4)

def muzzle(m):
 # Cast from in front onto this exact LOD for the lip and root hairs.
 # The vertical split starts just below the two openings of the nose.
 v,f=m.pieces[0];P=v[:,:3]
 a,b,c=P[f].transpose(1,0,2)
 e=b-a;g=c-a
 det=e[:,0]*g[:,1]-e[:,1]*g[:,0]
 det[abs(det)<1.e-8]=np.nan
 def tip(x,y,above=.0):
  u=((x-a[:,0])*g[:,1]-(y-a[:,1])*g[:,0])/det
  w=(e[:,0]*(y-a[:,1])-e[:,1]*(x-a[:,0]))/det
  inside=(u>=-.0001)&(w>=-.0001)&(u+w<=1.0001)
  return (x,y,np.max(a[inside,2]+e[inside,2]*u[inside]+g[inside,2]*w[inside])+above)
 k=m.q(0,1,2)
 dark='483029'
 # Slightly raised nose leather and two sloping nostrils.
 if k:
  m.tube([tip(0.,y,.11) for y in [52.,49.,45.,42.75,40.9]],[.42,.317,.298,.478,.565],dark,0,LIP,6)
 for s in [-1,1]:
  m.ellip(tip(s*2.91,53.9,-1.293),(4.21,2.34,2.26),'916151',0,NOSE,k+1,sz(s*.287))
  m.ellip(tip(s*3.04,53.66,.91),(2.151,.571,.413),'2f211c',0,NOSE,k+1,sz(s*.382))
  if k:
   m.tube([tip(s*x,y,z) for x,y,z in [(0.,52.4,.52),(2.,54.,.981),(4.12,55.28,.77),(5.42,55.82,.06),(6.693,56.31,-.228)]],[.33,.487,.417,.335,.161],'a8715d',0,NOSE,6)
   m.tube([tip(s*x,y,.144) for x,y in [(0.,40.9),(2.,39.6),(4.,39.1),(6.5,39.17),(8.,39.65),(10.,40.42),(11.,41.2)]],[.51,.581,.421,.362,.33,.22,.12],dark,0,LIP,5)
   m.tube([tip(s*x,y,.38) for x,y in [(0.,39.12),(1.97,38.73),(4.,38.43),(5.2,38.48)]],[.58,.549,.521,.271],'a9755e',0,CHIN,6)
 rng=np.random.default_rng(54639)
 if k<2:return
 for side in [-1,1]:
  for j in range(19):
   angle=-.574+.068*j+rng.uniform(-.124,.073)
   length=rng.uniform(21.,37.)
   x0=rng.uniform(9.,19.22)
   y0=rng.uniform(45.,56.7)
   if j in [1,2,3,12,17]:length*=.662;x0-=2.88
   _,_,z0=tip(x0*side,y0,-.358)
   if j%3==2:m.ellip((side*x0,y0,z0+.316),(.52,.368,.35),'795d46',0,LIP,0)
   forward=rng.uniform(-.161,.706)
   line=[]
   for frac in [.0,.213,.477,.733,1.]:
    left=length*frac
    line.append(((x0+left*cos(angle))*side,y0+left*(sin(angle)-.34*frac),z0+left*(forward-.317*frac)))
   m.tube(line,[.105,.104,.077,.056,.017],'d4c5ad' if j%3 else '614538',0,WHISKER,3)
  for j in range(4):
   m.tube([(27.*side,80.+j,79.),((32.+j)*side,88.+j,86.),((38.+j*1.81)*side,96.+j,96.+j)],[.093,.077,.018],'bda78e',0,WHISKER,3)

def cuttings(m):
 # A few blade tips, with a folded midrib. The loose ends are still
 # curled up from the floor within reach of the extended muzzle.
 rng=random.Random(6591)
 for i in range(26):
  yaw=rng.uniform(-1.52,1.46)
  along=np.array([sin(yaw),.0,cos(yaw)])
  across=np.array([cos(yaw),.0,-sin(yaw)])
  length=rng.uniform(41.,127.)
  half=rng.uniform(1.17,5.02)
  shade=rng.choice(['637138','898e42','798443','aca450','687b42','677739'])
  origin=arr(rng.uniform(-46.,46.),.357+.097*i,rng.uniform(-31.,30.))
  growth=rng.uniform(1.1,10.1)
  curve=rng.uniform(-.12,.12)
  pp=[];cc=[]
  for f in [.0,.21,.5,.787,1.]:
   center=origin+along*(f-.4)*length+across*(curve*length*f*f)
   center[1]+=(growth+.082*i)*f*f+1.29*sin(f*pi)
   if i>=22:
    # A raised end at the centre of the bunch, the rest lying flat.
    tip=arr((i-23.4)*5.312,12.+(i%3)*2.28,(i-23.6)*4.8)
    center=tip+along*(f-.846)*length*.756+across*(curve*length*f*f)
    center[1]=.421+tip[1]*ss(.0,.85,f)
   r=half*(1.-.939*f**2.3)
   for side in [-1.,.0,1.]:
    pp.append(center+across*side*r+arr(.0,abs(side)*r*.5,.0))
    cc.append(col(shade)*(.844+.142*f+.136*(1.-abs(side))))
  m.add(pp,grid(3,5,True),np.array(cc),0,18,two=True)

def build():
 bank=atlas('cuy')
 for k in range(3):
  m=Model(k)
  pelt(m)
  for s in (-1,1):
   feet(m,s)
   eyes(m,s)
   ears(m,s)
  muzzle(m)
  v,f=m.mesh()
  v[:,:3]*=.001
  # Winding is clockwise after writing to Godot.
  assert np.isfinite(v).all() and np.min(v[:,1])>-.004
  print(k,len(v),'vertices',len(f),'triangles',v[:,:3].min(0),v[:,:3].max(0),flush=True)
  bank.add('coat'+str(k),encode_mesh(FAUNA,v,f.ravel()))
 m=Model(1)
 cuttings(m)
 v,f=m.mesh();v[:,:3]*=.001
 bank.add('grass',encode_mesh(FAUNA,v,f.ravel()))
 bank.finish({'version':1})
if __name__=='__main__':build()

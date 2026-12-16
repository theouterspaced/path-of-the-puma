"""Original animal models. Llamas, alpacas, a condor and smaller birds.
The quadruped is an implicit swept surface. Front +Z, Y up, metres."""
from actor_mesh import *
from cougar import Sculpt
import sys,os
from scipy.interpolate import CubicSpline
FUR,ALT,HIDE,BEAD,CLAW,RED,GOLDEN,WRAP,DARK,IVORY,CORD,GREEN=range(16,28)
CORE,RUFF,NECK,POLL,JAW,EARL,EARR,TAIL=range(8)
def skeleton(i):
 side=(-1 if i%2==0 else 1)
 z=(.355 if i<2 else -.349)
 x=side*.131
 if i<2:
  places=[(x,.887,z+.051),(x,.665,z-.089),(x,.396,z+.022),(x,.107,z+.013),(x,.045,z+.065)]
 else:places=[(x,.945,z),(x,.691,z+.126),(x,.411,z-.083),(x,.113,z-.031),(x,.047,z+.024)]
 return np.array(places)
def alp(vertex,soft):
 if not soft:return np.asarray(vertex)
 v=np.asarray(vertex).copy()
 s=ss(1.18,1.5,v[...,1])
 v[...,1]-=.086*s
 v[...,2]-=.018*s
 return v
def camel(soft):
 # The larger angular pack animal and a smaller, fuller-fleeced grazer.
 size=.017 if soft else 0.
 sc=Sculpt((-.48,-.061,-.93),(.48,1.808,1.014),.0094,32)
 sc.egg((0,.872,-.028),(.247+size,.267+size,.503),.092,CORE)
 sc.sweep((0,1.028,-.388),(0,1.015,.306),.14,.135,.068,CORE,(1.23,.922,1.))
 sc.egg((0,.886,-.333),(.231+size,.279+size,.269),.079,CORE)
 sc.egg((0,.877,.286),(.209+size,.268+size,.257),.086,CORE)
 sc.egg((0,.858,.416),(.159+size,.189,.156),.056,CORE)
 # Long convex neck with two deformation centers
 sc.sweep((0,.926,.377),(0,1.258,.534),.169+size,.107+size,.092,(CORE,RUFF))
 sc.sweep((0,1.22,.531),(0,1.492,.585),.111+size,.083+size,.048,(RUFF,NECK))
 sc.sweep((0,1.431,.576),(0,1.581,.606),.091+size,.081,.031,(NECK,POLL))
 sc.egg((0,1.577,.649),(.098+size*.53,.105+size,.141),.038,POLL)
 sc.sweep((0,1.559,.681),(0,1.53,.811),.076,.047,.028,POLL,(1.,1.107,1.))
 sc.sweep((0,1.502,.668),(0,1.479,.807),.055,.034,.026,POLL,(.945,.813,1.))
 sc.egg((0,1.513,.812),(.058,.051,.059),.016,POLL)
 sc.egg((0,1.637,.695),(.083+size,.052+size,.084),.027,POLL)
 if soft:sc.egg((0,1.668,.716),(.096,.066,.087),.019,POLL)
 for s in (-1,1):
  sc.egg((.052*s,1.544,.647),(.052,.063,.081),.047,POLL)
  sc.egg((.044*s,1.604,.718),(.049,.037,.046),.031,POLL)
  sc.egg((.087*s,1.592,.736),(.023,.024,.032),.008,None,True)
  sc.egg((.023*s,1.506,.839),(.031,.024,.037),.008,POLL)
  # Woolly flanks, deeper than the main barrel
  sc.sweep((.13*s,.754,-.244),(.145*s,.772,.256),.104+size,.091+size,.079,CORE,(.84,1.43,1.))
  sc.sweep((.15*s,.993,-.422),(.153*s,.85,-.323),.121+size,.146+size,.056,CORE,(.69,1.,1.))
 # Short upturned tail
 sc.sweep((0,1.032,-.536),(0,1.002,-.679),.058+size,.072+size,.03,(CORE,TAIL))
 sc.sweep((0,1.002,-.679),(0,.895,-.71),.073,.028,.03,TAIL)
 for i in range(4):
  base,elbow,knee,fet,toes=skeleton(i)
  u=8+i*4
  p=i<2
  sc.sweep(base,elbow,.109+size,.069+size*.3,.074,(u,u),(1.,.956,1.234 if p else 1.343))
  sc.egg(elbow,(.075,.128 if p else .106,.094 if p else .128),.054,u if not p else u+1)
  sc.sweep(elbow,knee,.069+size*.46,.031,.052,(u+1,u+1),(.773,1.,1.225))
  sc.sweep(elbow*.571+knee*.429,knee,.036,.032,.014,u+1)
  sc.egg(knee,(.038,.047,.048),.011,u+1)
  sc.sweep(knee,fet,.029,.023,.013,u+2,(.961,1.,1.106))
  sc.egg(fet,(.034,.038,.037),.017,u+2)
  sc.sweep(fet,toes,.027,.039,.017,(u+2,u+3),(.993,.931,1.))
  for side in (-1,1):
   sc.sweep(toes+arr(.016*side,.0,.0),toes+arr(.017*side,-.016,.059),.023,.019,.008,u+3,(1.,1.24,1.))
 if soft:
  for i in range(4):
   a,b,*_=skeleton(i)
   sc.sweep(a,b,.136,.076,.061,8+i*4,(1.,1.19,1.282))
 p,n,w,f=sc.extract(15650)
 return p,n,w,f
@lru_cache(maxsize=3)
def sculpt(soft):
 path=Path('cache/fleece%d.npz'%soft)
 if path.exists() and '--sculpt' not in sys.argv:
  with np.load(path) as dat:return [dat[k] for k in 'pnwf']
 p,n,w,f=camel(soft)
 np.savez(path,p=p,n=n,w=w,f=f)
 return p,n,w,f
def write_coat(m,soft):
 verts,nn,w,f=sculpt(soft)
 p,f=simplify(verts,f,m.q(773,2778,16542))
 if len(p)!=len(verts):
  d,idx=cKDTree(verts).query(p,k=3)
  w=(w[idx]/(d+.0012)[:,:,None]).sum(axis=1)
  w/=np.maximum(w.sum(axis=1,keepdims=True),1e-8)
  nn=normals(p,f)
 x,y,z=p.T
 # Preserve a rigid skull, individual joints and coherent spine
 w[:,CORE]=np.maximum(w[:,CORE],(1.-ss(.657,.893,abs(z)))*ss(.688,.901,y)*ss(1.204,.938,y)*1.5)
 joint=np.argsort(-w,axis=1)[:,:2]
 vals=np.take_along_axis(w,joint,axis=1)
 inf=np.column_stack((joint,vals[:,1]/np.maximum(vals.sum(axis=1),1e-9)))
 short=sat(ss(.381,.661,y)*ss(1.671,1.53,y))*ss(.794,.656,z)
 fuzz=np.sin(71.*y+40.*x)*np.cos(76.*z-26.*x)
 fuzz+=.77*np.sin(103.*x-17.*y)*np.cos(93.*z+.8)
 # Small curls, long guard hairs, darker eyes and transition to the muzzle
 fuzz*=.42
 fine=sat(ss(.777,.403,y)*.65+ss(1.132,1.231,y)+ss(.551,.648,z))
 rng=np.random.default_rng(618+int(soft))
 eye=np.exp(-((abs(x)-.085)/.026)**2-((z-.739)/.034)**2-((y-1.586)/.033)**2)
 leg=ss(.386,.036,y)
 chin=ss(.752,.873,z)
 intensity=(.913+.077*nn[:,1]-.375*eye-.238*leg-.219*chin-.14*ss(1.507,1.459,y)*ss(1.19,1.446,y)+fuzz*short*.107)
 c=intensity[:,None]*np.array([1.,.961,.921])[None,:]
 kind=np.where((y<.054)|(z>.825),HIDE,FUR)
 if soft:kind=np.where((z>.716)&(y>1.46)&(y<1.59),ALT,kind)
 q=p+nn*((fuzz*short+.16*rng.uniform(-1,1,len(y)))*(.009 if soft else .006))[:,None]
 q=alp(q,soft)
 m.add(q,f,c,kind,inf,nn)
 if m.quality==2:
  weight=(.18+short*.73+.12*ss(.57,.33,y))*ss(.153,.58,y)*ss(.768,.704,z)
  if soft:weight+=ss(1.657,1.707,y)*.91
  count=7539 if soft else 5412
  j=rng.choice(len(p),size=count,p=weight/weight.sum())
  n=nn[j]
  depth=.019+.035*(1.-fine[j])
  if soft:depth*=1.25
  point=q[j]+n*rng.uniform(-.003,.005,size=(count,1))
  length=rng.uniform(.314,1.066,size=count)*depth
  down=np.broadcast_to(arr(0,-1,-.13),(count,3)).copy()
  down+=n*(.321-n[:,1:2]*.73)
  down+=rng.normal(0,.213,size=(count,3))
  down[:,0]+=np.sin(q[j,2]*35.)*.074
  down[:,2]+=np.sin(q[j,0]*56.)*.156
  side=unit(np.cross(n,down))
  wide=length*rng.uniform(.049,.12,size=count)+.00175
  fur=np.stack([point-side*wide[:,None],point+side*wide[:,None],point+unit(down)*length[:,None]],axis=1)
  normal=np.stack([n,n,n],axis=1)
  ft=np.arange(count*3).reshape((-1,3))
  a,b,d=fur.transpose(1,0,2)
  check=np.einsum('ij,ij->i',np.cross(b-a,d-a),n)
  ft[check<0]=ft[check<0,::-1]
  cc=np.repeat(c[j]*rng.uniform(.819,1.215,(count,1)),3,axis=0)
  m.add(fur,ft,cc,FUR,np.repeat(inf[j],3,axis=0),normal.reshape(-1,3))
 # Hair detail at the brow of the huacaya type
 if soft and m.quality:
  for i in range(7):
   a=tau*i/7
   m.ellip(alp([.065*cos(a),1.678+.013*sin(a),.728+.048*sin(a)],soft),(.041,.049,.047),.898,FUR,POLL,1 if m.quality else 0,bump=.068)
def head(m,soft):
 arc=m.q(4,7,13)
 def L(p):return alp(p,soft)
 for k,s in enumerate((-1,1)):
  # The long pinna curves inward in llamas; alpacas have a short, straight tip.
  wire=np.array([(.059,1.641,.6),(.077,1.699,.597),(.108,1.759,.588),(.109,1.826,.614),(.092,1.858,.656)])
  if soft:
   wire[:,0]-=[0,.013,.027,.036,.016]
   wire[:,1]=wire[0,1]+(wire[:,1]-wire[0,1])*.676
   wire[:,2]-=.016
  wire[:,0]*=s
  length=m.q(5,8,13)
  vec=alp(CubicSpline(np.arange(5),wire)(np.linspace(0.,4.,length)),soft)
  rx=CubicSpline(np.arange(5),[.036,.036,.037,.026,.004])(np.linspace(0.,4.,length))
  angle=np.linspace(.0,tau,arc+1)
  sinv=np.sin(angle)
  cosv=np.cos(angle)
  inward=.663*ss(.186,1.,cosv)
  ax=sy(.39*s)
  cross=np.column_stack((sinv,np.zeros_like(sinv),(cosv-inward)*.717))@ax.T
  p=vec[:,None,:]+cross[None,:,:]*rx[:,None,None]
  shade=np.where(cosv[None,:,None]>.559,.548,.979)+.215*np.linspace(0.,1.,length)[:,None,None]
  shade=np.repeat(shade,3,axis=-1).reshape((-1,3))
  m.add(p,grid(arc+1,length),shade,FUR,EARL+k)
  if m.quality:
   normal=arr(.86*s,.051,.54)
   basis=sy(1.063*s)
   center=L([s*.081,1.592,.733])
   m.ellip(center,(.0234,.0179,.015),'301b0f',BEAD,POLL,m.q(0,1,2),basis)
   m.ellip(center+normal*.0106,(.017,.0126,.007),'100f0b',BEAD,POLL,m.q(0,1,2),basis)
   if m.quality==2:
    m.ellip(center+normal*.016+arr(.0,.005,.002),(.005,.0035,.003),'c1d1c5',BEAD,POLL,1,basis)
    for y,rad in [(1,.0048),(-1,.0027)]:
     pts=[center+basis@arr(.024*cos(a),.018*sin(a)*y,.011) for a in np.linspace(0,pi,9)]
     m.tube(pts,np.array([.0038+rad*sin(a) for a in np.linspace(0,pi,9)]),.614,HIDE if y==1 else FUR,POLL,5)
   nose=L([s*.027,1.529,.862])
   m.ellip(nose,(.0127,.0069,.0082),'231b16',BEAD,POLL,1,sz(.441*s))
  m.ellip(L([s*.021,1.519,.853]),(.032,.022,.018),.735,HIDE,POLL,m.q(0,1,2))
 if m.quality:
  m.tube([L([.0,1.533,.875]),L([0,1.504,.872]),L([0,1.485,.857])],.0018,.733,BEAD,POLL,4)
  m.tube([L([-.047,1.487,.836]),L([-.023,1.482,.86]),L([0,1.481,.857]),L([.024,1.482,.86]),L([.047,1.487,.836])],.0027,.471,HIDE,POLL,5)
  m.ellip(L([.0,1.475,.816]),(.046,.017,.041),.809,FUR,JAW,m.q(0,1,2))
 for i in range(4):
  toe=skeleton(i)[-1]
  if m.quality:
   m.ellip(toe+arr(.0,-.022,.02),(.041,.025,.064),.76,HIDE,11+i*4,m.q(0,1,2))
   for k in [-1,1]:m.ellip(toe+arr(.017*k,-.025,.053),(.019,.02,.04),.744,CLAW,11+i*4,m.q(0,0,1),sx(.268))
def burden(m):
 n=m.q(9,13,23)
 # Andean panniers and a woven blanket tied to the back, no saddle or metal hardware.
 for s in [-1,1]:
  m.ellip([.29*s,.993,-.039],[.12,.201,.284],.727,IVORY,CORE,m.q(0,1,2),sz(s*.12),bump=.043)
  for z in (-.121,.114):
   loc=[[.185*s,.853,z],[.294*s,.812,z],[.379*s,.88,z],[.411*s,1.041,z],[.367*s,1.153,z],[.253*s,1.204,z],[.0,1.216,z]]
   m.tube(loc,.019,.829,CORD,CORE,m.q(4,6,8),True)
  for sign in [-1,1]:
   m.tube([[0,1.186,sign*.244],[s*.192,1.136,sign*.231],[s*.274,.956,sign*.21],[s*.187,.712,sign*.16],[.0,.591,sign*.156]],.019,.784,CORD,CORE,m.q(4,5,6))
 d=np.linspace(-pi*.659,pi*.659,n)
 profile=np.stack([np.column_stack([.269*np.sin(d),.893+.301*np.cos(d),z+.033*np.sin(d)]) for z in np.linspace(-.37,.272,5)])
 uv=np.stack(np.broadcast_arrays(np.linspace(.0,1.,n)[None,:],np.linspace(.0,1.,5)[:,None]),axis=2)
 m.add(profile,grid(n,5,True),.943,WRAP,CORE,uv=uv.reshape((-1,2)),two=True)
 m.tube([[-.193,1.241,-.034],[0,1.241,-.034],[.194,1.241,-.034]],.081,.82,WRAP,CORE,m.q(5,8,12),True)
 if m.quality:
  # Simple fibre tie, with short tassels under the neck
  a=np.linspace(.0,tau,21)
  pts=[[.126*sin(t),1.233,.533+.124*cos(t)] for t in a]
  m.tube(pts,.012,.877,RED,RUFF,6)
  for side in [-1,1]:
   m.tube([[.053*side,1.25,.655],[.081*side,1.176,.672],[.073*side,1.116,.687]],[.007,.013,.022],.913,GOLDEN,RUFF,6)
def herd(m,soft=False,load=False):
 write_coat(m,soft);head(m,soft)
 if load:burden(m)
def build():
 atlas=Atlas('wild')
 for i,key in enumerate(['llama','load','fleece']):
  atlas.models(key,lambda m:herd(m,i==2,i==1))
 if '--herd' not in sys.argv:
  import flight
  flight.models(atlas)
 atlas.finish({})
if __name__=='__main__':build()

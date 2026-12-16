"""A procedural, original skin and rig for Puma concolor. Units are metres.
The modelling operations are ellipsoid sculpting and tapered blends. Skin
influences follow the medial volumes of the muscle groups, not a voxel cage."""
import hashlib,os,sys,struct,math,json,time,io
from math import pi,cos,sin
from pathlib import Path
from functools import partial
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import CubicSpline
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
import trimesh
import zstandard
np.set_printoptions(precision=5,suppress=True)
start=time.perf_counter()
def log(*a):print('%.2f'%(time.perf_counter()-start),*a,flush=True)
def sat(t):return np.clip(t,0,1)
def ss(a,b,x):
 t=sat((x-a)/(b-a))
 return t*t*(3.-2.*t)
def norm(t):
 return t/np.maximum(1.e-12,np.linalg.norm(t,axis=-1,keepdims=True))
def blend(a,b,f):return (1.-f)*a+f*b
def tile(c,n):return np.broadcast_to(np.asarray(c,'f'),(n,len(c))).copy()
def smmin(a,b,r):
 return np.minimum(a,b)-np.maximum(r-abs(a-b),0)**2/(4*r)
def topology(pos,tri):
 dj=np.asarray(tri)[:,[0,1,2,0]].astype(np.int32)
 u=dj[:,0:3].ravel();v=dj[:,1:4].ravel()
 m=csr_matrix((np.ones(len(u)),(u,v)),shape=(len(pos),len(pos)))
 m=m+m.T;m.data[:]=1
 return m.multiply(1/np.maximum(m.sum(axis=1).A,1.)).tocsr()
def sphere(c,r):
 c=np.asarray(c);r=np.asarray(r)
 def evalxyz(x,y,z):
  return (np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2)-1)*min(r),0.
 return evalxyz
class Sculpt:
 def __init__(self,lo,hi,step,bones):
  self.lo=np.array(lo,'f')
  self.step=step;self.bones=bones
  self.vol=np.full(np.ceil((np.array(hi)-self.lo)/step).astype(int),.5,'f')
  self.items=[]
 def stamp(self,lo,hi,field,soft,bones=None,erase=False):
  padding=soft+.009
  low=np.maximum(((lo-self.lo-padding)/self.step).astype(int),0)
  high=np.minimum(((hi-self.lo+padding)/self.step).astype(int)+1,self.vol.shape)
  sl=tuple(slice(a,b) for a,b in zip(low,high))
  xx=[a+np.arange(b,d,dtype='f')*self.step for a,b,d in zip(self.lo,low,high)]
  d,t=field(xx[0][:,None,None],xx[1][None,:,None],xx[2][None,None,:])
  if erase:self.vol[sl]=-smmin(-self.vol[sl],d,soft)
  else:
   self.vol[sl]=smmin(self.vol[sl],d,soft)
   self.items.append((field,soft,bones))
 def egg(self,c,r,soft,bones,erase=False):
  c=np.array(c,'f');r=np.array(r,'f')
  self.stamp(c-r,c+r,sphere(c,r),soft,bones,erase)
 def sweep(self,a,b,r,rr,soft,bones,aspect=(1,1,1)):
  slope=np.array(aspect,'f')
  a=np.array(a,'f');b=np.array(b,'f')
  A=a/slope;B=b/slope;e=B-A;h=(e@e)
  def field(x,y,z):
   X=x/slope[0]-A[0];Y=y/slope[1]-A[1];Z=z/slope[2]-A[2]
   t=sat((X*e[0]+Y*e[1]+Z*e[2])/h)
   return np.sqrt((X-t*e[0])**2+(Y-t*e[1])**2+(Z-t*e[2])**2)-r-(rr-r)*t,t
  self.stamp(np.minimum(a-r*slope,b-rr*slope),np.maximum(a+r*slope,b+rr*slope),field,soft,bones)
 def weights(self,p,faces):
  n=len(p);wg=np.zeros((n,self.bones),'f')
  for f,soft,influence in self.items:
   d,t=f(*p.T)
   # Softmax blend, with narrower fields for toes and eyelids.
   prob=np.exp(-np.clip(d/max(.004,soft*.34),-3.,24)).astype('f')
   def put(k,s):
    if type(k)==dict:
     for b,strength in k.items():wg[:,b]+=strength*s
    else:wg[:,int(k)]+=s
   if type(influence)==tuple:
    put(influence[0],prob*(1-t));put(influence[1],prob*t)
   else:put(influence,prob)
  wg/=np.maximum(wg.sum(axis=1,keepdims=True),1e-15)
  mat=topology(p,faces)
  for j in range(8):wg=wg*.36+mat.dot(wg)*.64
  return wg
 def extract(self,goal,smooth=.59):
  log('marching',self.vol.shape)
  surface=gaussian_filter(self.vol,smooth)
  p,tri,n,values=marching_cubes(surface,0.,spacing=(self.step,)*3,allow_degenerate=False)
  p+=self.lo
  log('meshing',len(tri),np.min(p,0),np.max(p,0))
  if len(tri)>goal:
   p,tri=fs.simplify(p.astype(np.float64),tri.astype(np.int32),target_count=goal,agg=7.)
  mesh=trimesh.Trimesh(p,tri,process=False)
  if mesh.volume<0:mesh.invert()
  trimesh.smoothing.filter_taubin(mesh,lamb=.49,nu=.46,iterations=7)
  p=np.asarray(mesh.vertices).copy()
  tri=np.asarray(mesh.faces).copy()
  n=np.asarray(mesh.vertex_normals).copy()
  w=self.weights(p,tri)
  log('body',len(p),'vertices,',len(tri),'triangles; volume',mesh.volume)
  return p,n,w,tri
BONES=37
neckbase=(0,.588,-.344)
headbase=(0,.67,-.549)
eye_pivot=(.047,.716,-.747)
ear_pivot=(.083,.765,-.612)
tailpts=[(0,.60,.445),(0,.589,.511),(0,.547,.576),(0,.484,.633),(0,.409,.684),(0,.329,.742),(0,.251,.805),(0,.187,.881),(0,.146,.974),(0,.135,1.068),(0,.154,1.16),(0,.195,1.234)]
from stride_fit import skin_fit
from tailcoat import Brush
brush_tail=Brush(tailpts)

def joints(j):
 front=j<2
 x=1 if j%2==0 else -1
 if front:return [(.088*x,.556,-.358),(.111*x,.342,-.261),(.102*x,.123,-.337),(.102*x,.052,-.367),(.102*x,.032,-.436)]
 return [(.088*x,.557,.335),(.115*x,.347,.218),(.108*x,.204,.424),(.102*x,.054,.376),(.102*x,.032,.309)]
def rigdata():
 return dict(count=BONES,legs=[joints(i) for i in range(4)],tail=tailpts,neck=neckbase,head=headbase,eye=eye_pivot,ear=ear_pivot)
def mouthline(x,z):
 # A slightly upturned cheek corner, sweeping down to the pads below
 # the nose and up again at the midline. Positive z towards the nose.
 return (.594+.007*ss(.747,.69,z)+.0018*ss(.042,.07,x)+.0017*ss(.012,.0,x))
def model():
 s=Sculpt((-.255,-.055,-.92),(.255,.94,1.36),.00315,BONES)
 e=s.egg;link=s.sweep
 # Axial masses. The profile rises slightly over the rump. An elongated
 # ribcage and a smaller flank leave a visible abdominal tuck behind the ribs.
 e((0,.542,.31),(.146,.158,.207),.036,0)
 e((0,.552,.18),(.137,.134,.225),.03,{0:.46,1:.54})
 e((0,.516,.027),(.14,.154,.244),.032,1)
 e((0,.499,-.137),(.155,.187,.245),.044,{1:.41,2:.59})
 e((0,.512,-.272),(.155,.187,.185),.044,2)
 e((0,.541,-.348),(.142,.151,.144),.028,2)
 link((0,.630,-.306),(0,.626,.282),.061,.06,.043,(2,0),(.93,.69,1.))
 # Neck, throat and projecting chest
 link((0,.551,-.337),(0,.663,-.57),.15,.107,.04,({2:.83,3:.17},{3:.62,4:.38}),(.9,.97,1))
 link((0,.458,-.389),(0,.611,-.601),.089,.055,.027,(2,{3:.49,4:.51}),(.86,1.,1))
 e((0,.623,-.505),(.112,.112,.146),.03,3)
 # Adult head. The brow flows into a long, inclined nasal bridge.
 # Zygomatic arches, mandibular rami and fleshy cheek ruffs each have
 # different profiles in the cranial, transverse and sagittal planes.
 e((0,.692,-.621),(.115,.104,.131),.023,4)
 e((0,.703,-.672),(.112,.091,.094),.012,4)
 e((0,.668,-.679),(.111,.084,.083),.013,4)
 e((0,.676,-.722),(.058,.060,.061),.015,4)
 link((0,.739,-.715),(0,.668,-.779),.037,.039,.012,4,(.985,1.04,.67))
 link((0,.684,-.758),(0,.648,-.793),.039,.028,.009,4,(1.13,.79,.62))
 e((0,.61,-.718),(.081,.045,.069),.016,{4:.55,36:.45})
 e((0,.588,-.758),(.052,.028,.041),.009,36)
 e((0,.582,-.771),(.042,.018,.025),.011,36)
 # Join the central cushions behind the philtrum.
 e((0,.617,-.785),(.031,.018,.022),.009,4)
 for x,sign in enumerate((1,-1)):
  ear=5+x
  e((sign*.070,.665,-.682),(.047,.056,.056),.016,4)
  e((sign*.045,.65,-.735),(.041,.051,.047),.013,4)
  link((sign*.041,.748,-.725),(sign*.087,.745,-.69),.018,.019,.015,4,(1.,.741,1.))
  link((sign*.058,.697,-.723),(sign*.079,.68,-.708),.023,.021,.010,4)
  link((sign*.028,.769,-.712),(sign*.04,.739,-.738),.017,.016,.01,4,(.924,1.,.84))
  # Orbital recess with an elevated outer canthus.
  e((sign*.05,.716,-.746),(.024,.012,.018),.005,4,True)
  e((sign*.044,.716,-.763),(.021,.011,.027),.006,4,True)
  # Pale whisker cushions.
  e((sign*.03,.62,-.771),(.036,.028,.039),.008,4)
  e((sign*.024,.624,-.785),(.026,.024,.027),.009,4)
  # A shallow cup with a folded outer helix. The visible rim is widest
  # near the forehead and tapers towards a small rounded tip.
  link((sign*.075,.753,-.611),(sign*.109,.828,-.608),.039,.019,.013,({4:.33,ear:.67},ear),(1.07,1.,.642))
  e((sign*.097,.795,-.610),(.038,.048,.0225),.01,ear)
  e((sign*.105,.827,-.61),(.024,.019,.016),.006,ear)
  e((sign*.1,.799,-.624),(.029,.039,.021),.007,ear,True)
  link((sign*.072,.748,-.649),(sign*.081,.78,-.621),.021,.013,.009,({4:.72,ear:.28},ear))
  link((sign*.098,.759,-.612),(sign*.127,.796,-.616),.016,.008,.008,ear)
  e((sign*.1,.785,-.631),(.024,.033,.025),.005,ear,True)
  link((sign*.105,.758,-.622),(sign*.116,.775,-.63),.009,.003,.004,ear)
 for j in range(4):
  side=1 if j%2==0 else -1
  a,b,c,d,t=joints(j)
  arm=9+4*j;leg=arm+1;ankle=arm+2;paw=arm+3
  if j<2:
   # shoulders and triceps
   link((.072*side,.615,-.251),a,.07,.089,.022,({2:.92,arm:.08},{2:.37,arm:.63}),(.84,1,.92))
   link(a,b,.086,.058,.024,({arm:.72,2:.28},{arm:.72,leg:.28}),(.81,1.,1.04))
   e((side*.111,.459,-.309),(.074,.117,.105),.017,arm)
   e((side*.118,.345,-.241),(.049,.054,.050),.018,{arm:.53,leg:.47})
   link(b,c,.056,.034,.015,({arm:.34,leg:.66},{leg:.68,ankle:.32}),(.902,1,1.04))
   link((side*.118,.3,-.264),c,.044,.03,.007,leg,(.85,1,1))
   link(c,d,.034,.039,.018,({leg:.23,ankle:.77},{ankle:.52,paw:.48}),(1.,1.,1.09))
  else:
   # Gluteal and thigh muscles, rear hamstrings, long calcaneus and hock
   e((side*.093,.524,.348),(.09,.158,.155),.036,{arm:.65,0:.35})
   link((side*.101,.526,.33),b,.106,.076,.023,({arm:.76,0:.24},{arm:.87,leg:.13}),(.78,1.,1.13))
   link((side*.104,.497,.414),(.112*side,.34,.304),.079,.068,.019,({arm:.73,0:.27},{arm:.77,leg:.23}),(.77,1.,1.))
   e((side*.113,.379,.252),(.072,.1,.114),.014,arm)
   link(b,c,.072,.043,.018,({arm:.27,leg:.73},{leg:.83,ankle:.17}),(.85,1.,1.))
   link((side*.11,.335,.319),(.107*side,.222,.439),.067,.033,.015,leg,(.84,1.,1))
   link(c,d,.038,.037,.011,({leg:.32,ankle:.68},{ankle:.81,paw:.19}),(.938,1.,1.056))
  e((d[0],.052,d[2]-.008),(.044,.044,.047),.014,{ankle:.24,paw:.76})
  e((d[0],.032,d[2]-.029),(.052,.032,.039),.013,paw)
  # Four individual weight-bearing toes. The central pair reaches further.
  for k in range(4):
   q=k-1.5
   e((d[0]+q*.0251,.0271-(abs(q)-.5)*.003,t[2]+abs(q)*.011),(.0161,.027-abs(q)*.002,.0341-abs(q)*.002),.0042,paw)
  if j<2:e((c[0]-side*.027,.104,c[2]+.019),(.011,.019,.021),.006,ankle)
 for i,(a,b) in enumerate(zip(tailpts,tailpts[1:])):
  R=[.044,.043,.042,.039,.038,.037,.035,.0345,.034,.0348,.034,.027]
  t0={0:.62,25:.38} if not i else {25+i-1:.5,25+i:.5}
  t1={25+i:.5,26+i:.5} if i<10 else {35:1.}
  link(a,b,R[i],R[i+1],.024 if i==0 else .003,(t0,t1))
 # Open a continuous oral cleft before surface extraction. The upper palate
 # and the jaw under it remain separate as the puma calls or pants.
 def mouth(x,y,z):
  q=(.703+.009*ss(.044,.088,abs(x)))+z
  line=mouthline(abs(x),-z)
  depth=.0035+.0043*ss(.794,.754,-z)*ss(.070,.048,abs(x))
  return smmin(-q,depth-abs(y-line),.003)*-1.,0.
 s.stamp(np.array([-.105,.57,-.84]),np.array([.105,.652,-.65]),mouth,.0028,None,True)
 p,n,w,tri=s.extract(112000)
 x,y,z=p.T
 jaws=ss(.666,.709,-z)
 low=ss(.0039,-.0039,y-mouthline(abs(x),-z))
 w*=1.-jaws[:,None]
 w[:,4]+=jaws*(1.-low)
 w[:,36]+=jaws*low
 # Ease the two lip contours into soft contact at rest. Keeping a fine
 # separation allows them to part around the hinge of the lower jaw.
 lip=y-mouthline(abs(x),-z)
 cleft=ss(.697,.747,-z)*ss(.031,.0039,abs(lip))
 cut=.0049+.0051*ss(.796,.765,-z)
 y-=np.sign(lip)*cleft*np.minimum(cut,abs(lip)*.927)
 n=np.asarray(trimesh.Trimesh(p,tri,process=False).vertex_normals).copy()
 return p,n,w,tri
if __name__=='__main__' and '--sculpt' in sys.argv:
 p,n,w,f=model()
 np.savez('cache/cougar.npz',p=p,n=n,w=w,f=f)
def coat(p,n):
 X,Y,Z=p.T
 x=abs(X);y=Y;z=-Z
 def oval(cx,cy,rx,ry):
  return ((x-cx)/rx)**2+((y-cy)/ry)**2
 def dots(cx,cy,rx,ry):return np.exp(-oval(cx,cy,rx,ry)*1.22)
 def band(q,r):return np.exp(-(q/r)**2)
 def brush(mask,c,amount=1.):
  out[:]=blend(out,np.array(c),sat(mask*amount)[:,None])
 out=tile([158,117,87],len(p))
 # Countershading, rust on shoulder blades, darker dorsal line, soft cream undercoat.
 brush(ss(.085,.18,x),[169,129,96],.46)
 brush(ss(.48,.698,y)*ss(.51,.17,z),[112,84,62],.45)
 brush(ss(.51,.687,y)*band(x,.078)*ss(.654,.566,z),[104,73,52],.664)
 brush(ss(.578,.669,y)*band(x,.019)*ss(.683,.549,z),[83,59,42],.38)
 brush(ss(.612,.719,y)*band(x,.0082)*ss(.717,.628,z),[64,49,38],.374)
 # The hair on the shoulder blades and rear haunches is more rufous.
 brush(ss(.51,.657,y)*ss(.049,.142,x)*band(Z+.263,.233),[174,120,77],.48)
 brush(ss(.381,.686,y)*ss(.104,.146,x)*band(Z-.297,.193),[171,116,79],.52)
 belly=ss(.468,.352,y)*ss(.158,.069,x)*ss(-.41,-.169,z)
 brush(belly,[240,214,165],.91)
 brush(ss(.146,.065,x)*ss(.295,.09,y),[219,176,124],.74)
 brush(ss(.141,.053,x)*ss(-.137,-.26,z)*ss(.54,.316,y),[243,211,163],.83)
 brush(ss(.111,.032,x)*ss(.31,.46,z)*ss(.707,.493,y),[245,217,169],.95)
 brush(ss(.083,.017,y),[152,98,63],.65)
 brush(ss(.028,.006,y),[68,51,42],.73)
 brush(ss(.115,.06,y)*ss(.073,.059,x),[237,196,142],.64)
 # Creases between individual toes on both pairs of paws.
 foot=ss(.081,.044,y)
 toe=band(x-.102,.0039)+band(abs(x-.102)-.0251,.003)
 brush(foot*toe*(ss(.422,.456,z)+ss(-.318,-.284,z)*ss(-.188,-.24,z)),[69,49,31],.87)
 # Tail has a cinnamon shaft, pale underside and a nearly black terminal brush.
 tail=ss(.48,.596,Z)
 brush(tail,[151,111,78])
 brush(tail*ss(-.21,-.68,n[:,1]),[239,202,153],.9)
 brush(tail*ss(.6,1.,n[:,1]),[96,66,49],.35)
 brush(ss(1.039,1.156,Z+y*.03),[47,34,27])
 brush(ss(1.131,1.252,Z),[32,26,22])
 # Cheeks, brow, tear marks and the outer edges of the muzzle.
 h=ss(.538,.681,z)
 brush(h,[150,113,82],.93)
 brush(h*ss(.754,.807,y)*band(x,.053),[115,78,54],.58)
 brush(h*dots(.04,.725,.059,.109),[116,87,62],.6)
 brush(h*band(x+.036*(y-.761),.0051)*band(y-.765,.06),[61,43,34],.806)
 brush(ss(.719,.773,y)*band(x,.0072)*band(z-.658,.093),[75,51,38],.593)
 brush(h*band(x-.007+.06*(y-.731),.0028)*band(y-.766,.036),[179,131,86],.41)
 brush(h*band(x-.035+.19*(y-.719),.012)*band(y-.744,.044),[56,43,36],.81)
 brush(h*dots(.079,.671,.034,.044),[184,145,109],.81)
 brush(h*dots(.047,.69,.025,.028),[199,182,164],1.)
 brush(h*dots(.05,.738,.034,.019),[213,181,136],.82)
 brush(h*band(x-.029+(y-.738)*.197,.0065)*ss(.712,.728,y)*ss(.798,.755,y),[53,38,29],.913)
 brush(h*band(x-.033+(y-.761)*.209,.0057)*band(y-.767,.028),[98,78,58],.63)
 brush(h*band(y-.718-(x-.06)*.49,.0059)*ss(.055,.075,x)*ss(.103,.068,x),[46,32,24],.77)
 brush(h*ss(.628,.587,y),[229,212,185],.97)
 brush(h*dots(.087,.627,.039,.025),[228,191,148],.71)
 brush(h*dots(.047,.716,.026,.017),[37,29,24],.849)
 brush(h*dots(.051,.719,.028,.009),[23,21,20])
 brush(h*band(x-(.031-.17*(.707-y)),.0053)*band(y-.702,.0149),[36,28,22],.86)
 brush(h*band(x-.043+.111*(y-.712),.017)*band(y-.694,.019),[191,183,170],.79)
 brush(h*band(x-.030+.229*(.712-y),.0067)*band(y-.696,.025),[58,46,40],.91)
 brush(h*band(x-.036-.185*(.724-y),.011)*band(y-.702,.013),[187,171,148],.5)
 brush(h*band(x-.066-.6*(y-.731),.021)*band(y-.733-(x-.065)*.23,.0038),[219,192,152],.77)
 brush(h*band(x,.026)*band(y-.683,.046),[143,102,74],.62)
 brush(h*dots(.025,.674,.018,.029),[135,105,88],.49)
 brush(h*band(x,.033)*ss(.682,.65,y)*ss(.63,.642,y),[74,58,51],.7)
 brush(ss(.721,.767,z)*ss(1.96,.592,oval(.051,.632,.022,.029)),[44,35,31])
 brush(ss(.729,.777,z)*band(x-.053,.018)*band(y-.613,.023),[43,31,29],.81)
 brush(ss(.779,.801,z)*ss(.019,.006,abs(y-.64+.31*x)),[37,29,24],.85)
 brush(ss(.763,.791,z)*ss(1.61,.51,oval(.03,.618,.029,.023)),[210,200,180],.989)
 brush(ss(.779,.807,z)*band(y-.619,.028)*band(x,.0034),[78,59,43],.97)
 brush(ss(.735,.782,z)*band(y-(.594+.009*ss(.036,.077,x)),.0048),[68,49,36],.63)
 brush(ss(.734,.791,z)*ss(.592,.583,y),[222,202,177])
 for a in range(3):
  for b in range(4):brush(ss(.779,.797,z)*dots(.022+.007*b,.629-.005*a-.001*b,.0019,.0022),[67,47,36],.87)
 # Shadowed lip margins and interior pigment. The central chin stays light.
 line=mouthline(x,z)
 near=ss(.676,.746,z)
 brush(near*band(y-line,.0047),[28,21,20],.94)
 brush(near*ss(.059,.073,x)*band(y-line,.014),[76,53,43],.82)
 deep=ss(.669,.698,z)*ss(.796,.78,z)*ss(.078,.056,x)
 brush(deep*band(y-line,.011),[39,16,21])
 ear=ss(.744,.789,y)*ss(.053,.081,x)*ss(.688,.652,z)
 brush(ear,[31,26,24])
 brush(ear*ss(.599,.628,z),[186,139,99])
 brush(ear*dots(.1,.798,.027,.034)*ss(.59,.614,z),[65,46,36],.86)
 brush(ear*ss(.83,.846,y),[137,97,73],.743)
 brush(ear*dots(.099,.804,.019,.023)*ss(.604,.593,z),[109,79,58],.574)
 # The bowl is in shadow. A creamy patch of down covers the lower third.
 cup=ss(.599,.604,z)*ss(.624,.609,z)
 brush(ear*dots(.101,.799,.028,.021)*cup,[121,81,62],.614)
 brush(ear*dots(.097,.784,.026,.029)*cup,[179,155,121],.815)
 brush(ear*dots(.101,.818,.026,.014)*cup,[78,55,45],.54)
 brush(ear*dots(.115,.781,.016,.019)*ss(.608,.623,z),[208,179,145],.767)
 brush(ear*ss(.605,.594,z)*dots(.096,.803,.016,.023),[84,64,49],.414)
 # Small correlated strand variation on the base mesh
 rng=np.random.default_rng(16029)
 out*=1.+(.019*rng.normal(size=len(y))+.007*np.sin(Y*339+Z*115))[:,None]
 return np.clip(out/255.,0,1)
class Skin:
 def __init__(self,bones):
  self.bones=bones;self.parts=[]
 def add(self,p,n,w,f,c,m):
  c=np.asarray(c);p=np.asarray(p);n=np.asarray(n)
  if c.ndim==1:c=tile(c,len(p))
  if np.ndim(w)==0:
   wg=np.zeros((len(p),self.bones),'f');wg[:,int(w)]=1.;w=wg
  self.parts.append((p,n,w,np.asarray(f),c,np.broadcast_to(m,(len(p),))))
 def ellip(self,center,r,c,bone,m=1,axis=None,subdiv=2):
  mesh=trimesh.creation.icosphere(subdivisions=subdiv)
  vv=np.asarray(mesh.vertices);v=vv*r
  nn=norm(vv/np.array(r))
  if axis is not None:
   v=v@axis.T
   nn=nn@axis.T
  self.add(v+np.array(center),nn,bone,mesh.faces,c,m)
 def thread(self,points,rtip,rbase,c,bone,m=4,count=4):
  points=np.asarray(points)
  ns=norm(np.gradient(points,axis=0))
  perp=norm(np.cross(ns,np.array([0,1,0])))
  yp=norm(np.cross(ns,perp))
  t=np.linspace(0,2*pi,count+1)[:-1]
  nor=perp[:,None,:]*np.cos(t)[None,:,None]+yp[:,None,:]*np.sin(t)[None,:,None]
  vv=points[:,None,:]+nor*np.linspace(rbase,rtip,len(points))[:,None,None]
  idx=np.arange(len(points)*count).reshape(len(points),count)
  a=idx[:-1].ravel();b=np.roll(idx,-1,axis=1)[:-1].ravel()
  f=np.stack([a,b,a+count,a+count,b,b+count],axis=1).reshape(-1,3)
  self.add(vv.reshape(-1,3),nor.reshape(-1,3),bone,f,c,m)
 def combine(self):
  pp=[];nn=[];ww=[];ff=[];cc=[];mm=[];total=0
  for p,n,w,f,c,m in self.parts:
   pp.append(p);nn.append(n);ww.append(w);ff.append(f+total);cc.append(c);mm.append(m)
   total+=len(p)
  return [np.concatenate(k) for k in (pp,nn,ww,ff,cc,mm)]
 def write(self,name,data):
  p,n,w,f,c,m=self.combine()
  n=norm(n)
  joints=np.argsort(w,axis=1)[:,-4:][:,::-1]
  influences=np.take_along_axis(w,joints,axis=1)
  influences/=np.maximum(1e-12,influences.sum(axis=1,keepdims=True))
  log('rig vertices',len(p),'faces',len(f),'bones',self.bones)
  uv,across=brush_tail.groom(p)
  attrs=[p,n,uv,np.stack([p[:,1],m+across],axis=1),np.column_stack([c,np.ones(len(c))])]
  head=struct.pack('<III',len(p),len(f)*3,self.bones)
  raw=head+b''.join([a.astype('<f').tobytes() for a in attrs])+f[:,[0,2,1]].astype('<i').tobytes()+joints.astype('<i').tobytes()+influences.astype('<f').tobytes()
  target=Path('game/data')/(name+'.puma')
  target.write_bytes(struct.pack('<I',len(raw))+zstandard.ZstdCompressor(level=8).compress(raw))
  record=dict(data,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
  target.with_suffix('.json').write_text(json.dumps(record))
def nose(r):
 # The hairless pad flares over the upper lip. Each nostril is a curved
 # groove in the pad, with a lighter collar along its upper margin.
 rows,cols=32,68
 v=np.linspace(.0,1.,rows)[:,None]
 u=np.linspace(-1.,1.,cols+1)[None,:]
 a=abs(u)
 x=u*.02823 * (1.-.054*(2.*v-1.)**4)
 lower=.6323+.01082*ss(.0,.79,a)+.0044*ss(.72,1.,a)
 top=.65421+.0023*ss(.07,.595,a)-.00668*ss(.706,1.02,a)
 y=lower+v*(top-lower)
 y0=.63855+.01106*ss(.342,.845,a)
 taper=ss(.331,.482,a)*ss(.996,.882,a)
 notch=(y-y0)/(.00176+.00159*ss(.548,.851,a))
 cleft=taper*np.exp(-notch**4)
 roll=taper*np.exp(-((notch-1.19)*1.74)**2)
 groove=np.exp(-a*a/.022)*(1.-v)**2
 z=-.81285-.00397*np.sin(pi*v)+.00838*a**2.31+.00215*groove
 z+=.00281*cleft-.00073*roll+.00041*np.cos(pi*v*2.)
 # The curled outer edge dies into the surrounding fur.
 z+=.00231*ss(.782,.982,a)+.00281*ss(.903,1.,a)+.00128*ss(.867,1.,v)
 vtx=np.stack([x,y,z],-1)
 vtx=np.pad(vtx,((2,2),(2,2),(0,0)),mode='edge')
 for i in [0,1]:
  k=2-i
  vtx[i,:,1]-=.00111*k;vtx[-1-i,:,1]+=.0015*k
  vtx[:,i,0]-=.00061*k;vtx[:,-1-i,0]+=.00061*k
  vtx[[i,-1-i],:,2]+=.00203*k**2
  vtx[:,[i,-1-i],2]+=.00219*k**2
 dy,dx=np.gradient(vtx,axis=(0,1))
 nn=norm(np.cross(dy,dx))
 tone=ss(.628,.653,y)*(.384+.656*ss(1.,.44,a))-.135*groove
 tone=np.clip(tone-.66*ss(.893,1.,a)+roll*.185,0.,1.)
 col=blend(np.array([.116,.076,.069]),np.array([.469,.284,.226]),tone[:,:,None])
 col=blend(col,np.array([.032,.023,.023]),sat(1.513*cleft)[:,:,None])
 c=np.pad(col,((2,2),(2,2),(0,0)),mode='edge')
 c[[0,-1],:]*=.62;c[:,[0,-1]]*=.62
 n=vtx.shape[1];k=np.arange(vtx.shape[0]*n).reshape(-1,n)[1:,1:].ravel()
 f=np.column_stack((k,k-n,k-1,k-1,k-n,k-n-1)).reshape(-1,3)
 r.add(vtx.reshape(-1,3),nn.reshape(-1,3),4,f,c.reshape(-1,3),5)
def palate(r):
 # Deep mouth, tongue and little ivory cusps. All move with the skull
 # or mandible rather than with the painted whisker pads.
 r.ellip((0,.614,-.715),(.052,.017,.041),(.116,.051,.062),4,1)
 r.ellip((0,.602,-.733),(.045,.013,.042),(.171,.073,.078),36,1)
 r.ellip((0,.598,-.754),(.033,.011,.031),(.42,.192,.195),36,1)
 r.ellip((0,.603,-.754),(.001,.006,.025),(.197,.079,.088),36,1)
 for s in [-1.,1.]:
  c=(.591,.528,.429)
  r.thread([(s*.028,.61,-.765),(s*.029,.596,-.768),(s*.028,.587,-.767),(s*.028,.577,-.764)],.00079,.00614,c,4,1,7)
  r.thread([(s*.024,.579,-.772),(s*.023,.592,-.776),(s*.023,.6,-.776)],.00043,.0052,c,36,1,7)
  for i in range(3):
   r.ellip((s*(.0039+.0072*i),.599-.001*i,-.778+.002*i),(.0038,.005,.004),(.49,.462,.347),4,1,None,1)
def face(r,detailed=True):
 palate(r)
 nose(r)
 r.thread([(0,.636,-.8103),(0,.627,-.8085),(0,.62,-.8082),(.0,.609,-.8062),(0,.597,-.801)],.00069,.0012,(.151,.094,.072),4,1)
 for j,s in enumerate((1,-1)):
  bone=7+j
  eye=np.array(eye_pivot)*[s,1,1]
  import eyelids
  eyelids.build(r,eye,s,detailed)
  r.thread([(.0,.598,-.7983),(.014*s,.596,-.7952),(.026*s,.5957,-.7919),(.038*s,.595,-.7876),(.048*s,.597,-.7802)],.0003,.00087,(.23,.155,.129),4,1)
  # Muzzle vibrissae
  rng=np.random.default_rng(82+j)
  for i in range(15):
   yy=.628-(i%6)*.00351
   p=np.array([s*(.032+(i//6)*.009),yy,-.81+(i//6)*.005])
   samples=np.linspace(0,1,8)
   run=rng.uniform(.082,.149);fall=rng.uniform(-.038,.027);sweep=rng.uniform(.003,.051)
   pts=[p+np.array([s*run*t,fall*t-.02*t*t,.038*t*t-(.037-sweep)*t]) for t in samples]
   r.thread(pts,.000099,rng.uniform(.00026,.00048),rng.choice([(.691,.567,.441),(.78,.69,.57),(.39,.28,.211)]),4,4,3)
  for i in range(3):
   p=np.array([s*rng.uniform(.053,.065),.743,-.723])
   sweep=rng.uniform(.019,.043);height=rng.uniform(.033,.052)
   pts=[p+np.array([s*t*sweep,t*height,-np.sin(t*2.331)*.034]) for t in np.linspace(0,1,6)]
   r.thread(pts,.000055,.000243,(.584,.493,.426),4,4,3)
  # The rim of the pinna carries a few clumps of pale fur. Broad tapered
  # vanes underneath preserve their shape when they are just a few pixels.
  tufts=323 if detailed else 43
  for i in range(tufts):
   t=rng.uniform(-1.,1.)
   if i%4==0:
    edge=1. if i%8 else -1.
    root=np.array([s*(.099+edge*.024),.79+t*.02,-.612+rng.uniform(-.003,.004)])
    step=np.array([s*(-edge*rng.uniform(.005,.014)),rng.uniform(.008,.022),rng.uniform(-.009,-.002)])
   else:
    root=np.array([s*(.099+t*.023),.766+abs(t)*.009+rng.uniform(-.004,.006),-.612+rng.uniform(-.004,.006)])
    step=np.array([s*(-t*.011+rng.uniform(-.007,.004)),rng.uniform(.011,.034),rng.uniform(-.011,-.002)])
   up=rng.uniform(.0001,.0014)
   middle=root+step*.47+[0,up,-.0021]
   color=rng.choice([(.707,.622,.522),(.463,.359,.286),(.572,.499,.393),(.637,.561,.484)])
   color*=rng.uniform(.636,.89)
   if i%3==0 and detailed:
    r.thread([root,middle,root+step],.00008,.000281,color,5+j,4,3)
   else:
    width=rng.uniform(.00035,.000956) if detailed else .00135
    u=norm(np.cross(step,[0.,0.,1.]))*width
    n=[.04*s,-.232,-.97]
    r.add([root-u,root+u,middle-u*.619,middle+u*.619,root+step],[n]*5,5+j,
          [[0,1,2],[2,1,3],[2,3,4],[2,1,0],[3,1,2],[4,3,2]],
          np.array([color*.72,color*.72,color*.894,color*.982,color]),0)
def hair(skin,p,n,w,c,tri):
 # Tapered, short guard hairs grouped in tufts. The groom runs down the
 # legs, laterally down the flanks, and backwards along the crown and tail.
 rng=np.random.default_rng(1453)
 t=p[tri]
 areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
 a=tri[rng.choice(len(tri),21500,replace=True,p=areas/sum(areas))]
 b=rng.dirichlet([1.,1.,1.],size=len(a))
 def interp(arr):return np.einsum('ijk,ij->ik',arr[a],b)
 p0=interp(p);n0=norm(interp(n))
 x,y,z=p0.T
 cover=(z>-.721)&(y>.02)&((z>-.662)|(np.abs(y-.612)>.031))&(1.-.49*ss(.22,.049,y)>rng.random(len(a)))
 head=ss(-.425,-.668,z)
 leg=ss(.45,.261,y)*ss(.596,.44,z)
 fall=-.81+head*.58-leg*.77+ss(.78,1.,z)*.56
 flow=np.stack([x*(1.-leg),fall,.97-leg*.86],1)
 flow=brush_tail.direction(p0,flow)
 flow+=rng.standard_normal(flow.shape)*.14
 bitan=norm(np.cross(n0,flow))
 flow=norm(np.cross(bitan,n0)+.55*n0)
 ll=rng.uniform(.006,.013,size=len(a))*(1.-.49*leg-.5*head)*cover
 size=ll[:,None]
 base=p0-.0018*n0
 ends=p0+flow*size
 side=bitan*size*rng.uniform(.033,.112,size=len(a))[:,None]
 pp=np.vstack([base-side,base+side,ends])
 ids=np.where(cover)[0]
 ff=np.stack([ids,ids+len(a),ids+2*len(a)],-1)
 weights=interp(w);colors=interp(c)*rng.uniform(.857,1.083,size=len(a))[:,None]
 skin.add(pp,norm(np.vstack([n0,n0,n0*.92+flow*.08])),np.vstack([weights]*3),np.vstack([ff,ff[:,::-1]]),np.vstack([colors,colors,colors*1.05]),0)
from functools import lru_cache
@lru_cache(maxsize=1)
def prepared_body():
 d=np.load('cache/cougar.npz')
 p=d['p'];n=d['n'];w=d['w'];tri=d['f']
 w=skin_fit(p,tri,w,rigdata())
 p,n=brush_tail.reshape(p,n)
 return p,n,w,tri
def export():
 p,n,w,tri=prepared_body()
 skin=Skin(BONES)
 # Contact shadowing at folds and the insides of the legs.
 c=coat(p,n)
 t=topology(p,tri)
 h=p
 for j in range(25):h=t.dot(h)
 occlusion=1.-np.minimum(.23,np.maximum(0.,np.sum(n*(h-p),axis=1)*39))
 c*=occlusion[:,None]
 skin.add(p,n,w,tri,c,0)
 hair(skin,p,n,w,c,tri)
 face(skin)
 skin.write('puma',rigdata())
if __name__=='__main__':export()

def runner_meshes():
 # The same rig drives all graphics levels. Transfer paint, normals and joint
 # influences in rest space, discounting back-facing vertices across an ear.
 p,n,w,tri=prepared_body()
 tree=cKDTree(p)
 c=coat(p,n)
 t=topology(p,tri);h=p
 for j in range(25):h=t.dot(h)
 c*=(1.-np.minimum(.23,np.maximum(0.,np.sum(n*(h-p),axis=1)*39)))[:,None]
 for count,name in [(7900,'light'),(28200,'swift')]:
  v,f=fs.simplify(p.astype('f8'),tri.astype('i'),target_count=count,agg=6.72)
  seeds,ix=tree.query(v,k=6)
  g=norm(n[ix[:,0]])
  a=np.maximum(.01,(n[ix]*g[:,None,:]).sum(2))
  scores=a**4/(.00079+seeds)**2.3
  factors=scores/np.sum(scores,axis=1)[:,None]
  def aligned(src):return (src[ix]*factors[:,:,None]).sum(1)
  sk=Skin(BONES)
  sk.add(v,norm(aligned(n)),aligned(w),f,aligned(c),0)
  face(sk,False)
  sk.write(name,rigdata())
if __name__=='__main__':runner_meshes()

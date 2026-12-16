"""Three places in the Chinchaysuyu inventory. Cobo, Book XIII,
chapter 13, as edited in Rowe (1981), Ch-4:4, Ch-5:3 and Ch-6:4.
Each placement uses a later clue, from a street entrance to a whole
estate. No individual stone, disposition or measurement is recorded.
"""
from city import *
from wayside import samples
from scipy.spatial import ConvexHull
from functools import lru_cache

ALONG=U(196.-120j)
def entry(x,z):return 82+98j+ALONG*complex(x,z)
STREET=entry(-5.21,-5.821)
PIT=-92.-24j  # a terrain vertex beside the gate
LORD=q_at(50.186,84.361)

@lru_cache(None)
def sphere(n):
 i=np.arange(n)+.5
 z=i*(2./n)-1.
 s=i*(pi*(3.-sqrt(5.)))
 r=np.sqrt(1.-z*z)
 v=np.column_stack([r*np.cos(s),z,r*np.sin(s)])
 tri=ConvexHull(v).simplices.copy()
 p,q,t=np.swapaxes(v[tri],0,1)
 rev=np.sum(p*np.cross(q,t),axis=1)<0.
 tri[rev]=tri[rev,::-1]
 return v,tri

def fragment(W,p,u,y,rx,rz,h,tint,salt,solid=False):
 """Join worn faces by their rounded arrises. The two representations
 use the same fracture directions. Lighten the upward face and darken
 the stones at their bases, where rainwater collects."""
 prng=np.random.default_rng(salt)
 normals=prng.normal(size=(21,3))
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 normals=np.vstack([normals,np.eye(3),-np.eye(3)])
 normals*=prng.uniform(.926,1.17,(len(normals),1))
 power=prng.uniform(10.,23.)
 slant=prng.uniform(-.159,.159,2)
 phase=prng.random(3)*tau
 spin=np.array([[u.real,0.,u.imag],[.0,1.,.0],[-u.imag,.0,u.real]])
 for far,count in [(False,283 if solid else 127),(True,66 if solid else 32)]:
  points,tris=sphere(count)
  radius=np.sum(np.maximum(.0,points@normals.T)**power,axis=1)**(-1./power)
  radius*=1.+.031*np.sin((points*6.3+phase)).prod(axis=1)
  a=points*radius[:,None]
  a[:,0]+=slant[0]*a[:,1];a[:,2]+=slant[1]*a[:,1]
  b=np.array([rx,h*.5,rz])
  offset=(a*b)@spin
  vtx=offset+np.array(v(p,y+h*.5))
  face=np.cross(offset[tris[:,1]]-offset[tris[:,0]],offset[tris[:,2]]-offset[tris[:,0]])
  norm=np.zeros_like(vtx)
  for i in (0,1,2):np.add.at(norm,tris[:,i],face)
  norm/=np.linalg.norm(norm,axis=1)[:,None]
  rgb=(.712+.276*ss(-.586,.366,a[:,1])+.052*norm[:,1])[:,None]
  data=np.zeros((len(vtx),14),dtype='f')
  data[:,:3]=vtx;data[:,3:6]=norm;data[:,13]=1.
  if not far:
   data[:,6:8]=vtx[:,[0,2]]*.196
   data[:,8:10]=[CRAG,1.]
   data[:,10:13]=rgb*np.array(tint)
   W.batch.M(p).extend(data,tris[:,::-1])
  else:
   data[:,10:13]=rgb*np.asarray(shade(CRAG,tint))
   W.batch.M(p,FAR).extend(data,tris[:,::-1])
   if solid:
    W.batch.C(p).tris.frombytes(np.asarray(vtx[tris[:,::-1]],'<f').tobytes())
    fp=Polygon(vtx[ConvexHull(vtx[:,[0,2]]).vertices][:,[0,2]])
    W.obstacles.append(fp)
    W.avoid(fp)

def way_in(W):
 # A loose gathering to one side of the entrance. The group reads
 # across the open plaza. Keep the full beaten width of the street.
 # x, z in the street frame, two radii and exposed height.
 stones=[
  (-4.132,-5.163,.412,.374,.696),(-4.311,-6.097,.281,.319,.943),
  (-4.953,-5.717,.336,.347,.583),(-5.346,-4.887,.472,.321,.634),
  (-5.562,-6.55,.392,.357,.839),(-6.133,-5.619,.413,.473,1.127),
  (-6.793,-5.126,.366,.236,.435),(-6.783,-6.597,.52,.423,.607),
  (-7.336,-5.644,.307,.405,.696),(-3.572,-5.968,.246,.279,.353),
  (-3.556,-4.747,.187,.234,.267),(-3.672,-6.624,.217,.291,.276),
  (-4.483,-4.526,.253,.164,.347),(-4.851,-6.615,.238,.231,.422),
  (-5.241,-7.312,.322,.218,.366),(-6.138,-6.926,.22,.201,.365),
  (-6.08,-4.946,.172,.137,.24),(-7.666,-6.423,.241,.215,.335),
  (-7.561,-5.039,.243,.212,.212),(-5.683,-4.317,.232,.199,.287),
  (-4.384,-6.956,.188,.172,.17),(-7.211,-7.113,.197,.246,.353)]
 prng=random.Random(268259)
 tones=[(.982,.951,.988),(.911,.914,.952),(.976,.997,1.08),(1.144,1.069,.997),
        (.813,.838,.911),(.948,.878,.817),(1.295,1.264,1.215)]
 for j,(x,z,rx,rz,h) in enumerate(stones):
  p=entry(x,z)
  u=ALONG*angle(prng.uniform(.0,tau))
  burial=.051+h*.169
  fragment(W,p,u,W.y(p)-burial,rx,rz,h+burial,prng.choice(tones),179325+7*j,True)
  W.shade(p,None,max(rx,rz)*1.04,.416,.694)
 W.quantity('plaza_stones',len(stones))
 W.shade(entry(-3.967,-5.346),entry(-7.02,-5.937),.834,.35,1.421)

def colcapata(W):
 # One weathered block in the upper court. No image of the stone
 # survives in the account, and no anthropomorphic form is specified.
 from limestone import Ridge
 points=[(-.539,-.271),(-.311,-.46),(.033,-.431),(.322,-.495),
         (.518,-.224),(.595,.196),(.39,.324),(.28,.524),
         (-.062,.56),(-.319,.491),(-.478,.266),(-.586,.137)]
 at=W.y(LORD)
 class Block(Ridge):
  reductions={2681:.0112,961:.024,214:.071}
 k=Block(points,0j,at,-.716,2.48,188462,.027,.56)
 crown=1.586-.233*k.x+.162*k.z+.109*np.sin(8.76*k.x+2.318*k.z)
 k.form(crown,-.468,.104,.196)
 # A cleft down the natural grain on the outer shoulder.
 k.vol=np.maximum(k.vol,np.minimum(.038-np.abs(.823*k.x+.527*k.z-.238*k.y+.107),
                                     k.y-.834-.524*k.z))
 k.weather(.048)
 base=k.put(W,LORD,Q_AXIS*angle(.327),at,2681,961,214,soft=.723,tint=(.987,1.06,1.117))
 W.shade(LORD,None,.624,.524,.891)
 W.paint(Point(*xz(LORD)).buffer(1.232),'road',.616,1.562)
 W.quantity('court_stones')
 # Thin the ground cover immediately beneath this stone only.
 for key,group in list(W.nature.props.items()):
  t,level,id=key
  if id not in range(64,72)or t!=tile(LORD)or not len(group):continue
  data=np.asarray(group)
  keep=abs(data[:,3]+1j*data[:,11]-LORD)>1.673
  if keep.all():continue
  W.nature.props[key]=data[keep].copy()
  W.quantity('wild_grass',-int((~keep).sum()))

def wayra(W):
 # A small pit for the wind offerings, as described by Cobo.
 # At burial the contents would have been hidden from view. Model
 # exposed soil and loose grit at the edge of a recently opened pit.
 pos=PIT;u=NORTH_U
 iy,ix=int(pos.imag)+RANGE,int(pos.real)+RANGE
 before=W.height[iy-3:iy+4,ix-3:ix+4].copy()
 W.height[iy,ix]-=.489
 W.shade(PIT,w=.471,t=.461,blur=.791)
 prng=random.Random(646369)
 def floor(q):
  a,b=q.real+3.,q.imag+3.
  x,z=floor_int(a),floor_int(b)
  a-=x;b-=z;t=max(.0,a+b-1.)
  return float(before[z,x]*(1.-a-b+t)+before[z,x+1]*(a-t)
               +before[z+1,x]*(b-t)+before[z+1,x+1]*t)
 floor_int=int
 def vertex(rad,phi):
  wave=.043*cos(3*phi-.79)+.024*sin(5*phi+1.416)+.017*cos(11*phi+7*rad)
  rho=rad*(1.+wave)
  rel=u*complex(cos(phi)*rho*1.053,sin(phi)*rho*.938)
  chance=.562+.288*cos(phi-.286)+.208*sin(3*phi+2.14)
  lip=ss(.443,.667,rad)*ss(1.127,.682,rad)
  crumb=sin(16.7*rel.imag-24.1*rel.real)+.562*sin(25.7*rel.real+24.51*rel.imag)
  cut=-.251*(1.-ss(.144,.581,rad))
  h=floor(rel)+cut+lip*(.044+.073*chance)+(.004+.0096*lip)*crumb
  # The sunken vertex touches opposite corners of two full cells.
  # Keep the skirt just above the uncut ground until over both corners.
  reach=abs(rel)
  tail=1.539+.051*cos(3.*phi-.71)+.027*sin(9.*phi+.61)
  h+=.029*ss(.36,.536,rad)-.014*ss(1.021,1.358,reach)
  h-=.094*ss(tail-.045,tail+.191,reach)
  shade=.336+.41*ss(.193,.637,rad)+.074*crumb+.017*chance
  shade*=1.-.052*sin(2.63*phi)*ss(.03,.34,rad)
  return v(pos+rel,h),color((1.,.894,.79),shade)
 def build_mesh(l,sections,rings,collision=False):
  a=[]
  for rad in rings:
   b=[vertex(rad,tau*k/sections)for k in range(sections)]
   if a:
    for i in range(sections):
     indices=[a[i],b[i],b[i-1]]
     if a[0][0]!=a[1][0]:indices+=[a[i-1]]
     pts,cols=map(list,zip(*indices))
     if collision:W.batch.C(PIT).face(pts)
     if l:l.face(pts,DIRT,uv=[(x*.746,z*.746)for x,_,z in pts],hint=UP,cs=cols)
   a=b
 build_mesh(W.batch.M(PIT),57,[.0,.066,.126,.173,.232,.284,.318,.381,.41,.461,.502,.546,.61,.666,.72,.814,.923,1.033,1.104,1.171,1.266,1.347,1.424,1.516,1.622,1.754,1.91,2.108])
 build_mesh(None,32,[.0,.131,.199,.249,.341,.432,.521,.601,.703,.812,.943,1.067,1.151,1.228,1.337,1.493,1.628,1.804,2.119],True)
 for i in range(52):
  phi=prng.uniform(.0,tau)
  t=prng.uniform(1.043,1.425) if i>=29 else prng.uniform(.636,1.023)if i>5 else prng.uniform(.01,.251)
  a,co=vertex(t,phi)
  p=complex(a[0],a[2]);s=prng.uniform(.008,.025)if i>=29 else prng.uniform(.014,.052)if i>5 else prng.uniform(.012,.026)
  tint=prng.choice([(.622,.513,.469),(.797,.71,.646),(.709,.643,.593),(.886,.821,.733)])
  fragment(W,p,u*angle(phi*.85),a[1]-s*.657,s*1.41,s*.874,s*prng.uniform(.966,1.511),tint,89433+i)
 W.quantity('wind_pit')

def build(W):
 way_in(W)
 colcapata(W)
 wayra(W)
 W.log("Stones at the entrance, Qolqanpata and the pit at Qasana")

"""Close render geometry for tied, steep grass roofs.

These are plausible construction details. The poles and layers suggest
how the roof sheds rain. No individual roof of this date survives.
Packed by small ground cells, independent of large area mesh streaming.
"""
from meshpack import *
from collections import defaultdict
from pathlib import Path
from struct import pack
ICHU=17
CELL=8
MODULE=1.528
R=random.Random(87001)
def rand(a,b):return R.uniform(a,b)
def envelope(x,phase):
 # Adjacent spans meet along the same profile.
 return sin(pi*x)**.43*(.027*sin(x*32.+phase)+.024*cos(x*52.+.58*phase)+.017*sin(9.*x-phase)+.008*sin(9.*x))
def template(seed,light=False):
 R.seed(8115+seed*754)
 mesh=Mesh()
 phase=rand(-pi,pi)
 x0=rand(.09,.625)
 # A skirt of slightly convex bundles, rolled over the end of the last pole.
 # Individual stalks are rooted beneath several different layers.
 sections=31 if light else 76
 prior=[]
 for i in range(sections+1):
  x=i/sections
  tide=envelope(x,phase)
  warp=sin(pi*x)**.43
  glint=.965+warp*(.079*sin(x*32.+phase)+rand(-.109,.098))
  edge=-.081+tide*.656+rand(-.031,.026)*warp
  lip=.018*warp*rand(-.82,.69)
  knots=.017*cos(x*29.-phase)*warp
  profile=[(-.228,.652,.91),(-.089,.556+tide*.223,1.019),(.028,.469+knots*.63,1.015),(.103+tide*.261,.309+knots,.957),(.139+lip*.91+tide*.28,.094+tide*.68,.926),(.138+lip+tide*.374,edge,.805),(.032+lip,edge+.016,.646),(-.071,.033,.481)]
  band=[]
  for j,(z,y,tint) in enumerate(profile):
   ax=x-.5+warp*.003*sin(x*11.+j*.693)
   uv=(x0+x*.766,(.711-y)*.357+.018*j)
   band.append(((ax,y,z),uv,color(glint*tint)))
   if j and prior:
    row=(prior[j],band[j],band[j-1],prior[j-1])
    a,b,c=zip(*row)
    guide=UP if j==1 else DOWN if j>=6 else (0.,.2,1.)
    mesh.face(a,SOLID,WHITE,b,guide,cs=c)
  if i in (0,sections):
   # Tuck the cut end beneath the outer edge of the gable.
   sign=-1 if i==0 else 1
   cap=[(sign*.499,.258,-.014)]+[q[0] for q in band]
   for j in range(1,len(cap)):
    row=[cap[0],cap[j],cap[1 if j==len(cap)-1 else j+1]]
    mesh.face(row,SOLID,.773,[(z*.78+x0,.512-y*.29) for _,y,z in row],hint=(sign,0.,0.))
  prior=band
 # Curved blades emerge from beneath the outermost tied course. Vary
 # the length independently from the soft, wider rhythm of the bundles.
 count=31 if light else 147
 for i in range(count):
  x=(i+rand(.067,.94))/count
  amount=rand(.0,1.)
  side=rand(-.022,.022)+.013*sin(19.*x+phase)
  tide=envelope(x,phase)
  k=rand(.0,1.)
  root=rand(.457,.641)
  sway=rand(-.012,.022)
  end=-.082+tide*.744-rand(.003,.079)-k**6*.061
  z=rand(.146,.186)+tide*.349
  if i%6==0:
   z=rand(.014,.136)
   end-=.012
  elif i%9==0:
   z+=.019
   end+=.121
  span=rand(.00123,.0037)*(1.176 if i%4==0 else 1.)
  tone=rand(.688,1.114)
  offset=rand(.0,.727)
  yaw=rand(-.743,.743)
  hint=(sin(yaw),-.016,cos(yaw))
  prev=None
  for j in range(5):
   t=j*.25
   xb=x-.5+side*t*t+.004*sin(t*3.061)*sin(14.*x+phase)
   y=mix(root,end,t)
   ze=.139+.037*t-.97*max(.0,y+.010)**2 + sway*sin(pi*t) + (z-.176)*t*t
   w=span*(1.-.684*t*t)
   dx=cos(yaw+.219*t)*w
   dz=-sin(yaw+.219*t)*w
   now=[(xb-dx,y,ze-dz),(xb+dx,y,ze+dz)]
   if prev is not None:
    a=color(tone*(1.181-.282*t))
    b=color(tone*(1.181-.282*(t-.25)))
    mesh.face(now+prev[::-1],1,a,wuv(.012,.125,offset,.125*(j-1)),hint,
              mask=[t,t,t-.25,t-.25],ns=[hint]*4,cs=[a,a,b,b])
   prev=now
 return mesh
class Store:
 def __init__(self):
  self.parts=[]
  self.cells=defaultdict(lambda:defaultdict(list))
  self.added=0
 def shape(self,m):
  i=len(self.parts)
  # Weld shared profile points. Retain UV discontinuities at the back
  # of each tube and the flat cuts of the timber ends.
  vertices=np.frombuffer(m.v,dtype='f').reshape(-1,14)
  indices=np.frombuffer(m.i,dtype='uint32')
  key=np.delete(vertices,[3,4,5],axis=1)
  unique,first,lookup=np.unique(key,axis=0,return_index=True,return_inverse=True)
  lookup=lookup.ravel()
  values=vertices[first,:].copy()
  normals=np.zeros((len(first),3),'f')
  np.add.at(normals,lookup,vertices[:,3:6])
  values[:,3:6]=normals/np.maximum(.00001,np.linalg.norm(normals,axis=1)[:,None])
  assert np.all(np.linalg.norm(values[:,3:6],axis=1)>.99)
  self.parts.append(encode_mesh(ICHU,values,lookup[indices]))
  print('Module',i,len(first),'vertices',len(m.i)//3,'triangles')
  return i
 def add(self,idx,pos):
  key=(floor(pos[3]/CELL),floor(pos[11]/CELL))
  self.cells[key][idx].append(pos);self.added+=1
 def write(self):
  buf=io.BytesIO()
  buf.write(pack('<III',CELL,len(self.parts),len(self.cells)))
  for obj in self.parts:buf.write(pack('<I',len(obj))+obj)
  for (x,z),chunks in sorted(self.cells.items()):
   buf.write(pack('<iiI',x,z,len(chunks)))
   for idx,rows in chunks.items():
    buff=np.array(rows,dtype='<f')
    assert buff.shape[1]==16 and np.isfinite(buff).all()
    buf.write(pack('<II',idx,len(rows)))
    buf.write(buff.tobytes())
  raw=buf.getvalue()
  comp=zstandard.ZstdCompressor(level=15).compress(raw)
  target=Path('game/data/ichu.dat')
  cache=Path('cache/ichu.part')
  cache.write_bytes(pack('<II',len(raw),len(comp))+comp)
  cache.replace(target)
  print('Roof pieces',self.added,'cells',len(self.cells),'bytes',len(raw),len(comp))
def compile_tips(stage,d,members):
 x,z,ux,uz,w,depth,y,rise,r,g,b,hip,fancy,over,complete=d
 p=complex(x,z);u=complex(ux,uz);n=1j*u
 ex=w*.5+over
 ez=depth*.5+over
 thickness=.28+min(.25,ez*.036)+fancy*.037
 c=(r,g,b)
 for orient in (u,-1j*u,-u,1j*u):
  across=abs(dot(orient,u))>.5
  if not across and not hip:continue
  edge=orient*1j
  center=p+edge*(ez if across else ex)
  length=2.*(ex if across else ez)
  parts=max(1,round(length/MODULE))
  size=length/parts
  previous=-1
  for j in range(parts):
   k=R.randrange(len(members))
   if previous==k:k=(k+1)%len(members)
   previous=k
   center0=center+orient*((j+.5)*size-length*.5)
   scale=(size+.004,thickness/.46,1. if j==0 or j==parts-1 else rand(.982,1.018))
   join=(.24 if j==0 else .48 if j==parts-1 else .976) if hip and complete else .976
   stage.add(members[k],make_transform(center0,y,orient,scale,c,join))
  if not complete:break
# The remaining templates use +X as the pole axis. The outer cap rings
# and the narrow ties are real geometry, so light can rake across them.
def radial(m,stations,faces,mat,tone,uvscale=1.,rotate=.0,cap=False,flute=.0):
 prior=None
 wave=[R.uniform(-flute,flute) for k in range(faces)]
 tic=rand(.01,.66)
 for j,(x,r,value) in enumerate(stations):
  ring=[]
  for k in range(faces):
   a=k*tau/faces+rotate
   span=r*(1.+wave[k])
   ring.append((x,cos(a)*span,sin(a)*span))
  if j:
   dl=x-stations[j-1][0]
   for k in range(faces):
    nxt=(k+1)%faces
    a=k*tau/faces+rotate
    pt=[prior[k],prior[nxt],ring[nxt],ring[k]]
    uv=wuv(.765/faces,dl*uvscale,.765*k/faces,tic+x*uvscale)
    c1=color(tone,stations[j-1][2]);c2=color(tone,value)
    m.face(pt,mat,tone,uv,(0,cos(a),sin(a)),cs=[c1,c1,c2,c2])
  elif cap:m.face(ring,mat,color(tone,.72),hint=(-1.,0.,0.))
  prior=ring
 if cap:m.face(ring,mat,color(tone,.76),hint=(1.,0.,0.))
def rod():
 m=Mesh()
 radial(m,[(-.5,.993,.764),(.5,1.008,.812)],6,BARK,1.,cap=True,flute=.046)
 return m
def rope():
 m=Mesh()
 # Three turns with a smaller locking turn.
 for j in (-1,0,1):
  x=.294*j
  radial(m,[(x-.138,.947,.643),(x-.071,1.031,1.09),(x+.074,1.027,.943),(x+.139,.929,.662)],10,REED,1.,.312,rotate=.073*j)
 return m
def collar():
 m=Mesh()
 radial(m,[(-.5,.62,.676),(-.415,.91,.803),(-.08,1.01,.942),(.21,1.,.937),(.5,.875,.703)],13,STRAW,1.,.26,cap=True,flute=.038)
 for j in range(2):
  x=-.135+j*.11
  radial(m,[(x-.056,.994,.625),(x-.033,1.075,1.09),(x+.032,1.08,.941),(x+.054,1.024,.644)],12,REED,1.,.54,rotate=.021*j)
 return m
def verge():
 # The folded outside edge of a gable. An oblong cross-section lets it
 # follow both surfaces from drip to ridge without exposing a cut plane.
 m=Mesh()
 radial(m,[(-.5,.503,.811),(-.394,.571,.862),(-.209,.55,.948),(.032,.564,.961),(.158,.589,.935),(.262,.549,.862),(.5,.52,.81)],12,STRAW,1.,.396,cap=True,flute=.039)
 for j in range(2):
  x=.217+j*.046
  radial(m,[(x-.025,.567,.643),(x-.014,.617,1.103),(x+.011,.614,1.054),(x+.026,.555,.73)],12,REED,1.,.76,rotate=.023*j)
 values=np.frombuffer(m.v,dtype='f').reshape(-1,14)
 values[:,2]*=.568
 values[:,5]/=.568
 values[:,3:6]/=np.linalg.norm(values[:,3:6],axis=1)[:,None]
 return m
def edge_frame(a,b,r,c,normal,side):
 i=diff(b,a);j=mul(normal,r);k=mul(side,r)
 mid=mul(add(a,b),.5)
 t=tuple(v for l in range(3) for v in (i[l],j[l],k[l],mid[l]))
 return (*t,*color(c),1.)
def axis_pose(a,b,r,c=WHITE):
 i=diff(b,a)
 x=unit3(i)
 j=unit3(cross(x,(0,0,1.) if abs(x[2])<.87 else UP))
 k=cross(x,j)
 mid=mul(add(a,b),.5)
 t=tuple(v for l in range(3) for v in (i[l],j[l]*r,k[l]*r,mid[l]))
 return (*t,*color(c),1.)
def sticks(work,data,models):
 rod_id,rope_id,cap_id,edge_id=models
 x,z,ux,uz,w,d,y,rise,r,g,b,hip,fancy,over,complete=data
 if not complete:return
 p=complex(x,z);u=complex(ux,uz);n=u*1j
 ex=w*.5+over;ez=d*.5+over
 k=min(.88*ex,ez*hip);ridge=ex-k
 thick=.28+min(.25,ez*.036)+.037*fancy
 tone=(r,g,b)
 def plank(a,b,radius,tint):
  # Split long members for stable distance culling, with overlapping ends.
  L=sqrt(sum(t*t for t in diff(b,a)))
  parts=max(1,ceil(L/8.66))
  vector=diff(b,a)
  for j in range(parts):
   a0=add(a,mul(vector,j/parts))
   b0=add(a,mul(vector,(j+1)/parts))
   work.add(rod_id,axis_pose(a0,b0,radius,tint))
 def bind(a,b,size0,size1,at_tip=False):
  guide=diff(b,a);dr=unit3(guide)
  L=sqrt(sum(t*t for t in guide))
  if L<.4:return
  if at_tip:
   work.add(cap_id,axis_pose(add(a,mul(dr,-.156)),add(a,mul(dr,.246)),size0*1.152,tone))
  count=max(1,round(L/rand(.713,1.17)))
  for j in range(count):
   t=(j+.5+rand(-.086,.086))/count
   q=add(a,mul(guide,t))
   rad=mix(size0,size1,t)
   half=.024+.115*rad
   work.add(rope_id,axis_pose(add(q,mul(dr,-half)),add(q,mul(dr,half)),1.071*rad,color(tone,rand(.832,1.09))))
 # The ridge roll and the two hips on either side.
 high=y+rise+thick
 if ridge>.12:
  bind(v(p-u*ridge,high),v(p+u*ridge,high),.224,.224)
  if ridge>.68 and w<30.:
   plank(v(p-u*ridge,y+rise-.148),v(p+u*ridge,y+rise-.148),.091,.88)
 for sign in (1,-1):
  U=u*sign;N=n*sign
  if hip:
   for flip in (1,-1):
    a=p+U*ex*flip+N*ez
    b=p+U*ridge*flip
    bind(v(a,y+thick),v(b,high),.12,.15,True)
    plank(v(a-(U*flip+N)*.043,y+.009),v(b,y+rise-.167),.087,.856)
  else:
   # From the projecting ends of the front and rear slopes to the ridge.
   run=sqrt(ez*ez+rise*rise)
   step=max(1,round(run/1.17))
   normal=v(N*rise/run,ez/run)
   for side in (U,-U):
    e=p+side*(ex-.009)
    a=v(e+N*ez,y+thick*.5)
    b=v(e,y+rise+thick*.5)
    head=diff(b,a)
    first=add(a,mul(head,-.115/run))
    for j in range(step):
     last=add(a,mul(head,(j+1)/step))
     work.add(edge_id,edge_frame(first,last,thick*ez/run,tone,normal,v(side)))
     first=add(last,mul(head,-.012/run))
  # One longitudinal course every half metre up the pitch, tied from
  # below on the front and back. Finish before the hip pinches closed.
  for f in (0,1):
   if f and not hip:continue
   out=U if f else N
   tangent=-1j*out
   width=ez if f else ex
   cap=.0 if f else ridge
   run=ex-ridge if f else ez
   slant=sqrt(run*run+rise*rise)
   num=max(4,round(slant/.577))
   hue=rand(.751,.879)
   for i in range(1,num):
    t=(i+rand(-.087,.087))/num
    span=mix(width,cap,t)-.066
    if span<.285:continue
    q=p+out*((ex if f else ez)-t*run)
    level=y+rise*t-.047
    plank(v(q-tangent*span,level),v(q+tangent*span,level),rand(.031,.047),hue)
  # The short end frames have an extra rafter running up their centre.
  if hip:
   plank(v(p+U*(ex-.049),y-.017),v(p+U*ridge,y+rise-.11),.072,.839)
  # Rope while the beam still bears on the outer part of the wall.
  count=max(3,round((w-.65)/2.36))
  for i in range(count+1):
   a=p+u*((w-.65)*(i/count-.5))+N*(ez-.241)
   work.add(rope_id,axis_pose(v(a-N*.059,y-.045),v(a+N*.059,y-.045),.094,.923))

def build(rows):
 work=Store()
 members=[work.shape(template(i)) for i in range(4)]
 R.seed(98501)
 for data in rows:compile_tips(work,data,members)
 bindings=[work.shape(rod()),work.shape(rope()),work.shape(collar()),work.shape(verge())]
 for data in rows:sticks(work,data,bindings)
 for i in range(4):work.shape(template(i,True))
 work.write()
if __name__=='__main__':
 build(np.load('cache/roofml.npy'))

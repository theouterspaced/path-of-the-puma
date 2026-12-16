"""Giant hummingbird. Original model, dimensions in millimetres here only.
Williamson et al., PNAS 121 (2024), SI table S4, northern sample. The
wrist-to-tip chord of a closed wing is not half its extended wingspan.
Use the curving arm, then the length of the longest primary. The head,
neck angle, toe curl and feather arrangement are visual estimates.
"""
from math import cos,sin,pi,tau,sqrt
from pathlib import Path
import numpy as np
from meshpack import Mesh, FAUNA, color, encode_mesh
import struct,hashlib
from actor_mesh import Atlas
from nectar import records

def col(c):return np.asarray(color(c))
def vec(*a):return np.array(a,'d')
def mix(a,b,t):return a+(b-a)*t
def normal(v):return v/max(1.e-10,np.linalg.norm(v))
def clamp(v):return max(0.,min(1.,v))
def smooth(a,b,v):
 t=clamp((v-a)/(b-a))
 return t*t*(3.-2.*t)

def loft(m,rows,sides,palette,tag=0):
 # Elliptical sections along the spine. Local -Z points to the bill.
 def point(i,t):
  z,y,w,h=rows[i]
  return vec(w*cos(t),y+h*sin(t),z)
 rings=[]
 for i in range(len(rows)):
  ring=[]
  for j in range(sides):
   t=j*tau/sides
   p=point(i,t)
   a=point(i,t+.009)-point(i,t-.009)
   b=point(min(i+1,len(rows)-1),t)-point(max(0,i-1),t)
   n=normal(np.cross(a,b))
   ring.append((p,n,palette(p,t),(j/sides,i/(len(rows)-1))))
  rings.append(ring)
 for a,b in zip(rings,rings[1:]):
  for j in range(sides):
   k=(j+1)%sides
   ps,ns,cs,uv=map(list,zip(a[j],a[k],b[k],b[j]))
   if k==0:uv[1]=(1.,uv[1][1]);uv[2]=(1.,uv[2][1])
   m.face(ps,tag,cs[0],uv,ns=ns,cs=cs)
 for i,sign in [(0,-1),(-1,1)]:
  ps,ns,cs,uv=map(list,zip(*rings[i]))
  m.face(ps,tag,cs[0],uv,hint=(0,0,sign),cs=cs)

def oval(m,p,d,c,tag,n=9,band=6):
 rows=[]
 for j in range(band+1):
  a=(j/band-.5)*(pi-.055)
  rows.append((p[2]+d[2]*sin(a),p[1],d[0]*cos(a),d[1]*cos(a)))
 i=len(m.v)
 loft(m,rows,n,lambda v,t:col(c),tag)
 np.frombuffer(m.v,'f',offset=i*4).reshape(-1,14)[:,0]+=p[0]

def spine(m,a,b,r0,r1,c,tag):
 w=normal(b-a)
 u=normal(np.cross(w,vec(0,1,.01)))
 v=np.cross(w,u)
 for j in range(6):
  ns=[u*cos(j*tau/6)+v*sin(j*tau/6),u*cos((j+1)*tau/6)+v*sin((j+1)*tau/6)]
  m.face([a+r0*ns[0],a+r0*ns[1],b+r1*ns[1],b+r1*ns[0]],tag,c,[(0,0)]*4,ns=[*ns,*ns[::-1]])

def breast(p,t):
 x,y,z=p
 a=sin(t)
 # Cinnamon belly, gray neck, olive-brown saddle, pale rump.
 pale=col('eee8d4')
 back=mix(col('585343'),col('595744'),smooth(-15.,16.,z))
 back=mix(back,col('49453c'),smooth(15.,39.,z))
 chest=mix(col('beb3a3'),col('ad7145'),smooth(-17.,26.,z))
 chest=mix(chest,col('dbc0a1'),smooth(21.,44.,z))
 a+=.042*cos(x*.842)*sin(z*.57)
 tone=mix(chest,back,smooth(-.51,.378,a))
 tone=mix(tone,pale,smooth(29.,48.,z)*smooth(.04,.84,a)*.967)
 return tone*(.937+.076*cos(t*4.+z*.526)+.037*cos(13.*t+2.*z))

def torso(m):
 loft(m,[(-30.,1.,1.8,2.),(-28.,1.,9.2,9.6),(-24.,-.9,12.,12.8),(-20.,-1.2,13.4,14.2),
 (-15.,-1.3,14.,15.2),(-9.,-1.,16.4,17.9),(-2.,-1.,19.1,20.7),(5.,-2.,20.6,21.3),
 (11.,-2.8,21.3,21.9),(17.,-2.8,21.1,21.2),(23.,-2.1,20.,19.3),(30.,-1.8,17.2,16.6),
 (37.,-.6,14.,12.8),(44.,.6,11.4,9.9),(50.,1.4,8.6,6.7),(57.,1.8,6.,2.7),(62.,.1,3.6,.79)],32,breast)
 # Tarsi and folded toes drawn in against the lower belly. A miniature
 # pale tuft surrounds each foot. Pendants remain clear of the rectrices.
 for side in (-1.,1.):
  oval(m,(side*6.7,-13.8,33.2),(5.,4.,5.2),'ebddc6',4)
  a=vec(6.*side,-12.7,29.)
  b=vec(7.1*side,-20.6,35.2)
  spine(m,a,b,1.41,1.03,'463c36',4)
  for i in range(3):
   c=b+vec((i-1)*1.62,-.68,3.8-.46*abs(i-1))
   d=c+vec(.47*(i-1),-1.47,-.08)
   spine(m,b,c,.77,.605,'3e342f',4)
   spine(m,c,d,.607,.515,'342e29',4)
   spine(m,d,d+vec(.0,-.177,-2.2),.53,.062,'241f19',4)
  spine(m,b,b+vec(-.99*side,.11,-4.23),.84,.36,'3c322a',4)

def cheek(p,t):
 x,y,z=p
 n=sin(t)
 pale=col('e3d8c4')
 face=mix(col('ded4be'),col('715f4e'),smooth(-.784,.034,n))
 face=mix(face,col('554d3f'),smooth(.19,.692,n))
 face=mix(face,col('413831'),smooth(.69,.23,abs(n-.1))*.84)
 return face*(.96+.09*cos(t*16.-.832*z)+.036*cos(1.39*z))
def head(m):
 loft(m,[(-13.9,1.,.824,1.14),(-13.,1.4,4.93,5.7),(-11.5,1.5,8.96,8.7),
 (-8.3,1.4,11.9,11.56),(-4.9,1.2,13.3,13.52),(-1.,.88,14.3,14.73),
 (4.,.46,14.64,14.8),(8.9,.36,13.9,13.6),(13.1,.4,10.4,11.46),(16.1,.1,7.14,7.8),(18.,.0,2.2,2.41)],32,cheek,1)
 # Straight dark bill, slender end slightly decurved. Average exposed
 # length from the forehead feathering at -13 to the tip is 38.61 mm.
 def bill(p,t):
  return mix(col('191719'),col('5a4a3f'),(.671+.311*cos(p[2]*.128))*smooth(.3,-.85,sin(t)))*(.96+.36*max(.0,sin(t)))
 loft(m,[(-51.61,.92,.161,.119),(-50.8,1.36,.559,.499),(-48.,1.7,.71,.67),(-42.,1.86,.808,.754),
 (-32.,1.84,.936,.84),(-22.,1.64,1.24,1.021),(-16.,1.63,1.86,1.36),(-12.9,1.52,2.48,1.93),(-10.6,1.46,3.61,2.11)],12,bill,2)
 for s in (-1.,1.):
  # Narial slit and line of the closed mandibles.
  oval(m,(s*1.217,2.52,-16.2),(.21,.288,1.39),'171617',2,7,4)
  for z,w,t,k in [(-12.5,2.47,-21.,1.327),(-21.,1.327,-34.,.93),(-34.,.93,-48.,.675)]:
   spine(m,vec(s*w,1.12,z),vec(s*k,1.32,t),.094,.071,'796657',2)
  # Dark cheek patch with buff arcs above and below the eye, and
  # an irregular white post-ocular mark tapering toward the nape.
  oval(m,(s*13.48,2.33,-3.16),(.964,3.91,4.28),'a08e78',4,16,9)
  oval(m,(s*13.91,2.26,-3.27),(1.02,3.47,3.57),'352724',4,16,9)
  oval(m,(s*14.32,2.28,-3.41),(1.51,3.,3.03),'271917',5,20,11)
  oval(m,(s*14.86,2.27,-3.66),(1.245,2.39,2.392),'100f11',5,18,10)
  oval(m,(s*15.86,3.39,-4.47),(.264,.559,.472),'fffff2',6,9,6)
  oval(m,(s*15.99,2.87,-4.94),(.109,.166,.211),'d0d8ee',6,7,4)
  for x,y,z,h in [(14.299,3.4,1.23,1.19),(14.303,3.78,3.23,1.56),(14.11,4.41,5.72,1.11),(13.5,4.62,7.41,.75)]:
   oval(m,(s*x,y,z),(.59,h,1.81),'eee4d1',4,8,5)
def plume(m,a,b,width,tint,tag,curl=-3.,bow=1.,param=0.,short=False):
 # One rachis, two vanes, narrow leading edge. A graded cross section
 # keeps shafts visible even at oblique glancing angles.
 d=b-a
 side=normal(np.cross(d,vec(0,1,0)))
 marks=(.0,.34,.717,.901,1.) if short else (.0,.196,.428,.636,.802,.913,.974,1.)
 vs=(-1.,.0,1.) if short else (-1.,-.081,.0,.095,1.)
 last=None
 for t in marks:
  full=(.316+.735*smooth(-.149,.254,t))*(.367+.633*(1.-smooth(.71,1.,t)))
  if t>=1.:full=.032
  line=a+d*t+side*curl*t*(1.-t)*4.+vec(.0,bow*.94*t*(1.-t)*4.,.0)
  tangent=normal(d+4.*(1.-2*t)*(curl*side+vec(.0,bow*.94,.0)))
  row=[]
  for u in vs:
   y=full*(.41-.465*abs(u))
   if u==0:y+=.201*(1.-t)
   p=line+side*(u*width*full*(.779 if u<0 and tag==8 else 1.))+vec(.0,y,.0)
   n=normal(np.cross(side,tangent)+side*u*.121)
   c=tint(t)*(.929+.079*u+.044*(1.-abs(u)))*(.954+.053*sin(t*9.77+param*2.3))
   row.append((p,(u,t),n,c))
  if last:
   for i in range(1,len(vs)):
    ps,uv,ns,cs=map(list,zip(last[i-1],last[i],row[i],row[i-1]))
    m.face(ps,tag,cs[0],uv,ns=ns,cs=cs,t=param)
  last=row

def shoulder(m):
 # Smooth attached leading edge, elliptical in section. The wider
 # caudal margin nestles against the bases of the secondary feathers.
 rows=[(-7.,2.,2.3,5.8,5.6),(-4.,2.,2.4,7.9,8.3),(1.,2.4,1.2,7.67,8.72),
       (7.,2.61,.43,6.61,7.87),(13.2,2.81,-1.271,5.7,7.37),(19.,2.88,-2.96,4.88,6.35),
       (26.,2.63,-3.71,4.25,5.94),(35.,2.14,-4.47,3.22,5.13),(42.,1.78,-4.86,2.71,4.55),
       (48.,1.61,-5.01,1.87,3.57),(54.,1.49,-4.88,.71,1.72),(56.,1.41,-4.733,.25,.41)]
 def pt(i,t):
  x,y,z,h,w=rows[i]
  return vec(x,y+h*cos(t),z+w*sin(t))
 prev=[]
 for i in range(len(rows)):
  ring=[]
  for j in range(13):
   t=j/12.*tau
   a=pt(i,t+.01)-pt(i,t-.01)
   b=pt(min(i+1,len(rows)-1),t)-pt(max(i-1,0),t)
   p=pt(i,t)
   top=mix(col('5d5545'),col('494339'),smooth(-4.,46.,p[0]))
   c=mix(col('9d8c76'),top,smooth(-.947,-.084,cos(t)))*(.94+.043*cos(t*5.+p[0]*.441))
   ring.append((p,normal(np.cross(a,b)),c,(j/12.,p[0]/60.)))
  if prev:
   for j in range(12):
    ps,ns,cs,uv=map(list,zip(prev[j],prev[j+1],ring[j+1],ring[j]))
    m.face(ps,11,cs[0],uv,ns=ns,cs=cs)
  prev=ring
 # Soft tapered scapulars and median upperwing coverts.
 for rank in (0,1):
  for i in range(9-rank):
   u=i/(8.-rank)
   x=1.47+29.33*u-4.41*rank
   z=.233-6.67*u+2.37*rank
   y=9.21-.107*x-.68*rank
   a=vec(x,y-1.29,z)
   b=vec(x+8.23+5.*u,y-2.24-1.31*rank,z+9.161+3.71*rank-4.43*u)
   def cover(t):
    return mix(col('564e41'),col('76674e'),smooth(.863,.973,t))*(1.+.107*cos(i*2.33+rank))
   plume(m,a,b,4.311,cover,7,-.373,1.433,u,True)
 for i in range(10):
  u=i/9.
  a=vec(-.375+36.*u,-4.3+3.68*u,1.-5.74*u)
  b=vec(9.+49.*u,-1.63+1.11*u,16.-10.68*u)
  def under(t):
   return mix(col('928575'),col('746659'),smooth(.41,.87,t))*(.94+.064*sin(i*3.04))
  plume(m,a,b,4.88,under,7,-.536,-.78,u,True)

def wing(m):
 # Right wing in an extended pose. Distal primaries reach nearly
 # the same point. Secondary feathers form the rounded inner margin.
 lead=vec(21.4,1.2,-1.4)
 ends=[(149.86,-4.,-8.1),(147.,-4.,-.8),(141.,-4.9,5.5),(132.5,-4.6,11.2),
 (124.,-4.1,16.),(114.,-4.,20.9),(103.,-3.6,25.),(93.,-3.2,28.4),
 (83.,-2.9,31.3),(73.,-2.7,33.4),(62.7,-2.1,34.5),(52.8,-2.,35.1),
 (43.1,-2.2,35.3),(32.2,-2.3,35.),(22.7,-3.,33.1),(13.,-3.6,30.)]
 for i,b in enumerate(ends):
  def tint(t):
   return mix(col('796e60'),col('433e3c'),t*.86)*(.968+.052*cos(i*3.16))
  f=max(0.,i-9)
  a=lead+vec(-.818*i-1.61*f,0.-.119*i,.497*i)
  plume(m,a,vec(*b),min(9.38,5.48+.51*i),tint,8,
        -4.06+min(1.,i*.125)*3.,1.67-.076*i,1.-.045*i)
 # A narrow, arched patagium and two overlapping rows of coverts,
 # with smaller feathers extending onto the shoulder.
 shoulder(m)
 for rank,n in [(0,12),(1,9)]:
  for i in range(n):
   t=i/(n-1)
   a=vec(3.+23.*t,1.63+1.62*rank,-1.-3.*t)
   b=vec(4.+(66.-14.*rank)*t,.7+1.1*rank,3.2+(22.-6.*rank)*(1.-t**2)-1.6*rank)
   def dye(x):
    return mix(col('5d5748'),col('776552'),x)*(.841+.073*cos(5.*i)+.271*smooth(.89,1.,x))
   plume(m,a,b,6.41-.62*rank,dye,7,-1.47,1.84+.34*rank,t,True)

def tail(m):
 # Five pairs of rectrices. Closed, the pale bases remain visible
 # underneath a darker fork. Spread and stack them during braking.
 for i in range(5):
  a=(i+.5)/4.5
  length=[72.,73.8,76.33,79.51,80.44][i]
  for s in [-1,1]:
   p=vec(3.84*a*s,1.43-i*.614+s*.107,.0)
   d=vec(sin(.171*a*s),-.012,cos(.171*a*s))
   def color(t):
    pale=mix(col('777064'),col('dcd6ca'),smooth(.117,.63,a))
    base=mix(pale,col('46433c'),smooth(.533+.14*a,.652+.166*a,t))
    return mix(base,col('e0d8bb') if i==4 else col('968978'),.594*smooth(.957,1.,t))
   plume(m,p,p+d*length,7.3+i*.12,color,9,s*1.19,1.576,a*s)
 for i in range(7):
  t=(i-3)/3.
  p=vec(t*7.,3.4,0.)
  d=vec(t*11.,2.04,28.9-4.1*t*t)
  def cover(x):
   return mix(col('77735e'),col('e6ddc9'),.92*smooth(.124,.958,x))
  plume(m,p,d,5.08,cover,10,.0,1.7,t,True)

def part(name,fn,atlas):
 m=Mesh();fn(m)
 # Exact indexed vertices keep smooth rings and split each feather edge.
 v=np.frombuffer(m.v,'f').reshape(-1,14).copy()
 v[:,:3]*=.001
 v[:,10:]=np.clip(v[:,10:],.0,1.)
 w,j=np.unique(v,return_inverse=True,axis=0)
 i=j.ravel()[np.frombuffer(m.i,'I')].reshape(-1,3)
 a,b,c=w[i,:3].transpose(1,0,2)
 assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-14)
 assert np.allclose(np.linalg.norm(w[:,3:6],axis=1),1.,atol=.0001)
 print('%s  %d vertices, %d triangles'%(name,len(w),len(i)),flush=True)
 atlas.add(name,encode_mesh(FAUNA,w,i.ravel()))

def build():
 book=Atlas('colibri')
 for name,fn in [('pectorals',torso),('culmen',head),('rectrices',tail),('remiges',wing)]:
  part(name,fn,book)
 book.finish({})
 data=records()
 root=Path('game/data')
 hdr=struct.pack('<4sIII',b'QFL1',len(data),len(data[0]),len(data[0][0]))
 floats=np.asarray(data,'<f').tobytes()
 packet=hdr+hashlib.sha256((root/'colibri.art').read_bytes()).digest()+floats
 out=root/'cantuta.dat'
 temp=out.with_suffix('.tmp')
 temp.write_bytes(packet+hashlib.sha256(packet).digest());temp.replace(out)
 print(len(data),'flights',sum(f[0]!=0 for group in data for f in group),'flowers',len(packet)+32,'bytes')

if __name__=='__main__':build()

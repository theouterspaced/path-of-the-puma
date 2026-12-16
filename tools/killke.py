"""Local pottery from the longer history of the Cusco basin.

Dimensions in the profiles are millimetres. B. Bauer and C. Stanish
(1990), Fieldiana n.s. 15, figs. 1, 4, 5, 9 and 10. Follow reported
heights to the rim and broad forms. Shoulder widths, handle sections,
details of the paint and the little face are interpretations, as is
continued use at this date. These pieces have no secure 1450 context.
The designs below are drawn from strokes, without textures from the book.
"""
from meshpack import *
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.interpolate import PchipInterpolator
ARCH,FACE,POT,BOWL,CUP=range(220,225)
# Normalized local atlas after the storage for the cups and plates.
SLOTS={ARCH:(0,0,1024),FACE:(1024,0,1024),POT:(0,512,1024),BOWL:(1024,512,512),CUP:(1536,512,512)}
LAYER=54
def surface(key):
 rng=np.random.default_rng(116000+key)
 ox,oy,w0=SLOTS[key]
 W=w0-32
 H=480
 S=3
 wall=np.array((.738,.521,.315)) if key!=BOWL else np.array((.786,.573,.381))
 # Work in gamma-encoded colour, matching the existing tableware.
 clay=tuple(np.rint(255*wall).astype(int))
 black=(56,39,34)
 red=(149,59,38)
 cream=(222,178,119)
 im=Image.new('RGB',(W*S,H*S),clay)
 g=ImageDraw.Draw(im)
 # The ordinate is height along the body, from foot to lip.
 def at(x,y):return (round(W*S*x),round((1.-y)*H*S))
 def line(pts,t=2.6,c=black):
  g.line([at(*p)for p in pts],fill=c,width=int(t*S+.5),joint='curve')
 def area(pts,c=red):
  g.polygon([at(*p)for p in pts],fill=c)
 def band(y,h,c=red):
  area([(-.02,y-h*.5),(1.02,y-h*.5),(1.02,y+h*.5),(-.02,y+h*.5)],c)
 def bar(y,h,c=red,n=1,step=.016):
  band(y,h,c)
  for side in [-1,1]:
   for j in range(n):band(y+side*(h*.5+.006+step*j),.0059,black)
 def dot(x,y,r,c=black):
  dx=r/W;dy=r/H
  g.ellipse((at(x-dx,y+dy),at(x+dx,y-dy)),fill=c)
 def repeat(n,fn,shift=0):
  for i in range(-1,n+1):fn((i+shift)/n,i,1./n)
 def chevrons(x0,x1,lo,hi,width,sign=1):
  m=(x0+x1)*.5;d=.5*(x1-x0)
  top=hi if sign>0 else lo
  bottom=lo if sign>0 else hi
  for i in [-1,1]:
   line([(m+i*d*.914,top),(m,bottom)],width,red)
   for side in [-1,1]:
    for step in (0,.0073,.0147):
     dis=(side*(width*.5/W+.004+step))
     line([(m+i*(d*.914+dis),top),(m+i*dis*.8,bottom+sign*max(.0,-dis)*3.1)],2.56)
 if key==ARCH:
  # High handle and pendant triangles. The two registers of teeth
  # point in opposite directions across the narrow throat.
  bar(.677,.038,n=1)
  band(.993,.017)
  band(.971,.006,black)
  band(.704,.006,black)
  for i in range(18):
   x=i/18.;y=(i+1)/18.
   area([(x,.972),((x+y)*.5+.002,.866),(y,.972)],black)
   area([(x,.704),((x+y)*.5,.823),(y,.704)],black)
  for i in range(4):
   a=.125+i*.25
   chevrons(a-.124,a+.124,.102,.655,21.)
   line([(a-.086,.602),(a+.086,.602)],2.4)
   line([(a-.079,.585),(a+.079,.585)],2.6)
 elif key==FACE:
  # A cap, headband, and folded arms flanking the little relief face.
  band(.989,.043)
  for x in np.arange(-.05,1.05,.125):
   line([(x-.009,.961),(x+.011,.816)],26.,red)
   for s in [-1,1]:
    for i in range(3):
     a=s*(.019+i*.007)
     line([(x-.01+a,.961),(x+.009+a,.816)],2.9)
  bar(.781,.048,n=2)
  band(.682,.008,black)
  band(.733,.007,black)
  for i in range(21):
   x=i/21.;w=1./21
   area([(x,.735),(x+w*.5,.698),(x+w,.735)],black)
   area([(x,.684),(x+w*.5,.715),(x+w,.684)],red)
  bar(.541,.033,n=1)
  for s in [-1,1]:
   def paint(pts,t=3.,c=black):line([(.5+s*x,y)for x,y in pts],t,c)
   for dx in (-.129,.0,.127):
    for dy in (.0,.047):
     paint([(.104+dx,.636+dy),(.174+dx,.636+dy)],2.)
   for dx in (.016,.027,.041):
    paint([(dx,.552),(dx,.062)],2.33)
   paint([(.171,.514),(.137,.354),(.075,.352)],20.,red)
   paint([(.215,.503),(.181,.302),(.073,.302)],3.06)
   paint([(.193,.508),(.161,.318),(.072,.318)],3.1)
   paint([(.147,.511),(.117,.393),(.076,.393)],2.9)
   paint([(.073,.122),(.18,.123),(.214,.239)],14.3,red)
   paint([(.068,.145),(.163,.145),(.193,.237)],3.16)
   for t in range(5):paint([(.072,.39-t*.018),(.057,.393-t*.021)],2.22)
  for x in [.296,.704]:chevrons(x-.078,x+.078,.073,.493,17.,-1)
  for i in range(7):
   y=.12+i*.055
   line([(.486,y),(.5,y+.024),(.514,y),(.5,y-.024),(.486,y)],2.5)
   dot(.5,y,3.,red)
 elif key==POT:
  band(.979,.04)
  bar(.85,.037,n=2)
  band(.903,.005,black)
  band(.943,.005,black)
  for i in range(42):
   x=i/42.
   dot(x,.918,2.51)
   line([(x+.01,.91),(x+.012,.937)],2.1)
  for i in range(6):
   y=.112+i*.117
   for h in (0,.013):band(y+h,.005,black)
   for j in range(-1,15):
    x=j/14.
    for d in (0,.015):
     line([(x-.036,y+.062),(x,y+.109-d),(x+.036,y+.062),(x,y+.022+d),(x-.036,y+.062)],2.53)
    line([(x-.012,y+.062),(x,y+.08),(x+.012,y+.062),(x,y+.054),(x-.012,y+.062)],2.2,black)
  for x in [.25,.75]:
   for i in [-1,1]:line([(x+.20*i,.121),(x+.19*i,.789)],13.,red)
 elif key==CUP:
  bar(.115,.071)
  bar(.513,.142)
  band(.986,.027,red)
  def links(x,i,w):
   for y in [.741,.841]:
    pts=[]
    for t in np.linspace(0,2*pi,33):
     pts.append((x+w*.444*cos(t),y+.0304*sin(t)+.009*sin(2*t)))
    line(pts,2.24)
    line([(x+w*.428,y+.008),(x+w*.586,y-.006)],1.94)
  repeat(12,links,.52)
  for x in (.25,.75):
   line([(x,.573),(x,.975)],28.,red)
   for s in (-1,1):line([(x+.036*s,.573),(x+.036*s,.975)],2.3)
 else:
  # Two hanging, crosshatched triangles on the INSIDE of the bowl.
  # At mid-height the angular width narrows to compensate for curvature.
  band(.959,.006,black)
  for x in (.245,.749):
   def q(u,t):
    return (x+u*.086*(1.-t)**.72,.956-.657*t)
   for s in (1.,-1.):
    line([q(s,t) for t in np.linspace(0,1,38)],3.08)
    for j in range(11):
     pts=[]
     for t in np.linspace(.0,.964,121):
      v0=1.8-j*.274-t*1.97
      if abs(v0)>.982:continue
      pts.append(q(s*v0,t))
     if len(pts)>=2:line(pts,1.97)
  band(.985,.024,black)
 # Duller pigment at the edges, broken up with fired flecks.
 rgb=np.asarray(im.resize((W,H),Image.Resampling.LANCZOS),float)
 yy,xx=np.mgrid[0:H,0:W]
 def noise(x,y):
  return gaussian_filter(rng.standard_normal((H,W)),(y,x),mode='wrap')*sqrt(4*pi*x*y)
 def sampled(xx,yy):
  return np.stack([map_coordinates(rgb[...,i],[yy,xx],order=1,mode='grid-wrap')for i in range(3)],axis=2)
 dx=noise(10.,34.)*1.48+.53*noise(3.,4.)+.29*noise(.67,.67)
 dy=noise(24.,15.)*2.576+.543*noise(5.,3.)+.195*noise(.79,.9)
 pigment=sampled(xx+dx,(yy+dy).clip(0,H-1))
 worn=np.clip(0.088+.077*noise(26.,40.)+.05*noise(4.8,3.)+.059*noise(.86,1.2),0,.61)
 dark=.956+.047*noise(28.,21.)+.026*noise(3.,3.)+.019*noise(1.,1.)
 out=((1.-worn[...,None])*pigment+worn[...,None]*clay)*dark[...,None]
 out=np.pad(np.pad(out,((0,0),(16,16),(0,0)),mode='wrap'),((16,16),(0,0),(0,0)),mode='edge')
 return np.rint(out).clip(0,255).astype('u1')
def decorate():
 atlas=np.empty((1024,2048,3),'u1')
 for key,(x,y,w)in SLOTS.items():atlas[y:y+512,x:x+w]=surface(key)
 return atlas
# Outer profile (height, radius) to the point of maximum elevation.
# The inside of the bowls and cups is visible as far as the foot.
PROFILES={
 ARCH:[(0,43),(2.5,46),(8.,53.),(19,63),(30,71),(42,76.5),(55,79.),(65,80.),(78,78.5),(91,73.2),(102,64),(115,52),(123,44.5),(127,42.45),(134,41),(149,41.5),(167,45.),(181,50.4),(183.4,50.5),(185,48)],
 FACE:[(0,23.),(2,29),(5.5,36),(11,43),(22,51),(32,56),(43,58),(54,57.6),(65,54.8),(77,49),(90,40.),(100,34.3),(107,31.),(112,29),(121,28),(131,28.3),(138,29.8),(149,31.5),(155,31.3),(164,28.4),(169.4,28.2),(172,29.),(174,28.8),(175,27.)],
 POT:[(0,32),(1.8,39),(6,47.4),(15,56),(23,60),(33,61.5),(42,61.1),(55,58.3),(68,53.4),(83,47.),(96,42.2),(102,41.),(111,42.3),(124,50.),(126,49.85),(128,47.6)],
 BOWL:[(0,23.4),(1.2,25),(6.2,29.7),(17.,38.4),(29,46.6),(43,54.5),(53,59.),(61,63.5),(62.34,63.2),(63.,61.39)],
 CUP:[(0,23.5),(1,24.8),(7.8,26.1),(18,27.4),(33,30.3),(48,31.1),(60,31.3),(69,32.1),(77,34.3),(82,36.5),(83.4,36.3),(84,34.7)]}
INNER={
 ARCH:[(183.5,44),(167,39),(149,35.5),(134,35.4),(126,36.18),(111,47),(94,60),(79,68.),(49,69),(23,57),(10,38)],
 FACE:[(173.,24.7),(163,23.),(149,26.),(132,23),(119,22),(107,25),(91,32),(68,47.4),(45,50),(31,48),(16,38),(9.,23.)],
 POT:[(126,45),(110,37.),(102,35.),(96,36.5),(85,39),(67,48),(51,53),(29,54),(19,49),(12,42),(7.5,30.)],
 BOWL:[(62.55,60),(61,59.),(53,55.6),(43,50.5),(29,42.9),(17,33.2),(10,25),(6,18),(4.65,12),(4.,5.)],
 CUP:[(83.6,33.3),(82,32.7),(77,30.5),(69,28.),(50,26.9),(30,25.6),(19,23.9),(11,21.9),(8,17.),(6.5,10.)]}
BOUNDS={ARCH:(85,211),FACE:(61,175),POT:(67,131),BOWL:(64,63),CUP:(37,84)}
def bridge(m,pts,hints,mat,uv,colors):
 for i in range(len(pts)-1):
  for j in range(len(pts[0])-1):
   corners=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
   normals=[hints[t]for t in corners]
   values=[pts[t]for t in corners]
   m.face(values,mat,1.,uv=[uv[t]for t in corners],ns=normals,hint=np.sum(normals,axis=0),cs=[colors[t]for t in corners])
def normed(a):
 return a/np.maximum(1.e-11,np.linalg.norm(a,axis=-1)[...,None])
def normal_field(M,side=1.):
 around=np.roll(M[:,:-1],-1,1)-np.roll(M[:,:-1],1,1)
 return normed(side*np.cross(np.concatenate((around,around[:,:1]),axis=1),np.gradient(M,axis=0)))
def form(m,key):
 n=56 if key in [ARCH,FACE] else 48
 H=PROFILES[key][-1][0]
 h,r=np.array(PROFILES[key]+INNER[key],float).T
 h=h[:,None];r=r[:,None]
 phi=np.linspace(-pi,pi,n+1)[None,:]
 roll=(key-220)*1.931
 f=h/H
 radius=r*(1.+.0072*np.sin(phi*3.96+roll)*np.sin(phi)**2+.01*np.cos(2.*phi+roll+f*.974)+.0028*np.sin(8*phi))
 rise=h+np.minimum(1.,h/7.)*(.0039*H*np.cos(4.*phi+.71*roll)+.0031*H*np.sin(3.*phi+f*.7))
 # No discontinuity in position at the texture seam.
 M=np.stack([radius*np.sin(phi)+f*1.02*np.cos(roll),rise,radius*np.cos(phi)-f*.7],axis=2)*.001
 M[:,-1]=M[:,0]
 ns=normal_field(M)
 u=.5+phi/tau
 ox,oy,w=SLOTS[key]
 uv=np.stack([(ox+16.+u*(w-32.)+h*.0)/2048.,(1024.+oy+16.+(1.-f)*480.+phi*.0)/2048.],axis=2)
 painted_len=len(PROFILES[key])
 outside=np.broadcast_to((.979-.253*np.exp(-h*.077))[...,None],M.shape)
 if key==BOWL:
  outside=outside*np.array([.705,.483,.315])
 bridge(m,M[:painted_len],ns[:painted_len],55 if key==BOWL else 54,uv[:painted_len],outside[:painted_len])
 darkness=.966-(1.-f)**.57*(.456 if key==BOWL else (.727 if key==CUP else .846))
 inside=darkness[...,None]*np.array([1.,1.,1.] if key==BOWL else [.576,.352,.211])
 inside=np.broadcast_to(inside,M.shape).copy()
 if key!=BOWL:inside[painted_len-1:painted_len+2]*=np.array([1.034,.628,.71])
 at=painted_len-1
 bridge(m,M[at:],ns[at:],54 if key==BOWL else 55,uv[at:],inside[at:])
 for i,hint in [(0,DOWN),(-1,UP)]:
  y=float(h[i,0])*.001
  col=(.48,.292,.191) if i==0 else ((.396,.28,.167) if key==BOWL else (.138,.088,.06))
  for j in range(n):m.face([(0.,y,0.),M[i,j],M[i,j+1]],55,col,uv=[(.0,.0)]*3,hint=hint)
def tube(m,axis,path,rgb,width=1.):
 a=np.array(path)*.001
 t=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 xyzr=PchipInterpolator(t,a)(np.linspace(0.,t[-1],2*len(t)+1))
 y,r,thick=xyzr.T
 x,z=axis.real,axis.imag
 D=normed(np.gradient(xyzr[:,:2],axis=0))
 # Elliptical section swept along the curve in its vertical plane.
 normal=np.stack([-D[:,0]*x,D[:,1],-D[:,0]*z],axis=1)
 tangent=np.array([-z,0.,x])
 theta=np.linspace(0.,tau,15)[None,:]
 M=np.stack([r*x,y,r*z],axis=1)[:,None,:]+thick[:,None,None]*(normal[:,None,:]*np.cos(theta)[...,None]+tangent*np.sin(theta)[...,None]*width)
 ns=normal_field(M)
 if (ns[:,0]*normal).sum()<0:ns*=-1.
 tint=.895+np.sin(theta)*.079+np.cos(theta*3.)*.041+np.sin(t[:1])*.0
 bridge(m,M,ns,55,np.zeros((*M.shape[:2],2)),np.broadcast_to(tint[...,None]*np.array(rgb),M.shape))
def knob(m,key,centre,radii,rgb,tilt=0.):
 # Small relief elements, oval rather than raised shapes in the texture.
 import furnishings as pieces
 vertices,tri=pieces.hull(key)
 c=np.cos(tilt);s=np.sin(tilt)
 rot=np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])
 pts=((vertices*np.array(radii))@rot+np.array(centre))*.001
 ns=normed((vertices/radii)@rot)
 for row in tri:
  m.face(pts[row],55,rgb,uv=[(.0,.0)]*3,hint=ns[row[0]],ns=ns[row])
def details(m,key):
 ear=(.628,.413,.272)
 sun=(.721,.488,.291)
 rust=(.539,.209,.132)
 coal=(.165,.105,.087)
 if key==ARCH:
  tube(m,-1j,[(91,65,8),(112,64,9),(134,73,8),(159,80,8),(182,83,8),(194,76,8.9),(200,64,9.),(197,53,8.),(186,45,8.7),(178,41,8.)],(.587,.321,.19),1.47)
 elif key==POT:
  for side in (-1,1):
   tube(m,complex(side,0.),[(93,39,5.),(99,54,5.7),(109,58,6.),(121,56,6.3),(123,51,6.2),(122,44,6.)],(.625,.352,.218),1.68)
 elif key==FACE:
  tube(m,-1j,[(96.,30.,6.),(103,43,6.2),(120,51,6.1),(137,47,5.),(147,33.,5.3),(150,27,6.)],(.623,.375,.25),1.43)
  # The vessel portrays a figure with a projecting face. Pierced ears
  # and rays of paint flank the oval eyes, under a painted headband.
  for s in (-1,1):
   knob(m,2,(s*14.4,104.,27.),(12.7,9.3,7.56),sun,s*.05)
   knob(m,1,(s*14.,112.,27.),(10.34,2.2,4.52),ear,-s*.04)
   knob(m,1,(s*14.,109.4,31.),(4.51,1.67,1.98),coal,-s*.16)
   knob(m,1,(s*13.,109.8,32.4),(1.37,1.05,.61),sun)
   for j in range(3):
    knob(m,1,(s*(12.+j*3.3),101.4,34.51-j*.293),(1.03,1.25,.645),rust)
   tube(m,complex(s,0.),[(115.,25.9,1.8),(117.,34,2.24),(113.,38.,2.29),(108.,37.9,2.46),(105.,33.,2.72),(105.,28.,2.5)],ear,1.04)
  knob(m,2,(.0,107.6,31.6),(4.3,9.6,6.07),ear)
  knob(m,2,(.0,102.9,35.45),(5.7,4.41,4.91),sun)
  knob(m,2,(.1,96.,36.86),(7.39,1.53,1.69),rust)
  knob(m,1,(.1,95.5,38.3),(6.38,.68,.94),coal)
  knob(m,2,(.1,94.4,36.67),(7.42,1.24,2.357),ear)
 elif key==CUP:
  knob(m,2,(.0,46.,31.),(4.,6.,3.8),rust)
  for s in [-1,1]:
   knob(m,1,(s*4.,44.,30.),(1.,6.,1.8),ear,-s*.23)
def piece(key):
 m=Mesh()
 form(m,key)
 details(m,key)
 v0=np.frombuffer(m.v,'f').reshape(-1,14)
 vv,idx=np.unique(v0,axis=0,return_inverse=True)
 ix=idx.reshape(-1)[np.asarray(m.i)]
 new=Mesh()
 new.extend(vv,ix)
 return new
def shapes():
 import plant_models
 for key in SLOTS:plant_models.model(key)[OPAQUE]=piece(key)

"""A small Andean household dog. Skin in millimetres, facing +Z.

Interpreted from Cobo IX.45 and the regional measurements of González
Venanzi et al., Chungara 54 (2022), 71–90, especially tables 2 and 7.
Tilcara is in Argentina. The dimensions guide proportions only. Neither
the presence of this particular type in Cusco nor its coat is certain.
"""
from actor_mesh import *
from scipy.interpolate import PchipInterpolator

RUMP,CHEST,NECK,HEAD=range(4)
L_EAR,R_EAR,L_BLINK,R_BLINK,JAW=range(4,9)
FRONT,BACK,BRUSH=9,17,25
BODY,RUFF,SKIN,LINING,IRIS,REFLECTION,NOSE,LIP,HAIR,NAIL,PAW=range(11)
def g(a):return np.exp(-a*a)
def side_bone(s,base):return base+int(s>0)
def bones(a,b,t):return wf(np.full(np.shape(t),a),np.full(np.shape(t),b),sat(t))
def blend_at(z):
 return bones(RUMP,CHEST,ss(-158.,137.,z))
def outline(m,n,rows,ends=True):
 f=grid(n,rows,False,True)
 if ends:
  e=np.arange(1,n-1)
  end=np.column_stack((e*0,e,e+1))
  f=np.concatenate([f,end[:,::-1],end+(rows-1)*n])
 return f
def rings(m,points,counts,sides):
 # Along z. The first column is the forward distance, followed by
 # half breadth, chest line and dorsal line. Preserve local extrema.
 d=np.asarray(points)
 t=PchipInterpolator(d[:,0],d[:,1:])
 n=m.q(*sides);r=m.q(*counts)
 z0=d[0,0];z1=d[-1,0]
 a,b=np.meshgrid(np.arange(n)*tau/n,np.linspace(.0,pi,r))
 z=z0+(z1-z0)*(.5-.5*np.cos(b.ravel()))
 w,lo,hi=t(z).T
 return outline(m,n,r),z,w,(lo+hi)*.5,(hi-lo)*.5,np.cos(a.ravel()),np.sin(a.ravel())
def coat(m,kind,p,f,base,skin,strands,direction,soft=1.,allow=None):
 p=np.asarray(p).reshape((-1,3))
 tone=np.broadcast_to(np.array(base).reshape(-1,1),(len(p),1))
 if hasattr(m,'segments'):
  m.segments.append((p,f,tone[:,0],skin))
  return
 nn=normals(p,f)
 m.add(p,f,tone,kind,skin,nn)
 if m.quality<2 or strands<=0:return
 r=m.rng
 area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)
 sel=r.choice(len(f),strands,p=area/area.sum())
 weights=r.dirichlet([1.,1.,1.],strands)
 def interp(v):return np.einsum('ijk,ij->ik',v[f[sel]],weights)
 root=interp(p)
 up=unit(interp(nn))
 live=(up[:,1]>-.888)&(root[:,1]>26.)
 if allow is not None:live&=allow(*root.T)
 root=root[live];up=up[live]
 count=len(up)
 shade=interp(tone)[live]
 if not count:return
 aim=direction(*root.T)+r.normal(0,.108,(count,3))
 edge=unit(np.cross(up,aim))
 along=unit(np.cross(edge,up))
 width=r.uniform(.138,.524,(count,1))*soft
 length=r.uniform(5.,14.,(count,1))*soft
 stem=root+up*.142
 tip=stem+length*(along+up*r.uniform(.134,.32,(count,1)))
 color=shade*r.uniform(.502,1.137,(count,1))
 pad=stem-edge*width
 v=np.stack([pad,stem+edge*width,tip],1)
 index=np.arange(3*count).reshape(-1,3)[:,::-1]
 if np.isscalar(skin):joints=skin
 else:
  # Use the closest vertex's primary pair. Interpolate the blend when
  # the parent pair agrees across a face, including an ear seam.
  joints=skin[f[sel,weights.argmax(1)]].copy()
  common=np.all(skin[f[sel],:2]==joints[:,None,:2],axis=(1,2))
  joints[common,2]=interp(skin)[common,2]
  joints=np.repeat(joints[live],3,axis=0)
 m.add(v,index,np.repeat(color,3,axis=0),HAIR,joints,np.repeat(up,3,axis=0))

def trunk(m):
 f,z,w,mid,h,c,t=rings(m,[
  (-229.,.42,331.,331.8),(-226.,19.,306.,352.),(-215.,36.,276.,370.),
  (-194.,48.,254.,390.),(-168.,56.,246.,398.),(-145.,58.,242.,400.),
  (-119.,56.,238.,398.),(-85.,54.,233.,393.),(-61.,54.5,225.,392.),
  (-21.,61.,209.,393.),(18.,66.,192.,399.),(61.,69.,180.,404.),
  (82.,68.3,178.,409.),(114.,66.,180.,411.),(132.,63.,184.,410.),
  (157.,58.,196.,404.),(180.,58.,217.,395.),(199.,45.,235.,381.),
  (212.,29.,258.,365.),(217.,16.,281.,350.),(219.,1.,317.,319.)],(21,36,69),(12,20,39))
 # Broad upper thorax, narrow breastbone and hollow flank
 x=c*w*(1.+.115*t-.059*t*t)
 y=mid+t*h
 x+=np.sign(x)*(3.*g((z+155.)/44.)*g((t-.49)/.28)-3.2*g((z+59.)/19.)*g((t+.04)/.51))
 y+=(1.-ss(175.,351.,y))*14.31*g((z-53.)/111.)
 y+=3.*g((x)/12.8)*ss(.64,1.,t)*ss(-225.,-176.,z)
 y-=2.*g(x/11.)*ss(.6,.97,-t)*ss(-111.,31.,z)
 p=np.column_stack([x,y,z])
 shade=(.711+.278*ss(182.,323.,y))*(1.-.193*g((abs(x)-54.)/14.)*(g((z-123.)/43.)+g((z+158.)/38.)))
 def aim(x,y,z):
  return np.column_stack([.19*np.sign(x),-.79+.726*ss(216.,401.,y)-.44*g((z+205.)/30.),-.87+.861*ss(146.,202.,z)])
 coat(m,BODY,p,f,shade,blend_at(z),6261,aim)
def neck(m):
 # Crescent of fur from the sternum to the back of the cheek.
 points=np.array([
 [257.,166.,28.,32.],[279.,161.,50.,59.],[303.,155.,64.,73.],
 [336.,156.,69.,88.],[361.,165.,72.,85.],[385.,178.,68.,79.],
 [412.,207.,63.,74.],[436.,224.,60.,66.],[458.,239.,51.,56.],
 [474.,253.,41.,39.],[481.,266.,27.,27.],[485.,264.,9.,9.]])
 r=m.q(10,18,36);n=m.q(10,18,38)
 a,y=np.meshgrid(np.arange(n)*tau/n,np.linspace(points[0,0],points[-1,0],r))
 base,w,deep=PchipInterpolator(points[:,0],points[:,1:])(y.ravel()).T
 # Forward-facing side of a ring goes toward the right as phase
 # increases. The last ring is the highest.
 x=w*np.sin(a.ravel())
 z=base+deep*np.cos(a.ravel())
 y=y.ravel()
 rows=outline(m,n,r)
 x*=1.+.046*np.sin(z*.097)*g((y-359.)/38.)
 y-=6.*g((x-41.)/23.)*g((y-352.)/32.)
 shade=.727+.242*ss(259.,382.,y)+.037*np.sin(69.*x)
 f=ss(268.,386.,y+.36*(z-146.))
 k=bones(CHEST,NECK,f)
 other=(y+.077*z)>432.
 k[other]=bones(NECK,HEAD,ss(423.,481.,y[other]+.1*z[other]))
 def aim(x,y,z):
  return np.column_stack([np.sign(x)*.214,-.974+.817*ss(266.,95.,z),-.697+.472*ss(139.,229.,z)])
 coat(m,RUFF,np.column_stack([x,y,z]),rows,shade,k,3198,aim,1.22)

def face(m):
 # With skin the 157 mm skull becomes ~181 mm long. A defined stop,
 # arched brow, full cheek, narrow jaw and a slightly sloping snout.
 f,z,w,mid,h,c,t=rings(m,[
  (196.,.35,441.,442.),(203.,29.,407.,475.),(217.,48.,393.,487.),
  (234.,55.,383.,497.),(249.,58.,380.,500.),(266.,59.,378.,500.),
  (278.,57.,377.,497.),(290.,51.,379.,491.),(301.,45.,382.,480.),
  (311.,40.,388.,468.),(318.,35.4,392.,454.),(325.,33.,393.,447.),
  (337.,32.,393.,442.),(355.,30.,392.,440.),(367.,26.,391.,439.),
  (377.,22.,394.,437.),(384.,15.,399.,432.),(387.,5.,411.,426.),
  (388.,.39,420.,422.)],(18,28,60),(14,22,44))
 x=w*c*(1.-.088*t-.117*t*t)
 y=mid+t*h
 # Width of the bridge, sculpted orbital hollow, orbital rim and jowl.
 x0=abs(x)
 side=np.sign(x)
 socket=g((z-306.)/15.)*g((y-448.)/12.3)
 x-=side*(4.61*socket+3.6*g((y-435.)/21.)*g((z-321)/10.))
 z-=4.11*socket*g((x0-34.)/13.)
 brow=g((z-302.)/16.2)*g((x0-33.)/13.)*ss(449.,469.,y)
 z+=4.93*brow;y+=3.65*brow
 x+=side*(4.56*g((y-418.)/18.1)*g((z-351.)/21.)+2.84*g((z-271.)/12.)*g((y-431.)/16.))
 z+=ss(360.,387.,z)*(1.7-3.*g(x/2.4))*g((y-404)/9.)
 y-=5.11*ss(310.,338.,z)*ss(420.,391.,y)
 y-=3.4*g((x0-15.)/8.8)*ss(329.,369.,z)*ss(424.,392.,y)
 t=ss(396.,468.,y)
 shade=.68+.323*t-.41*socket+.081*brow
 shade-=.18*g((y-479.)/19.)*g((z-245.)/25.)
 def aim(x,y,z):
  return np.column_stack([.52*np.sign(x),-.553+.763*ss(402.,478.,y),-.878+.081*np.cos(y*.21)])
 def ok(x,y,z):return (z<365.)&((np.hypot(y-447.,z-306.)>16.)|(abs(x)<14.))
 if hasattr(m,'segments'):
  coat(m,BODY,np.column_stack([x,y,z]),f,shade,HEAD,2594,aim,.442,ok)
  return
 details=m.q(0,1,2)
 # A moving underjaw, curved line of the lips and an inset tongue.
 shape=[(0.,407.,279.),(0.,392.,304.),(0.,384.,325.),(0.,382.,343.),(0.,381.,359.),(0.,385.,373.),(0.,388.,376.)]
 m.tube(shape,[21.,31.,28.,26.,23.,16.,6.],.73,BODY,JAW,m.q(7,13,23),True,.59)
 m.ellip((0.,389.,345.),(24.,9.,35.96),'3b2420',LIP,JAW,details)
 if details:m.ellip((0.,389.4,352.),(14.,3.17,18.),'a95056',LIP,JAW,details)
 for s in [-1,1]:
  line=[(s*a,b,e) for a,b,e in [(34.,399.,304.),(31.,394.,315.),(25.,389.,327.),(22.,387.4,342.),(19.,386.4,357.),(15.,387.,368.),(10.,389.,377.),(5.,392.,380.),(-.6,393.,381.)]]
  m.tube(line,[.21,1.54,2.13,2.46,2.72,2.83,2.571,2.19,1.32],'261916',LIP,HEAD,m.q(3,5,8))
 # Leather, nostrils and rim of the nose.
 o=arr(0.,424.,381.)
 m.ellip(o,(19.7,13.,11.),'2b2220',NOSE,HEAD,details+1,sx(.267))
 if not details:return
 m.ellip(o+arr(0.,-7.,3.7),(11.,8.,6.),'261d1b',NOSE,HEAD,details)
 m.tube([o+arr(0,2,11.12),o+arr(0,-8,9.1),o+arr(0,-18,6.99),o+arr(0,-24,6.)],[.57,.742,.66,.42],'1d1714',LIP,HEAD,5)
 for s in (-1,1):
  m.ellip(o+arr(10.3*s,.32,9.03),(5.48,3.68,1.67),'0b0807',LINING,HEAD,details,sy(.37*s)@sz(-s*.448))
  pts=[o+arr(s*(10.84+6.1*cos(a)),.187+4.82*sin(a)-1.7*cos(a),8.14-2.73*cos(a)) for a in np.linspace(-.4,pi*1.3,11)]
  m.tube(pts,np.linspace(.125,1.19,len(pts)),'332825',NOSE,HEAD,6)
  for j in range(3):
   for k in range(4):
    p=arr(s*(26.-j*.67-k*.61),400.+j*5.1-k*.15,338.+k*6.2+j*4.2)
    if details==2:
     m.ellip(p,(1.53,.98,1.24),'42251e',LIP,HEAD,0)
     length=31.+13.*sin(k*.67+j*2.71)
     h=arr(s*length,6.*j-6.,(k-1.8)*6.-3.)
     m.tube([p,p+h*.44+arr(0.,2.3,0.),p+h*.81,p+h+arr(0.,-4.,0.)],[.34,.254,.107,.02],'ab8e70',SKIN,HEAD,3)

def eyes(m,s):
 k=m.q(0,1,2)
 # Canine eyes look forward but open out towards the temples.
 out=unit(arr(.613*s,.124,.774))
 right=unit(np.cross(arr(0,1,0),out))
 up=unit(np.cross(out,right))
 axis=np.column_stack([right,up,out])
 pivot=arr(s*31.45,447.8,303.56)
 def pt(x,y,z):return pivot+axis@arr(x,y,z)
 m.ellip(pt(0.,.0,-1.92),(13.5,9.5,9.43),'301f17',LINING,HEAD,k,axis@sz(.145*s))
 m.ellip(pt(0.,0.,.0),(11.5,7.99,8.43),'180f0b',IRIS,HEAD,k+1,axis)
 if k>0:
  m.ellip(pt(-s*1.6,.0,6.55),(6.01,6.01,2.62),'734019',IRIS,HEAD,k,axis)
  m.ellip(pt(-s*1.72,.06,7.76),(4.76,4.94,1.79),'100d0b',IRIS,HEAD,k,axis)
  m.ellip(pt(-3.24,2.8,9.08),(1.423,1.014,.71),'fefcde',REFLECTION,HEAD,k,axis)
  m.ellip(pt(2.08,2.29,9.02),(.62,.52,.41),'bfdcdb',REFLECTION,HEAD,1,axis)
 # Skin of upper eyelid slides down on a separate pivot.
 span=m.q(6,12,19)
 for high in [False,True]:
  n=span
  t=np.linspace(.0,pi,span)
  sy0=1. if high else -1.
  v=[]
  lid=side_bone(s,L_BLINK) if high else HEAD
  for line in range(4):
   for a in t:
    x=(11.39+line*1.56)*cos(a)
    y=sy0*[5.67,7.24,10.1,16.36][line]*sin(a)+1.48*s*cos(a)
    z=1.37+sin(a)**.778*[5.32,5.3,3.44,-3.6][line]-1.97*line*abs(cos(a))**2.11
    v.append(pt(x,y,z))
  ff=grid(n,4,high,False)
  v=np.array(v)
  c=[.537,.54,.675,.837] if high else [.48,.511,.721,.886]
  skin=bones(HEAD,lid,np.repeat([1.,.96,.63,.0],span))
  m.add(v,ff,np.repeat(c,n)[:,None],BODY,skin)
  if k:m.tube(v[:span],.77+np.sin(t)**.67*.71,'241710',LINING,lid,m.q(3,5,8),True)
 if k==2:
  for j in range(4):
   a=1.2+j*.343
   pt0=pt(14.3*cos(a),12.*sin(a),.191)
   delta=arr(12.3*s,18.-j*.9,8.6)
   m.tube([pt0,pt0+.511*delta,pt0+delta],[.244,.133,.026],'c8ac88',SKIN,HEAD,3)

def ear(m,s):
 n=m.q(10,21,41)
 # A rolled, hair-lined cup with a broad lower ear and thin pointed tip.
 r=[.001,.73,1.] if not m.quality else [.001,.35,.6,.75,.86,.95,1.]
 a,d=np.meshgrid(np.arange(n)*tau/n,r)
 t=d*np.sin(a);w=d*np.cos(a)
 # Project a gently tapered ellipse into a triangular cone.
 dy=t*.5+.5
 x=39.2+23.1*dy**1.6+w*(28.6-16.87*t-2.37*t*t)
 y=468.+86.*dy+4.86*w-4.61*w*w
 z=261.-20.*dy-3.7*w-6.*t*t-13.*w
 edge=5.1*(1.-ss(.84,1.,d))
 front=z-(1.-d*d)*23.+1.81*np.sin(8.*w)*ss(.65,.22,d)+edge
 back=z-(1.-d*d)*35.-edge-8.3*g((d-.61)/.21)
 face=grid(n,len(r),s>0,True)
 pivot=side_bone(s,L_EAR)
 skin=bones(HEAD,pivot,ss(470.,492.,y.ravel()))
 p=np.stack([s*x,y,front],2).reshape(-1,3)
 c0=col('634034')+(col('c38977')-col('634034'))*(.5+.48*t).reshape(-1,1)
 c0*=.842+.165*d.reshape(-1,1)
 c0*=1.-.534*g((d-.75)/.112).reshape(-1,1)
 tone=np.where(d.ravel()[:,None]<.71,c0,col('5b3926')*(.609+.181*d.reshape(-1,1)))
 m.add(p,face,tone,SKIN,skin)
 v=np.stack([s*x,y,back],2).reshape(-1,3)
 def tilt(x,y,z):return np.column_stack([np.sign(x)*.34,.89+0.*x,-.47+.0*z])
 coat(m,BODY,v,face[:,::-1],(.613+.351*ss(464.,530.,y)).ravel(),skin,326,tilt,.476)
 rim=p[-n:]
 row=np.vstack([rim,rim[0]])
 m.tube(row,np.maximum(.57,2.48-ss(483.,566.,row[:,1])*2.2),.712,BODY,pivot,m.q(3,5,8))
 if m.quality:
  fold=p[n*(len(r)-4):n*(len(r)-3)]
  h=fold[int(n*.48):]
  m.tube(h,np.linspace(1.,3.1,len(h)),'89604d',SKIN,pivot,m.q(3,5,8))
 if m.quality==2:
  rng=m.rng
  hairs=[]
  for i in range(157):
   j=rng.integers(n)
   stem=mix(p[5*n+j],p[4*n+j],rng.uniform(.1,.94))
   if stem[1]>550.:continue
   tip=stem+arr(-s*cos(tau*j/n)*rng.uniform(3.7,9.99),4.11-4.82*sin(tau*j/n),rng.uniform(-.88,3.32))
   flank=arr(.255,0.,-.017)
   hairs+=[stem+flank,stem-flank,tip]
  hv=np.array(hairs);f=np.arange(len(hv)).reshape((-1,3))
  m.add(hv,f,'ae8970',SKIN,pivot,two=True)

def leg(m,s,fore):
 # Joint centres correspond to the IK model in allqu_pose.gd.
 # Vary the fore-aft section depth through stifle, carpus and heel.
 if fore:
  key=FRONT+int(s>0)*4
  points=[
   (9.,51.,154.,4.1,11.),(17.,51.,149.,14.,22.),(25.,51.,146.,17.,23.),
   (36.,51.,141.,14.,18.),(56.,51.,137.,11.7,13.),(73.,50.,134.,12.5,15.4),
   (84.,51.,132.,11.4,13.6),(99.,51.,131.,11.6,14.2),
   (133.,51.,128.,13.65,18.1),(154.,51.,123.,15.21,21.82),
   (181.,53.,116.,19.,25.),(201.,55.,107.,21.31,26.87),
   (218.,54.,115.,22.91,32.84),(238.,53.,128.,24.4,38.23),
   (266.,50.,140.,28.,42.),(293.,48.,148.,30.5,46.),
   (314.,47.,145.,32.86,43.),(338.,43.,134.,32.3,44.),
   (362.,40.,118.,30.,43.),(383.,37.,115.,19.,29.),(397.,35.,113.,3.,6.)]
  levels=[22.,70.,200.,302.]
  bx,bz=51.,150.
 else:
  key=BACK+int(s>0)*4
  points=[
   (8.,54.,-173.,4.,13.),(20.,54.,-181.,16.,21.),(33.,54.,-181.,14.,17.),
   (57.,55.,-186.,12.,15.),(84.,55.,-190.,12.,15.),
   (100.,55.,-193.,14.6,19.),(114.,55.,-187.,14.5,24.5),
   (132.,55.,-163.,16.2,31.),(158.,54.,-143.,20.,39.),
   (182.,54.,-126.,24.,41.),(198.,53.,-117.,25.,48.),
   (213.,53.,-117.,26.,55.),(239.,50.,-135.,31.,65.),
   (268.,48.,-150.,35.,69.),(301.,46.,-158.,37.5,66.),
   (319.,46.,-164.,37.,61.),(349.,44.,-160.,31.,57.),
   (376.,41.,-155.,23.,44.),(390.,38.,-151.,6.,11.)]
  levels=[22.,104.,202.,309.]
  bx,bz=54.,-177.
 d=np.asarray(points)
 n=m.q(7,12,20)
 rows=m.q(13,20,39)
 t,y=np.meshgrid(tau*np.arange(n)/n,np.linspace(d[0,0],d[-1,0],rows))
 mid,z0,w,a=PchipInterpolator(d[:,0],d[:,1:])(y.ravel()).T
 y=y.ravel()
 x=s*mid+w*np.sin(t.ravel())
 x*=1.-.091*ss(248.,337.,y)
 z=z0+a*np.cos(t.ravel())
 f=outline(m,n,rows)
 chest=CHEST if fore else RUMP
 _,wrist,knee,hip=levels
 j=bones(key+3,key+2,ss(14.,41.,y))
 for a0,b0,h,l,r in [(key+2,key+1,wrist,22.,19.),(key+1,key,knee,39.,36.),(key,chest,hip,51.,82.)]:
  sel=y>=h-l
  j[sel]=bones(a0,b0,ss(h-l,h+r,y[sel]))
 shade=(.726+.256*ss(5.,65.,y))*(1.-.273*ss(25.,57.,54.-abs(x))*ss(140.,236.,y))
 def aim(x,y,z):return np.column_stack([np.sign(x)*.14,-.98+.0*y,-.46-.29*ss(174.,296.,y)])
 if hasattr(m,'segments'):
  coat(m,BODY,np.column_stack([x,y,z]),f,shade,j,911 if not fore else 695,aim,.606 if fore else .856)
  return
 toes(m,s*bx,bz,key+3,s,fore)

def toes(m,x,z,j,s,fore):
 width=1. if fore else .916
 k=m.q(0,1,2)
 m.ellip((x,15.7,z+4.),(21.3*width,15.21,28.7),.85,BODY,j,k)
 if k==0:return
 m.ellip((x,6.8,z-6.),(15.51,6.6,14.17),'3a2c29',PAW,j,1)
 for f in [-1.5,-.5,.5,1.5]:
  xx=x+f*width*10.46
  zz=z+23.5-f*f*2.55
  axis=sy(.143*f)@sx(.208)
  m.ellip((xx,11.9,zz),(7.41*width,11.357,17.45),.815,BODY,j,k-1,axis)
  if k<2:continue
  m.ellip((xx,4.7,zz+3.71),(5.97,4.5,9.41),'44342e',PAW,j,0,sy(.175*f))
  m.tube([[xx+1.37*f,14.,zz+11.7],[xx+1.78*f,12.3,zz+16.],[xx+1.91*f,8.1,zz+18.],[xx+2.18*f,4.61,zz+19.46]],[2.7,2.31,1.39,.24],'7e5d43',NAIL,j,6,True)
 if fore:
  m.ellip((x-12.*s,39.,z-19.),(3.82,6.41,4.27),'825640',PAW,j-1,1)
  if k==2:m.tube([(x-13.*s,39.,z-19.),(x-15.*s,35.,z-18.),(x-15.*s,31.,z-17.)],[2.2,1.67,.35],'755342',NAIL,j-1,5)

def tail(m):
 # Seven articulated links. Render the long underside fur as a flange.
 path=np.array([[0.,351.,-200.],[0.,350.,-251.],[0.,322.,-295.],[0.,279.,-327.],[0.,227.,-347.],[0.,177.,-354.],[0.,134.,-367.],[0.,111.,-388.]])
 r=m.q(9,16,32);n=m.q(6,11,18)
 t=np.linspace(0.,7.,r)
 axis=PchipInterpolator(np.arange(8),path)(t)
 direction=unit(np.gradient(axis,axis=0))
 out=arr(1,0,0)
 across=np.cross(direction,out)
 radius=PchipInterpolator(np.arange(8),[25.4,23.34,24.16,25.4,26.91,25.,17.74,.32])(t)
 a=np.arange(n)*tau/n
 fan=out[None,None,:]*np.cos(a)[None,:,None]+across[:,None,:]*np.sin(a)[None,:,None]*(1.287+.284*np.sin(a)[None,:,None])
 p=axis[:,None,:]+fan*radius[:,None,None]
 j=np.minimum(np.floor(t),6).astype(int)
 w=np.maximum(0.,BRUSH+j-1)
 joins=wf(np.where(j==0,RUMP,w),BRUSH+j,ss(0.,.915,t-j))
 def aim(x,y,z):return np.column_stack([np.sign(x)*.12,-.41-.47*ss(342.,205.,y),-.8+.27*ss(359.,172.,y)])
 f=outline(m,n,r)
 shade=.907-.094*np.tile(np.sin(a),r)
 coat(m,BODY,p,f,shade,np.repeat(joins,n,axis=0),1757,aim,1.18)

def build():
 from dog_skin import sculpt
 bank=atlas('allqu')
 mass=Model(2)
 mass.segments=[]
 trunk(mass);neck(mass);face(mass)
 for s in [-1,1]:
  for fore in [True,False]:leg(mass,s,fore)
 bodies=sculpt(mass.segments)
 def direction(x,y,z):
  down=1.-ss(144.,314.,y)
  fore=ss(79.,213.,z)*(1.-ss(347.,445.,y))
  return np.column_stack([np.sign(x)*.247,-.514+.469*ss(224.,388.,y)-.554*fore-.317*down,-.81+.617*fore+.47*down])
 def valid(x,y,z):
  return (z<320.)&((np.hypot(y-447.,z-306.)>23.)|(abs(x)<11.))&(z<290.+(474.-y)*1.6+71.)

 for quality in range(3):
  m=Model(quality)
  m.rng=np.random.default_rng(77603)
  coat(m,BODY,*bodies[quality],14228,direction,.845,valid)
  face(m);tail(m)
  for s in [-1,1]:
   eyes(m,s);ear(m,s)
   leg(m,s,True);leg(m,s,False)
  v,f=m.mesh()
  v[:,:3]*=.001
  assert np.isfinite(v).all() and np.min(v[:,1])>-.004
  assert (v[:,8]%32>=0).all() and v[:,8].max()<=1023.
  print(quality,len(v),'vertices',len(f),'triangles',v[:,:3].min(0),v[:,:3].max(0),flush=True)
  bank.add('dog'+str(quality),encode_mesh(FAUNA,v,f.ravel()))
 bank.finish({'version':1})
if __name__=='__main__':build()

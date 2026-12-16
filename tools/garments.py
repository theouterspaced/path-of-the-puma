"""Uncut woven clothing draped on the skeleton. Units are metres.

The silhouette, limited colours, two small garments, and modes of fastening
follow Phipps, Garments and Identity (2004), especially pp.18–21. Early
colonial descriptions and surviving late-Inka pieces give useful analogies
but do not fix a particular court's dress or the appearance of a person.
"""
from actor_mesh import *
BODY,SPINE,CHEST,HEAD,ARM=range(5)
SKIN,HAIR,CLOTH,TRIM,CAPE,PATTERN,THREAD,JEWEL,LEATHER=range(1,10)
TUNIC,DRESS,MANTLE,YACOLLA,BELT,POUCH,CARRY,BAND=range(28,36)
SECTIONS=np.array([.168,.262,.456,.538,.684,.807,.90])

def cloth(m,points,colors,ink,weights,u,v,flip=False,closed=False,lined=False):
 # A regular patch with its own warp and weft directions. Smooth the
 # unrolled back seam only where it represents a continuous material.
 n0,n1=points.shape[:2]
 f=grid(n1,n0,flip)
 flat=points.reshape(-1,3)
 n=normals(flat,f).reshape(points.shape)
 if closed:n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
 if np.ndim(weights)>1:weights=np.broadcast_to(weights,points.shape).reshape(-1,3)
 if np.ndim(colors)==2:colors=np.repeat(np.broadcast_to(colors,(n0,n1)).reshape(-1,1),3,1)
 uv=np.stack(np.broadcast_arrays(u,v),2).reshape(-1,2)
 m.add(flat,f,colors,ink,weights,n.reshape(-1,3),uv,two=lined)
def skin(y,x):
 # Dedicated animated sections round both thighs. The outer corners at
 # the top of the arm openings fold with the moving upper arm.
 t=np.interp(y,SECTIONS,np.arange(len(SECTIONS)))
 i=np.minimum(5,np.floor(t))
 thigh=wf(i+20,i+21,t-i)
 trunk=wf(np.where(y<1.019,BODY,SPINE),np.where(y<1.019,SPINE,CHEST),
     np.where(y<1.019,ss(.862,1.019,y),ss(1.017,1.247,y)))
 cap=wf(CHEST,np.where(x>0,ARM+1,ARM),ss(.126,.239,abs(x))*.529)
 return np.where((y<=.8999)[:,:,None],thigh,np.where((y<1.245)[:,:,None],trunk,cap))
def dress(m,female,version):
 # A broad rectangular tunic, folded down the shoulders. The preceding
 # measurements are of the cloth at rest, not of a fitted cut.
 if not female:
  hem=.524
  profile=[
   (.524,.201,.167,.016),(.682,.197,.159,.003),(.807,.191,.153,.0),
   (.9,.18,.147,-.001),(1.008,.184,.139,-.005),(1.12,.19,.145,-.005),
   (1.223,.204,.152,.0),(1.286,.242,.142,.0),(1.335,.241,.116,.0),
   (1.362,.215,.097,.0),(1.388,.18,.086,.003),(1.405,.111,.072,.006),(1.41,.047,.043,.011)]
 else:
  hem=.147
  profile=[
   (.147,.222,.197,-.013),(.262,.224,.195,-.004),(.456,.22,.172,.006),
   (.538,.215,.164,.011),(.684,.206,.152,.002),(.807,.192,.138,-.003),
   (.9,.185,.13,-.005),(.95,.161,.122,-.006),(1.004,.158,.119,-.005),(1.041,.165,.126,-.005),
   (1.103,.18,.132,-.004),(1.213,.188,.143,.006),(1.295,.199,.141,.004),
   (1.332,.213,.112,.0),(1.375,.172,.09,.0),(1.394,.123,.079,.003),(1.402,.045,.041,.007)]
  if version==3:
   profile[-5:]=[(1.213,.193,.143,.006),(1.295,.229,.142,.005),(1.332,.233,.115,.0),
      (1.365,.191,.102,.001),(1.387,.146,.086,.003),(1.397,.09,.074,.006),(1.403,.044,.044,.007)]
 def form(seg,profile,factor=1.):
  sec=np.array(profile)
  vshape=sec[:,0]
  a=np.linspace(-pi,pi,seg+1)[None,:]
  y=vshape[:,None]*np.ones_like(a)
  # Varied pleats with narrow returns. Long folds fan out below the belt.
  t=a+.038*np.sin(8.*y+2.*a)+.134*(1.-y)*np.cos(a*3.5)
  pressure=ss(.892,.948,y)*(1.-ss(.991,1.072,y)) if female else .0
  wr=(.0067*np.sin(t*9.-y*.9)+.0064*np.cos(t*14.+y*1.32)+.0045*np.cos(t*6.-y*2.2))
  wr+=.0038*np.sin(24.*t+2.*y)*ss(.67,1.,y)
  wr+=.0031*np.sin(38.*y+2.45*np.sin(4.*a))*ss(.81,1.273,y)
  wr*=ss(1.427,1.347,y)*(1.-pressure*.864)*factor
  side=abs(np.sin(a))
  ca=np.cos(a)
  sa=np.sin(a)
  # Softly turned corners, with the broadest fold at the arm opening.
  power=.876-.209*ss(1.175,1.321,y)
  x=(sec[:,1:2]+wr)*np.sign(sa)*abs(sa)**power
  z=(sec[:,2:3]+wr)*np.sign(ca)*abs(ca)**power+sec[:,3:4]
  if female:
   join=ss(.019,.0,abs(a-.47))*ss(.94,.798,y)
   z+=.011*join
   if version==3:
    # Gather the front and back edges over the shoulders.
    toward=ss(.074,.017,abs(abs(x)-.125))*ss(1.198,1.349,y)
    fans=np.sin(161.*abs(x)+16.*y+.67)*toward
    z+=.0052*fans*ca
    y+=.004*fans-.009*ss(.076,.018,abs(x))*ss(1.332,1.41,y)*ss(.034,.073,z)
    y-=.018*ss(1.286,1.358,y)*ss(.182,.233,abs(x))
    wr+=.008*fans
  else:
   # Shallow recess to suggest the two woven edges at the neck.
   z-=.008*ss(.092,.02,abs(a))*ss(1.17,1.275,y)
   y-=.018*ss(1.292,1.37,y)*ss(.184,.245,abs(x))
  y+=.0084*np.sin(a*3.+.55)*ss(.806,hem,y)+.006*np.sin(7.*a)*ss(.847,hem,y)
  fac=(.945+.036*np.cos(t*6.+y)+.018*np.cos(3.*a)+.049*wr/.014)
  fac*=1.-.14*ss(.397,.107,y)
  fac*=1.-.122*ss(1.346,1.411,y)
  fac*=1.-.09*ss(.856,1.,side)*ss(1.344,1.226,y)
  if female:fac*=1.-.1*ss(.824,.939,y)*ss(1.134,.99,y)
  return np.stack([x,y,z],2),fac,skin(y,x),(a+pi)/tau,(vshape[:,None]-vshape[0])/(vshape[-1]-vshape[0])
 seg=m.q(10,20,48)
 if m.quality==2:
  # Extra rows across broad panels catch low grazing light.
  r=np.asarray(profile)
  y0=np.sort(np.r_[r[:,0],(r[1:,0]+r[:-1,0])*.5])
  profile=np.column_stack([np.interp(y0,r[:,0],row) for row in r.T])
 p,c,w,u,v=form(seg,profile)
 cloth(m,p,c,DRESS if female else TUNIC,w,u,v,closed=True,lined=m.quality==2)
 if m.quality:
  fringe=p[0].copy()
  fringe[:,1]+=.002;fringe[:,0]*=1.005;fringe[:,2]*=1.005
  # Rounded lower selvedge at the free edge of the cloth.
  m.tube(fringe,.0024,.73,THREAD,w[0],4)
 if female:
  # Chumpi, woven separately, gathered over the acsu.
  heights=np.array([.919,.931,.966,1.004,1.013])
  clothband=np.column_stack([heights,[.183,.18,.169,.167,.169],[.14,.138,.132,.129,.131],[-.006]*len(heights)])
  bp,bc,bw,bu,bv=form(seg,clothband,.26)
  cloth(m,bp,bc,BELT,bw,bu,bv,closed=True)
  if m.quality:
   for j in [0,-1]:m.tube(bp[j],.0029,.94,TRIM,bw[j],4)
   if m.quality==2:
    # One folded edge of the wrap lies in front of the other.
    j=seg//2+4
    upper=np.argmax(p[:,j,1]>.93)+1
    join=p[:upper,j].copy()
    join[:,0]*=1.007;join[:,2]*=1.006
    m.tube(join,.0021,.746,THREAD,w[:upper,j],4)
 if (female and version!=3) or version==1:mantle(m,female,version)
def mantle(m,female,version):
 # A rectangle wraps from one corner at the breast, across the back,
 # to the other corner. Its two edges overlap at the fastening.
 # Smooth drape from the neck, over the crest of each shoulder and
 # down to the chest, upper arms and back. Keep the edges in strict
 # front-to-rear order, even where cloth gathers by the pin.
 from scipy.interpolate import PchipInterpolator
 seg=m.q(14,28,60)
 d=np.linspace(.0,1.,m.q(7,10,19))
 u=np.linspace(.0,1.,seg+1)
 # Seven contour lines. First and last columns meet at the neck.
 raw=np.asarray([
  [(0,1419,64),(29,1422,61),(47,1424,46),(63,1428,29),(70,1430,1),(68,1433,-23),(54,1435,-43),(31,1436,-57),(0,1436,-59)],
  [(-3,1401,102),(46,1403,100),(83,1409,91),(119,1412,69),(157,1411,4),(127,1414,-62),(99,1418,-84),(55,1421,-92),(0,1423,-97)],
  [(-6,1379,134),(55,1382,130),(119,1384,121),(172,1386,91),(226,1382,4),(191,1386,-92),(132,1389,-119),(71,1393,-129),(0,1394,-132)],
  [(-10,1353,159),(55,1353,158),(141,1346,145),(208,1344,119),(277,1341,5),(239,1343,-109),(158,1345,-149),(96,1343,-161),(0,1345,-163)],
  [(-13,1314,181),(70,1317,175),(159,1306,161),(247,1304,132),(293,1300,7),(258,1299,-122),(175,1298,-167),(100,1292,-181),(0,1294,-178)],
  [(-17,1281,193),(72,1274,188),(159,1263,174),(249,1246,142),(302,1228,6),(265,1179,-136),(188,1136,-171),(108,1115,-186),(0,1112,-188)],
  [(-32,1235,187),(65,1224,182),(168,1204,167),(247,1183,147),(316,1142,11),(276,1029,-141),(191,945,-174),(111,891,-186),(0,864,-191)]],float)*.001
 # An edge curves a few centimetres further on the shorter side.
 if female and version==1:raw[-1,5:,1]-=[.035,.072,.082,.105]
 if not female:raw[-1,4:,1]-=[.042,.055,.071,.112,.117]
 a=1.-abs(2.*u-1.)
 side=np.where(u<.5,1.,-1.)
 p0=PchipInterpolator(np.linspace(.0,1.,9),raw,axis=1)(a)
 p=PchipInterpolator([.0,.173,.271,.391,.515,.754,1.],p0,axis=0)(d)
 p[:,:,0]*=side
 s=u[None,:]
 t=d[:,None]
 front=ss(.4,.0,a)
 ang=tau*s
 back=ss(.42,.838,a)
 if not female:
  # One end of the yacolla is hitched higher at the fastening.
  lifted=ss(-.05,-1.,np.sin(ang))
  p[:,:,1]+=.092*lifted*ss(.47,1.,t)
  p[:,:,2]-=.01*back*ss(.701,1.,t)
 # Flutes first form towards the edges. The central fold carries the
 # head of the pin and partly covers the two gathered corners.
 ribs=np.sin(13.*ang-2.4*t+.71*np.sin(5.*ang))+.62*np.sin(9.*ang-1.9*t)+.371*np.cos(22.*ang+t*4.35)
 amp=ss(.08,.793,t)
 crease=amp*ribs*.009
 x=p[:,:,0]+crease*np.sin(ang)
 z=p[:,:,2]+crease*np.cos(ang)
 h=p[:,:,1]+.0051*np.cos(8.*ang+1.422)*amp
 z+=.0067*ss(.851,.97,s)*ss(.0,.492,t)
 h-=.0073*ss(.882,.98,s)
 p=np.stack([x,h,z],2)
 follow=ss(.141,.296,abs(x))*(.34+.539*ss(1.328,1.146,h))*(1.-.961*back)
 w=wf(CHEST,np.where(x>=0,ARM+1,ARM),follow)
 brightness=.913+.048*ribs*amp+.025*np.cos(11.*t+3.*np.cos(ang))-.169*ss(.197,.0,t)-.047*ss(.84,1.,t)
 cloth(m,p,brightness,MANTLE if female else YACOLLA,w,s,1.-t,True,False,m.quality>=1)
 if m.quality:
  m.tube(p[-1],.0024,.923,TRIM,w[-1],4)
  if m.quality>1:
   for j in (0,-1):m.tube(p[:,j],.0025,.867,TRIM,w[:,j],4)
   m.tube(p[0],.0038,.775,TRIM,w[0],5)
 if female:
  # Short ttipqui and head, across the overlapping corners.
  q=arr(.022,1.272,.205)
  m.ellip(q,(.0187,.0182,.0041),.923,JEWEL,CHEST,m.q(0,1,2))
  if m.quality:
   m.ellip(q+[.0,.0,.003],[.012,.012,.0036],.769,JEWEL,CHEST,1)
   m.ellip(q+[.0,.0,.0061],[.0054,.0054,.0029],.99,JEWEL,CHEST,1)
   m.tube([q-[.0,.0,.002],q+[-.033,-.005,.002],q+[-.061,-.008,-.013],q+[-.078,-.01,-.014]],[.003,.0026,.0024,.00056],.917,JEWEL,CHEST,5)
 else:
  # Men's yacolla is tied in a knot in place of a pin.
  q=arr(.001,1.278,.198)
  m.ellip(q,[.041,.036,.027],.868,CAPE,CHEST,m.q(0,1,2))
  if m.quality:
   for i in (-1,1):
    m.tube([[.057*i,1.312,.165],[.022*i,1.296,.209],[.0,1.279,.224],[-.017*i,1.251,.209],[-.041*i,1.209,.189]], [.014,.023,.018,.016,.009],.885,CAPE,CHEST,6,True,.641)

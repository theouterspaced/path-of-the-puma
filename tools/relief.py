"""Elevation, terraces and water grades. Use smooth cuts to preserve the hills
between plateau sites. The terrain meshes and physics sample the same array."""
from meshpack import *
from plan import *
import dem
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
import shapely
import scipy.ndimage as ndi
from PIL import Image,ImageDraw
from functools import lru_cache
from pathlib import Path
def ss(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3-2*t)
def layout(s):
 return np.meshgrid(np.arange(s[1].start-RANGE,s[1].stop-RANGE,dtype='f'),np.arange(s[0].start-RANGE,s[0].stop-RANGE,dtype='f'))
def rect(x0,z0,x1,z1,pad=1):
 k=lambda a:max(0,min(NE,a+RANGE))
 return np.s_[k(floor(z0-pad)):k(ceil(z1+pad)+1),k(floor(x0-pad)):k(ceil(x1+pad)+1)]
def patch(poly,margin=4):
 shape=poly if hasattr(poly,'bounds') else Polygon(poly)
 s=rect(*shape.bounds,margin+1)
 x,z=layout(s)
 # Signed distance at every vertex in the local footprint
 d=shapely.distance(shapely.points(x,z),shape).astype('f')
 return s,x,z,d
def segment(a,b,width):
 s=rect(min(a.real,b.real),min(a.imag,b.imag),max(a.real,b.real),max(a.imag,b.imag),width+1)
 x,z=layout(s)
 h=U(b-a)
 l=max(abs(b-a),1e-5)
 t=np.clip(((x-a.real)*h.real+(z-a.imag)*h.imag)/l,0,1)
 d=np.hypot((x-a.real)-t*(b-a).real,(z-a.imag)-t*(b-a).imag)
 return s,x,z,d,t
def noise(seed,m,n=NE):
 rng=np.random.default_rng(seed)
 a=rng.normal(0,1,(m,m)).astype('f')
 # Keep the phase and pitch of the central elevations and materials
 # independent of the additional row of sectors around the core.
 if n==NE:
  size=2689
  layer=ndi.zoom(a,size/m,order=3,mode='reflect')
  return np.pad(layer,(NE-size)//2,mode='reflect')
 return ndi.zoom(a,n/m,order=3,mode='reflect')
def sample_terrain(a,p):
 x=p.real+RANGE;z=p.imag+RANGE
 i=int(x);j=int(z)
 if i<0 or j<0 or i>=NE-1 or j>=NE-1:return float(a[max(0,min(NE-1,j)),max(0,min(NE-1,i))])
 s=x-i;t=z-j
 return float((1-t)*((1-s)*a[j,i]+s*a[j,i+1])+t*((1-s)*a[j+1,i]+s*a[j+1,i+1]))
def wet(station,t):
 return station[2]-t
def river_at(r,z):
 for a,b in zip(r,r[1:]):
  if z<=b[1]:
   f=(z-a[1])/(b[1]-a[1])
   return complex(mix(a[0],b[0],f),z),mix(a[2],b[2],f),mix(a[3],b[3],f),U(pt(b[:2])-pt(a[:2]))
 return complex(*r[-1][:2]),r[-1][2],r[-1][3],U(pt(r[-1][:2])-pt(r[-2][:2]))
def deck(rid,z,width):
 # The deck rests above the *upstream* top course. Taking its elevation
 # at the centre line can leave higher masonry piercing half the planks.
 # Follow the direction of the water even where the channel bends.
 profile=RIVERS[rid]
 p,h,w,u=river_at(profile,z)
 top=h
 for sign in (-1.,1.):
  t=p+u*sign*(width*.5+.372)
  top=max(top,river_at(profile,t.imag)[1])
 return top+.241
def grade(g,s,t,a):
 g[s]=g[s]+a*(t-g[s])
# Measured overall alignment from modern topography, individual corners
# reconstructed across the surviving span. The north wall faces Chukipampa.
ZIG_X=np.array([-547,-534,-526,-519,-510,-501,-491,-480,-470,-456,-447,-438,-429,-422,-411,-400,-390,-380,-367,-354,-345,-337,-323,-312,-300,-291,-282,-272,-261,-251,-239,-230,-221,-212,-202,-191,-181,-172,-162],dtype='f')
ZIG_Z=np.array([-887,-896,-889,-898,-888,-895,-885,-892,-882,-887,-878,-885,-875,-880,-871,-877,-867,-874,-865,-870,-862,-870,-863,-874,-866,-878,-869,-879,-869,-877,-868,-874,-864,-872,-862,-870,-865,-873,-861],dtype='f')
def terrace_zig(x):
 return np.interp(x,ZIG_X,ZIG_Z)
def hill_base(x):
 return 172.3+.004*(-x-360)
def hill_levels(x):
 # The conjectural west and east work fronts are nearer the ground. The core
 # shows substantial foundations. Many upper stretches are cut earth alone.
 done=ss(-536,-470,x)*ss(-164,-251,x)
 lower=2.4+4.25*done
 middle=1.56+2.38*done
 high=1.23+1.92*done
 return lower,middle,high
def plaza_y(x,z):
 return .73-(z-65)*.0097+(x+39)*.004
def qollqa_terrain(g,restore=False):
 s,X,Z,D=patch(BLOCKS['qollqa'],79.)
 a=X-Q_START.real;b=Z-Q_START.imag
 S=a*Q_AXIS.real+b*Q_AXIS.imag
 T=a*Q_AXIS.imag-b*Q_AXIS.real
 # Allow ramps outside both ends of the terrace. Ease the sharp slope on
 # the west but keep the characteristic gully leading down to the Saphi.
 flank=1.-ss(-1.,5.62,np.maximum(-S,S-112.))
 ground=Q_GROUND-.238*np.maximum(0.,-T-16.)
 cut=Q_GROUND+np.interp(T,[-79,-36,-17,-8,5,35,55,75,96,124,144,200],
                         [-17.,-5.7,-2.18,-.63,3.28,10.27,13.18,16.13,21.07,26.43,31.85,49.])
 for level,rise in Q_STAGES:
  if level>120.:
   # The very top riser only spans the upper western end of the plot.
   near=ss(36.93,30.817,S)
   ground+=rise*mix(ss(level-6.4,level+8.61,T),ss(level+1.19,level+2.441,T),near)
  else:
   ground+=rise*ss(level+1.19,level+2.441,T)
 y=mix(cut,ground,flank)
 # West edge of the valley needs the widest transition.
 grade(g,s,y,1.-ss(.0,1.79,D) if restore else 1.-ss(6.,46.+21.*ss(23.,-32.,S),D))

def eastern_profiles(g,side):
 # Grade the slope below Pumakurku, before fitting the actual revetments.
 # Rebuilt at street scale to remove the radar imprint of modern roofs.
 line=list(map(pt,E_LANE));n=len(line)
 dh=[54.97,29.02,15.44,5.79,1.86,-.43,-4.68,-6.68,-8.39,-11.24]
 width=[abs(p-pt(b)) for p,b in zip(line,E_BANK)]
 deep=[abs(p-pt(b)) for p,b in zip(line,E_HER[:7])]+[77.,69.,60.]
 s,X,Z,D=patch([*E_LANE,*E_HER[::-1]],129)
 nearest=np.full(X.shape,1.e6,dtype='f')
 along=X*0.;beyond=X*0.
 for j,(a,b) in enumerate(zip(line,line[1:])):
  u=U(b-a);l=abs(b-a)
  dx=X-a.real;dz=Z-a.imag
  lead=dx*u.real+dz*u.imag
  t=np.clip(lead,.0,l)
  d=(dx-t*u.real)**2+(dz-t*u.imag)**2
  w=d<nearest;nearest[w]=d[w]
  beyond[w]=(dx*u.imag-dz*u.real)[w]
  if j==0:t=np.minimum(l,lead)
  if j==n-2:t=np.maximum(.0,lead)
  along[w]=E_DIST[j]+t[w]
 def interp(values):return np.interp(along,E_DIST,values)
 lane=interp(E_LEV)
 up=interp(dh)
 hill=interp(deep)
 upper=lane+(up-lane)*np.clip(-beyond/hill,0.,1.32)
 edge=interp(width)
 rim=upper+(interp(E_BASE)-upper)*ss(edge-10.14,edge-.72,beyond)
 surge=1.-ss(317.,460.,along)
 local=ss(-36.,-5.,along)*(1.-ss(E_DIST[-1]-26.,E_DIST[-1]+12.,along))
 local*=ss(2.34,6.33,side[s])
 local*=1.-ss(edge+1.65,edge+9.72,beyond)
 local*=ss(-hill-53.*surge,-hill+22.*(1.-surge),beyond)
 grade(g,s,rim,local)

def make():
 channel_layout(False)
 demdata=dem.demread()
 coords=np.arange(-RANGE,RANGE+1,dtype='f')
 # resample only the local DEM subset with cubic interpolation
 x,z=np.meshgrid(coords,coords)
 yi=np.array([(-13-dem.LAT+z/dem.z_m)*3600,(dem.LON+73+x/dem.x_m)*3600])
 a=tuple(int(np.min(k))-5 for k in yi);b=tuple(int(np.max(k))+6 for k in yi)
 crop=demdata[a[0]:b[0],a[1]:b[1]]
 y=ndi.map_coordinates(crop,yi-np.array(a)[:,None,None],order=3).astype('f')-3405.
 # Register the inner raster to the same sample window as the original
 # city measurements. A cubic spline can change where it meets a new edge.
 inner=np.s_[RANGE-1344:RANGE+1345,RANGE-1344:RANGE+1345]
 core=yi[(slice(None),*inner)]
 c=tuple(int(np.min(k))-5 for k in core);d=tuple(int(np.max(k))+6 for k in core)
 earlier=demdata[c[0]:d[0],c[1]:d[1]]
 registered=ndi.map_coordinates(earlier,core-np.array(c)[:,None,None],order=3).astype('f')-3405.
 across=ss(1304.,1344.,np.maximum(abs(x[inner]),abs(z[inner])))
 y[inner]=registered+across*(y[inner]-registered)
 del yi,demdata,registered,across,core
 g=ndi.gaussian_filter(y,8)
 broad=noise(10,44)*1.28+noise(218,82)*.62+noise(4,164)*.32+noise(173,336)*.09+noise(90,672)*.035
 hills=ss(170,650,np.hypot(x-.68*z,z*.67))
 g+=broad*(.23+.77*hills)
 roadm=np.zeros_like(g);pave=np.zeros_like(g);sand=np.zeros_like(g);fields=np.zeros_like(g)
 ao=np.ones_like(g);water=np.zeros_like(g)
 # Reconstruct a gently inclined central district instead of following the roof-height variations in the radar.
 center=np.array([[-295,-178],[-145,-224],[42,-237],[165,-261],[266,-169],[347,-65],[464,140],[540,353],[573,544],[643,825],[679,955],[558,870],[209,533],[-120,358],[-300,172]])
 s,X,Z,D=patch(center,65)
 base=2.5-.036*Z+.00015*np.minimum(Z+8,0)**2-.000012*np.maximum(Z-220,0)**2
 base+=.0035*X+.43*np.sin(X*.026)+.49*np.cos(Z*.02)
 # Land drops toward both rivers and rises sharply on the ridge to the north.
 west=-.65+np.abs(.76*Z-X-116)
 east=np.abs(.52*Z-X+350)
 a=1-ss(0,54,D)
 a*=.83*(.58+.42*ss(-250,-93,Z))
 grade(g,s,base,a)
 s,X,Z,D=patch(PLAZA,50)
 grade(g,s,plaza_y(X,Z),1-ss(2,42,D))
 sand[s]=1-ss(.5,3,D)
 s,X,Z,D=patch(INTI,21)
 grade(g,s,-8.4-(Z-413)*.036+(X-330)*.003,1-ss(1,18,D))
 pave[s]=np.maximum(pave[s],1-ss(.15,3,D))
 s,X,Z,D=patch(ABRA_RESERVE,22)
 grade(g,s,-13.65-(Z-354)*.032+np.maximum(490-X,0)*.034,1-ss(0,21,D))
 # The modern radar surface east of the Tullumayu drops into a
 # seven-metre hollow next to modern roofs and the covered
 # channels of the twentieth-century city. Continue the open valley's
 # grade toward the northeast ravine along the Q’olla Calle alignment.
 s,X,Z,D=patch([(463,101),(638,76),(731,267),(702,375),(610,379),(522,317)],96)
 q=558.3+.342*(344.7-Z)
 xriver=np.interp(Z,[35,153,330,382],[399,474,535.12,545.])
 creek=np.interp(Z,[35,153,330,382],[-2.6,-8.3,-15.4,-17.562])
 crest=np.interp(Z,[45,80,115,153,219,277,320,348,399],[-5.61,-6.39,-6.27,-7.19,-10.947,-13.11,-14.31,-15.31,-17.37])
 slope=mix(creek+.45,crest,np.clip((X-xriver)/np.maximum(q-xriver,9.42),.0,1.))
 slope-=np.maximum(0,X-q)*.027
 ease=(1.-ss(.0,81.,D))*ss(78,209,Z)*ss(9,38,X-xriver)
 ease*=1.-ss(48,176,X-q)
 grade(g,s,slope,ease)
 # A narrower break along the west bank connects the two plazas.
 s,X,Z,D=patch(LIMAQ_SMALL,10)
 sand[s]=np.maximum(sand[s],.68*(1-ss(.4,3.11,D)))
 s,X,Z,D=patch(RIMAQ,32)
 # Cut a gentle plane east of the river, blending with the surrounding
 # cultivated slopes. Allow runoff down valley and away from the wall.
 floor=-15.15-(Z-344)*.04-.012*(X-555)
 grade(g,s,floor,1-ss(.0,30.,D))
 sand[s]=np.maximum(sand[s],.81*(1-ss(.7,4.83,D)))
 # Summit and the north terrace faces. Partial construction around mid-century.
 s,X,Z,D=patch([(-554,-918),(-485,-961),(-223,-928),(-159,-898),(-170,-826),(-382,-758),(-536,-797)],60)
 az=terrace_zig(X)
 d=Z-az
 lower,middle,top_layer=hill_levels(X)
 bench=hill_base(X)+lower*ss(.7,3.82,d)+middle*ss(12.,15.66,d)+top_layer*ss(23.8,27.7,d)
 bench+=np.maximum(0,d-30)*.029+np.sin(X*.033)*ss(35,68,d)*1.15
 grade(g,s,bench,1-ss(0,56,D))
 sand[s]=np.maximum(sand[s],(1-ss(-16,-60,d))*(1-ss(-11,-2,d))*.61*(1-ss(0,8,D)))
 # Terraces above San Cristóbal. The radar measures a mixture of
 # high tree cover, modern roofs and agricultural terraces. Use an
 # inclined plane at the outer paths and cut several level benches within.
 qollqa_terrain(g)
 # Temple precinct. Set the summit and three garden levels before fitting its curved face.
 s,X,Z,D=patch([(260,473),(307,426),(384,384),(447,523),(422,585),(361,575)],39)
 # Relative to western end of long wall. Local x runs NE, local z SE.
 u=U(67-31j)
 A=(X-302)*u.real+(Z-430)*u.imag
 B=-(X-302)*u.imag+(Z-430)*u.real
 t=-9.2-2.35*ss(-5,-8,A)-2.6*ss(-13,-16,A)-2.1*ss(86.2,90.2,B)-2.45*ss(103.2,107.2,B)-2.6*ss(120.2,124.2,B)-2.8*ss(136.2,143.2,B)
 grade(g,s,t,1-ss(.5,21,D))
 # Reconstruct a stepped slope between Awacpinta and the eastern river.
 # Its northern shoulder meets the temple rather than following the
 # garden terraces all the way across the street.
 s,X,Z,D=patch([sp(92,-4),sp(235,16),sp(174,341),sp(89,346)],19.)
 A=(X-302)*u.real+(Z-430)*u.imag
 B=-(X-302)*u.imag+(Z-430)*u.real
 land=-9.37-.043*B-.000012*B**2-1.31*ss(109.,143.,A)-1.56*ss(156.,209.,A)
 road=np.interp(B,[0,58,88,114,149,197,248,297,350],[-9.2,-9.91,-11.67,-13.99,-16.55,-18.46,-20.1,-23.15,-26.0])
 profile=road+(land-road)*ss(99.,118.,A)
 grade(g,s,profile,.956*ss(86.,93.,A)*(1.-ss(.01,16.,D)))
 # A broad cultivated shoulder west of the Saphi replaces the clutter of
 # modern roof heights in the radar data. Retain the natural hilltop and
 # valley bottom. Individual revetments are cut where there is space.
 s,X,Z,D=patch([xz(west_at(a,b)) for a,b in
              [(39,-345),(910,-345),(940,11),(188,877),(-86,810),(21,95)]],65)
 dx=X-WEST.real;dz=Z-WEST.imag
 S=dx*WEST_U.real+dz*WEST_U.imag
 T=dx*WEST_U.imag-dz*WEST_U.real
 flat=-.58+.0147*S-.04245*T+.000123*np.minimum(T,0.)**2
 flat+=.507*np.sin((T-.411*S)*.018)*ss(20.,139.,S)
 blend=(1.-ss(0.,46.,D))*ss(-53.,144.,S)
 blend*=(1.-ss(792.,934.,S))*(1.-ss(934.,1017.,S+.901*T))
 blend*=ss(-358.,-235.,T)*ss(91.,169.,S+np.maximum(0.,T))
 grade(g,s,flat,.966*blend)
 # Roads carry continuous walkable grades. Carve the inland paths into the slope.
 trail_pre=ndi.gaussian_filter(g,3.1)
 for name,w,k,pts in ROADS:
  for a,b in zip(pts,pts[1:]):
   a,b=pt(a),pt(b)
   s,X,Z,D,f=segment(a,b,w+5)
   key=roadm if k<2 else pave
   wa=1-ss(.5*w-.7,.5*w+1.45,D)
   key[s]=np.maximum(key[s],wa)
   G=trail_pre
   if abs(b-a)<180 and name not in ('Kuntisuyu','Collasuyu','Saqsay road'):
    # local average of centreline, blending out over the shoulder
    gx=a.real+f*(b-a).real; gz=a.imag+f*(b-a).imag
    # Keep the single-precision road measurement on its original
    # reference grid before adding the wider shoulders of the new DEM.
    def index(q):
     return (q+1344).astype('f8')+(RANGE-1344)
    target=ndi.map_coordinates(G,[index(gz),index(gx)],order=1,mode='nearest')
    grade(g,s,target,(1-ss(.27*w,.5*w+3.2,D))*.67)
 # Keep streets from forcing the open plaza into separate strips.
 for p in [PLAZA]:
  s,X,Z,D=patch(p,8); mask=1-ss(0,5,D)
  grade(g,s,plaza_y(X,Z),mask)
  pave[s]*=1-mask
 # Retain one continuous riverbed where a tributary joins or where
 # branches draw close. Use the distance to the bank rather than the centre.
 side=np.full_like(g,1.e4);bank=np.zeros_like(g);rim=np.zeros_like(g)
 for ri,r in enumerate(RIVERS):
  for a,b in zip(r,r[1:]):
   s,X,Z,D,f=segment(pt(a[:2]),pt(b[:2]),40)
   delta=D-.5*(a[3]+f*(b[3]-a[3]))
   mask=delta<side[s]
   side[s][mask]=delta[mask]
   if min(a[3],b[3])<2.49:
    width=a[3]+f[mask]*(b[3]-a[3])
    rim[s][mask]=.216*ss(2.49,1.451,width)
   bank[s][mask]=a[2]+f[mask]*(b[2]-a[2])
 fall=1-ss(1.3,24,side)
 g+=fall*(bank-g)
 eastern_profiles(g,side)
 import garden_profile
 garden_profile.levels(g,side)
 # The bed is shallow, with slight natural variation beneath the surface.
 # Narrow headwaters are fully cut at the centre despite metre-grid sampling.
 bed=1.675+.043*np.sin(x*.17+z*.127)+.047*np.sin(z*.071-x*.118)
 g-=bed*(1-ss(-.467,.66,side-rim))
 del bed
 water=np.maximum(water,1-ss(-.2,1.3,side))
 pave=np.maximum(pave,.85*(1-ss(1.3,3.5,side))*ss(-.4,.66,side)*ss(-700,-280,z))
 ao=np.minimum(ao,.78+.22*ss(-.9,2.4,side))
 # The wide mouth of the Huatanay has a single deeper merge pool.
 s,X,Z,D=patch([(672,975),(680,970),(686,979),(690,989),(685,990)],4)
 grade(g,s,HUATANAY[0][2]-1.65-(Z-984)*.04,1-ss(0,2.7,D))
 water[s]=np.maximum(water[s],1-ss(0,2.7,D))
 # Small natural irregularities in open countryside only
 g+=noise(115,1610)*.018*(1-np.maximum.reduce([roadm,pave,sand,water]))
 g=g.astype('f')
 del broad
 import wayside
 g=wayside.apply(g)
 print('base elevation',g.min(),g.max(),'m',flush=True)
 for p in [0+50j,-400-865j,-150-320j,335+430j,664+956j,421-102j]:
  print('datum',p,'elev',round(sample_terrain(g,p),2),flush=True)
 # Save editable surfaces for the construction pass
 Path('cache/base').mkdir(exist_ok=True,parents=True)
 for k,vv in zip(('height','road','pave','sand','field','ao','water'),(g,roadm,pave,sand,fields,ao,water)):
  np.save('cache/base/'+k,vv)
def arrays():
 return [np.load('cache/base/'+n+'.npy') for n in ('height','road','pave','sand','field','ao','water')]
if __name__=='__main__':make()

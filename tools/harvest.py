"""Seasonal crops for the Cusco basin.

Each plant is constructed in metres. Adjacent specimens vary in growth and
colour. Two-sided ribbons follow the maize sheath and blade. The compact
cutouts for longer views are made from projections of these same plants.
The agricultural calendar sets the broad stages, not a chronology for each
individual piece of ground.
"""
from meshpack import *
rng=random.Random()
R=rng.uniform
C=rng.choice
MAIZE,QUINOA,TUBERS=range(3)
OFFSET=300
def frond(g,index):
 rr=g.R
 v=g.C
 g.r.seed(141575+index)
 if index==29:                       # maize, entire margins and parallel veins
  # Greys are modulated by colours of the individual leaves.
  g.fill([-.5,.5,.5+1j,-.5+1j],v('e9e9d5'))
  for i in range(184):
   x=rr(-.501,.5);y=rr(-.58,.96)
   shade=rr(.89,1.039)*(.96 if x<0 else 1.)
   if abs(x)>.465:shade*=.87
   w=rr(.001,.027)
   g.path([complex(x,y),complex(x+.002,y+.198),complex(x,y+rr(.32,1.27))],v('edede1',shade),w)
  for x,col,w in [(0,'ccccad',.036),(.006,'ffffee',.02),(.019,'e9eecc',.004)]:
   g.path([x,x+1j],v(col),w)
  for i in range(70):
   center=complex(rr(-.5,.5),rr(.13,1.))
   g.bead(center,rr(.002,.012),v('ccb581',rr(.7,1.12)))
 if index==30:                        # branched staminate inflorescence
  g.path([-.03j,.1j,.55j],v('b49d59'),.019)
  for t in [1,-1,.82,-.78,.57,-.53,.3,-.33,.16,-.094,.0]:
   foot=1j*rr(.034,.302)
   reach=complex(t*rr(.31,.476),.978-t*t*rr(.25,.51))
   old=foot
   for j in range(48):
    f=(j+1)/48
    q=g.mix(foot,reach,f)+t*1j*rr(.0,.07)*f*(1.-f)
    g.path([old,q],v('b59b5b',rr(.81,1.17)),.008)
    old=q
    if f<.17:continue
    idx=(1. if j%2 else -1.)
    b=q+idx*rr(.009,.024)+rr(.011,.043)*1j
    g.leaf(q,b,.006,v(g.r.choice(['ad8954','d1ab66','ca9967','ddbb84','99784c']),rr(.93,1.15)))
    g.bead(b,.0058,v('ecba6d',rr(.933,1.203)))
 if index==31:
  # The left half wraps around an undulating central panicle. The right
  # carries irregular glomerules that branch at different angles.
  def cluster(at,q,lum):
   for i in range(56):
    a=g.k(rr(.0,tau))
    r=rr(.0,1.)**.584
    shift=complex(a.real*.584,a.imag*.963)
    pos=at+shift*(q*r)
    w=q*rr(.062,.153)
    light=rr(.641,1.21)*lum*(1.15-.43*r*r+.123*a.imag)
    g.bead(pos,w*1.39,v("716155",light))
    g.bead(pos,w*.921,v("fdf8e7",light))
    g.bead(pos+w*.518j,w*.474,v("fffdf2",light*1.31))
  for j in range(482):
   x=rr(-.503,-.032)
   y=rr(-.026,1.026)
   cluster(complex(x,y),rr(.019,.044),rr(.673,1.217))
  g.path([.257,.254+.707j,.251+.883j],v('b9a271'),.018)
  for j in range(67):
   y=rr(.145,.911)
   head=.209*(1.-.863*y)
   q=complex(.258+rr(-head,head),y)
   g.path([.256+1j*(y-.123),q],v('d3b185',rr(.563,.964)),.005)
  for i in range(187):
   y=rr(.227,.939)
   x=.243*(1.-y*.856)*rr(-1.,1.)
   cluster(complex(.253+x,y),(.076-.04*y)*rr(.743,1.264),rr(.736,1.221))
 if index==32:
  # Deltoid toothed leaves. The second half of the layer holds a
  # branching side shoot with smaller leaves for the upper internodes.
  outline=[(.013,.314),(.148,.298),(.253,.324),(.278,.316),(.304,.346),(.444,.366),(.406,.421),
     (.491,.471),(.431,.484),(.437,.547),(.362,.534),(.403,.623),(.326,.602),(.335,.699),
     (.262,.678),(.254,.743),(.195,.763),(.215,.821),(.149,.807),(.124,.884),(.055,.91),(.0,.989)]
  def toothed(start,end,w,fac):
   u=(end-start)
   d=u/(abs(u) or 1.)*(-1j*w)
   a=start+u*.32
   g.path([start,a],v('c4ae77',fac),w*.029)
   for side in [-1.,1.]:
    leaf=[start+u*y+d*side*x for x,y in outline]
    g.fill(leaf,v('efefd9',fac*(1. if side>0. else .869)))
    g.path(leaf,v('c8cdab',fac),w*.009)
    for j in [2,5,7,9,11,13,15,17,19]:
     p=start+u*(.331+(outline[j][1]-.32)*.711)
     b=leaf[j]
     mid=g.mix(p,b,.518)-.013*u
     g.path([p,mid,b],v("bdc883",fac),w*.017)
     g.path([p+.002*u,mid+.004*u,b],v("fffde4",fac),w*.008)
     for i in range(4):
      c=g.mix(p,mid,.196*i+.2)
      e=g.mix(mid,b,.14+.16*i)
      g.path([c,g.mix(c,e,.19)+u*rr(.0,.046)],v("f6f5ce",fac),w*.004)
   g.path([start+.23*u,start+.963*u],v("fffdde",fac),w*.016)
  toothed(-.254,-.254+.996j,.474,1.)
  g.path([.246,.255+.23j,.234+.54j,.252+.817j],v("b4a865"),.011)
  for i in range(8):
   t=.085+i*.079
   side=1 if i%2 else -1
   a=.247+1j*t
   b=a+complex(side*rr(.129,.222)*(1.-t*.44),rr(.096,.315))
   toothed(a,b,.179-t*.067,rr(.793,1.054))
  toothed(.251+.633j,.296+.994j,.155,1.068)
 if index==33:                        # compound potato leaf
  g.path([-.02j,.71j],v('a9aa76'),.014)
  def blade(p,q,w,lum):
   u=(q-p)*1j/abs(q-p)
   m=g.mix(p,q,.48)
   for f in [-1,1]:
    edges=[]
    for k in range(21):
     t=k/20
     edges.append(g.mix(p,q,t)+w*u*f*(sin(pi*t)**.709*(1.03-.211*t)+.026*sin(t*36)))
    g.fill(edges,v('dbe3b9',lum*(.89 if f<0 else 1.)))
    for j in range(3,19,4):
     g.path([g.mix(p,q,(j-3)/20),edges[j]],v('f5f4cd',lum),rr(.003,.006))
   g.path([p,q],v('eee8cc',lum),.011)
  for i in range(7):
   y=.148+i*.073
   w=rr(.092,.132)
   p=y*1j
   q=p+(1 if i%2 else -1)*rr(.297,.438)+rr(.041,.183)*1j
   blade(p,q,w,rr(.78,1.17))
  blade(.571j,.97j,.156,1.11)
 if index==34:                         # pentamerous flower and yellow cone
  for i in range(5):
   d=g.k(i*tau/5)
   pts=[d*(complex(.242+.217*cos(t),.203*sin(t)))+.5j for t in np.linspace(.0,tau,46)]
   g.fill(pts,v('f5edf1',rr(.963,1.08)))
   for x in np.arange(-.894,.924,.078):
    g.path([.5j,.5j+d*(.253+complex(rr(.0,.136),x*.16))],v('c6b5cb',rr(.91,1.093)),.006)
  g.bead(.5j,.112,v('d28231'))
  for i in range(5):
   q=.5j+g.k(i*tau/5)*.07
   g.bead(q,.044,v('ffc549'))
   g.bead(q+.021j,.017,v('ffda6b'))
 if index==35:                         # silk
  for i in range(126):
   col=v(g.r.choice(['915732','ada14a','b07045','773f2b']),rr(.61,1.24))
   tip=complex(rr(-.466,.461),rr(.139,.913))
   p=rr(-.096,.096)-.093j
   mid=complex(tip.real*.31,rr(.583,1.))
   g.path([p*(1.-f)**2+mid*2*f*(1.-f)+tip*f*f for f in np.linspace(0.,1.,14)],col,rr(.005,.014))
def pipe(obj,p,y,q,h,r0,r1,c,c1=None,wind=(0.,.46),sides=4):
 old=None
 for i in range(sides+1):
  d=angle(i*tau/sides)
  lo=v(p+r0*d,y)
  hi=v(q+r1*d,h)
  n=unit3(v(d,.58))
  if old:
   a,b,bn=old
   obj.face((a,lo,hi,b),-2,c,wuv(1.,1.),ns=[bn,n,n,bn],
            cs=[c,c,c1 or c,c1 or c],mask=[wind[0]]*2+[wind[1]]*2)
  old=lo,hi,n
def blade(obj,p,y,u,reach,rise,fall,width,col,basewind,tipwind,fold=0.,kind=29):
 # A drooping leaf. Longitudinally curved with a twist toward the apex.
 count=7 if kind==29 else 3
 old=None
 for i in range(count+1):
  t=i/count
  wa=mix(basewind,tipwind,t)
  x=p+u*reach*(t*t*.29+.71*t)
  h=y+rise*t-fall*t*t
  slope=(rise-2.*fall*t)/max(.002,reach)
  twist=fold*t*t
  n0=unit3(v(u*(-.31*slope+1j*.42*twist),1.))
  w=width
  if kind==29:w*=.546*(1.-t**3.91)+.543*sin(pi*t)**.636+.013
  if kind==29:w*=1.+.047*sin(19.*t+fold*11.)
  a=v(x-u*1j*w,h-w*twist)
  b=v(x+u*1j*w,h+w*twist)
  c=color(col,.717+.313*t+.152*sin(t*pi))
  if old:
   lo,hi,bc,bw,bn=old
   obj.face((lo,hi,b,a),kind+1,c,wuv(.493 if kind==32 else 1.,1/count,.0,1.-t),ns=[bn,bn,n0,n0],cs=[bc,bc,c,c],mask=[bw,bw,wa,wa])
  old=a,b,c,wa,n0
def maize(m,obj,p,stage):
 u=angle(R(.0,tau))
 h=R(1.359,1.722) if stage==0 else R(1.051,1.358)
 young=stage==2
 if young:h=R(.133,.317)
 def wind(t):return (.047 if young else .494)*t
 a=p+u*R(-.063,.059)*h
 dry=R(.0,1.)
 base=C(['869139','869b40','71853b','9a9137','a19752']) if stage==0 else C(['6b9439','879f3f','719937','86a842'])
 pipe(obj,p,-.163,a,h,.011 if young else .024,.007,color(base,.656),color(base,1.147),(.0,wind(1.)))
 for i in range(5 if young else 11):
  t=.087+i*(.165 if young else .084)+R(-.015,.014)
  d=u*angle(pi*i+R(-.472,.47))
  pos=mix(p,a,t)
  size=(.38 if young else 1.)*R(.85,1.2)
  reach=(.582+sin(pi*t)*.14-t*t*.353)*size
  lift=size*(.513+t*.638)
  droop=size*(.745-.104*t+R(-.098,.146))
  if young:lift*=1.231
  tint=base
  if stage==0 and (t<dry*.45 or i<2):
   tint=C(['b18d4a','aca153','b29858','b5904a','c7ac61'])
   droop+=.156
  c=color(tint,R(.865,1.178)*(.801+.314*t))
  blade(obj,pos,t*h,d,reach,lift,droop,.055*sqrt(size),c,
        wind(t),wind(t)+.243*size,R(-1.36,1.273))
 if young:return
 if stage==0:
  # One or two ears, still wrapped in overlapping husks.
  for i in range(1+int(R(.0,1.)<.299)):
   t=.479+R(-.067,.08)-i*.179
   start=mix(p,a,t)
   y=t*h
   d=u*angle(R(-.61,.41)+pi*i)
   tip=start+d*R(.043,.13)
   mid=mix(start,tip,.467)
   w=wind(t)
   co=color(C(['a3aa59','b09c4a','b7a34a','ac9c52']),R(.893,1.224))
   pipe(obj,start,y,mid,y+.129,.018,.051,color(co,.765),co,(w,w+.042),5)
   pipe(obj,mid,y+.129,tip,y+.293,.051,.009,co,color(co,1.14),(w+.042,w+.102),5)
   m.leaf(obj,tip,y+.279,d*1j,.062,.077,35,WHITE,w+.141,d*.023,False,base_sway=w+.098)
   blade(obj,mid,y+.079,d,.158,.371,.239,.041,co,w+.033,w+.125,.73)
  for f in [1.,1j]:
   m.leaf(obj,a,h-.099,u*f,.321,.468,30,color(WHITE,R(.87,1.154)),.621,u*.026,False,base_sway=wind(.946))
def panicle(obj,p,y,axis,h,radius,ink,w0,w1,compact):
 # The tapers outline clusters of glomerules. Share vertices along the
 # grain axis. Duplicate just the longitudinal seam for the wrapped skin.
 count=5
 steps=7 if compact else 6
 turn=R(-pi,pi)
 bend=angle(turn+.17)*h*R(.036,.079)
 section=[]
 for j in range(steps+1):
  t=j/steps
  a=p+axis*t+bend*(sin(pi*t)*.51)
  r=radius*(.60+.393*sin((.22+.73*t)*pi))*(1.-.41*t*t)
  if j==0:r=radius*.084
  if j==steps:r=radius*.043
  if not compact and j%2==0:r*=.766
  z=y+h*t
  sway=mix(w0,w1,t)
  start=len(obj.v)//14
  ring=[]
  for n in range(count):
   phi=tau*n/count+turn+.31*sin(j*.77)
   d=angle(phi)
   lobe=R(.68,1.173)
   delta=R(-.036,.036)*h if j not in [0,steps] else -.011*radius
   raw=v(a+d*r*lobe,z+delta)
   normal=unit3(v(d+angle(phi+1.57)*R(-.193,.172),R(.232,.551)+.498*t*t))
   light=(.634+.56*t**.43)*(.76+.276*lobe)*R(.881,1.104)
   tone=tuple(v0*light for v0 in ink)
   ring.append((raw,normal,tone))
  for n,(raw,normal,tone) in enumerate(ring+[ring[0]]):
   obj.v.extend((*raw,*normal,.012+.441*n/count,1.-t,32,sway,*tone,1.))
   if j and n:
    prev=start-count-1+n
    obj.tri(prev-1,start+n-1,prev)
    obj.tri(prev,start+n-1,start+n)
  section.append(start)
 for n in range(1,count-1):
  obj.tri(section[0],section[0]+n,section[0]+n+1)
  obj.tri(section[-1],section[-1]+n+1,section[-1]+n)

def quinoa(m,obj,p,stage):
 # Form and relative scale informed by INIA/FAO's Peruvian botanical
 # descriptions (2013, pp. 47 and 51). No named modern cultivar implied.
 young=stage==2
 ripe=stage==0
 compact=R(.0,1.)>.42
 h=R(1.205,1.66) if ripe else (R(.134,.245) if young else R(.784,1.189))
 angle0=R(.0,tau)
 u=angle(angle0)
 offset=u*R(.045,.176)*h
 tip=p+offset
 wind=.433*h
 tint=C(['dcb27d','dea45f','c16e54','c38866','e1c497','b46151','99543a','d79052','d8ba72','bcaa6a']) if ripe else '9ca955'
 stem=C(['c28543','a27533','9d5430','966143','aa8b3b']) if ripe else '6a9046'
 length=R(.293,.349) if compact else R(.199,.294)
 if not ripe:length*=.566
 crown=h*(1.-length)
 pos=mix(p,tip,1.-length)
 w=wind*(1.-length)
 main_r=R(.046,.064)*(1. if ripe else .63)
 # Petioles, stem and lateral stalks meet at matching wind weights.
 pipe(obj,p,-.078,pos,crown,.009 if not young else .0043,.005 if not young else .002,color(stem,.682),color(stem,1.13),(.0,w),4)
 if not young:
  panicle(obj,pos,crown,offset*length,h-crown,main_r,color(tint,1.176),w,wind,compact)
  for i in range(6 if ripe else 4):
   axis=u*angle(i*2.3997)
   if i<3:
    t=1.+length*i*.23
    rise=(h-crown)*R(.54,.81)*(1.-i*.064)
    reach=R(.025,.079)
   else:
    t=R(.714,.943)
    rise=(h-crown)*R(.449,.846)
    reach=R(.065,.119)
   branch=mix(p,pos,t)
   stalk=w*t
   size=R(.106,.133)*(1. if ripe else .663)
   foot=axis*1j*size*.5
   target=branch+axis*reach
   nx=unit3(v(axis,.789))
   uv=wuv(.454,1.,.527)
   verts=[v(branch-foot,crown*t),v(branch+foot,crown*t),v(target+foot,crown*t+rise),v(target-foot,crown*t+rise)]
   col=color(tint,R(1.12,1.383))
   lit=color(col,.616)
   obj.face(verts,32,lit,uv,ns=[nx]*4,cs=[lit,lit,col,col],mask=[stalk,stalk,stalk+.116,stalk+.116])
  for i in range(6 if not ripe else 5):
   t=.139+.153*i+R(-.046,.049)
   axis=u*angle(i*2.3997+.78)
   loc=mix(p,pos,t)
   weight=w*t
   across=axis*1j*R(.11,.16)
   end=loc+axis*R(.133,.262)*(1.-.46*t)
   delta=R(.222,.425)*(1.-.426*t)
   norm=unit3(v(axis*(-.617+R(-.61,.33)+.317j),.876))
   points=[v(loc-across,t*crown),v(loc+across,t*crown),v(end+across,t*crown+delta),v(end-across,t*crown+delta)]
   leaves=C(['8c8743','9b8943','7b853a','929c52','98a142','7d8a53']) if ripe else C(['7d8e36','668d39','859848','879e47'])
   low=color(leaves,R(.572,.833))
   high=color(leaves,R(1.12,1.381))
   obj.face(points,33,low,wuv(.474,1.,.512),ns=[norm]*4,cs=[low,low,high,high],mask=[weight,weight,weight+.104,weight+.104])
 # Alternate leaves are broad and toothed low on the plant, shorter
 # and narrower at flowering height. Reduce older leaves near harvest.
 n=6 if young else (14 if ripe else 17)
 for i in range(n):
  t=(i+1.)/(n+.092)
  d=u*angle(i*2.399+R(-.28,.32))
  a=mix(p,pos,t)
  ink=C(['8b8544','919457','80823e','a28a3d','898843','9e8852','71814b']) if ripe else C(['628331','5b8532','809649','739246'])
  f=R(.97,1.317)*(.529 if young else 1.)*(1.-.17*t*t)
  span=.203*f
  rise=(.149+.094*t)*f
  drop=(R(.092,.232)+.057*(1.-t))*f
  width=.063*f*(1.-.16*t)
  blade(obj,a,crown*t,d,span,rise,drop,width,color(ink,R(.881,1.182)),w*t,w*t+.085*f,R(-.72,.741),32)
def potato(m,obj,p,stage):
 mature=stage==0
 f=R(.789,1.174)*(1. if mature else .568)
 h=.453*f
 u=angle(R(0.,tau))
 for j in range(6):
  d=u*angle(j*2.399)
  q=p+d*R(.077,.274)*f
  y=h*R(.677,1.238)
  wind=.118*f
  pipe(obj,p,-.124,q,y,.009,.004,color('445426'),color('72853f'),(.0,wind),3)
  for i in range(4):
   t=.216+i*.255
   a=mix(p,q,t)
   rot=d*angle(i*2.39+R(-.23,.26))
   c=C(['638339','6a7f42','62853d','788c43','587738'])
   blade(obj,a,t*y,rot,R(.196,.334)*f,.297*f,R(.193,.328)*f,.136*f,color(c,.742+.472*t),
         wind*t,wind*t+.111*f,R(-.73,.67),33)
  if mature and j<2:
   for i in range(3):
    rot=d*angle(i*tau/3)
    a=q+rot*.042
    pipe(obj,q,y,a,y+.071,.003,.002,color('738b44'),None,(wind,wind+.032),3)
    m.leaf(obj,a,y+.037,rot*1j,.059,.037,34,color(C(['ffffff','f3cffa','ecb2da','efe4fc'])),wind+.056,rot*.042,False,base_sway=wind+.03)
def cut(m,obj,p,species):
 for j in range(4 if species!=QUINOA else 2):
  a=p+angle(R(.0,tau))*R(.03,.136)
  col=color(C(['b99c60','9e7c49','c5a25f','b7a067']),R(.783,1.127))
  d=angle(R(.0,tau))
  h=R(.071,.364) if species==MAIZE else R(.048,.176)
  if species==TUBERS:h*=.381
  pipe(obj,a,-.117,a+d*.022,h,.011,.007,color(col,.731),col,(.0,.06),3)
  blade(obj,a,.0,d,R(.116,.258),.191,.177,.022,col,.0,.058,.75)
def write(m):
 # Keep the old keys in the cell streams. These are shadowed, reduced
 # versions covering the transition from physical rows to painted terrain.
 for k in range(3):
  rng.seed(43507+k)
  dest=m.model(50+k,m.FLOWER)
  dest.v=array.array('f');dest.i=array.array('I')
  width=[2.54,2.,1.97][k]
  height=[2.63,1.86,1.061][k]
  under=[-.12,-.1,-.103][k]
  for a,scale,off in ((.0,.97,.147),(.286,.881,-.219),(1.431,.736,.108)):
   m.leaf(dest,1j*off,under,angle(a),width*scale,height*(1.+a*.061),k+8,
          color(WHITE,.941),[.497,.413,.174][k],off*-2j,False,base_sway=.0)
  for stage in range(4):
   for variant in range(3):
    rng.seed(118007+stage*71+k*7+variant)
    idx=OFFSET+stage*9+k*3+variant
    obj=m.model(idx,m.FLOWER)
    count=[3,5,2][k]
    for i in range(count):
     p=((i+.5)/count-.5)*1.37+R(-.051,.051)+1j*R(-.1,.119)
     start=len(obj.v)//14
     if stage==1 or (stage==2 and k==TUBERS):cut(m,obj,p,k)
     else:[maize,quinoa,potato][k](m,obj,p,stage)
     # Store the individual root in the fractional part of the texture
     # index and the integral part of the wind weight. All of a plant's
     # surfaces then bend together as the puma brushes past.
     a=np.frombuffer(obj.v,dtype=np.float32).reshape(-1,14)[start:]
     a[:,8]+=p.real*.49
     a[:,9]+=2.*round((p.imag+.13)*200.)
     del a
def project(m,pages,which,size=880):
 import canopy
 stage=which//3
 k=which%3
 idx=OFFSET+stage*9+k*3
 fr=canopy.framing
 fr.width=[2.54,2.,1.97][k]
 fr.ground=[-.12,-.1,-.103][k]
 fr.height=[2.63,1.86,1.061][k]*[(1.,1.,1.),(.219,.202,.27),(.31,.264,.27),(.83,.782,.682)][stage][k]
 return canopy.raster(m,idx,pages,size,cultivated=True)

def furrows(W,renew=None):
 import sys
 # At each grid vertex encode a row normal, the local phase and crop.
 # Reconstruct the sub-metre coordinates in the shader. This avoids spending
 # hundreds of megabytes on a high-resolution field-height texture.
 if renew is None:
  atlas=np.zeros((NE,NE,3),dtype=np.uint8)
 else:
  # Replace the furrows only under a newly graded terrace.
  import shapely
  from relief import rect,layout
  data=Path('game/data/furrows.dat').read_bytes()
  size,packed=struct.unpack('<II',data[:8])
  assert len(data)==8+packed and size==NE*NE*3
  raw=zstandard.ZstdDecompressor().decompress(data[8:],max_output_size=size)
  atlas=np.frombuffer(raw,dtype=np.uint8).reshape(NE,NE,3).copy()
  s=rect(*renew.bounds)
  x,z=layout(s)
  atlas[s][shapely.contains_xy(renew,x,z)]=0
 for p,u,w,d,kind in W.patches:
  species=dict(maize=0,quinoa=1,potato=2,temple=0,bare=3,stubble=3).get(kind,3)
  pitch=(1.14,1.03,.982,1.31)[species]
  rows=max(1,int(d/pitch))
  step=max(.713,d/rows)
  a,b=xz(p)
  off=u*1j
  radius=(w+d)*.5+1.7
  z,x=np.mgrid[max(-RANGE,floor(b-radius)):min(RANGE+1,ceil(b+radius)),max(-RANGE,floor(a-radius)):min(RANGE+1,ceil(a+radius))]
  co=((x-a)+(z-b)*1j)*u.conjugate()
  valid=(abs(co.real)<.5*w+.46)&(abs(co.imag)<.5*d+.48)
  zi,xi=z[valid]+RANGE,x[valid]+RANGE
  t=(co.imag[valid]/step+.5*rows-.5)%1.
  a=(atan2(off.imag,off.real)/tau)%1.
  atlas[zi,xi,0]=round(a*255)
  atlas[zi,xi,1]=np.uint8(t*255+.5)
  atlas[zi,xi,2]=64*species+int(np.clip(round(44./step),1,63))
 if '--all' in sys.argv or ('--temple' in sys.argv and '--wards' in sys.argv):
  import ceques
  p=ceques.STONES
  i,j=round(p.imag)+RANGE,round(p.real)+RANGE
  z,x=np.mgrid[i-5:i+6,j-5:j+6]
  view=atlas[i-5:i+6,j-5:j+6]
  view[ceques.field_gap((x-RANGE)+1j*(z-RANGE))<0.]=0
 if hasattr(W,'displaced'):
  from rodadero import OUTLINE
  import shapely
  from relief import rect,layout
  s=rect(*OUTLINE.bounds)
  x,z=layout(s)
  atlas[s][shapely.contains_xy(OUTLINE,x,z)]=0
 raw=atlas.tobytes()
 comp=zstandard.ZstdCompressor(level=10).compress(raw)
 Path('game/data/furrows.dat').write_bytes(struct.pack('<II',len(raw),len(comp))+comp)
 W.log('%d m² planted for the yearly cycle, %.2f MB'%(np.count_nonzero(atlas[...,2]),len(comp)/1e6))

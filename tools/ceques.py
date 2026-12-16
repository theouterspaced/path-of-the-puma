"""A selection of places in the lists of shrines.

Specific references and proposed locations are shown with each site.
Cobo as edited by Rowe (Histórica V.2, 1981), pp. 223–228, 253–257.
References to houses belong to colonial Cusco. The geometry, dimensions
and use of any of these particular structures in 1450 are hypothetical.
X increases to the east and Z to the south. The metric frames for the
temple, the lower city and the western bank are different.
"""
from city import *

# Ch-2:2. In the frontage south of the former Augustinian convent.
WINDOW=334.282913+154.042925j
ALONG=U(-52.-96j)
# Ch-3:1. On the level ground outside the solar compound.
FIRE=sun_at(70.24,2.436)
# Ch-3:2, Ch-3:3, Ch-4:2. Beltrán-Caballero 2013, pp. 150–156.
# Santa Catalina Angosta and Arequipa cut through the enclosure later.
LANE=city_at(52.71,-146.257)
COURT=city_at(38.624,-216.496)
FLAT=city_at(46.271,-132.70)
# Ch-6:3, Ch-6:7, Ch-7:3. The line of the Saphi and the Santa Ana hill.
ROAD=-87+14j
ROOT=-461-386j
STONES=-758.23-177.34j

def round_stone(W,p,u,h,rx,rz,rise,tint,salt,block=True,lean=.0j,sharp=.759):
 """One smooth stone. Unequal axes, a low foot and a slight overhang.
 A low harmonic continues across the azimuth seam. Average the normals
 at the crown instead of joining narrow wedges with visible seams."""
 t=random.Random(salt)
 s=t.uniform(0,tau)
 m=t.uniform(0,tau)
 twist=t.uniform(-.25,.323)
 shift=t.uniform(-.063,.05)
 d0=t.uniform(-1.,1.);d1=t.uniform(-1.,1.)
 def sign(x,power):
  return copysign(pow(abs(x),power),x)
 def pt(a,b):
  # A flattened underside gives the boulder a stable seat.
  z=sin(b)
  d=cos(b)
  f=(sign(z,.849)+1.)*.5
  rr=max(0.,d)**sharp
  r=rr*(1.+shift*z+(.047*cos(3.*a+.27*z+s)+.024*sin(5.*a-1.53*z+m)+.008*cos(11.*a-z*.73+s))*d)
  x=a+twist*z
  off=u*(complex(cos(x)*rx,sin(x)*rz)*r+lean*f)
  h0=max(.0,(f-.034)/.966)
  y=h+rise*h0*(1.+.045*rr*cos(x+s)+.02*rr*cos(5.*x-m))
  return np.array(v(p+off,y))
 def draw(M,rings,sides,distant,collider):
  pts=[[pt(tau*j/sides,(i/rings-.5)*pi)for j in range(sides)] for i in range(rings+1)]
  normals=[]
  for i,row in enumerate(pts):
   ns=[]
   for j,P in enumerate(row):
    if i==0:nn=DOWN
    elif i==rings:nn=UP
    else:
     a=pts[i+1][j]-pts[i-1][j]
     b=row[(j+1)%sides]-row[j-1]
     nn=unit3(cross(a,b))
    ns.append(nn)
   normals.append(ns)
  for i in range(rings):
   for j in range(sides):
    ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
    if not i:ids.pop(-1)
    if i==rings-1:ids.pop(2)
    line=[pts[z][x%sides] for z,x in ids]
    ns=[normals[z][x%sides] for z,x in ids]
    # Planar projection near the crown. The wall of a steep stone
    # benefits from a near-cylindrical mapping.
    uv=[(d0+x/sides*tau*(rx+rz)/3.68,d1+(1.-z/rings)*(rise+rx*.82)/1.87) for z,x in ids]
    if i==0 or i==rings-1:
     uv=[((a+d0)/1.9,(b+d1)/1.9)for a,_,b in line]
    colors=[color(tint,.711+.316*ss(.03,.573,(a[1]-h)/rise))for a in line]
    if distant:M.face(line,SOLID,shade(STONE,tint),hint=ns[1],ns=ns)
    else:M.face(line,STONE,tint,uv,hint=ns[1],cs=colors,ns=ns)
    if collider:collider.face(line)
 B=W.batch
 draw(B.M(p),21,34,False,None)
 draw(B.M(p,FAR),8,14,True,B.C(p)if block else None)
 return p

def window(W,a,b,ta,tb,ba,bb,thick,mat,tint):
 """A real splayed opening in a battered wall. Clip the simplified
 silhouette, occluder and physical faces to the same aperture."""
 c=(a+b)*.5
 if abs(c-WINDOW)>1.e-3:return False
 u=U(b-a);n=-u*1j
 assert abs(u-ALONG)<.0001 and abs(ta-tb)<.01
 lo=-abs(b-a)*.5;hi=-lo
 y=W.y(c)
 H=(ta+tb)*.5-y
 la=ba-y;lb=bb-y
 M=W.batch.M(c);D=W.batch.M(c,FAR);C=W.batch.C(c)
 base=.952;cap=1.849
 wide=.512;slim=.403
 def spread(x,z):
  floor=mix(la,lb,(x-lo)/(hi-lo))
  return thick*.5-.07*(z-floor)/(H-floor)
 def local(x,z,front=1.,extra=.0):
  return v(c+u*x+n*(spread(x,z)*front+extra),z+y)
 def panel(loop,f):
  v0=[local(x,z,f) for x,z in loop]
  uv=[((x+dot(c,u))/TEX_SCALE[mat][0]+.07*floor(-dot(a,n)*.5),-(y+z)/TEX_SCALE[mat][1]) for x,z in loop]
  M.face(v0,mat,tint,uv,hint=v(n*f))
  D.face(v0,mat,tint,uv,hint=v(n*f))
  C.face(v0)
  if f>0:W.visibility.add(c,[local(x,z,.0)for x,z in loop])
 for f in (-1.,1.):
  panel([(lo,la),(hi,lb),(hi,base),(lo,base)],f)
  panel([(lo,base),(-wide,base),(-slim,cap),(lo,cap)],f)
  panel([(wide,base),(hi,base),(hi,cap),(slim,cap)],f)
  panel([(lo,cap),(hi,cap),(hi,H),(lo,H)],f)
 def end(a,b,n0,tone=.73):
  pts=[local(*a,-1.),local(*b,-1.),local(*b),local(*a)]
  M.face(pts,STONE,tone,hint=n0)
  D.face(pts,SOLID,shade(STONE,tone),hint=n0)
  C.face(pts)
 end((lo,la),(lo,H),v(-u))
 end((hi,lb),(hi,H),v(u))
 end((lo,H),(hi,H),UP,.93)
 end((-wide,base),(wide,base),UP,.706)
 end((-slim,cap),(slim,cap),DOWN,.576)
 for f in (-1.,1.):end((wide*f,base),(slim*f,cap),v(-u*f),.722)
 # Oversailing lintel, sloped cheeks and one dressed sill. The sight
 # lines either side still reveal the courtyard at puma eye height.
 from coursing import rock
 state=r.getstate()
 r.seed(132061)
 for f in (-1.,1.):
  def skin(q):
   return local(q.real,q.imag,f)
  def piece(l,b,r,t,atop=None):
   A,B=atop or (l,r)
   border=[complex(l,b),complex(r,b),complex(B,t),complex(A,t)]
   stone=color((.721,.744,.757),rnd(.898,1.022))
   rock(M,border,skin,u,n*f,.062,STONE,stone,tight=.489,scale=2.157)
  piece(-.853,base-.276,.881,base)
  piece(-.854,base,-wide,cap,(-.767,-slim))
  piece(wide,base,.881,cap,(slim,.796))
  piece(-.876,cap,.921,cap+.344)
 r.setstate(state)
 round_stone(W,c+n*.035-u*.027,u,y+base-.001,.293,.251,.606,(.517,.454,.379),3121,True,.055-.024j,.691)
 W.record_wall(a,b,thick)
 W.quantity('window_stones')
 W.log('Racramirpay window, assumed sill at %.5f'%(y+base))
 return True

def nina(W):
 """Ch-3:1. Cobo specifies a brazier made of a single stone at the
 temple. Its profile, the colour of the andesite and the fuel are guesses."""
 c=FIRE
 u=SUN_U
 y=W.y(c)
 t=random.Random(144056)
 B=W.batch
 M=B.M(c);D=B.M(c,FAR);C=B.C(c)
 # The hollow and the outer surface continue over the lip without
 # joints. A shallow cut and grey ash surround a deeper bed of coals.
 profile=[(-.15,.468,.714),(.11,.506,.866),(.463,.598,.909),(.559,.611,.927),
          (.633,.589,.942),(.661,.557,.973),(.666,.496,.951),(.665,.445,.879),
          (.651,.408,.801),(.619,.39,.625),(.505,.342,.353),(.452,.287,.293),
          (.426,.202,.257),(.421,.01,.226)]
 def point(i,a):
  h,d,_=profile[i]
  r=angle(a)
  w=.011*sin(5.*a-.2*h)+.007*cos(3.*a)+.0026*sin(9.*a+.4)
  power=.79+.11*ss(.0,10.,i)
  q=complex(copysign(abs(r.real)**power,r.real),copysign(abs(r.imag)**power,r.imag))
  p=c+u*q*(d+w*ss(.0,.267,d))
  level=y+h+.0052*cos(3.*a-.252)+.0023*sin(6.*a+1.332)
  if i>11:level=y+h
  return v(p,level)
 for far,steps in [(True,20),(False,65)]:
  rings=[[point(i,tau*j/steps)for j in range(steps)]for i in range(len(profile))]
  ns=[]
  for i,path in enumerate(rings):
   row=[]
   for j,a in enumerate(path):
    section=diff(rings[min(len(profile)-1,i+1)][j],rings[max(0,i-1)][j])
    around=diff(path[(j+1)%steps],path[j-1])
    row.append(unit3(cross(section,around)))
   ns.append(row)
  for i in range(len(rings)-1):
   for j in range(steps):
    indices=[(i,j),(i+1,j),(i+1,(j+1)%steps),(i,(j+1)%steps)]
    line=[rings[k][a]for k,a in indices]
    normals=[ns[k][a]for k,a in indices]
    col=[color((.758,.768,.795),profile[k][2])for k,a in indices]
    if far:
     D.face(line,SOLID,shade(STONE,col[0]),hint=normals[0],ns=normals)
     if i<=9:C.face(line)
    else:
     if i<=3:uv=[((j*1.481/steps if t0 in (0,1) else (j+1)*1.481/steps),.437-.578*profile[idx[0]][0])for t0,idx in enumerate(indices)]
     else:uv=[(x*.647,z*.647)for x,_,z in line]
     M.face(line,STONE,uv=uv,hint=normals[0],cs=col,ns=normals)
  if far:
   for i in range(steps):C.face([v(c,y+.588),rings[10][i],rings[10][i-1]])
 # Individual ash-coated pieces abut a charred core. A few brighter
 # faces and the exposed ends of sticks carry the pulsating emission.
 EMBER=22
 n=39
 for i in range(n):
  M.face([v(c,y+.496),v(c+.349*angle(tau*i/n),y+.497),v(c+.349*angle(tau*(i+1)/n),y+.497)],DIRT,(.332,.298,.271),hint=UP)
 for i in range(81):
  a=angle(2.399963*i)
  p=c+a*sqrt(i)*.03324
  h=y+.542+.056*(1.-i/81.)+t.uniform(-.014,.022)
  u0=angle(t.random()*pi)
  q=u0*t.uniform(.022,.063)
  mat=EMBER if t.random()<.865 else STONE
  c0=color((1.,.143,.013),t.uniform(.665,1.061))if mat==EMBER else color((.547,.491,.431),t.uniform(.41,.938))
  rho=t.uniform(.027,.054)
  side=u0*1j
  rise=t.uniform(.013,.043)
  axis=v(u0)
  phase=t.random()*tau
  older=None
  for z in range(6):
   phi=(z*.2-.5)*pi
   point=p+q*1.322*sin(phi)
   loop=[]
   for k in range(8):
    a=tau*k/8.+phase+.182*sin(z+k)
    arm=rho*cos(phi)*(.831+.294*cos(3.*a+.8*z))
    loop.append(v(point+side*cos(a)*arm,h+rise*sin(phi)+arm*.814*sin(a)))
   if older:
    for k in range(8):
     face=[older[k-1],older[k],loop[k],loop[k-1]]
     if z==1:face.pop(0)
     if z==5:face.pop()
     normal=diff(tuple(np.mean(face,axis=0)),v(p,h))
     ca=color(c0,.643+.391*(.5+.5*cos(7.*z+2.2*k)))
     M.face(face,mat,ca,hint=normal)
   older=loop
 for i in range(7):
  a=angle(i*2.638)
  wood=c+a*t.uniform(.278,.364)
  end=c-a*t.uniform(.041,.158)+1j*a*t.uniform(-.083,.097)
  base=y+.578+.032*(i/6.)
  seed=y+.636+.0195*i
  M.capsule(v(wood,base-.016),v(mix(wood,end,.562),mix(base,seed,.562)-.016),.037,.0425,BARK,(.511,.447,.381),13,True)
  tip=mix(wood,end,.527)
  M.capsule(v(tip,mix(base,seed,.527)-.016),v(end-a*.01,seed-.016),.0412,.043,EMBER,color((1.,.171,.017),t.uniform(.458,.776)),13,True)
 # Keep it separate from exterior cooking fires, especially when it rains.
 W.add_effect('nina',c,y+.603,1,1.547)
 W.record_wall(c-u*.075,c+u*.075,1.224)
 W.quantity('stone_braziers')

class Source:
 """Dressed stones at two very different scales in the same compound.
 Local Z increases in the direction of flow. All levels refer to one
 datum at the emergence, never to the varying downstream grade."""
 def __init__(self,W,p,u,seed):
  self.W=W
  self.c=p
  self.u=u
  self.n=u*1j
  self.y=W.y(p)
  self.rand=random.Random(seed)
  self.B=W.batch
 def at(self,x,z):
  return self.c+self.u*complex(x,z)
 def shade(self,x,a,b,width):
  self.W.shade(self.at(x,a),self.at(x,b),width,.43,.58)
 def block(self,x,z,w,d,b,h,tone=1.,bevel=.021,solid=True,near=False):
  u=self.u;c=self.at(x,z)
  W=self.W;B=self.B
  M=B.M(c,DETAIL if near else OPAQUE)
  y0=self.y+b;y1=self.y+h
  assert w>0. and d>0. and y1>y0
  if solid:B.C(c).box(c,u,w,d,y0,y1)
  if not near:B.M(c,FAR).box(c,u,w,d,y0,y1,SOLID,shade(STONE,(.771,.779,.792),tone))
  tip=self.rand.uniform(.856,1.178)*min(bevel,(y1-y0)*.163,w*.133,d*.125)
  ink=color((.78,.791,.808),self.rand.uniform(.911,1.046)*tone)
  def loop(shrink,radius,Y):
   a=w*.5-shrink;b=d*.5-shrink
   corners=[(-a+radius,b),(a-radius,b),(a,b-radius),(a,-b+radius),
            (a-radius,-b),(-a+radius,-b),(-a,-b+radius),(-a,b-radius)]
   return [v(c+u*complex(q,k),Y)for q,k in corners]
  path=[loop(tip,tip*.48,y0),loop(.0,tip,y0+tip),
        loop(.0,tip,y1-tip),loop(tip,tip*.48,y1)]
  for j in range(8):
   for i in range(3):
    a=path[i];b=path[i+1]
    face=[a[j-1],a[j],b[j],b[j-1]]
    # Project UVs in the local section so a tool mark continues down
    # the bevel even on an oblique face.
    ux=U(complex(a[j][0]-a[j-1][0],a[j][2]-a[j-1][2]))
    uv=[(dot(complex(x,z),ux)*.481,-y*.481) for x,y,z in face]
    normal=(ux*1j)
    M.face(face,STONE,color(ink,(.561,.973,1.014)[i]),uv,hint=v(normal))
  M.face(path[-1],STONE,ink,hint=UP)
  M.face(path[0][::-1],STONE,color(ink,.647),hint=DOWN)
 def water(self,x,a,b,w,level,impact=None,register=True):
  from waterworks import pool
  p=self.at(x,(a+b)*.5)
  pool(self.W.stream,p,self.y+level,self.u,w+.022,b-a+.031,impact)
  if register:
   self.W.water_rectangle(p,self.u,self.y+level,w,b-a)
   self.W.map_land.append(['pool',[xz(q) for q in plane(p,self.u,w,b-a)]])
   self.B.M(p,FAR).face([v(q,self.y+level) for q in plane(p,self.u,w+.02,b-a+.023)],SOLID,(.215,.339,.35),hint=UP)
 def lip(self,start,end,w,h,lower,throw,r=.052):
  from waterworks import spill
  rim=max(.075,w*.359)
  self.block(0.,(start+end)*.5,w+rim*2.,end-start,h-.206,h-.054,.723,.012)
  for sign in (-1.,1.):
   self.block(sign*(w+rim)*.5,(start+end)*.5,rim,end-start,h-.081,h+.092,.761,.013)
  self.water(.0,start,end-.018,w,h,register=False)
  return spill(self.W,self.W.stream,self.at(.0,end-.025),self.n,self.y+h,self.y+lower-.042,throw,r)
 def pan(self,a,b,w,base,level,lip,side,impact,slot=.0,back=True):
  # Tight course under the water. No exposed invisible floor in the
  # overhang beyond the shoulders of the block.
  self.block(0.,(a+b)*.5,w+.066,b-a+.079,-.653,base,.715,.011)
  if back:self.block(.0,a-side*.5,w+2.*side,side,-.629,lip+.001,.814)
  half=(w+side)*.5
  for sign in (-1.,1.):
   mid=(a+b)*.5+.0085*sign
   for q,t in [(a,mid),(mid,b)]:
    self.block(sign*half,(q+t)*.5,side,t-q-.002,-.671,lip,.913,.018)
   self.shade(sign*half,a,b,.341)
  if slot:
   for sign in [-1.,1.]:
    self.block(sign*(w+side*2.+slot)*.25,b+side*.5,(w+side*2.-slot)*.5,side,-.615,lip+.002,.961,.019)
  else:self.block(.0,b+side*.5,w+2.*side,side,-.615,lip+.003,.96,.019)
  self.shade(.0,b,b+side,half)
  self.water(.0,a,b,w,level,impact)
  self.W.quantity('stone_basins')
 def eye(self,z,level,width,height):
  # The dark aperture is truly recessed behind the head of the flume.
  self.block(.0,z-.092,width,.217,level-.083,level+height,.235,.009)
  for sign in [-1.,1.]:
   self.block(sign*(width+.158)*.5,z+.061,.158,.421,level-.25,level+height,.852)
  self.block(.0,z+.092,width+.364,.469,level+height-.003,level+height+.17,.761)
 def finish(self,a,b,w):
  W=self.W
  W.record_wall(self.at(.0,a+w*.16),self.at(.0,b-w*.16),w)
  W.paint(rectpoly(self.at(.0,(a+b)*.5),self.u,w+1.68,b-a+1.47),'pave',.896,1.236)
  W.quantity('fountains')
  W.quantity('irrigation_spouts')

def lane_source(W):
 """Ch-3:2. A small water outlet off the wall of an urban passage."""
 flow=Source(W,LANE,1j*MAIN_U,27427)
 block=flow.block
 for sign in (-1.,1.):
  x=sign*.981
  block(x,.093,.772,.548,-.641,.457,.913)
  block(x,.048,.714,.537,.454,.967,1.035)
  block(x,.021,.709,.537,.966,1.409,1.)
 block(.0,.086,1.221,.555,-.718,.804,.936)
 for sign in (-1.,1.):
  block(sign*.453,.036,.326,.572,.793,1.384,.951)
 block(.0,-.02,1.289,.32,1.192,1.436,1.031)
 block(.0,.024,2.67,.577,1.406,1.577,.989)
 flow.eye(.134,.924,.304,.269)
 fall=flow.lip(.145,.774,.202,.924,.181,.346,.052)
 flow.pan(.481,1.754,1.768,.036,.181,.279,.239,fall,back=False)
 block(.0,.373,1.779,.225,-.423,.694,.839)
 # A notch below the water level at the downstream end of the pan
 # suggests an outlet under the paving. Its course is unknown.
 block(.647,1.746,.148,.035,.071,.203,.312,.005,False,True)
 flow.shade(.0,.185,1.794,1.425)
 flow.finish(.0,1.993,2.593)

def court_source(W):
 """Ch-3:3. A larger fountain inside the precinct. Two falls in series
 give the spring its own small watercourse. The plan is an interpretation."""
 flow=Source(W,COURT,MAIN_U,15883)
 block=flow.block
 # Two returns flank the head. Large stones bridge the opening and
 # make the small projecting channel part of the same masonry.
 block(.0,.032,1.404,1.188,-.695,1.141,.824,.037)
 block(.0,-.242,1.329,.655,1.122,1.882,1.022)
 for sign in (-1.,1.):
  block(sign*.483,.31,.439,.532,1.136,1.864,.947)
  block(sign*1.418,.187,1.431,1.628,-.733,.661,.986,.043)
  block(sign*1.36,.115,1.305,1.496,.655,1.262,.983,.037)
  block(sign*1.312,.032,1.224,1.39,1.261,1.737,.932,.034)
  block(sign*2.438,.617,.606,2.436,-.719,.214,.79)
  block(sign*2.408,.533,.587,2.129,.212,.493,.853)
  block(sign*2.355,.263,.567,1.473,.49,.755,.977)
  for j in range(3):
   block(sign*1.612,2.407+j*1.073,.768,1.067,-.791,.092,.985,.023)
 block(.0,.138,1.841,1.472,1.859,2.118,.982,.034)
 flow.eye(.319,1.302,.319,.382)
 fall=flow.lip(.334,1.332,.218,1.302,.286,.593,.066)
 flow.pan(.921,3.816,1.838,.054,.286,.403,.275,fall,.394)
 # Keep the wet floor of the spillway level with the upper surface.
 block(0.,3.912,.396,.286,-.603,.123,.747)
 overflow=flow.lip(3.812,4.491,.225,.269,.053,.302,.054)
 flow.pan(4.334,6.853,2.731,-.037,.053,.162,.333,overflow)
 for sign in (-1.,1.):
  # The two turned ends at the outlet wear a little faster.
  block(sign*.953,7.353,1.472,.353,-.711,.024,.839,.014)
 block(-1.362,6.327,.029,.188,-.027,.091,.251,.004,False,True)
 flow.shade(.0,-.146,.757,2.619)
 flow.finish(-.513,7.361,3.693)
 W.quantity('irrigation_spouts')

HILL_U=U(-.542+1j)
BANK_U=U(-1.-1j)
def field_gap(q):
 """Signed distance to a small bare area among the potato rows."""
 a=(q-STONES)/HILL_U
 d=np.hypot(np.maximum(.0,np.abs(a.real-.086)-1.29),a.imag+.647)
 return d-1.482
def keep_growth(id,p):
 """Never plant a crop through a stone. Keep other fields unchanged."""
 keep=field_gap(p)>(.396 if id in (50,51,52,72)else .0)
 # Low roots above the Saphi. Open the understory but leave the
 # flowering shrub near one fork and all the other trees untouched.
 a=(p-ROOT)/BANK_U
 away=np.hypot(np.maximum(.0,np.abs(a.real+.37)-1.13),a.imag+.426)
 return keep&(away>1.074)
def clear(W):
 for key,group in list(W.nature.props.items()):
  (x,z),level,id=key
  if id not in (50,51,52,64,65,66,67,68,69,70,71,72):continue
  mid=TILE*complex(x+.5,z+.5)
  if min(abs(mid-STONES),abs(mid-ROOT))>TILE*.71+5.:continue
  data=np.asarray(group)
  valid=keep_growth(id,data[:,3]+1j*data[:,11])
  if valid.all():continue
  W.nature.props[key]=data[valid]
  W.quantity('crop_clumps' if id in (50,51,52,72)else 'wild_grass',-int((~valid).sum()))
 s,x,z,d,_=segment(STONES-HILL_U*2,STONES+HILL_U*2,4.)
 gap=field_gap(x+1j*z)
 W.field[s]*=ss(-.339,.399,gap)
 W.road[s]=np.maximum(W.road[s],.547*(1.-ss(-.119,.396,gap)))

def marcatampu(W):
 """Ch-7:3. Cobo lists several round stones near Carmenca. The group
 here is conjectural, including the number, mineralogy and this terrace."""
 u=HILL_U
 for x,z,rx,rz,h,burial,rot,tilt,mix0,c,salt in [
     (-.196,-.289,.691,.638,1.454,.241,.104,.094+.047j,.853,(.752,.686,.62),81934),
     (.933,-.547,.487,.54,1.093,.16,-.69,-.038+.031j,.917,(.773,.758,.745),58491),
     (-1.202,-.663,.456,.428,.871,.19,.265,-.041+.01j,.826,(.641,.647,.631),15745)]:
  p=STONES+u*complex(x,z)
  round_stone(W,p,u*angle(rot),W.y(p)-burial,rx,rz,h,c,salt,True,tilt,mix0)
  W.shade(p,None,max(rx,rz)*.97,.437,.826)
  W.obstacles.append(Point(*xz(p)).buffer(max(rx,rz)))
  W.quantity('round_stones')

class Queuna:
 """Ch-6:7. A single old tree, opening into forks just above the bank.
 Local x points upriver, z points away from the Saphi. The root and
 the low wood carry physical surfaces cut from the visible growth."""
 def __init__(self,W):
  self.W=W
  self.t=random.Random(371465)
  self.c=c=ROOT
  self.M=W.batch.M(c)
  self.F=Mesh()
  self.solids=[]
  self.L=W.batch.M(c,FLOWER)
  self.C=W.batch.C(c)
  self.origin=np.array(W.V(c))
  self.b0=np.array(v(BANK_U));self.b1=np.array(v(BANK_U*1j))
  self.up=np.array(UP,dtype=float)
  self.tips=[]
 def xyz(self,x,y,z):
  return self.origin+x*self.b0+y*self.up+z*self.b1
 def branch(self,knots,sides=18,steps=3,bark=.99):
  import manifold3d as mf
  store=self.M
  self.M=tmp=Mesh()
  tip=self.wood([(self.xyz(x,y,z),w) for x,y,z,w in knots],sides,steps,bark)
  self.M=store
  rows=np.asarray(tmp.v).reshape(-1,14).astype(float)
  rows[:,:3]-=self.origin
  faces=np.asarray(tmp.i).reshape(-1,3)[:,::-1].astype('uint64')
  branch=mf.Manifold(mf.Mesh64(rows,np.ascontiguousarray(faces)).merge())
  assert branch.status()==mf.Error.NoError and branch.volume()>.0001
  self.solids.append(branch)
  return tip
 def graft(self):
  """Close all low wood into one solid and ease the abrupt changes
  of direction at each graft. Keep the two grain directions separate
  but carry a shared normal and tint over the suture."""
  import manifold3d as mf
  from scipy.sparse import csr_matrix
  from scipy.spatial import cKDTree
  def unit(a):return a/np.maximum(1.e-11,np.linalg.norm(a,axis=1,keepdims=True))
  shape=mf.Manifold.batch_boolean(self.solids,mf.OpType.Add).simplify(.006)
  assert shape.status()==mf.Error.NoError and shape.genus()==0
  src=shape.to_mesh64()
  rows=src.vert_properties.copy()
  F=src.tri_verts.copy()
  vert,inverse,count=np.unique(rows[:,:3],axis=0,return_inverse=True,return_counts=True)
  inverse=inverse.ravel()
  faces=inverse[F]
  N=len(vert)
  old=rows[:,3:6]
  def group(data):
   total=np.zeros((N,data.shape[1]))
   np.add.at(total,inverse,data)
   return total/count[:,None]
  groups=group(old)
  gap=np.linalg.norm(groups,axis=1)
  # The cut at the tip of each small branch need not be rounded.
  seam=ss(.003,.116,1.-gap)*(.327+.673*ss(.087,.421,vert[:,1]))
  join=ss(.00007,.00152,1.-gap)
  # A short falloff across the one-ring neighbourhood.
  a=faces.ravel();b=faces[:,[1,2,0]].ravel()
  A=csr_matrix((np.ones(len(a)),(a,b)),shape=(N,N))
  total=(A@np.ones(N))[:,None]
  tint=group(rows[:,10:13])
  base=vert.copy()
  for i in range(6):
   join=np.maximum(join,.823*(A@join)/total[:,0])
   # Overlapping UVs share the exact same geometric vertex.
   weight=(.756*seam+.014)[:,None]
   vert+=weight*(A@vert/total-vert)
   tint+=weight*(A@tint/total-tint)
   seam=np.maximum(.68*seam,np.asarray(A@seam)/total[:,0])
  def average_normals(pos):
   a,b,c=pos[faces].transpose(1,0,2)
   tmp=np.cross(b-a,c-a)
   normals=np.zeros((N,3))
   for i in range(3):np.add.at(normals,faces[:,i],tmp)
   return unit(normals)
  normals=average_normals(vert)
  normals=unit(normals*.744+.256*unit(groups))
  rows[:,:3]=vert[inverse]+self.origin
  rows[:,3:6]=normals[inverse]
  rows[:,10:13]=tint[inverse]
  rows[:,9]=-18.-join[inverse]
  self.M.extend(rows,F[:,::-1])
  # Move the attached curls together with the bark.
  flakes=np.frombuffer(self.F.v,'f').reshape(-1,24,14)
  point=flakes[:,:2,:3].mean(1)-self.origin
  dist,ids=cKDTree(base).query(point,4)
  frac=1./(.000125+dist**2)
  delta=vert-base
  shift=(delta[ids]*frac[:,:,None]).sum(1)/frac.sum(1,keepdims=True)
  flakes[:,:,:3]+=shift[:,None,:]
  # One collider, without interior faces between trunk and roots.
  body=mf.Manifold(mf.Mesh64(vert,faces.astype('uint64'))).simplify(.023)
  assert body.status()==mf.Error.NoError and body.genus()==0
  raw=body.to_mesh64()
  tri=raw.vert_properties[raw.tri_verts[:,::-1]]+self.origin
  self.C.tris.frombytes(tri.astype('<f').tobytes())
  self.W.log('Queuña, %.3f cubic metres, %d collision faces'%(body.volume(),len(tri)))
 def wood(self,knots,sides,steps,bark):
  # Sweep a turned, uneven surface around a curved centre. Project
  # the old cross axis into each subsequent cross section, so joints
  # work just as well on a horizontal root as on an upright spur.
  t=self.t
  M=self.M
  def direction(a):
   return a/max(.000001,sqrt(a@a))
  phase=t.uniform(0.,tau)
  wave=t.uniform(.71,1.62)
  turn=t.uniform(-.45,.57)
  rmax=max(a[1] for a in knots)
  spin=t.uniform(.0,1.)
  accent=t.uniform(.772,1.106)*bark
  stain=(.987,t.uniform(.679,.784),t.uniform(.566,.676))
  points=[np.array((*p,w))for p,w in knots]
  nodes=[]
  for i in range(len(knots)-1):
   a=points[i];b=points[i+1]
   c=points[max(0,i-1)]
   d=points[min(len(points)-1,i+2)]
   d0=(b-c)*(.44 if i else .811)
   d1=(d-a)*(.44 if i<len(knots)-2 else .811)
   for j in range(steps):
    f=j/steps
    nodes.append(mix(a,b,(3.-2.*f)*f*f)+((1.-f)*d0-f*d1)*f*(1.-f))
  nodes.append(points[-1])
  lines=[];tints=[];grain=[];normals=[];tangent=[]
  distance=.0
  angles=np.arange(sides)*(tau/sides)
  rate=1. if rmax>=.18 else .84
  wraps=max(1,round(tau*knots[0][1]/1.043))
  scale=wraps if rmax>.148 else max(.14,5.391*rmax)
  # A sharp local bend can fold neighbouring sections into each other.
  # Limit the change of axis in proportion to their separation and
  # radius. This leaves the centreline and the tips in place.
  path=np.asarray(nodes)
  axes=np.gradient(path[:,:3],axis=0)
  axes/=np.linalg.norm(axes,axis=1,keepdims=True)
  if sides>=8:
   diff0=np.diff(path[:,:3],axis=0)
   sizes=np.maximum(path[:-1,3],path[1:,3])[:,None]*1.32
   for _ in range(32):
    dist=np.minimum((axes[:-1]*diff0).sum(1,keepdims=True),(axes[1:]*diff0).sum(1,keepdims=True))
    swing=np.diff(axes,axis=0)
    length=np.linalg.norm(swing,axis=1,keepdims=True)
    excess=1.-np.maximum(.0,dist)/(sizes*np.maximum(1.e-8,length))
    if excess.max()<=.008:break
    shift=swing*np.clip(.462*excess,.0,.462)
    axes[:-1]+=shift
    axes[1:]-=shift
    axes/=np.linalg.norm(axes,axis=1,keepdims=True)
  for j,k in enumerate(nodes):
   center=k[:3];size=k[3]
   axial=axes[j]
   if j==0:A=self.b0 if abs(axial@self.b0)<.9 else self.b1
   else:distance+=np.linalg.norm(center-nodes[j-1][:3])
   A=direction(A-axial*(axial@A))
   B=np.cross(axial,A)
   a=angles+turn*distance
   # The hollows between the ribs twist more slowly than the grain.
   q=a+phase+.061*np.sin(3.*a+wave*distance)
   ridge=.101*np.sin(3.*q+distance*.581)+.058*np.sin(5.*a-.751*distance+phase)
   if sides>12:ridge+=.033*np.sin(9.*q+wave*distance*1.74)+.022*np.cos(7.*q-.36*distance)
   if sides>24:ridge-=.028*np.cos(15.*a+distance*3.27)
   if sides<10:ridge*=.42
   radial=np.outer(np.cos(a),A)+np.outer(np.sin(a),B)
   positions=center+radial*((1.+ridge)*size)[:,None]
   h=positions[:,1]-self.origin[1]
   color_at=(accent*(.914+.75*ridge+.073*np.sin(3.*a+distance*1.87+phase)))*(.617+.438*ss(-.071,.653,h))
   tints.append(np.outer(color_at,stain))
   lines.append(positions)
   grain.append(spin-rate*distance/1.57)
   normals.append(radial)
   tangent.append(axial)
  lines=np.asarray(lines);tints=np.asarray(tints)
  b=np.gradient(lines,axis=0)
  a=np.roll(lines,-1,axis=1)-np.roll(lines,1,axis=1)
  n=np.cross(a,b)+np.asarray(normals)*np.linalg.norm(a,axis=2,keepdims=True)*np.linalg.norm(b,axis=2,keepdims=True)*.286
  n/=np.maximum(1.e-7,np.linalg.norm(n,axis=2,keepdims=True))
  # Duplicate only the seam. Every other pair of faces meets in a
  # single vertex with the same colour, grain coordinate and normal.
  uv=np.stack(np.meshgrid(np.linspace(.0,scale,sides+1),np.array(grain)),axis=-1)
  def closed(x):return np.concatenate([x,x[:,:1]],axis=1)
  attrs=np.ones((len(lines),sides+1,14),'f')
  attrs[:,:,:3]=closed(lines)
  attrs[:,:,3:6]=closed(n)
  attrs[:,:,6:8]=uv
  attrs[:,:,8]=BARK
  attrs[:,:,9]=0.
  attrs[:,:,10:13]=closed(tints)
  i=(np.arange(len(lines)-1)[:,None]*(sides+1)+np.arange(sides)[None,:]).reshape(-1,1)
  triangles=i+np.array([[0,sides+2,1,0,sides+1,sides+2]])
  M.extend(attrs.reshape(-1,14),triangles)
  if sides>=8:
   for i,ring,l in [(0,lines[0,::-1],.55),(-1,lines[-1],.78)]:
    for j in range(sides):
     M.face([nodes[i][:3],ring[j-1],ring[j]],BARK,color(stain,l))
  if sides>=14:
   self.peel(lines,tints,n,tangent,grain,rmax)
  return knots[-1][0]
 def peel(self,lines,tints,n,tangent,grain,radius):
  # Free edges of the thin, papery layers of bark. The base of each
  # curl crosses the radial surface and its outer tip catches skylight.
  t=self.t
  R=t.uniform
  M=self.F
  sides=lines.shape[1]
  for _ in range(int((grain[0]-grain[-1])*min(radius,.45)*218)):
   i=t.randrange(1,len(lines)-1)
   j=t.randrange(sides)
   z=n[i,j];y=tangent[i]
   x=np.cross(y,z)
   point=lines[i,j]+x*R(-.021,.021)
   if point[1]<self.origin[1]-.195:continue
   side=1. if t.random()<.67 else -1.
   width=R(.011,.049)
   length=R(.025,.122)
   slope=R(-.47,.47)
   rise=R(.007,.026)
   tint=t.choice([(.867,.581,.349),(.631,.393,.379),(.798,.493,.362),(.728,.432,.269)])
   c=tuple((np.asarray(tint)*.632+tints[i,j]*.678)*R(.654,1.132))
   old=None
   g=R(.0,.911)
   j=R(.195,.916)
   for step in range(4):
    f=step/3.
    w=width*(1.-.33*f+R(-.15,.15))
    offset=z*(-.005+rise*f*f)+y*side*length*(f-.376*f**4)+x*slope*length*f
    center=point+offset
    d=x*w*.5
    a=center-d+z*R(-.0007,.0007)+y*R(-.0013,.0013)
    b=center+d+z*R(-.0007,.0007)+y*R(-.0013,.0013)
    if old:
     a0,b0=old
     bright=.453+.837*f
     M.face([a0,b0,b,a],BARK,color(c,bright),
         wuv(width*.81,length*.23,g,j-f*length*.691),two=True)
    old=a,b
 def roots(self):
  # Downstream there is a single massive root. Two smaller divisions
  # parallel the slope and disappear beneath the turf. Branches that
  # emerge from a low joint start within the parent to keep it closed.
  self.branch([(.023,.683,.084,.392),(-.485,.43,.032,.462),
       (-1.054,.311,-.114,.405),(-1.626,.257,-.05,.41),(-2.261,.167,-.301,.336),
       (-2.858,-.012,-.283,.239),(-3.371,-.119,-.537,.183),
       (-3.631,-.317,-.992,.128),(-4.312,-.438,-1.159,.037)],36,5)
  self.branch([(-1.883,.237,-.185,.268),(-2.153,.138,.124,.271),
       (-2.211,-.054,.58,.205),(-2.614,-.203,1.053,.168),
       (-3.184,-.379,1.238,.104),(-3.307,-.568,1.547,.041)],20,4)
  self.branch([(-.237,.511,-.14,.285),(-.489,.212,-.555,.32),
       (-.827,.154,-.938,.273),(-1.497,.068,-1.253,.193),
       (-1.885,-.032,-1.663,.153),(-2.449,-.191,-1.778,.052)],22,4)
  self.branch([(.031,.682,-.041,.331),(.352,.609,-.315,.334),
       (.735,.332,-.583,.342),(1.074,.253,-1.108,.235),
       (1.518,.215,-1.394,.174),(2.133,.129,-1.080,.101),
       (2.682,.011,-1.241,.036)],24,5)
  self.branch([(.112,.791,.061,.246),(.459,.473,.268,.331),
       (.904,.213,.419,.235),(1.358,.137,.374,.209),
       (1.809,.112,.68,.136),(1.975,-.064,1.19,.091),(2.451,-.207,1.446,.031)],24,4)
  self.branch([(-.04,.511,.14,.27),(-.197,.216,.585,.219),
       (-.113,.055,1.017,.161),(-.418,-.151,1.416,.139),(-.225,-.384,1.983,.059)],20,4)
  self.W.shade(ROOT,None,1.744,.531,1.683)
  self.W.shade(ROOT,BANK_U*(-3.041-.319j)+ROOT,.664,.427,1.029)
  self.W.obstacles.append(Point(*xz(ROOT)).buffer(.961))
 def frame(self):
  branch=self.branch
  self.roots()
  # The old bole with its main leader turning towards the light.
  tips=[]
  tips.append(branch([(-.019,-.458,.097,.565),(-.161,.184,.032,.596),
       (.028,.706,.041,.513),(.045,1.207,-.167,.459),(.392,1.862,-.296,.373),
       (.294,2.563,-.092,.321),(.577,3.077,.248,.307),(.418,3.748,.475,.256),
       (.698,4.144,.231,.214),(.698,4.681,-.166,.161),
       (1.053,5.222,-.099,.103),(1.029,5.456,-.296,.063)],36,5))
  tips.append(branch([(.199,1.577,-.244,.316),(-.288,1.845,-.53,.299),
       (-.527,2.319,-.716,.246),(-1.11,2.542,-.887,.214),(-1.634,2.788,-.832,.19),
       (-1.979,3.296,-.661,.153),(-2.489,3.674,-.961,.117),
       (-2.918,3.864,-1.411,.069)],24,4))
  tips.append(branch([(-1.082,2.551,-.859,.167),(-1.168,2.931,-1.319,.164),
       (-.96,3.256,-1.783,.138),(-1.36,3.696,-1.952,.117),
       (-1.494,4.122,-2.514,.079)],18,4))
  tips.append(branch([(.454,2.924,.141,.239),(-.098,3.423,.35,.196),
       (-.47,3.617,.192,.169),(-.725,4.12,.28,.151),
       (-1.012,4.68,.139,.131),(-1.468,4.788,.387,.078)],20,4))
  tips.append(branch([(.008,1.061,-.094,.344),(-.478,1.688,.212,.296),
       (-.712,2.174,.491,.27),(-1.069,2.369,.923,.226),(-1.684,2.582,1.241,.184),
       (-2.147,2.998,1.517,.143),(-2.532,3.062,1.593,.101),
       (-2.936,3.388,1.364,.068)],24,4))
  tips.append(branch([(-1.28,2.414,1.018,.137),(-1.139,2.823,1.492,.146),
       (-.971,3.388,1.608,.114),(-.695,3.682,2.011,.076)],18,4))
  tips.append(branch([(.284,1.798,-.284,.257),(.801,2.122,-.478,.239),
       (1.131,2.207,-.887,.226),(1.734,2.715,-1.029,.184),
       (2.193,2.918,-1.318,.166),(2.419,3.437,-1.486,.142),
       (2.862,3.574,-1.321,.071)],22,4))
  tips.append(branch([(1.916,2.762,-1.125,.12),(1.787,3.26,-1.387,.117),
       (1.917,3.647,-1.847,.095),(1.695,4.139,-2.197,.056)],16,4))
  tips.append(branch([(.429,3.119,.216,.196),(.953,3.381,.651,.181),
       (1.394,3.596,.69,.139),(1.896,3.372,1.021,.108),
       (2.369,3.693,1.061,.081),(2.698,3.849,1.625,.057)],18,4))
  tips.append(branch([(.531,3.592,.463,.187),(.478,3.806,.942,.143),
       (.608,4.251,1.231,.123),(.937,4.713,1.294,.078),
       (1.107,4.824,1.583,.041)],16,3))
  self.tips=tips
 def sprays(self):
  t=random.Random(65685)
  R=t.uniform
  x=self.b0;z=self.b1;h=self.up
  def d(phi,r=1.,rise=.0):
   return x*(r*cos(phi))+z*(r*sin(phi))+h*rise
  def spray(source,dir,climb,image,vigour,lean):
   size=(.685,.439)[image]*R(.871,1.122)
   v=dir*cos(climb)+h*sin(climb)
   ortho=np.cross(h,dir)
   normal=h*.75+dir*.511
   normal=normal/np.linalg.norm(normal)
   width=(ortho*cos(lean)+np.cross(v,ortho)*sin(lean))*(size*.471)
   tip=source+v*size
   edge=R(.0,.093)*size*h
   pts=(source-width,source+width,tip+width+edge,tip-width+edge)
   base=R(.011,.052)
   coeff=R(.32,.68)
   co=color(t.choice([(1.,.967,.944),(.964,.949,.913),(.922,.969,1.)]),vigour)
   left=R(.86,1.07)
   cs=[color(co,f)for f in [.695,.718,1.09,1.119*left]]
   self.L.face(pts,60+image,co,[(0.,1.),(1.,1.),(1.,.0),(0.,.0)],
      hint=normal,ns=[normal]*4,cs=cs,mask=[base,base,coeff,coeff])
  for i,a in enumerate(self.tips):
   q=a-self.origin
   phi=atan2(q@z,q@x)
   for j in range(5):
    theta=phi + j*2.39996 + R(-.36,.36)
    width=R(.651,1.042)
    lift=R(.21,1.05)-.325*width+.224
    if j==0:lift=R(.271,.611)
    if j==2:lift+=.236
    b=a+d(theta,width*.451,lift*.614)+d(theta+1.57,R(-.231,.243))
    p=a+d(theta,width*.83,lift*.73)+d(theta-1.57,R(-.123,.129))
    c=a+d(theta,width,lift)
    f=.83 if i in (7,9) else 1.
    self.wood([(a,.052*f),(b,.0488*f),(p,.042*f),(c,.032*f)],8,2,R(.83,1.245))
    for k in range(4):
     origin=p if k==0 else c
     alpha=theta+k*2.402+R(-.491,.491)
     reach=R(.197,.609)
     rise=R(-.132,.71)
     e=origin+d(alpha,reach,rise)
     e1=mix(origin,e,.454)+d(alpha+pi*.5,R(-.119,.152),R(-.042,.132))
     tone=R(.829,1.171)
     tint=color((.904,.644,.51),tone)
     self.M.capsule(origin,e1,.0235,.0189,BARK,tint,5,True,False)
     self.M.capsule(e1,e,.0192,.0128,BARK,tint,5,True,False)
     for l in range(3):
      psi=alpha+l*2.399963+R(-.411,.411)
      source=e if l else e1
      tip=source+d(psi,R(.097,.328),R(-.158,.324))
      self.M.capsule(source,tip,.0121,.0057,BARK,tint,4,True,False)
      for u in range(2):
       direction=d(psi+(R(.838,2.474) if u==1 else R(-.463,.534)))
       spray(tip,direction,R(-.341,1.651),1 if t.random()<.239 else 0,tone,R(-.94,.92))
     spray(e,d(alpha),R(.641,1.38),1,tone,R(-.666,.711))
  self.W.log('Canopy %d sprays'%(len(self.L.i)//6))
 def build(self):
  self.frame()
  self.graft()
  self.W.batch.M(self.c,DETAIL).extend(np.asarray(self.F.v).reshape(-1,14),np.asarray(self.F.i))
  self.sprays()
  self.W.nature.spawn(21,self.c,self.origin[1],1.,(1.372,1.251,1.352),(.774,.81,.849),0.,0)
  self.W.quantity('trees')
  self.W.quantity('sacred_roots')
  self.W.log('Queuña at %.3f m local relief'%self.origin[1])

def build(W):
 state=r.getstate()
 assert W.totals['window_stones']==1
 r.seed(145031)
 nina(W)
 lane_source(W)
 court_source(W)
 clear(W)
 marcatampu(W)
 Queuna(W).build()
 r.setstate(state)

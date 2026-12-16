"""Vessels in the solar hall and a stone basin in the open court.

The larger and smaller sizes follow three wooden keros in The Met
(1996.225, 1979.206.1074 and 2004.212). Material, detailing and
placement in the room are interpretations. See Q9 and H3.
"""
from meshpack import *
from plan import SUN_U,sun_at

# height, mouth diameter, radius at foot / radius at rim, flare
PATTERNS=[(.216,.197,.699,1.47),(.156,.121,.687,1.16),(.117,.102,.688,1.81)]
Y=-9.20+.125+.763
CENTRE=sun_at(30.367+28.371*.5-.976-.7,10.95)
# Distance along the stone, set-back, size, separation, slight rotation.
PAIRS=[(-2.037,.267,1,.198,.061),(-.998,.307,2,.17,-.147),
       (.0,.288,0,.292,-.019),(1.058,.281,2,.168,.139),(2.066,.239,1,.193,-.098)]

def positions():
 for x,z,which,sep,ang in PAIRS:
  for side in (-1.,1.):
   local=complex(x,z)+.5*sep*side*angle(ang)
   yield CENTRE+SUN_U*1j*local,local,which

def bounds():
 # The paw placement solver uses the same ten profiles as the display.
 for p,_,which in positions():
  height,diameter,foot,flare=PATTERNS[which]
  yield [0,p.real,p.imag,Y,Y+height,diameter*.5]

def aquilla(m,p,which):
 from furnishings import wheel
 h,diameter,base,curve=PATTERNS[which]
 r=diameter*.5
 def radius(t):return base+(.995-base)*(.176*t+.824*t**curve)
 def lip(t):return radius(t)-.024
 data=[(.0,base-.032,.437),(.006,base-.009,.663),(.018,base,.849),
       (.062,radius(.062),.956),(.185,radius(.185),.994),(.372,radius(.372),1.)]
 # Very shallow repoussé bands. Each pair has the same treatment.
 for height in ((.445,.582),(.598,.669),(.707,.771))[which]:
  for t,dr,l in ((-.017,.0,.993),(-.011,.0,.94),(-.003,.012,1.058),(.004,.012,1.068),(.011,.0,.94),(.017,.0,1.)):
   data.append((height+t,radius(height+t)+dr,l))
 data.extend([(.85,radius(.85),1.),(.927,radius(.927),.997),
              (.943,radius(.943)-.004,.931),(.949,radius(.949)+.009,1.056),
              (.959,radius(.959)+.006,1.02),(.965,radius(.965),.956),
              (.984,.993,1.),(.992,1.,1.039),(.998,.997,1.101),
              (1.,.985,1.114),(1.,.975,1.07),(.997,.964,1.),(.988,.962,.958)])
 for t in (.91,.79,.683,.553,.405,.277,.159,.066,.034):
  data.append((t,lip(t),.368+.561*t**.76))
 data.extend([(.022,base-.041,.371),(.017,base-.069,.306)])
 profile=[(Y+t*h,r*a)for t,a,b in data]
 shade=[color((1.,.986,.921),b)for t,a,b in data[1:]]
 k=40
 turn=.083
 start=len(m.v)//14
 wheel(m,p,profile,k,GOLD,turn=turn,offset=Y,dim=h,colors=shade)
 # Use one patch of hammered metal in the atlas. Reflect the patch on
 # the opposite face so there is no sheet seam at the back of the cup.
 a=np.frombuffer(m.v,dtype='f').reshape(-1,14)[start:]
 a[:,6]=.046+.165*abs((a[:,6]+.25)*2.-1.)
 a[:,7]=.157+h*a[:,7]
 del a
 for i,direction in ((0,DOWN),(-1,UP)):
  y,s=profile[i]
  ring=[s*angle(turn+(i+.5)*tau/k) for i in range(k)]
  m.face([v(p+q,y) for q in ring],GOLD,data[i][2],
         [(.12+.5*q.real,.279+.85*q.imag) for q in ring],direction)

def offerings(M,L,p,u,y):
 from chucuylla import topper
 assert abs(p-CENTRE)<1e-6 and abs(u-SUN_U*1j)<1e-6 and abs(y-Y)<1e-6
 shadows=[]
 for q,place,k in positions():
  aquilla(L,q,k)
  h,d,base,_=PATTERNS[k]
  s=.5*base*d
  for r,alpha in [(1.177,.549),(2.037,.218)]:
   shadows.append((*xz(place),r*s,r*s,alpha,2.))
 topper(M,p,u,y,5.67*.94,1.71*.94,ASHLAR,.79,shadows,.036)

def inlet(W,p,u,h,water):
 # A hypothetical small jet. Garcilaso (III.23) describes stone
 # troughs and golden outlets. Neither the pier nor the placement
 # of this feature in the open court is recorded.
 from waterworks import spill
 from chucuylla import topper
 m=W.batch.M(p); c=W.batch.C(p)
 # The upper surface shades from both the vessel and the feed block.
 def deck(z):return p+u*z
 x=.13
 m.box(deck(x),u,3.83,3.316,h-.22,h+.172,STONE,.854,tip=.041,top=False)
 c.box(deck(x),u,3.784,3.283,h-.22,h+.169)
 topper(m,deck(x),u,h+.172,3.83*.959,3.316*.959,STONE,.854,
        [(-x,.0,.882,.882,.456,4.),(-x,.0,1.123,1.123,.104,2.),(1.114,.0,.439,.52,.468,4.)],.052)
 stone=(.776,.772,.752)
 for z,width,length,floor,top,colour in [
   (1.237,.803,.996,.154,.356,.94),(1.221,.708,.867,.349,.653,1.038),
   (1.212,.678,.834,.649,1.091,.983),(1.199,.721,.883,1.086,1.219,1.074)]:
  m.box(deck(z),u,width,length,h+floor,h+top,STONE,color(stone,colour),True,tip=.043)
  c.box(deck(z),u,width-.007,length-.007,h+floor,h+top-.003)
 # The opening has a narrow folded lip, a dark throat around the stream
 # and a second collar where the metal enters the upright facing stone.
 base=h+.913
 n=36
 right=v(u*1j)
 # Distance down the outlet from the wall, radius, shade.
 channel=[(-.027,.129,.573),(.026,.127,.927),(.04,.121,1.),
          (.043,.093,.981),(.053,.086,.902),(.061,.08,1.048),
          (.067,.068,1.016),(.089,.066,.993),(.097,.063,.891),
          (.211,.062,.989),(.217,.066,1.),(.238,.067,1.054),
          (.243,.062,1.),(.244,.048,.974),(.238,.045,.74),
          (.169,.045,.36),(-.014,.043,.197)]
 def radial(i):return add(mul(right,cos(tau*i/n)),mul(UP,sin(tau*i/n)))
 for j,(q,r,tone)in enumerate(channel):
  start=v(deck(.885-q),base)
  ring=[add(start,mul(radial(i),r))for i in range(n)]
  if j:
   t0,r0,b=channel[j-1]
   def normal(i):return unit3(add(mul(radial(i),q-t0),v(u*(r-r0))))
   for i in range(n):
    k=(i+1)%n
    a,f=normal(i),normal(k)
    uv=[(.028+.177*abs(2.*s/n-1.),.153+t)for s,t in ((i,t0),(i+1,t0),(i+1,q),(i,q))]
    m.face([prev[i],prev[k],ring[k],ring[i]],GOLD,tone,uv,a,ns=[a,f,f,a])
  prev=ring
 c.box(deck(.768),u,.257,.149,base-.065,base+.063)
 return spill(W,W.batch,deck(.676),-u,base,water-.044,.469,.041)

def courtyard(W,p,u,h):
 M=W.batch.M(p);C=W.batch.C(p)
 # Set the rim about 50 cm above the court on a low plinth.
 WATERLINE=h+.438
 impact=inlet(W,p,u,h,WATERLINE)
 h-=.303
 # A solid stone hollowed out from above. The texture of the lip and
 # shallow bed lies flat, the two rising faces wrap at constant scale.
 n=64
 axis=[u*angle(tau*i/n) for i in range(n)]
 section=[(.411,.84,.621),(.453,.832,.704),(.522,.818,.939),
          (.791,.76,.974),(.806,.749,1.),(.808,.737,1.),(.808,.627,1.),
          (.804,.614,.98),(.787,.601,.945),(.742,.589,.892),
          (.726,.585,.817),(.552,.539,.68),(.535,.526,.623),(.529,.503,.595)]
 rings=[]
 for y,r,d in section:
  rings.append([v(p+a*r,h+y)for a in axis])
 for j,((a,r,ta),(b,s,tb)) in enumerate(zip(section,section[1:])):
  upright=j<=2 or 8<=j<=10
  slope=U((b-a)-1j*(s-r))
  def at(i):return v(axis[i]*slope.real,slope.imag)
  for i in range(n):
   k=(i+1)%n
   qs=[rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]]
   cs=[color(.837*x)for x in (ta,ta,tb,tb)]
   uv=None
   if upright:
    scale=2./n if j<=2 else 1./n
    uv=[(t*scale,.858-y/2.5)for t,y in [(i,a),(i+1,a),(i+1,b),(i,b)]]
   M.face(qs,STONE,uv=uv,hint=at(i),cs=cs,ns=[at(i),at(k),at(k),at(i)])
 # A small return cut at the foot. The stone beneath the water is
 # projected in plan all the way to the aperture.
 deep=p-u*.291
 bed=rings[-1]
 for st,rad,t0,t1 in ((.529,.064,.498,.646),(.524,.054,.646,.488),
                       (.512,.048,.488,.374),(.479,.047,.374,.169)):
  row=[v(deep+rad*a,h+st)for a in axis]
  cs=[color(t0),color(t0),color(t1),color(t1)]
  for i in range(n):
   k=(i+1)%n
   hint=UP if rad>.054 else v(-axis[i],.08)
   M.face([bed[i],bed[k],row[k],row[i]],STONE,hint=hint,cs=cs)
  bed=row
 M.face(bed,STONE,.173,hint=UP)
 # Waves and foam spread from the point at which the stream arrives.
 for i in range(n):
  points=[p,p+.614*axis[i],p+.614*axis[(i+1)%n]]
  uv=[xz((q-impact)/u) for q in points]
  W.batch.M(p,WATER).face([v(q,WATERLINE)for q in points],2,WHITE,uv,UP,t=.5)
 # For the paws, keep the bed below the water, with the same clear
 # width as the visible basin. The .279 m rise can be stepped over.
 for j in (0,3,5,6,8,11,13):
  row=rings[j][::2]
  if j:
   for i in range(len(row)):
    k=(i+1)%len(row)
    C.face([old[k],old[i],row[i],row[k]])
  old=row
 C.face(row[::-1])
 W.water_circle(p,WATERLINE,.589)
 W.map_land.append(['pool',[xz(p+q*.589)for q in axis[::4]]])

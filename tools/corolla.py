"""Two renderings of each hanging flower of Cantua buxifolia.

The terminals, flower sites and growth directions are identical at both
ranges. The open flower has a nominal length of three inches (76.2 mm),
and measures about 34 mm across its five lobes, within the interval
given in W. J. Bean, Wall Shrubs and Hardy Climbers (1951), under
Cantua buxifolia. The range of colours, ribs of the calyx and projecting
stamens are informed by photographs from Cusco. These are estimates of
living forms, not a claim that we know the plants of a particular bed.
"""
from math import sin,cos,sqrt,pi,tau

# The low-detail rim also supplies the anchors used by the visitors.
LENGTH=.0762
RADIUS=.00981
STYLE=.0978
TUBE=.397
FERN=[
 ('6e6c31','76532c','f96b23','ed3026','fe4835'),
 ('736b39','664a30','cd324f','ed2362','fb4386'),
 ('85652f','80512a','ff8e37','f24e3a','ff644d')]
def flower(g,outer,fine,tip,yy,p,y,s,phi,lean,form,br,wind):
 def point(t,r=.0,theta=.0):
  axis_r=r*cos(theta)
  return g.v(p+s*u*(lean*t+f*axis_r+1j*r*sin(theta)),y+s*(-f*t+lean*axis_r))
 def normal(t,flaring=.0,invert=1.):
  return g.unit3(g.v(u*(f*cos(t)-lean*flaring+1j*sin(t))*invert,(lean*cos(t)+f*flaring)*invert))
 def sway(t):return wind+t*.393
 def mask(o,pts,ns,cs,sw):
  o.face(pts,TUBE,cs[0],[(.0,.0)]*len(pts),ns=ns,cs=cs,mask=sw)
 u=g.angle(phi)
 f=sqrt(1.-lean*lean)
 # The fine pedicel starts exactly on the solid twig which supports it.
 for o in (outer,fine):
  for turn,R in [(1j,.00163),(1.,.00149)]:
   d=u*turn*R
   o.face([g.v(tip-d,yy),g.v(tip+d,yy),g.v(p+d,y),g.v(p-d,y)],TUBE,(.377,.42,.179),[(.0,.0)]*4,mask=[.0,.0,wind,wind])
 col=FERN[form]
 # Render a simpler silhouette beyond the immediate foreground. Keep
 # even the rear mouth and filament for moving views through the grove.
 count=5
 prev=None
 for i,(along,radius,slope) in enumerate([(.0,.0023,.16),(.0168,.0048,-.03),(.0433,.00577,.044),(.069,.00698,.114),(LENGTH,RADIUS,.737)]):
  sw=sway(along)
  c=g.color(col[i],br)
  ring=[];ns=[]
  for j in range(count):
   t=j*tau/count+.145
   ring.append(point(along,radius,t))
   ns.append(normal(t,slope))
  if prev:
   for j in range(count):
    k=(j+1)%count
    mask(outer,[prev[j],prev[k],ring[k],ring[j]],[pn[j],pn[k],ns[k],ns[j]],[pc,pc,c,c],[pw,pw,sw,sw])
  prev=ring;pn=ns;pw=sw;pc=c
 for j in range(count):
  k=(j+1)%count
  t=(j+.5)*tau/count+.145
  tint=g.color(col[-1],br*1.11)
  mask(outer,[ring[j],ring[k],point(.0747,.0162,t+.337),point(.0747,.0162,t-.337)],
       [ns[j],ns[k],g.UP,g.UP],[c,c,tint,tint],[sw,sw,sw+.001,sw+.001])
  outer.face([ring[k],ring[j],point(.061)],TUBE,g.color(col[2],.556*br),[(.0,.0)]*3,ns=[g.DOWN]*3,t=sw)
 outer.face([point(.071,.00142),point(.071,.00142,pi),point(STYLE)],TUBE,g.color('fc9b39',.921),[(.0,.0)]*3,t=sw)
 # At arm's length the tube is subtly striped and fluted. Between the
 # broader seams, an extra line of light runs down each of the five lobes.
 count=20
 prev=None
 def segment(a,b):
  ps,ns,cs,ms=map(list,zip(*[a[0],a[1],b[1],b[0]]))
  mask(fine,ps,ns,cs,ms)
 for i,(l,r,h,slope,brightness) in enumerate([
   (.0,.00221,0,.173,.849),(.0052,.00421,0,.262,.962),(.0146,.00479,1,-.051,.961),
   (.0161,.00416,2,.011,.633),(.028,.00489,2,.057,.939),(.058,.00642,3,.038,.99),
   (.069,.00689,3,.114,.948),(.0737,.00799,4,.49,.973),(LENGTH,RADIUS,4,1.25,1.04)]):
  ring=[]
  for j in range(count+1):
   t=j*tau/count+.145
   rib=cos(5.*(t-.145))
   gain=(.953-.086*rib+.029*sin(phi-2.*t)+.078*(j%4==1))
   radial=r*(1.-.028*max(.0,rib)) if i not in (0,8) else r
   ring.append([point(l,radial,t),normal(t,slope),g.color(col[h],br*brightness*gain),sway(l)])
   if j and prev:segment(prev[j-1:j+1],ring[j-1:j+1])
  prev=ring
 # Individual lobes curve back, with a lifted rim, a central vein and
 # small variations in width. The bases share every point with the tube.
 for j in range(5):
  t=(j+.5)*tau/5.+.145
  variation=sin(t+phi*2.71)
  prev=ring[4*j:4*j+5]
  for i,(l,radius,width,up,ratio) in enumerate([
     (.07721,.01273,.615,.18,1.037),(.0769,.0156,.529,-.443,.988),(.0746,.01769,.361,-1.23,1.147)]):
   strip=[]
   for k in range(5):
    w=(k-2)*.5
    alpha=t+width*w+.038*variation
    side=w*w
    radius1=radius+variation*.000477-(.00056+i*.000754)*side
    along=l+.000716*variation-.00148*side-.000313*(k==2)
    # Below the rim the surface turns over. Mix its local radius
    # with the upward axis and the small transverse curl.
    a=alpha+w*.143
    n=g.unit3(g.v(u*((f*cos(a)+1j*sin(a))*up-lean),lean*cos(a)*up+f))
    tint=g.color(col[-1],br*ratio*(1.009-.166*(k==2)+.048*variation-.091*side))
    strip.append([point(along,radius1,alpha),n,tint,sway(LENGTH)])
    if k:segment(prev[k-1:k+1],strip[k-1:k+1])
   prev=strip
  # Dark tapering sepals over the upper part of the tube.
  a=point(.011,.00477,t-.563);b=point(.011,.00477,t+.563)
  apex=point(.0212+.00163*variation,.00519,t)
  ridge=point(.0143,.0056,t)
  for ps in [[a,ridge,apex],[ridge,b,apex]]:
   mask(fine,ps,[normal(t)]*3,[g.color(c,br) for c in (col[0],col[1],'926236')],[sway(q) for q in (.011,.0143,.021)])
 # Filaments hang towards the lower side of the leaning flower.
 # They diverge at the ends and carry small, pale-tipped anthers.
 for j in range(6):
  v=j/5.
  style=j==5
  theta=pi+(.0 if style else (v-.4)*2.171)
  h=STYLE if style else .0907+.0021*sin(21.*v+phi)
  d=.00172 if style else .00437
  c=g.color('d63958' if form==1 else 'e75021',br*1.016)
  dark=g.color('a23919' if style else '74472d',br*.888)
  pale=g.color('edb849' if style else 'f4b758',br)
  x=point(.0603,.00339,theta)
  a=point(h-.00165,d,theta)
  b=point(h,d,theta)
  center=point(h-.00071,d,theta)
  tangent=g.unit3(g.diff(b,x))
  # Three-sided filaments remain visible from below and in silhouette.
  right=g.unit3(g.cross(tangent,g.v(u)))
  along=g.cross(tangent,right)
  rays=[g.add(g.mul(right,cos(tau*i/3)),g.mul(along,sin(tau*i/3))) for i in range(4)]
  for k in range(3):
   radius=(.000378 if style else .000347)*s
   u0,u1=rays[k:k+2]
   p0=g.add(x,g.mul(u0,radius));p1=g.add(x,g.mul(u1,radius))
   q0=g.add(a,g.mul(u0,radius*.83));q1=g.add(a,g.mul(u1,radius*.83))
   mask(fine,[p0,p1,q1,q0],[u0,u1,u1,u0],[c]*4,[sway(.0603)]*2+[sway(LENGTH)]*2)
   r0=g.add(center,g.mul(u0,radius*2.48));r1=g.add(center,g.mul(u1,radius*2.48))
   mask(fine,[a,r1,r0],[g.mul(tangent,-1.),u1,u0],[dark]*3,[sway(LENGTH)]*3)
   mask(fine,[r0,r1,b],[u0,u1,tangent],[dark,pale,pale],[sway(LENGTH)]*3)

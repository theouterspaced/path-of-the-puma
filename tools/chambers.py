"""Cut stone wall sections at Qorikancha, in local metres.

The two- and three-door fronts and rows of recesses follow Gasparini &
Margolies as printed in Montes Zuñiga (2023), Fig. 2. The diagram and
the text there disagree on area. Use the scale on the drawing and check
against Beltrán-Caballero, Fig. 3.14. Splays, section depths, upper works,
metalwork and any assignment to c.1450 are interpretations.
"""
from meshpack import *
from typing import NamedTuple

class Cut(NamedTuple):
 center:float
 bottom:float
 top:float
 base:float
 crown:float
 depth:float
 kind:str='niche'

 def sides(self,h):
  half=mix(self.base,self.crown,(h-self.bottom)/(self.top-self.bottom))*.5
  return (self.center-half,self.center+half)

def door_set(label,width):
 if label in ('A','B'):
  # Centre spacing is less than half the length of the room.
  return width*.373,1.726,2.573
 if label in ('C','E'):
  return width*.259,1.431,2.46

def plan(label,j,w,d):
 """Rows in the direction of the wall. The rear wall runs in reverse."""
 inside=[]
 exterior=[]
 def row(n,clear,base=.494,lo=1.433,hi=2.237,depth=.313):
  for i in range(n):
   x=(i-(n-1)*.5)*clear/(n-1)
   inside.append(Cut(x,lo,hi,base,base*.792,depth))
 if label in ('A','B'):
  if j==2:row(9,w-3.436,.511)
  elif j in (1,3):row(5,d-4.466,.493)
  else:
   # Twenty-five small recesses and a larger one opposite another
   # on the outer wall. Both leave masonry at the back of the cut.
   for side in (-1,1):
    for x in (1.211,w*.293,w*.383):
     inside.append(Cut(x*side,1.433,2.237,.46,.363,.27))
   inside.append(Cut(.0,1.015,2.436,1.183,.968,.301,'tabernacle'))
   exterior.append(Cut(.0,.978,2.511,1.284,1.059,.293,'tabernacle'))
 elif label in ('C','E'):
  if j==2:row(9,w-3.18,.442,1.432,2.126,.268)
  elif j==0:
   for sign in (-1,1):
    for x in (.1295*w,.386*w):inside.append(Cut(sign*x,1.432,2.126,.408,.342,.246))
  else:
   # Three consecutive openings on one axis, each with a single
   # stone sill and head, look through both buildings across D.
   for s in (-1,1):inside.append(Cut(s*1.094,1.432,2.126,.421,.354,.266))
   if label=='E' or j==1:
    window=Cut(.0,1.432,2.126,.417,.353,.0,'window')
    inside.append(window)
    exterior.append(window)
   else:inside.append(Cut(.0,1.432,2.126,.446,.382,.303))
 return (inside,exterior)

def panel(M,L,layout,p,u,y,height,thick,batter,x0,x1,xa,xb,h0,h1,f,mat,tint,room):
 # Cut the two polygons independently. A mitred end and a battered
 # doorway both have moving horizontal limits at successive heights.
 inner=f<0
 n=u*1j
 face=n*f
 finish_code=layout[2] if len(layout)>2 else None
 wrapped=len(layout)>3
 def offset(h):return (thick+h*batter if wrapped else thick) if inner else h*batter
 def point(x,h,d=.0):return v(p+u*x-n*(offset(h)+f*d),y+h)
 def ends(h):
  t=(h-h0)/(h1-h0)
  return mix(x0,xa,t),mix(x1,xb,t)
 surfaces=layout[0 if inner else 1]
 active=[]
 for a in surfaces:
  if a.bottom<h0 or a.top>h1:continue
  lo,hi=ends((a.bottom+a.top)*.5)
  if not lo<=a.center<=hi:continue
  for yy in [a.bottom,a.top]:
   lo,hi=ends(yy);left,right=a.sides(yy)
   if left<lo+.009 or right>hi-.009:
    raise ValueError(('Requested recess would break the arris',p,u,lo,hi,yy,a))
  active.append(a)
 if not active and not inner:return False
 active.sort()
 sx,sy=TEX_SCALE[mat]
 address=room if inner else .0
 def fill(x1,x2,X1,X2,low,high):
  if high-low<.0001 or x2-x1<.0001:return
  points=[(x1,low),(x2,low),(X2,high),(X1,high)]
  uv=[((dot(p,u)+x)/sx,-h/sy) for x,h in points]
  if wrapped:
   j,radius,unit=layout[3]
   rad=radius-(thick/sqrt(1.-(unit*.5)**2) if inner else .0)
   uv=[(((j+.5)*radius*unit-x*radius/(rad-h*.057))/sx,-(h+y)/sy) for x,h in points]
  mask=None if inner or wrapped else [2.+height-h for x,h in points]
  def wash(h):
   # The wall paint is tagged separately from the stone of each sill.
   if wrapped:return color(tint,.54 if inner else 1.)
   if inner and finish_code is not None:
    import maruri
    return maruri.wash(finish_code,tint,mat,h,height)
   if inner:
    return (*color((.973,.975,.966),.796+.111*min(1.,h*.92)-.145*max(.0,h-height+.74)),.49)
   return color(tint,.72+.263*min(1.,h*.58))
  M.face([point(x,h) for x,h in points],mat,tint,uv,hint=v(face),cs=[wash(h) for x,h in points],mask=mask,t=address)
 levels=sorted(set([h0,h1]+[z for a in active for z in (a.bottom,a.top)]))
 for low,high in zip(levels,levels[1:]):
  beg,end=ends(low)
  start,finish=ends(high)
  for a in active:
   if a.bottom>low or a.top<high:continue
   l,r=a.sides(low);l1,r1=a.sides(high)
   assert l>beg+.003 and l1>start+.003
   fill(beg,l,start,l1,low,high)
   beg,start=r,r1
  fill(beg,end,start,finish,low,high)
 for a in active:
  tab=a.kind=='tabernacle'
  window=a.kind=='window'
  def rect(shrink=.0,depth=.0,other=False):
   h=a.bottom+shrink
   H=a.top-shrink
   def cap(yy):
    l,r=a.sides(yy)
    space=thick-batter*yy-depth if other else depth
    return point(l+shrink,yy,space),point(r-shrink,yy,space)
   bl,br=cap(h)
   tl,tr=cap(H)
   return [bl,br,tr,tl]
  # Outward bevel to jamb, jamb to back. The soles, heads and sides
  # point into the recess, the back points into the room.
  def bridge(near,far,brightness,bevel=.0,layer=STONE):
   for i in range(4):
    k=(i+1)%4
    normal=[UP,v(-u),DOWN,v(u)][i]
    tone=color((.865,.862,.843),brightness*(1.08,.863,.664,.875)[i])
    if layer==GOLD:tone=color(.91,brightness)
    if a.kind=='alcove':
     if finish_code==2:tone=color((.936,.386,.278),brightness*(1.083,.902,.734,.874)[i])
     if finish_code==3:tone=color((.846,.712,.545),brightness*(1.066,.861,.743,.886)[i])
    cs=None
    if a.kind=='alcove' and not bevel:
     # The arris catches light. Little of it reaches the deep corners.
     cs=[color(tone,factor) for factor in (1.221,1.221,.681,.681)]
    M.face([near[i],near[k],far[k],far[i]],layer,tone,hint=add(normal,v(face*bevel)),t=address,cs=cs)
  chamfer=.017 if not tab else .023
  lip=rect(chamfer,chamfer)
  bridge(rect(),lip,.925,.7)
  if window:
   if not inner:bridge(lip,rect(chamfer,chamfer,True),.654)
   continue
  if not tab:
   rear=rect(.034,a.depth)
   bridge(lip,rear,.685 if address< -31.5 else .574)
   tone=(.365,.348,.329) if address< -31.5 else ((.122,.113,.097) if a.kind=='drain' else (.265,.264,.246))
   if a.kind=='alcove':
    if finish_code==2:tone=(.482,.174,.126)
    elif finish_code==3:tone=(.331,.294,.237)
    else:tone=(.271,.26,.239)
   cs=[color(tone,factor) for factor in (1.139,1.139,.718,.718)] if a.kind=='alcove' else None
   M.face(rear,STONE,tone,hint=v(face),t=address,cs=cs)
  else:
   gold=rect(.039,.046)
   rim=rect(.074,.049)
   rear=rect(.095,a.depth)
   bridge(lip,gold,.72,.2)
   bridge(gold,rim,.97,1.,GOLD)
   bridge(rim,rear,.69,.0,GOLD)
   M.face(rear,GOLD,.68,hint=v(face),t=address)
   # The shallow grooves around these larger niches may have held
   # relief sheets. Keep the pitch and the stones an interpretation.
   for side in (-1.,1.):
    def edge(h,delta,deep):
     x=a.sides(h)[int(side>0.)]+side*delta
     return point(x,h,deep)
    for delta,size,value in [(.061,.026,.49),(.114,.023,.83),(.162,.014,.51)]:
     L.face([edge(h,z,-.006) for h,z in [(a.bottom,delta),(a.bottom,delta+size),(a.top,delta+size),(a.top,delta)]],STONE,value,hint=v(face),t=address)
    for i in range(6):
     h=mix(a.bottom+.084,a.top-.084,i*.2)
     L.capsule(edge(h,.113,-.006),edge(h,.113,-.037),.038,.033,GOLD,.934,9)
     L.capsule(edge(h,.113,-.035),edge(h,.113,-.048),.024,.017,SOLID,(.073,.481,.413),9)
 return True


def window_parts(ports,a,b,h0,h1):
 # Window apertures are below puma clearance. The sight and shadow
 # surfaces still follow their jambs, not a solid bounding rectangle.
 for w in ports[0]:
  if w.kind=='window':
   bl,br=w.sides(w.bottom)
   tl,tr=w.sides(w.top)
   m=.016
   return [(a,b,a,b,h0,w.bottom+m),(a,bl+m,a,tl+m,w.bottom+m,w.top-m),
           (br-m,b,tr-m,b,w.bottom+m,w.top-m),(a,b,a,b,w.top-m,h1)]
 return []

def court_wall(delta):
 # Four cut niches above three low rain outlets. Their axis continues
 # through the lintelled passage between the two western buildings.
 cuts=[Cut(delta+(i-1.5)*1.327,1.683,3.041,.811,.658,.352) for i in range(4)]
 cuts+=[Cut(delta+i*1.327,.491,.801,.28,.203,.477,'drain') for i in (-1,0,1)]
 return ([],cuts)

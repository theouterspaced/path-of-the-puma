"""Individually composed civic spaces and a kancha grammar for the other blocks.
Ruled geometry is used for the terraces, not a rectangular modern street grid."""
from architecture import *
def entry_paving(W,junction,out,width,length,h,fall,tone):
 """Fit a short stone apron to the roadbed at the foot or head.
 Each outer flag slopes under the earthen approach. Depths are local
 estimates. Keep the broken joints out of the smooth walking surface."""
 center=junction+out*(length*.5)
 M=W.batch.M(center);C=W.batch.C(center)
 axis=out*1j
 seed=random.Random(round(center.real*10239-center.imag*173))
 def top(a,b,x,z,y0,y1):
  p=junction+out*a;q=junction+out*b
  return [v(p+axis*z,y0),v(q+axis*z,y1),v(q+axis*x,y1),v(p+axis*x,y0)]
 def block(x,z,a,b,y0,y1,c):
  upper=top(a,b,x,z,y0,y1)
  lower=top(a,b,x,z,h-.71,h-.71)
  M.face(upper,STONE,c,hint=UP)
  for i,n in enumerate([axis,out,-axis,-out]):
   j=(i+1)%4
   M.face([lower[i],lower[j],upper[j],upper[i]],STONE,color(c,.79),hint=v(n))
 def shape(x,z,a,b,y0,y1):
  upper=top(a,b,x,z,y0,y1)
  lower=top(a,b,x,z,h-.71,h-.71)
  C.face(upper)
  for i in range(4):
   if (i==3 and a>0.) or (i==1 and b<length):continue
   j=(i+1)%4
   C.face((lower[i],lower[j],upper[j],upper[i]))
  C.face(lower[::-1])
 half=width*.5
 split=length*.414
 for a,b,y0,y1 in [(-.002,split,h,h),(split,length,h,h-fall)]:
  shape(-half,half,a,b,y0,y1)
  count=max(3,round(width/seed.uniform(.736,1.035)))
  x=-half
  for j in range(count):
   z=(j+1)*width/count-half+(seed.uniform(-.097,.097) if j<count-1 else .0)
   height=seed.uniform(.004,.009)
   block(x+.002,z-.002,a+.002,b-.002,y0+height,y1+height,tone*seed.uniform(.907,1.052))
   x=z
  # Darker bedding glimpsed through the open joints.
  M.face(top(a,b,-half,half,y0-.026,y1-.026),STONE,tone*.636,hint=UP)
def riser(M,p,u,w,run,base,y,dh,mat,tone,seed):
 """Staggered treads. A worn bevel and recessed joints give each step
 its own silhouette from a low angle looking up the flight."""
 n=u*-1j
 # The undercourse shows through the small joints, closing the flight.
 M.box(p+n*(run*.5+.018),u,w-.008,run-.012,base-.45,y-.031,STONE,color(tone,.49))
 divisor=max(1,round(w/seed.uniform(.996,1.431)))
 raw=[seed.uniform(.72,1.28) for _ in range(divisor)]
 span=sum(raw);x=-w*.5
 stones=[]
 material=STONE if mat==PAVING else mat
 for j,f in enumerate(raw):
  a=x;z=x+w*f/span;x=z
  start=a+.004;end=z-.004
  bevel=seed.uniform(.012,.024)
  lip=seed.uniform(-.014,.001)
  top=y+seed.uniform(-.0043,.0044)
  stones.append([round(z,5),round(lip,5),round(bevel,5),round(top,5)])
  q=p+n*lip
  c=color(tone,seed.uniform(.892,1.071))
  xmin=seed.random()*2.;travel=(z-a)/2.77
  def side(xx):
   return [v(q+u*xx,top-dh-.041),
           v(q+u*xx,top-bevel),v(q+u*xx+n*bevel,top),
           v(q+u*xx+n*(run+.006),top),
           v(q+u*xx+n*(run+.006),top-dh-.041)]
  left=side(start);right=side(end)
  for k,mul0,mul1,hint,depth in [(0,.589,.986,v(-n),dh),(1,1.002,1.164,v(-n),bevel),(2,1.064,.731,UP,run)]:
   row=[left[k],right[k],right[k+1],left[k+1]]
   M.face(row,material,c,wuv(travel,depth/2.72,xmin,.68-k*.109),hint=hint,cs=vertex_tint(c,mul0,mul1))
  M.face(left,material,color(c,.749),hint=v(-u))
  M.face(right,material,color(c,.749),hint=v(u))
 return stones

def steps(W,p,u,w,lower,upper,count,run=.39,mat=STONE,c=.91,b=None,side=False):
 # rise along -i*u. p at the foot of the first step
 n=-1j*u
 B=b or W.batch
 M=B.M(p);C=B.C(p);F=B.M(p,FAR)
 L=run*count;dh=(upper-lower)/count
 # Keep this detail independent of the rest of the procedural city.
 seed=random.Random(round(p.real*1103+p.imag*12501))
 treads=[]
 for i in range(count):
  a=p+n*run*i
  treads.append(riser(M,a,u,w,run,lower,lower+dh*(i+1),dh,mat,color(c,rnd(.94,1.03)),seed))
 # Retain the actual stone lips and top faces as well as the smooth
 # plane for the collision capsule. Contacts use the surface of each step.
 W.flights.append([p.real,p.imag,n.real,n.imag,w,lower,upper,run,treads])
 C.face([v(p-u*w*.5,lower),v(p+u*w*.5,lower),v(p+u*w*.5+n*L,upper),v(p-u*w*.5+n*L,upper)])
 C.face([v(p-u*w*.5,lower-.15),v(p-u*w*.5+n*L,upper),v(p-u*w*.5+n*L,lower-.5)])
 C.face([v(p+u*w*.5,lower-.15),v(p+u*w*.5+n*L,upper),v(p+u*w*.5+n*L,lower-.5)])
 # Keep the far silhouette inclined, including the two side returns.
 a=p-u*w*.5;b=p+u*w*.5
 F.face([v(a,lower),v(b,lower),v(b+n*L,upper),v(a+n*L,upper)],SOLID,shade(mat,c),hint=UP)
 for t,vec in [(a,-u),(b,u)]:
  F.face([v(t,lower),v(t+n*L,upper),v(t+n*L,lower-.45)],SOLID,shade(mat,c,.79),hint=v(vec))
 W.quantity('stairs')
 if side:
  for q in (-1,1):
   t=p+u*q*(w*.5+.28)
   slab(W,t,t+n*L,lower+.37,upper+.35,lower-.34,lower-.34,.58,mat,c,register=False)
def roundhouse(W,p,face,radius,height,y=None,count=22,style='round'):
 # Main example is the Sunturwasi. Smaller circular storehouses use pitched cones.
 if y is None:y=W.y(p)
 elite=(style=='suntur')
 m=W.batch.M(p);f=W.batch.M(p,FAR);c=W.batch.C(p);l=W.batch.M(p,DETAIL)
 bottom=y+.13
 mat=ASHLAR if elite else PIRKA
 rise=radius*1.43+1.2
 th=.78 if elite else .53
 over=1.874 if elite else .66
 tint=(.93,.935,.97) if elite else (.91,.83,.71)
 door=2.76 if elite else 1.78
 shape=Point(*xz(p)).buffer(radius)
 W.avoid(shape);W.foundations.append(shape);W.obstacles.append(shape)
 W.flatten(shape,y,.99,3.02)
 W.paint(shape,'shade',.46,1.9)
 W.map_land.append(['round',[xz(p),radius]])
 W.quantity('round_buildings')
 t0=atan2(face.imag,face.real)-pi/count
 tip=v(p,bottom+height+rise)
 for j in range(count):
  a=angle(t0+j*tau/count);b=angle(t0+(j+1)*tau/count)
  n=U(a+b)
  asp=radius-.057*height
  q0=p+a*radius;q1=p+b*radius
  d0=p+a*asp;d1=p+b*asp
  dirs=[a,b,b,a];y1=bottom+height
  for sign in (0.,-th):
   t=radius+sign
   x0=bottom+door if not j else bottom
   x1=y1
   pts=[v(p+a*(t-(x0-bottom)*.057),x0),v(p+b*(t-(x0-bottom)*.057),x0),v(d1+b*sign,y1),v(d0+a*sign,y1)]
   if not elite or not maruri.angle_panel(m,l,j,count,p,n,bottom,radius,height,th,tint,sign<0):
    m.face(pts,mat,tint if not sign else color(tint,.54),wuv(abs(q0-q1)/6.,(x1-x0)/3.15,j*abs(q0-q1)/6.,-x1/3.15),v(n if not sign else -n))
   c.face(pts)
   if not sign:f.face(pts,SOLID,shade(mat,tint),hint=v(n))
  if not j:
   for sn,sg in [(a,-1),(b,1)]:
    m.face([v(p+sn*rad,hh) for rad,hh in [(radius,bottom),(radius-th,bottom),(radius-door*.057-th,bottom+door),(radius-door*.057,bottom+door)]],mat,.65,hint=v(-n*1j*sg))
   if elite:surround(m,(q0+q1)*.5+n*.05,-n*1j,bottom,abs(q0-q1),door,th,STONE,.89,True)
  if elite:
   for band_base,band_mat,sz in [(y1-.96,TEXTILE,.68),(y1-1.18,GOLD,.14)]:
    t=radius-(band_base-bottom)*.057+.075
    m.face((v(p+a*t,band_base),v(p+b*t,band_base),v(p+b*t,band_base+sz),v(p+a*t,band_base+sz)),band_mat,.95,wuv(1.,.5),v(n))
   if not j:
    a0=abs(q1-q0)*.5
    k=cos(pi/count)
    foot=p+n*radius*k
    for t in (-1.,1.):
     s=t*1j*n
     h=bottom+door
     q=foot-n*door*.057*k
     inner=p+n*(radius-th-door*.057)*k
     for ii,dd,qq in [(1,radius,foot),(-1,radius-th,foot-n*th*k)]:
      x=qq+s*dd*sin(pi/count)
      qx=qq-n*.057*door*k
      m.face([v(x,bottom),v(qx+s*(dd-.057*door)*sin(pi/count),h),v(qx+s*a0*.746,h)],mat,.93 if ii>0 else .61,hint=v(n*ii))
     m.face([v(foot+s*a0,bottom),v(q+s*a0*.746,h),v(inner+s*a0*.746,h),v(foot+s*a0-n*th*k,bottom)],STONE,.777,hint=v(-s))
    m.face([v(q-a0*.748*n*1j,h),v(q+a0*.748*n*1j,h),v(inner+a0*.748*n*1j,h),v(inner-a0*.748*n*1j,h)],STONE,.713,hint=DOWN)
    m.box(foot-n*(th*k+.024+door*.057),-n*1j,a0*2+.484,.184,h-.017,h+.328,STONE,.681,True)
  if not elite:
   w0=p+a*(radius+over);w1=p+b*(radius+over)
   roofsurf=[v(w0,y1+.45),v(w1,y1+.45),tip]
   uv=[(0.,1.),(abs(w0-w1)/3.,1.),(abs(w0-w1)/6.,1.-rise/4.)]
   col=(.9,.91,.86)
   m.face(roofsurf,STRAW,col,uv,UP)
   m.face([v(w0,y1),v(w1,y1),v(p,tip[1]-.36)],STRAW,.38,uv,DOWN)
   m.face((v(w0,y1),v(w1,y1),roofsurf[1],roofsurf[0]),STRAW,.61,wuv(.94,.22),v(n))
   m.face([v(q,y1) for q in (w0,w1,d1-b*.26,d0-a*.26)],STRAW,.642,hint=DOWN)
   f.face(roofsurf,0,shade(STRAW,col),hint=UP)
   c.face(roofsurf)
   l.capsule(v(w0,y1-.02),v(p,tip[1]-.37),.077,.054,WOOD,.73,5)
  m.face([v(q0,bottom),v(q1,bottom),v(p,bottom)],PAVING,.78,hint=UP)
  c.face([v(q0,bottom),v(q1,bottom),v(p,bottom)])
 m.capsule(v(p,y-.52),v(p,y+.13),radius+.31,radius+.31,mat,tint,count,cap=False)
 if not elite:m.capsule(v(p,tip[1]-.65),v(p,tip[1]+.42),.38,.155,STRAW,.8,10)
 if elite:
  import joinery
  joinery.drum(W,p,face,bottom,height,radius,over,rise,count)
  m.capsule(v(p,tip[1]+.19),v(p,tip[1]+1.19),.113,.082,WOOD,1.,8)
  m.capsule(v(p,tip[1]+.77),v(p,tip[1]+1.06),.184,.16,GOLD,1.,9)
 W.track(p+face*radius,p+face*(radius+5),2.65,elite)
def ceremonial(W):
 import waterworks
 waterworks.reserve(W)
 p=-17+50j;u=U(80-56j)
 import libations
 libations.build(W,p,u,W.y(p))
 import rimaq
 rimaq.make(W)
 W.quantity('plaza_sectors',2)
 # Two open approaches into the hall-lined northeastern plaza edge
 for a,b in [(-96+15j,-10-55j),(-8-57j,80+80j),(77+79j,3+131j),(-128+195j,-195+65j),(-186+53j,-104+26j)]:
  W.track(a,b,4.5,True,.95)
 W.log('square')
# Edge-fitting for irregular house plots
def fit_hall(W,corners,edge_no,style='court',width=8.,depth=6.,inset=1.8,inward=True,blocked=None,offset=0,**kw):
 a=corners[edge_no];b=corners[(edge_no+1)%len(corners)]
 u=U(b-a)
 shape=outline(corners)
 direct=1 if shape.exterior.is_ccw else -1
 u=u*direct
 n=u*1j
 length=min(width,abs(a-b)-2*inset)
 if length<4.2:return
 order=[0.0,-.07,.07,-.16,.16,-.24,.24]
 for i in range(9):
  span=length*(1-i*.074)
  if span<4.8:break
  for f in order:
   p=(a+b)*.5+n*(inset+depth*.5)+u*(offset+f*length)
   rect0=rectpoly(p,u,span+2.18,depth+2.14)
   if not shape.contains(rect0):continue
   if blocked and any(t.intersects(rect0) for t in blocked):continue
   if blocked is not None:blocked.append(rect0.buffer(1.1,join_style='mitre'))
   hall(W,p,u if inward else -u,span,depth,style,**kw)
   return (p,u,span,depth)
def court(W,p,u,w,d,style='court',doors=1,richer=False,cover=4,court_gate=False):
 # Four sides of a kancha. Opening is in front. Width is the total footprint.
 n=u*1j
 depth=min(6.25,max(3.3,d*.244))
 width=min(6.11,max(3.6,w*.24))
 foot=rectpoly(p,u,w,d)
 W.paint(foot,'road',.92)
 W.avoid(foot)
 use=style if not richer else 'royal'
 back_w=max(5.,w-1.5)
 main=p-n*(d-depth)*.5
 hall(W,main,u,back_w,depth,use,doors=doors,decor=1 if richer else 0)
 past=p+n*(d-depth)*.5
 f_len=(depth+1.76) if cover==4 else 1.4
 if cover==4:
  if w>23:
   for j in (-1,1):
    hall(W,past+u*j*(w+4.3)*.25,-u,(w-5.1)*.5,depth-.68,style,doors=1)
  else:
   hall(W,past-u*2.35,-u,w-6.11,depth-.68,style,doors=1)
 d2=d-depth-2.-f_len
 if d2>5. and w>width*2.+5.4:
  for j in (-1,1):
   if j==1 and cover<3:continue
   hall(W,p+u*j*(w-width)*.5+n*(depth+2.-f_len)*.5,n*j,d2,width,style,doors=1 if d2<16 else 2)
 if court_gate:
  enclosure(W,rectpoly(p,u,w+4.9,d+4.9),2.2,PIRKA,gate={0:.5},fin=1)
 W.track(p,p+n*(d*.5+2.),2.8,richer,.86)
 W.daily.append(['court',*xz(p),*xz(u),min(w,d)*.12])
 W.quantity('courtyard_groups')
def courtyard_block(W,key,fore,entrances,rank=1,facing=False,outside=(),open_end=False):
 orig=Polygon(BLOCKS[key])
 # Parcel edges are near the axes of the lanes. Set back each wall.
 margin={'qasana':3.7,'kiswar':3.25,'aqlla':2.42,'kusi':2.36,'roca':2.56,'hatun':2.39,'puma4':2.56,'suntur':2.64,'rivercourt':2.45}.get(key,2.28)
 shape=orig.buffer(-margin,join_style='mitre')
 if shape.is_empty:return
 pts0=ring(shape)
 # Restore the authored order, avoiding geometry library changes in orientation.
 if shape.exterior.is_ccw!=orig.exterior.is_ccw:pts0=pts0[::-1]
 idx0=min(range(len(pts0)),key=lambda i:abs(pts0[i]-pt(BLOCKS[key][0])))
 corners=pts0[idx0:]+pts0[:idx0]
 gate={e%len(corners):v for e,v in entrances.items()}
 centre=pt(shape.centroid.coords[0])
 W.avoid(shape)
 W.paint(shape,'road',.753 if rank else .64,1.45)
 if key=='uppercourt':
  import uppercourt
  uppercourt.build(W,shape,corners)
  return
 blocked=[]
 if len(corners)!=len(BLOCKS[key]):print('changed vertices',key,len(corners))
 # A ceremonial palace is organized around its yards. Leave an inward path to each gate.
 for j,t in gate.items():
  p=mix(corners[j],corners[(j+1)%len(corners)],t)
  q=mix(p,centre,min(.85,19./abs(p-centre)))
  blocked.append(LineString([xz(p),xz(q)]).buffer(2.55))
  W.track(p,q,3.5,rank>=1,.81)
 # Fit the principal hall and wings first.
 fore=fore%len(corners)
 major=rank>=2
 hspan=abs(corners[fore]-corners[(fore+1)%len(corners)])
 ds=8.95 if rank==2 else 10.45 if rank==3 else rnd(6.6,8.2)
 wp=min(hspan-.9,85 if rank==3 else 58 if rank==2 else 37.)
 kind='long' if rank==3 else ('royal' if rank==2 else 'court')
 token=fit_hall(W,corners,fore,kind,wp,ds,2.05,not facing,blocked,doors=max(1,int(wp/(8.4 if major else 10.))),decor=1 if major else 0,band=key in ('qasana','kiswar','aqlla'),hip=.68 if major else .38)
 if not token:
  token=fit_hall(W,corners,fore,'court',wp*.63,6.22,2.1,not facing,blocked)
 # Several smaller houses front onto a shared yard. Alternate low gables with hip roofs.
 order0=[(fore+i)%len(corners) for i in range(1,len(corners))]
 order0.sort(key=lambda i:(i in gate,-abs(corners[i]-corners[(i+1)%len(corners)])))
 for i in order0:
  length=abs(corners[(i+1)%len(corners)]-corners[i])
  if length<10.:continue
  sections=max(1,round(length/(31 if rank else 21)))
  for j in range(sections):
   width=length/sections
   offset=(j+.5-sections*.5)*width
   kind=choose('work','court','court') if rank<2 else choose('royal','court','court')
   depth=rnd(5.35,7.15) if rank else rnd(4.72,6.55)
   if j==0 and rank==0 and r.random()>.45:kind='store'
   hip=choose(.73,.85,.48,0.)
   fit_hall(W,corners,i,kind,width-2.65,depth,rnd(1.75,2.74),i not in outside,blocked,offset=offset,hip=hip,phase=.66 if key=='qasana' and j==1 else 1.)
 # Inscribe one independent court in larger interiors. Respect both gate corridors.
 if shape.area>3500:
  u=U(corners[(fore+1)%len(corners)]-corners[fore])
  for scale in [1.07,.96,.88]:
   found=False
   for off in [0,-9,9,-9j,9j,9+9j,-9-9j,-16,16,-13j,13j]:
    p=centre+u*off
    rec=rectpoly(p,u,29*scale,33*scale)
    if not shape.contains(rec) or any(rec.intersects(b) for b in blocked):continue
    court(W,p,u,26*scale,30*scale,choose('court','work') if rank else 'home',richer=rank>=2,cover=3)
    blocked.append(rec);found=True;break
   if found:break
 # Along the preferred avenue, some facades have projecting stone gateways.
 if not open_end:
  import ceques
  apertures={3:ceques.window} if key=="lower_east" else None
  enclosure(W,corners,3.62 if rank>1 else (2.94 if rank==1 else 2.33), ASHLAR if major else POLY if rank else PIRKA,(.911,.914,.916) if rank else (.97,.88,.79),gate,.87 if rank>1 else .71,fin=min(rank+1,3),openings=apertures)
 else:
  for j,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
   if j==fore or j in gate:continue
   edge(W,a,b,2.47,.77,POLY,(.862,.84,.813))
 W.monuments.append((key,shape,corners))
 W.daily.append(['court',centre.real,centre.imag,1,0,4.8])
 W.quantity('walled_precincts')
def heart(W):
 import intikillu
 intikillu.terrain(W)
 ceremonial(W)
 import capital
 capital.build(W)
 # No completed Amaru Kancha or later rulers' palace in the southern blocks.
 # The early places below use generic workshop and court fabric there instead.
 configs=[
 ('qasana',3,{0:.64},3,True,(),True),
 ('kiswar',5,{1:.31,3:.72},3,True,(),True),
 ('uppercourt',1,{2:.67,4:.41},1,False,(),False),
 ('roca',2,{0:.34},2,False,(),False),
 ('east',2,{1:.46,3:.34},1,False,(),False),
 ('lower_east',1,{2:.421,3:.714},1,False,(),False),
 ('council',5,{0:.46,2:.48},1,False,(),False),
 ('rivercourt',3,{0:.57,2:.525},1,False,(),False),
 ('puma3',0,{1:.22,2:.42},1,False,(),False),
 ('puma4',1,{0:.36,3:.45},1,False,(),False),
 ('puma5',0,{2:.56},0,False,(),False),
 ('puma6',1,{0:.68,2:.45},0,False,(),False)]
 for cfg in configs:
  if cfg[0]=='qasana':
   import qasana
   qasana.build(W)
  elif cfg[0]=='rivercourt':
   import intikillu
   intikillu.build(W)
  elif cfg[0]=='kiswar':
   import kiswar
   kiswar.make(W)
   import highyards
   highyards.make(W)
  else: courtyard_block(W,*cfg)
 import qollqa
 qollqa.make(W)
 import eastern
 eastern.make(W)
 import rimaq
 rimaq.households(W)
 W.log('central precincts')

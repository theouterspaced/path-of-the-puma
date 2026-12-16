"""Open channels, crossings, stone-paved margins and shallow street drains."""
from architecture import *
def bridge(W,b,rid,z,d,wood):
 p,y,w,u=river_at(RIVERS[rid],z)
 n=u*1j
 L=w*.5+1.38
 m=b.M(p);c=b.C(p);f=b.M(p,FAR);detail=b.M(p,DETAIL)
 y=deck(rid,z,d)
 W.avoid(rectpoly(p,n,L*2+3,d+2.55))
 W.quantity("bridges")
 W.effects.append(['span',*v(p,y),*xz(n),L,d*.5,int(wood)])
 for e in (-1,1):
  W.track(p+e*n*L,p+e*n*(L+6.1),d*.91,not wood)
 W.waypoints.append(['bridge',p.real,p.imag,y])
 W.map_land.append(['bridge',[xz(s) for s in plane(p,n,L*2,d)]])
 # Stone abutments take the weight of the deck. Shallow approaches meet the path.
 for e in (-1,1):
  a=p+n*e*(L-.65)
  m.box(a,u,d+.7,1.43,y-1.85,y-.104,ASHLAR,.89,tip=.055)
  c.box(a,u,d+.7,1.44,y-1.82,y+.03)
  # Match both edges of the sloping bank, including steep highland crossings.
  end=a+n*e*3.4
  # A straight chord between corner samples can bridge a dip
  # in the centre of a trail. Fit adjacent narrow panels to the bank.
  # The western abutment at -515 has a separate fitted approach.
  if rid!=0 or z!=-515 or e!=1:
   count=max(4,ceil((d-.22)/.542))
   lip=a+n*e*.586
   near=[];far=[]
   for k in range(count+1):
    t=(k/count-.5)*(d-.22)
    q=end+u*t
    near.append(v(lip+u*t,y+.032))
    far.append(v(q,W.y(q)-.054))
   for k in range(count):
    pad=[far[k],far[k+1],near[k+1],near[k]]
    c.face(pad)
    # Worn paving follows each grade; the edges settle into the
    # road, ending in a short row of heavier headers at the span.
    mid=[v(mix(far[ix][0]+1j*far[ix][2],near[ix][0]+1j*near[ix][2],.721),mix(far[ix][1],near[ix][1],.721)) for ix in (k,k+1)]
    m.face([far[k],far[k+1],mid[1],mid[0]],PAVING,.914,hint=UP)
    header=[mid[0],mid[1],near[k+1],near[k]]
    m.face(header,STONE,.871+.062*sin(k*.765+z),hint=UP)
    if k%2==0:
     # Fine joints divide the stone at the point of support.
     pad=[(x,h+.005,z0) for x,h,z0 in (near[k],mid[0])]
     detail.face(pad+[v(x+1j*z0+u*.015,h) for x,h,z0 in reversed(pad)],SOLID,.251,hint=UP)
   # Close both cheeks of the approach. The downhill side can be
   # appreciably taller than the upstream side in a steep ravine.
   for side,j in [(-1.,0),(1.,-1)]:
    l,r0=near[j],far[j]
    bot=min(y-.877,l[1]-1.932,r0[1]-.32)
    cheek=[l,r0,(r0[0],bot,r0[2]),(l[0],bot,l[2])]
    m.face(cheek,PIRKA,.824,hint=v(side*u))
    c.face(cheek)
    f.face(cheek,SOLID,shade(PIRKA,.834),hint=v(side*u))
  for side in (-1,1):
   at=p+e*n*(L-.72)+u*side*(d*.5+.175)
   m.box(at,n,1.66,.52,y-.1,y+.52,STONE,.87,tip=.10)
   c.box(at,n,1.64,.5,y-.12,y+.48)
 # Keep an individual colour scheme for every crossing. Use a
 # local stream for the fine joints to isolate their variation.
 import decks
 rng=random.Random(8407+rid*5461+int(z*1047.))
 if wood:
  pattern=[(rnd(-.012,.016),rnd(.78,1.023)) for _ in range(max(14,round(2*L/.32)))]
  decks.timber(m,detail,p,y,n,L,d,pattern,rng)
 else:
  pattern=[rnd(.79,1.) for _ in range(round(d/1.08))]
  decks.paved(m,detail,p,y,n,L,d,pattern,rng)
 c.box(p,n,2*L,d,y-.427,y+.012)
 f.box(p,n,L*2,d,y-.55,y,0,shade(WOOD if wood else STONE,.81))
def lined_bed(W,m,c,v0,v1,w0,w1,n0,n1,h0,h1,order):
 # Paved channel at Rimaqpampa (Beltrán-Caballero, p.124). Its seam
 # pattern and widths are inferred. The bottom shows in refraction.
 def point(t0,u,delta=.0):
  a=v0+n0*u*(w0*.5-.237)
  b=v1+n1*u*(w1*.5-.237)
  return v(mix(a,b,t0),mix(h0,h1,t0)+delta-1.576)
 edges=[(0.,-1.),(0.,1.),(1.,1.),(1.,-1.)]
 c.face([point(t,u) for t,u in edges])
 m.face([point(t,u,-.025) for t,u in edges],STONE,.412,hint=UP)
 count=4
 for j in range(count):
  s=order*count+j
  t0=j/count+.0021;t1=(j+1)/count-.0021
  offset=sin(s*.942)*.134
  knots=[-1.,-.342+offset,.416+offset,1.]
  for i,(a,b) in enumerate(zip(knots,knots[1:])):
   tint=.766+.093*sin(13*i+s*4.37)
   pts=[point(t0,a+.004),point(t0,b-.004),point(t1,b-.004),point(t1,a+.004)]
   m.face(pts,STONE,(.744*tint,.749*tint,.81*tint),hint=UP)
   for k in range(4):
    p=pts[k];q=pts[(k+1)%4]
    m.face([p,q,add(q,(0,-.113,0)),add(p,(0,-.113,0))],STONE,.444,two=True)
   W.quantity('channel_flags')
def river(W,rid):
 R=RIVERS[rid]
 B=W.stream
 # The upper Tullumayu is rebuilt after fitting the rock above the
 # crossing. Its draft is still used for density, vegetation and the
 # distribution of farms. Isolate the geometry from the start.
 upper=rid==1 and R[2][1]==-1230
 if upper:
  draft=Batch()
  W.puqro_old=[]
  W.puqro_dist=[]
 prev=None
 dist=0
 # shared tangents at bends prevent gaps along the top of the channel
 normals=[]
 for j,row in enumerate(R):
  a=pt(row[:2])
  before=U(a-pt(R[j-1][:2])) if j>0 else 0.
  after=U(pt(R[j+1][:2])-a) if j<len(R)-1 else 0.
  normals.append(U(before+after)*1j)
 seg=0
 edge_seg=0
 outside=random.Random(342718+rid)
 for j,(a,b) in enumerate(zip(R,R[1:])):
  start=pt(a[:2]);finish=pt(b[:2])
  N=ceil(abs(finish-start)/4.0)
  for l in range(N+1):
   if j and not l:continue
   t=l/N
   p=mix(start,finish,t)
   base=mix(a[2],b[2],t)
   n=U(mix(normals[j],normals[j+1],t))
   w=mix(a[3],b[3],t)
   near=rid<2 and -697<p.imag<985 or rid==3 and -1100<p.real<872 or rid==5 and -421<p.imag<1051
   raised=rid<2 and -532<p.imag<963 or rid==3 and -887<p.real<733 or rid==5 and -332<p.imag<876
   if prev is not None and abs(p.real)<RANGE-1 and abs(p.imag)<RANGE-1:
    q,b0,n0,w0=prev
    displaced=upper and -1355.<p.imag<=-882.
    if upper:B=draft if displaced else W.stream
    m=B.M(p);c=B.C(p);L=B.M(p,DETAIL);F=B.M(p,FAR)
    # Preserve the sequence of stones and sound sources along
    # the original surveyed reach. Each adjoining reach samples
    # its two banks separately, with continuous distance UVs.
    outer=max(abs(p.real),abs(p.imag))>=1343.
    if outer:
     edge_seg+=1
     marker=edge_seg
    else:
     seg+=1
     marker=seg
    length=abs(p-q);k=U(p-q)
    old=dist;dist+=length
    if displaced:
     if not W.puqro_dist:W.puqro_dist.extend((old,dist))
     else:W.puqro_dist[1]=dist
    for sign in (-1,1):
     u=p+n*sign*(w*.5+.13);v0=q+n0*sign*(w0*.5+.13)
     # Four bays on the west bank open onto the lower stone landing.
     if rid==0 and sign==1 and a[1]==154 and 3<=l<=6:continue
     if raised:
      facing=ASHLAR if -184<p.imag<485 else POLY
      outward=sign*n
      for typ,h0,h1,dep,layout in [(facing,-1.91,.083,1.075,0),(STONE,.084,.17,.99,1)]:
       e1=n*dep*.5*sign;e2=n0*dep*.5*sign
       poly0=[v(v0-e2,b0+h0),v(u-e1,base+h0),v(u-e1,base+h1),v(v0-e2,b0+h1)]
       sy=TEX_SCALE[typ][1]
       uv=[(old/4.9,-h0/sy),(dist/4.9,-h0/sy),(dist/4.9,-h1/sy),(old/4.9,-h1/sy)]
       # Mark the inside face of each lining in metres above the
       # adjacent water surface. Negative values identify these faces
       # even at the coping. Keep UVs continuous along the entire reach.
       level=[h-(-1.244)-4. for h in (h0,h0,h1,h1)]
       m.face(poly0,typ,(.82,.84,.84),uv,hint=v(-outward),mask=level)
       poly1=[v(v0-e2,b0+h1),v(u-e1,base+h1),v(u+e1,base+h1),v(v0+e2,b0+h1)]
       poly2=[v(v0+e2,b0+h1),v(u+e1,base+h1),v(u+e1,base+h0),v(v0+e2,b0+h0)]
       if layout:
        m.face(poly1,typ,.92,hint=UP);c.face(poly1)
        fcs=[color(.61),color(.61),color(.52),color(.52)]
        F.face(poly1,0,.49,hint=UP,cs=fcs)
        for tt in (.0,.3333,.66667):
         center=mix(v0,u,tt)
         yy=mix(b0,base,tt)+h1
         edge0=U(mix(n0,n,tt))*.487
         L.face([v(center-edge0,yy+.005),v(center+edge0,yy+.005),v(center+edge0+k*.017,yy+.005),v(center-edge0+k*.017,yy+.005)],SOLID,.24,hint=UP)
       m.face(poly2,typ,.85,hint=v(outward))
       c.face(poly0);c.face(poly2)
      W.shade(u,v0,.46,.23,.64)
     # Irregular water-worn boulders line the uncanalized sections
     elif not near and marker%2==0:
      if outer:W.river_edge.append((u,outside.uniform(.35,1.29)))
      else:W.stones.append((u,rnd(.35,1.29)))
    # The central channel is shallow enough for a bounding animal.
    a1=q-n0*w0*.5; a2=q+n0*w0*.5
    b1=p-n*w*.5; b2=p+n*w*.5
    if rid==1 and 333<p.imag<375:
     lined_bed(W,m,c,q,p,w0,w,n0,n,b0,base,seg)
    points=(v(a1,b0-1.244),v(a2,b0-1.244),v(b2,base-1.244),v(b1,base-1.244))
    B.M(p,WATER).face(points,SOLID,WHITE,[(0,old),(w0,old),(w,dist),(0,dist)],UP,mask=[0,1,1,0])
    F.face(points,0,(.24,.375,.386),hint=UP)
    if not marker%4:
     W.add_effect('spring',p,base-1.17,rid)
     if displaced:W.puqro_old.append(('effects',W.effects[-1]))
   prev=(p,base,n,w)
 for z,width,wood in BRIDGES[rid]:
  if upper and z in (-1200.,-1022.):
   counts={k:len(getattr(W,k))for k in ('effects','map_land','paths','waypoints','excluded')}
   bridge(W,draft,rid,z,width,wood)
   for k,n in counts.items():W.puqro_old.extend((k,item)for item in getattr(W,k)[n:])
  else:bridge(W,W.stream,rid,z,width,wood)
def west_ascent(W):
 # At the Saphi crossing the deck sits askew to the ascent. Fan the
 # pavement out from the lower landing to meet the west abutment.
 # The uphill flights and the Qarmenqa landing are built in hillside.
 p,y,width,river=river_at(RIVERS[0],-515)
 across=river*1j
 start=p+across*(width*.5+1.38-.65+.55)
 foot=-606.79-510.851j
 up=U(-665.45-497.08j-foot)
 end=foot-up*1.46
 a=river*2.364;b=-1j*up*1.654
 low=deck(0,-515,next(d for z,d,_ in BRIDGES[0] if z==-515))+.038;hi=26.588
 def point(t,k):
  return mix(start+a*k,end+b*k,t)
 def height(t):
  return mix(low,hi,t)
 def corner(t,k,h=.0):
  return v(point(t,k),height(t)+h)
 spread=outline([start-a,end-b,end+b,start+a])
 # Lower the soil just under the flagstones. Stay clear of the water
 # and ease the shoulders into the old bank.
 s,X,Z,D,f=segment(start,end,5.23)
 aim=U(end-start)
 along=(X-start.real)*aim.real+(Z-start.imag)*aim.imag
 blend=ss(-.14,.79,along)*(1.-ss(abs(end-start),abs(end-start)+1.23,along))
 blend*=ss(4.26,1.915,D)
 grade(W.height,s,mix(low,hi,f)-.157,blend)
 # Ease the downhill bank into the splayed side of the flagstones.
 # The course crosses a contour. A parallel strip on the west side
 # alone would leave an unintended step on the trail below it.
 offset=((X-start.real)+1j*(Z-start.imag))/river
 corner1=end+b
 edge=(corner1-start-a)/river
 frac=np.clip(offset.imag/edge.imag,0.,1.)
 toe=offset.real-abs(a)-frac*edge.real
 bank=mix(low,hi,frac)-.114-.068*np.maximum(0.,toe)
 blend=ss(-1.24,.21,offset.imag)*ss(edge.imag+1.58,edge.imag-.27,offset.imag)
 blend*=ss(-2.15,-.48,toe)*ss(3.47,.29,toe)
 grade(W.height,s,np.maximum(W.height[s],bank),blend)
 # Fit the final timber ends into the upper bank, at the upstream
 # corner of this oblique crossing.
 alpha=ss(-1.54,-.625,offset.imag)*ss(1.081,.31,offset.imag)*ss(3.39,2.41,np.abs(offset.real))
 grade(W.height,s,np.minimum(W.height[s],low-.158),alpha)
 W.paint(spread,'pave',1.,.615)
 W.avoid(rectpoly(-612.5-508.5j,U(-17+7j)*1j,5.72,abs(-17+7j)+4.))
 m=W.stream.M(end);c=W.stream.C(end);far=W.stream.M(end,FAR)
 for j in range(9):
  r0=j/9.;r1=(j+1)/9.
  plane0=[(r0,-1.),(r1,-1.),(r1,1.),(r0,1.)]
  c.face([corner(t,k) for t,k in plane0])
  m.face([corner(t,k,-.028) for t,k in plane0],STONE,.444,hint=UP)
  far.face([corner(t,k) for t,k in plane0],SOLID,shade(PAVING,.931),hint=UP)
  # Alternating offsets keep the joints broken. Seven pieces per
  # course, from the broad outer headers to the inner stretchers.
  line=[-1.]+[-1.+(i+(.335 if j%2 else -.114))*2./7 for i in range(1,7)]+[1.]
  for k0,k1 in zip(line,line[1:]):
   q=[(r0+.0009,k0+.0023),(r1-.0009,k0+.0023),
      (r1-.0009,k1-.0023),(r0+.0009,k1-.0023)]
   color0=rnd(.821,1.016)
   m.face([corner(t,k) for t,k in q],STONE,color0,hint=UP)
   for i in range(4):
    pair=(q[i],q[(i+1)%4])
    depth=.515 if (i==0 and k0==-1.) or (i==2 and k1==1.) else .038
    m.face([corner(t,k) for t,k in pair]+[corner(t,k,-depth) for t,k in reversed(pair)],STONE,.679,two=True)
def build(W):
 W.river_edge=[]
 for i in range(len(RIVERS)):river(W,i)
 import waterworks
 waterworks.court(W)
 import gutters
 gutters.reserve(W)
 west_ascent(W)
 W.log('rivers, bridges, drains')

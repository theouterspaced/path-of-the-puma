"""Battered walls, interior courts, lintels and steep grass roofs. Axes are
complex ground vectors. The public facade of a hall faces local +Z."""
from city import *
import lintels,chambers,maruri
def bar(m,a,b,y,h,w,mat=WOOD,c=WHITE,base=True):
 m.box((a+b)*.5,U(b-a),abs(b-a),w,y,y+h,mat,c,base=base)
def pier(M,C,a,b,h0,h1,w,mat,c,depth=.08):
 u=U(b-a)*1j
 for f in (-1,1):
  j=u*f*w*.5;i=u*f*(w*.5-depth)
  M.face((v(a+j,h0),v(b+j,h0),v(b+i,h1),v(a+i,h1)),mat,c,hint=v(u*f))
 for p,t in ((a,-1),(b,1)):
  M.face((v(p-j,h0),v(p+j,h0),v(p+i,h1),v(p-i,h1)),mat,c,hint=v(U(b-a)*t))
 M.face((v(a-i,h1),v(a+i,h1),v(b+i,h1),v(b-i,h1)),mat,c,hint=UP)
 if C:C.box((a+b)*.5,U(b-a),abs(b-a),w-.06,h0,h1)
def face_panel(M,p,q,u,f,h0,h1,offset0,offset1,mat,c,shade0=1.,shade1=1.,shift=0,scale=1.,roof_y=None,plaster=None,wall_base=None,room=.0):
 # A single wall panel. Extend the local horizontal coordinates across openings so courses align.
 a,b=p
 d,e=q
 pts=[v(a+u*offset0,h0),v(b+u*offset0,h0),v(e+u*offset1,h1),v(d+u*offset1,h1)]
 sx,sy=TEX_SCALE[mat]
 axis=u*(-1j)
 uv=[((dot(z,axis)+shift)/sx,-(y+shift*.067)/sy*scale) for z,y in [(a,h0),(b,h0),(e,h1),(d,h1)]]
 # Mask values above two encode distance below the eaves on outside faces.
 distance=None if roof_y is None else [2.+roof_y-h0]*2+[2.+roof_y-h1]*2
 if wall_base is not None and mat==ASHLAR:
  # The lowest bed begins at the sill, even where the terrain falls.
  uv=[(x0,ty+wall_base/sy) for x0,ty in uv]
 cols=vertex_tint(color(c),shade0,shade1)
 if plaster is not None:
  # Height above the base of the earth finish. The colour alpha of
  # uncoated clay (such as ceramics) remains one.
  if mat==CLAY:
   cols=[(*col,min(.944,max(.0,(h-plaster)/7.25))) for col,h in zip(cols,[h0,h0,h1,h1])]
  elif mat==PIRKA and f>0:
   cols[2]=cols[3]=color((.936,.941,.927),shade1)
 M.face(pts,mat,c,uv,hint=v(u*f),cs=cols,mask=distance,t=room)
def surround(M,p,u,h,w,rise,basew,mat=STONE,c=.85,double=False):
 # Fitted sill stones and sloped uprights, optionally a recessed second jamb.
 n=u*1j
 topw=w*.74
 for row in range(2 if double else 1):
  pp=p+n*(row*.105)
  dep=.22-row*.05
  o=.26+row*.39
  bw=.35 if double else .29
  for sign in [-1,1]:
   a=pp+sign*u*(w*.5+o-.22)
   b=pp+sign*u*(topw*.5+o-.22)
   pts=[v(a,h),v(a+u*bw*sign,h),v(b+u*bw*sign-n*.115,h+rise+row*.3),v(b-n*.115,h+rise+row*.3)]
   M.face(pts,mat,c,hint=v(n))
   for ii,side in [(0,-1),(1,1)]:
    i1=ii;i2=3-ii
    M.face((pts[i1],pts[i2],add(pts[i2],v(-n*dep)),add(pts[i1],v(-n*dep))),mat,color(c,.78),hint=v(side*sign*u))
  M.box(pp-n*.187,u,topw+2*(o+bw+.014),.51,h+rise+row*.3-.012,h+rise+.275+row*.3,mat,c,True)
 # Dark threshold
 M.box(p-n*.32,u,w+.26,.97,h-.05,h+.085,STONE,.81,False)
def portal_wall(W,M,L,C,p,u,width,y,h,thick,mat,c,holes=[],adobe=None,finery=0,batter=.048,niches=False,mitred=False,sheltered=True,room=.0,ports=None,lining=None):
 # Holes = (local horizontal centre, bottom width, opening height)
 n=u*1j
 edge=width*.5
 frame=lintels.fit(width,holes,finery,thick,h)
 out=h*batter
 cap=min(h*.6,.846 if mat==PIRKA else 1.02) if adobe is not None else 0.
 def pos(t,offset=0.):
  # A freestanding gate has finished reveals. Faces at a shared
  # building corner recede together along their true mitre.
  if mitred and abs(abs(t)-edge)<1.e-5:
   t-=copysign(offset,t)
  return p+u*t
 def side_at(a,b,ta,tb,h0,h1,f,layer,shade):
  if frame and f==1:
   # Widen the opening at the front of the wall only. Keep the inner
   # aperture, interior floor and collision consistent across variants.
   if h1<=frame.rise+.0001:
    gap=frame.allowance
    upper=gap
    if h1>frame.rise-.0001:
     h1+=frame.header
     upper-=frame.header*frame.slope
    if a>-edge+.001:a+=gap
    if ta>-edge+.001:ta+=upper
    if b<edge-.001:b-=gap
    if tb<edge-.001:tb-=upper
   elif h0>=frame.rise-.0001:
    h0+=frame.header
  d0=-h0*batter if f==1 else -thick
  d1=-h1*batter if f==1 else -thick
  if ports:
   z0,z1,za,zb=[dot(pos(x,-d)-p,u) for x,d in [(a,d0),(b,d0),(ta,d1),(tb,d1)]]
   if chambers.panel(M,L,ports,p,u,y,h,thick,batter,z0,z1,za,zb,h0,h1,f,layer,shade,room):return
  face_panel(M,(pos(a,-d0),pos(b,-d0)),(pos(ta,-d1),pos(tb,-d1)),n,f,y+h0,y+h1,d0,d1,layer,shade,
   (.72 if h0<=.05 else .97)*(.5 if f<0 else 1.),(.74 if h1>h-.48 and f<0 else 1.)*(.55 if f<0 else 1.),roof_y=y+h if f>0 and sheltered else None,
   plaster=(y+cap if f>0 and mat==PIRKA else y-3.162) if adobe is not None else None,wall_base=y,room=room if f<0 else .0)
 def block(a,b,ta,tb,h0,h1):
  if b-a<.001:return
  for f in (1,-1):
   if adobe is not None and h0<cap:
    t=(cap-h0)/(h1-h0)
    s=mix(a,ta,t);e=mix(b,tb,t)
    side_at(a,b,s,e,h0,cap,f,mat,c)
    side_at(s,e,ta,tb,cap,h1,f,CLAY,adobe)
   else:side_at(a,b,ta,tb,h0,h1,f,CLAY if adobe is not None else mat,adobe if adobe is not None else c)
  parts=chambers.window_parts(ports,a,b,h0,h1) if ports else []
  if parts:
   for piece in parts:solid(*piece)
  else:solid(a,b,ta,tb,h0,h1)
 def solid(a,b,ta,tb,h0,h1):
  if (b-a)*(h1-h0)>1.05:
   # Keep the occlusion plane behind the deepest internal cut and
   # inside the batter at the upper courses.
   depth=thick*(.481 if ports and len(ports)>2 and ports[0] else .712)
   inner=-n*depth
   W.visibility.add(p,[v(pos(x,depth)+inner,y+rise) for x,rise in [(a,h0),(b,h0),(tb,h1),(ta,h1)]])
  if C is not None:
   left=(a+ta)*.5;right=(b+tb)*.5
   C.box(pos((left+right)*.5)-n*(thick*.51),u,right-left,thick*.94,y+h0,y+h1)
 if holes:
  a=ta=-edge
  for t,w,rise in holes:
   l=t-w*.5;tl=t-w*.37
   block(a,l,ta,tl,0,rise)
   a=t+w*.5;ta=t+w*.37
   if frame:
    lintels.surround(M,L,p+u*t,u,y,w,thick,batter,frame,c,room,lining)
   else:
    for xx,bx,f in ((l,tl,1),(a,ta,-1)):
     pts=[v(pos(xx),y),v(pos(bx)-n*batter*rise,y+rise),v(pos(bx)-n*thick,y+rise),v(pos(xx)-n*thick,y)]
     if adobe is not None and cap<rise:
      top=mix(xx,bx,cap/rise)
      a1=v(pos(top)-n*batter*cap,y+cap);a2=v(pos(top)-n*thick,y+cap)
      M.face((pts[0],a1,a2,pts[-1]),mat,color(c,.75),hint=v(f*u),t=room)
      finish=color(adobe,.775)
      wash=[(*finish,alpha) for alpha in (.0,(rise-cap)/7.25,(rise-cap)/7.25,.0)] if mat==PIRKA else [(*finish,.756)]*4
      M.face((a1,pts[1],pts[2],a2),CLAY,finish,hint=v(f*u),cs=wash,t=room)
     else:M.face(pts,mat,color(c,.75),hint=v(f*u),t=room)
    # Lintel underside, visible when passing through the doorway.
    if adobe is not None or (mitred and mat==PIRKA):
     lintels.hewn(M,p+u*t,u,y,w,rise,thick,batter)
    else:
     M.face([v(pos(xx)-n*z,y+rise) for xx,z in [(tl,rise*batter),(ta,rise*batter),(ta,thick),(tl,thick)]],STONE,.66,hint=DOWN)
   W.shade(pos(t)-n*.28,w=w*.47,t=.29)
  block(a,edge,ta,edge,0,rise)
  block(-edge,edge,-edge,edge,rise,h)
 else:block(-edge,edge,-edge,edge,0,h)
 # Close the jamb ends of isolated portals and join the wall tops.
 if not mitred:
  for t,e in ((-edge,-1),(edge,1)):
   a=pos(t)
   M.face((v(a,y),v(a-n*thick,y),v(a-n*thick,y+h),v(a-n*out,y+h)),mat,c,hint=v(e*u))
 M.face([v(z,y+h) for z in [pos(-edge,out)-n*out,pos(edge,out)-n*out,pos(edge,thick)-n*thick,pos(-edge,thick)-n*thick]],mat,c,hint=UP)
 if L is not None and niches and not holes:
  count=max(1,min(10,int(width/2.8)))
  for j in range(count):
   off=(j-(count-1)*.5)*(width-1.)/count
   niche(L,p+u*off-n*(thick+.01),-u,y+min(1.1,h*.36),.84,min(h*.38,1.44),material=mat)
def niche(L,p,u,base,w,h,material=STONE):
 # Narrow ceremonial recesses cut into the inward-facing surface.
 n=u*1j
 a=p-u*w*.5;b=p+u*w*.5;c=p+u*w*.37;d=p-u*w*.37
 L.face((v(a,base),v(b,base),v(c,base+h),v(d,base+h)),material,.235,hint=v(n))
 for q,t,f in [(a,d,-1),(b,c,1)]:
  L.face((v(q,base),v(t,base+h),v(t+n*.153,base+h),v(q+n*.153,base)),material,.49,hint=v(-u*f))
 L.box(p+n*.08,u,w+.23,.216,base-.13,base+.02,material,.86)
 L.box(p+n*.077,u,w*.74+.19,.209,base+h-.01,base+h+.124,material,.7,True)
def gable_end(W,p,axis,w,d,y,rise,ez,M,L,C,F,outer,inner,fabric,tint,rank,finish=None):
 # Thick, sloping gables close the space up to the inner surface of
 # the thatch. At the foot, each face meets the uppermost wall course.
 n=1j*axis
 x=w*.5-outer
 z=d*.5-outer
 ix=w*.5-inner
 iz=d*.5-inner
 taper=min(.235,.49*(inner-outer))/rise
 def surface(ex,span,slope):
  foot=(1.-span/ez)*rise
  nodes=[(-span,.004),(span,.004),(span,foot+.044),(.0,rise+.044),(-span,foot+.044)]
  return [v(p+axis*(ex-slope*h)+n*z0,y+h) for z0,h in nodes]
 outerface=surface(x,z,taper)
 inside=surface(ix,iz,.0)
 def texture(pts):
  sx,sy=TEX_SCALE[fabric]
  return [(dot(complex(xx,zz),-n)/sx,-yy/sy) for xx,yy,zz in pts]
 uv=texture(outerface)
 cols=[color(tint,k) for k in (1.,1.,.736,.691,.736)]
 if fabric==CLAY:cols=[(*col,.853) for col in cols]
 M.face(outerface,fabric,tint,uv,v(axis),cs=cols)
 if finish:maruri.gable(M,inside,fabric,axis,tint,*finish,rise)
 else:M.face(inside,fabric,(*color(tint,.457),.853),texture(inside),v(-axis))
 F.face(outerface,fabric,tint,uv,v(axis),cs=cols)
 C.face(outerface)
 W.visibility.add(p,[inside[0],inside[1],inside[3]])
 for i,j,sign in ((1,2,1.),(0,4,-1.)):
  M.face((outerface[i],outerface[j],inside[j],inside[i]),fabric,color(tint,.76),hint=v(n*sign))
  beam=p+axis*(x+.11)+n*(ez-.09)*sign
  tip=p+axis*(x+.078-taper*rise)
  L.capsule(v(beam,y-.089),v(tip,y+rise-.06),.084,.072,BARK,.719,6)
 # Short timber ends through the upper courses support the eave.
 hshift=sin(p.real*.393+p.imag*.823)
 for i in ([-1,1] if hshift>-.28 or rank else [0]):
  offset=i*z*.411
  height=rise*(.371 if i else .517)
  center=p+axis*(x-height*taper)+n*offset
  L.box(center-axis*.093,n,.209,.734,y+height-.104,y+height+.104,WOOD,.728,True)
  if rank:
   L.box(center+axis*.162,n,.246,.091,y+height-.118,y+height+.122,REED,.814,True)
 L.box(p+axis*(x-rise*taper-.032),n,.236,.883,y+rise-.224,y+rise+.037,BARK,.749,True)

def roof(W,p,u,w,d,y,rise,c,hip=1.,fancy=0,over=1.,complete=True,wall=(.105,.53,CLAY,(.911,.813,.76)),finish=None):
 W.roofs.append([*xz(p),*xz(u),w,d,y,rise,*c,hip,fancy,over,int(complete)])
 # Four thick sloping rafts with individual end hips and bound thatch ridges.
 M=W.batch.M(p);L=W.batch.M(p,DETAIL);F=W.batch.M(p,FAR);C=W.batch.C(p)
 n=u*1j
 ex=(w*.5+over);ez=d*.5+over
 k=min(ex*.88,ez*hip)
 ridge=ex-k
 thickness=.28+min(.25,ez*.036)+fancy*.037
 top=y+rise
 complete=bool(complete)
 rr=[]
 for sign in (1,-1):
  U=u*sign;N=n*sign
  a=p-U*ex+N*ez;b=p+U*ex+N*ez
  qt=p+U*ridge;st=p-U*ridge
  portals=[(a,y),(b,y),(qt,top),(st,top)]
  rr.append((portals,N,ex,ridge))
  if k>.01:
   rr.append(([(b,y),(p+U*ex-N*ez,y),(qt,top)],U,ez,0))
  else:
   gable_end(W,p,U,w,d,y,rise,ez,M,L,C,F,*wall,fancy,finish)
 for index,(portals,N,hw,rw) in enumerate(rr):
  slen=(abs(dot(portals[0][0]-p,N))**2+rise**2)**.5
  points=[v(q,h+thickness) for q,h in portals]
  raw=[v(q,h) for q,h in portals]
  x0=rnd(.0,.65)
  scale=rnd(3.3,5.2)
  uv=[(x0,1.),(x0+2*hw/scale,1.),(x0+(hw+rw)/scale,1.-slen/4.5),(x0+(hw-rw)/scale,1.-slen/4.5)][:len(points)]
  if complete or index==0:
   M.face(points,STRAW,c,uv,hint=UP,cs=[color(c,1.04),color(c,1.04),color(c,.84),color(c,.84)])
   M.face(raw,STRAW,color(c,.477),uv,hint=DOWN)
   # The upper binding bears on both the wall plate and transverse
   # poles. Close the soffit between the drip line and those plates.
   inset=over+(.239 if not fancy else .398)
   end=-N*1j
   a,b=portals[0][0],portals[1][0]
   ai=a+(end-N)*inset
   bi=b-(end+N)*inset
   if not hip:
    ai-=end*inset
    bi+=end*inset
   soffit=[raw[0],raw[1],v(bi,y+.014),v(ai,y+.014)]
   M.face(soffit,STRAW,color(c,.646),wuv(2*hw/3.184,inset/3.411),DOWN)
   if fancy>0:
    L.capsule(v(ai,y-.032),v(bi,y-.032),.123,.116,BARK,.71,7)
   C.face(points);C.face(raw)
   W.visibility.add(p,[v(q,h+thickness*.51) for q,h in portals])
   F.face(points,STRAW,c,uv,hint=UP,cs=[color(c,1.03),color(c,1.03),color(c,.83),color(c,.83)])
   # Strong eave silhouette. The uneven fringe belongs to the near mesh.
   fascia=[raw[0],raw[1],points[1],points[0]]
   M.face(fascia,STRAW,color(c,.78),wuv(2*hw/2.4,.18),v(N),cs=vertex_tint(c,.47,.88))
   C.face(fascia)
   F.face(fascia,SOLID,shade(STRAW,c,.565),hint=v(N))
   a,b=portals[0][0],portals[1][0]
   D=(b-a)/abs(b-a)
   if len(raw)==4 and (not hip or not complete):
    for j,jj,sign in [(0,3,-1),(1,2,1)]:
     endcap=[raw[j],raw[jj],points[jj],points[j]]
     M.face(endcap,STRAW,color(c,.66),wuv(slen/2.4,.18),v(D*sign))
     F.face(endcap,SOLID,shade(STRAW,c,.634),hint=v(D*sign))
    if not complete:
     # Exposed edges of a single course already laid on the frame.
     cut=[raw[2],raw[3],points[3],points[2]]
     M.face(cut,STRAW,color(c,.76),wuv(2*rw/2.4,.16),v(-N))
     F.face(cut,SOLID,shade(STRAW,c,.74),hint=v(-N))
   clumps=ceil(2*hw/(.22 if fancy else .34))
   end=v(a+N*.019,y-.012)
   for j in range(clumps):
    frac=(j+1)/clumps
    start=end
    tip=rnd(-.063,.002)
    end=v(mix(a,b,frac)+N*rnd(.009,.028),y+tip)
    h=.83*thickness
    pts=[start,end,v(mix(a,b,frac)+N*.007,y+h),v(mix(a,b,j/clumps)+N*.007,y+h)]
    L.face(pts,STRAW,color(c,rnd(.52,.82)),wuv(rnd(.082,.178),.175),v(N))
   # Bound ridge seams, leading from the four corners to the main peak.
   if len(points)==4 and hip:
    for j,jj in ((0,3),(1,2)):
     L.capsule(points[j],points[jj],.12,.15,STRAW,color(c,.73),6,round=True)
  else:
   # A roof under construction. Leave part of the timber frame visible.
   beam_n=max(3,int(hw*2/.88))
   for i in range(beam_n+1):
    k1=i/beam_n
    a=mix(portals[0][0],portals[1][0],k1);b=mix(portals[-1][0],portals[2][0],k1)
    M.capsule(v(a,y),v(b,top),.082,.06,WOOD,.85,5)
    # Keep the exposed frame under the one thatched slope at a distance.
    step=N*1j
    F.face([v(a-step*.082,y),v(a+step*.082,y),v(b+step*.06,top),v(b-step*.06,top)],
           WOOD,.85,hint=UP,t=-19.,two=True)
   for j in range(1,7):
    t=j/7
    a=mix(portals[0][0],portals[-1][0],t)
    b=mix(portals[1][0],portals[2][0],t)
    L.capsule(v(a,mix(y,top,t)+.04),v(b,mix(y,top,t)+.04),.045,.043,BARK,.8,4)
 if ridge>.12:
  M.capsule(v(p-u*ridge,top+thickness),v(p+u*ridge,top+thickness),.224,.224,STRAW,color(c,.84),7,round=True)
  if fancy>0:
   for s in (-1,1):
    end=p+u*(ridge-.19)*s
    L.capsule(v(end-u*s*.7,top-.1),v(end+u*s*.38,top+thickness+.45),.102,.091,WOOD,.68,7)
 # Rafters and tie beams support the steep pitch. Short rafters extend past the wall face.
 count=max(3,round((w-.65)/2.36))
 for i in range(count+1):
  a=p+u*((w-.65)*(i/count-.5))
  L.capsule(v(a-n*(ez-.05),y-.045),v(a+n*(ez-.05),y-.045),.086,.086,BARK,.72,5)
  if abs(dot(a-p,u))<ridge:
   for s in (1.,-1.):
    L.capsule(v(a+s*n*(ez-.06),y-.035),v(a,top-.075),.068,.058,WOOD,.8,5)
 return top+thickness
def hall(W,p,u,w,d,style='home',doors=None,h=None,hip=None,gold=False,band=False,y=None,phase=1.0,decor=0,c=None,temple=None,eaves=None,fabric=None,finish_code=None):
 # One undivided rectangular room with a sheltered threshold.
 spec={
 'home':(2.69,.49,0,.72),
 'store':(2.22,.47,0,.48),
 'work':(3.1,.54,0,.63),
 'court':(3.55,.66,1,.77),
 'royal':(4.2,.79,2,.78),
 'long':(4.96,.91,2,.80),
 'shrine':(4.32,.92,3,.76),
 'sun':(5.56,.98,4,.89)}
 height,thick,fin,baseHip=spec[style]
 assert w>2.9 and d>2.6 and abs(abs(u)-1)<.00001
 n=u*1j
 if h is None:h=height*rnd(.962,1.051)
 if hip is None:hip=baseHip if fin>=2 or r.random()>.42 else 0.
 if doors is None:doors=max(1,round((w-2.5)/(5.6 if fin>0 else 7.8))) if style in ('long','work','court') else 1
 if c is None:c=choose((.98,.98,1.),(.91,.9,.86),(.9,.93,.98),(.97,.965,.94))
 adobe=None
 if not fin:
  mat=PIRKA
  adobe=choose((.89,.84,.74),(.98,.97,.93),(.92,.815,.62),(.83,.70,.61),(.8,.84,.87),(.89,.78,.73))
  if style=='store' or r.random()<.13:adobe=None
  # Earthen washes, plain lime-rich clay, occasional hematite red surfaces.
  # Choose by site so texture changes leave parcel placement deterministic.
  if adobe is not None and style!='store':
   value=sin(p.real*647.3+p.imag*86.2)
   if value>.76:adobe=(.756,.367,.268)
   if value<-.73:adobe=(1.,1.19,1.38)
   if -.31<value<-.18:adobe=(.938,.634,.382)

 else:
  mat=ASHLAR if fin>1 else choose(ASHLAR,POLY,ASHLAR)
  if style=='sun' or style=='shrine':c=(.78,.80,.83)
  if style=='court' and rnd(0,1)<.15:adobe=(.96,.93,.82)
 if fabric is not None:
  mat=fabric;adobe=None
 x0=w*.5;z0=d*.5
 site=rectpoly(p,u,w,d)
 if y is None:
  back=W.y(p-n*z0);front=W.y(p+n*z0)
  y=front*.4+W.y(p)*.45+back*.15
 W.flatten(site,y,1.,max(2.7,min(5.,d*.41)))
 W.paint(site,'road',1.,2.3)
 W.paint(site,'shade',.465,1.85)
 W.track(p+n*z0,p+n*(z0+2.5),2.1,False,.86)
 W.add_house(p,u,w,d,fin)
 W.quantity('roofed_rooms')
 W.quantity('accessible_doors',doors)
 # Foundation plinth. The paired stone slopes finish in a thinner top course.
 M=W.batch.M(p);F=W.batch.M(p,FAR);L=W.batch.M(p,DETAIL);C=W.batch.C(p)
 door_h=min(h*.735,1.76+fin*.29+(style=='long')*.53)
 door_w=min(w/doors-.88,(1.46+.36*fin)*(1.13 if style=='long' else 1.))
 if style=='store':door_w=1.18
 pitch=w/(doors+.1)
 openings=[((i-(doors-1)*.5)*w/(doors+.1),door_w,door_h) for i in range(doors)]
 if temple:
  pitch,door_w,door_h=chambers.door_set(temple,w)
  openings=[((i-(doors-1)*.5)*pitch,door_w,door_h) for i in range(doors)]
 lift=.075 if fin<2 else .113
 M.box(p,u,w+.24,d+.24,y-.57,y+lift,mat,color(c,.7))
 C.box(p,u,w+.23,d+.23,y-.58,y+lift)
 W.visibility.add(p,[v(q,y-.08) for q in plane(p,u,w,d)])
 y+=lift
 a,b,s,t=plane(p,u,w,d)
 # The closely spaced paired rooms at Qorikancha leave less room
 # for projecting rafters than the principal hall or the royal courts.
 if eaves is None:eaves=(.565,.895,.895,.761,1.11)[fin]
 # Interior faces share a four-texel record of their daylight openings.
 # Negative integers below -31 are reserved for these room addresses.
 room=-32.-len(W.daylights)
 W.daylights.append((p.real,p.imag,u.real,u.imag,
                    w,d,y,h,thick,doors,pitch,door_w,
                    door_h,eaves,phase,fin+{'C':.125,'E':.25}.get(temple,0)))
 # interior earthen flooring
 M.face([v(q,y+.012) for q in plane(p,u,w-thick*.88,d-thick*.88)],DIRT,.62 if not fin else .69,hint=UP,t=room)
 for j,(A,D,ax,len0) in enumerate([(a,b,u,w),(b,s,-n,d),(s,t,-u,w),(t,a,n,d)]):
  portal_wall(W,M,L,C,(A+D)*.5,ax,len0,y,h,thick,mat,c,openings if j==0 else [],adobe,fin,batter=.043 if fin else .036,niches=(finish_code is None and not temple and j==2 and (fin or decor) and style not in ("court","royal","long") and (style!="shrine" or doors!=2)),mitred=True,sheltered=bool(hip) or j in (0,2),room=room,ports=chambers.plan(temple,j,w,d) if temple else maruri.profiles(style,j,w,d,h,adobe,thick,room,openings,finish_code),
              lining=(SILVER if temple in ('A','B') else GOLD) if temple else None)
  if gold:
   bar(M,A-ax*1j*(h*.042-.033),D-ax*1j*(h*.042-.033),y+h-.76,.41,.075,GOLD,1.)
  if band and j==0:
   base=y+h-.78
   M.face((v(A-n*.095,base),v(D-n*.095,base),v(D-n*.095,base+.5),v(A-n*.095,base+.5)),TEXTILE,1.,wuv(w/2.1,.5),v(n))
  if decor and j==0:
   for x in (-(w*.5-1.11),w*.5-1.11):
    z=p+n*(z0-.065)+x*u
    L.capsule(v(z-.71*u,y+h-.52),v(z+.71*u,y+h-.52),.055,.055,WOOD,.87,5)
    l=1.27 if decor==1 else 1.92
    z+=n*.18
    ta=y+h-.54
    L.face([v(z-.51*u,ta-l),v(z+.51*u,ta-l),v(z+.51*u,ta),v(z-.51*u,ta)],TEXTILE,1.,wuv(.74,1.0),v(n),two=True)
 # Distant silhouette
 # Preserve the value range, angle and shadow of the eaves at a distance.
 # Separate door polygons let even small compounds retain readable openings.
 for A,D,ax in ((a,b,u),(b,s,-n),(s,t,-u),(t,a,n)):
  out=ax*1j
  indent=h*(.043 if fin else .036)
  face_panel(F,(A,D),(A+ax*indent,D-ax*indent),out,1,y-1.52,y+h+.23,.0,-indent,CLAY if adobe is not None else mat,
    adobe if adobe is not None else c,.64,.991,roof_y=y+h+.23)
 if phase<1.:F.face([v(q,y+h-.072) for q in (a,b,s,t)],0,(.23,.18,.112),hint=UP)
 for i in range(doors):
  if doors>0:
   x,ww,hh=openings[i];q=p+n*(z0+.06)+u*x
   F.face([v(q-ww*.48*u,y),v(q+ww*.48*u,y),v(q+ww*.37*u,y+hh),v(q-ww*.37*u,y+hh)],0,(.135,.095,.06),hint=v(n))
 rise=(z0+eaves)*rnd(1.18,1.435)
 if style in ('long','sun'):rise=min(rise,10.65)
 straw=choose((.77,.738,.703),(.85,.9,.957),(.762,.761,.801),(.992,.998,.96),(.928,.86,.77))
 wall=(h*(.043 if fin else .036),thick,CLAY if adobe is not None else mat,adobe if adobe is not None else c)
 finish=(room,y,h) if style in ('long','royal','court') or finish_code is not None else None
 top=roof(W,p,u,w,d,y+h-.009,rise,straw,hip,fin,eaves,phase>=1,wall,finish)
 if style=='long' and phase>=1.:
  import joinery
  joinery.great_hall(W,p,u,w,d,y,h,rise,hip,eaves,doors)
 # Reserve the interior for pottery, textile displays and bedding.
 W.courts.append((p,u,w,d,y,style,doors))
 return top
def thresholds(W):
 # A neighbouring cut may regrade the land directly under a room. Restore
 # the finished earthen level under each plinth, transitioning to the street
 # over a short distance. Where aprons meet, only the nearest foundation
 # affects the grade. A separate base field avoids dependency on build order.
 dist=np.full_like(W.height,1.93)
 level=W.height.copy()
 for p,u,w,d,y,style,doors in W.courts:
  x=p.real;z=p.imag
  width=.5*(w*abs(u.real)+d*abs(u.imag))
  depth=.5*(w*abs(u.imag)+d*abs(u.real))
  sel=rect(x-width,z-depth,x+width,z+depth,2.1)
  X,Z=layout(sel)
  X-=x;Z-=z
  a=np.abs(X*u.real+Z*u.imag)-w*.5
  b=np.abs(-X*u.imag+Z*u.real)-d*.5
  delta=np.hypot(np.maximum(0.,a),np.maximum(0.,b))
  choose=delta<dist[sel]
  dist[sel][choose]=delta[choose]
  level[sel][choose]=y-(.113 if style in ('long','royal','shrine','sun') else .075)
 W.height+=(level-W.height)*(1.-ss(.772,1.93,dist))
 W.log('foundation and threshold levels')
def slab(W,a,b,ta,tb,ba,bb,w=.61,mat=PIRKA,c=WHITE,band=0,collide=True,distant=True,register=True,stream=None,batter=.07,cap=True,front_cuts=None,dressed=None):
 if abs(b-a)<.01:return
 u=U(b-a)
 n=u*1j
 p=(a+b)*.5
 B=stream if stream is not None else W.batch
 M=B.M(p);F=B.M(p,FAR);C=B.C(p)
 if dressed:
  import cobbles
  cobbles.courses(M,a,b,ta,tb,ba,bb,w,c,batter,dressed)
 hh=w*.5;hh1=max(.075,hh-batter)
 shifted=dot(a,u);size=abs(a-b)
 if cap and stream is None and (ta-ba+tb-bb)*size>3.:
  W.visibility.add(p,[v(a,ba),v(b,bb),v(b,tb),v(a,ta)])
 sx,sy=TEX_SCALE[mat]
 phase=.07*floor(dot(a,n)*.5)
 x0=shifted/sx+phase
 x1=x0+size/sx
 ua=-ta/sy
 ub=-tb/sy
 for f in (1,-1):
  a1=a+f*n*hh;b1=b+f*n*hh
  a2=a+f*n*hh1;b2=b+f*n*hh1
  pts=[v(a1,ba),v(b1,bb),v(b2,tb),v(a2,ta)]
  uv=[(x0,ua+(ta-ba)/sy),(x1,ub+(tb-bb)/sy),(x1,ub),(x0,ua)]
  if f>0 and front_cuts:
   assert abs(ba-bb)+abs(ta-tb)<1.e-6
   x=size*.5
   drawn=chambers.panel(M,None,front_cuts,p+n*hh,u,ba,ta-ba,w,batter/(ta-ba),-x,x,-x,x,0.,ta-ba,f,mat,c,.0)
   assert drawn
  elif not dressed:M.face(pts,mat,c,uv,hint=v(n*f),cs=vertex_tint(c,.68,1.03))
  if distant:F.face(pts,mat,c,uv,hint=v(n*f),cs=vertex_tint(c,.68,1.03))
  if collide:C.face(pts)
  if band:
   b0=[v(a2+n*f*.032,ta-.44),v(b2+n*f*.032,tb-.44),v(b2+n*f*.012,tb-.18),v(a2+n*f*.012,ta-.18)]
   M.face(b0,GOLD if band==2 else TEXTILE,1.,wuv(size/2.55,.5),hint=v(n*f))
 if cap:
  for q,h,y,f in [(a,ba,ta,-1),(b,bb,tb,1)]:
   pts=[v(q-n*hh,h),v(q+n*hh,h),v(q+n*hh1,y),v(q-n*hh1,y)]
   if not dressed:M.face(pts,mat,c,hint=v(u*f))
   if collide:C.face(pts)
 pts=[v(a-n*hh1,ta),v(b-n*hh1,tb),v(b+n*hh1,tb),v(a+n*hh1,ta)]
 if not dressed:M.face(pts,mat,c,hint=UP)
 if collide:C.face(pts)
 if register:W.record_wall(a,b,w)
def edge(W,a,b,h,w=.68,mat=POLY,c=WHITE,band=0,smooth=False,register=True,opening=None):
 if abs(b-a)<.04:return
 intervals=max(1,ceil(abs(b-a)/(5.6 if smooth else 8.7)))
 q=a
 y=W.y(a)
 for i in range(intervals):
  p=mix(a,b,(i+1)/intervals)
  z=W.y(p)
  sy=y+h;sz=z+h
  if not smooth:
   mid=W.y((q+p)*.5)
   sy=sz=(mid*.42+.29*(y+z)+h)
   if abs(z-y)>.75:sy=y+h;sz=z+h
  b0=min(y-.56,W.y((q+p)*.5)-.26)
  b1=min(z-.56,W.y((q+p)*.5)-.26)
  if opening and opening(W,q,p,sy,sz,b0,b1,w,mat,c):pass
  elif w==.87 and 240.7<q.real<307 and abs((q.imag+12.66)+(q.real-240.94)*37/70)<.22 and abs(U(p-q)-U(70-37j))<.004:
   from coursing import carved_front
   slab(W,q,p,sy,sz,b0,b1,w,STONE,.41,band,register=register)
   carved_front(W,q,p,sy,sz,b0,b1,w)
  else:slab(W,q,p,sy,sz,b0,b1,w,mat,c,band,register=register)
  q=p;y=z
def gateway(W,p,u,span=5.5,height=4.1,opening=2.13,mat=ASHLAR,finery=2,gold=False,raised=False):
 y=W.y(p)
 n=u*1j
 portal=rectpoly(p,u,span+.52,2.35)
 W.flatten(portal,y,1.,2.35,.92)
 M=W.batch.M(p);F=W.batch.M(p,FAR);C=W.batch.C(p);L=W.batch.M(p,DETAIL)
 rise=min(height*.72,2.68 if finery>1 else 2.14)
 portal_wall(W,M,L,C,p+n*.457,u,span,y-.09,height+.09,.95,mat,.935,[(0,opening,rise)],None,finery,batter=.031)
 if gold:M.box(p,u,span+.1,1.01,y+height-.46,y+height-.23,GOLD,.92)
 F.box(p,u,span,.93,y-1.,y+height,SOLID,shade(mat,.89))
 # Stepped capstones, peg holes and threshold.
 M.box(p,u,span+.12,1.055,y+height-.06,y+height+.13,mat,.82,True)
 for f in (1,-1):
  q=p+f*u*span*.5
  W.record_wall(p+f*u*(opening*.50+.055),q,.88)
  if finery>1:
   t=p+f*u*(opening*.5+1.01)
   L.capsule(v(t-n*.54,y+rise-.34),v(t+n*.71,y+rise-.34),.112,.103,STONE,.88,7)
 W.track(p-n*3.6,p+n*4.2,opening+.45,True,.96)
 if not hasattr(W,'gates_at_grade'):W.gates_at_grade=[]
 if not raised:W.gates_at_grade.append((p,u,span,y-.09,opening,mat,rise))
 W.quantity('gateways')
 W.points.append(p)
def enclosure(W,shape,h=3,mat=POLY,c=.92,gate=None,w=.73,second=None,band=0,fin=2,openings=None,skip=()):
 if gate is None:gate={}
 points=ring(shape) if hasattr(shape,'exterior') else shape
 # Positive (x,z) signed area has its outside on -i. Orient our portals outward.
 flip=outline(points).exterior.is_ccw
 for j,(a,b) in enumerate(zip(points,points[1:]+points[:1])):
  if j in skip or abs(a-b)<.3:continue
  if j in gate and abs(a-b)>7:
   u=U(b-a)
   t=gate[j]
   middle=mix(a,b,t)
   width=min(6.6 if fin==3 else (5.2 if fin>=2 else 4.3),.75*abs(a-b))
   gap=width*.5 if fin else 1.45
   if fin>0:
    gateway(W,middle,-u if flip else u,width,max(3.42,h+.73),min(width*.48,2.33 if fin>1 else 1.85),mat,fin,band==2)
   else:W.track(middle-u*1j*3,middle+u*1j*3,2.2,False)
   edge(W,a,middle-u*(gap-.12),h,w,mat,c,band,opening=openings.get(j) if openings else None)
   edge(W,middle+u*(gap-.12),b,h,w,mat,c,band)
  else:edge(W,a,b,h,w,mat,c,band)

def gate_feet(W):
 # The ears of a freestanding gate are wider than the path it frames.
 # Finishing the terrain can lower the soil against one of the jambs.
 # Extend a socket of masonry down from each jamb, keeping the splayed
 # reveals and the headroom of the original gate. Include a little extra
 # width for the proud outer edging and a buried margin at the foot.
 for p,u,span,y,opening,mat,rise in getattr(W,'gates_at_grade',()):
  n=u*1j
  for sign in (-1.,1.):
   w=.5*(span-opening)
   a=p+sign*u*(opening*.5+w*.5)-.018*n
   low=min(W.y(a+u*complex(x,z))for x in np.linspace(-.5*w-.027,.5*w+.027,17)
           for z in np.linspace(-.522,.522,9))
   if low>y+.029:continue
   m=W.batch.M(p)
   b=low-.271
   m.box(a,u,w+.042,1.028,b,y+.013,mat,(.648,.674,.692),tip=.012)
   W.batch.C(p).box(a,u,w,.948,b,y+.003)
   W.quantity('buried_gate_feet')

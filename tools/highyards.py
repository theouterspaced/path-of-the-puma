"""Reconstruction of the enclosures between Ataúd and Palacio.

The street cut through this block called Purgatorio is colonial. A
nine-kancha alternative was proposed in Beltrán-Caballero 2013, p.163
and figs. 3.40, 3.49. Below its southern lane the limits of the cathedral
precinct are less clear. The alignments of the passages here are based
on fig. 3.40. Gate positions, interiors and level changes are our own.
All units are metres.
"""
from precincts import *
from hillside import steps_on_road
from plan import HIGH_X as X,HIGH_Z as Z,city_at as G,MAIN_U as AX

def box_nodes():
 for i in range(3):
  for j in range(3):
   a=X[j]+(3.014 if j==0 else 2.478)
   b=X[j+1]-(3.37 if j==2 else 2.487)
   z=Z[i]+(3.322 if i==0 else 2.467)
   t=Z[i+1]-(3.728 if i==2 else 2.474)
   yield a,z,b,t,i,j
 for i in range(3,6):
  for j in range(1,3):
   a=104.849 if j==1 else X[j]+2.492
   b=X[j+1]-(2.894 if j==2 else 2.476)
   z=Z[i]+(3.824 if i==3 else 2.463)
   t=Z[i+1]-(3.48 if i==5 else 2.483)
   yield a,z,b,t,i,j

def coordinates(p):return (p-MAIN_ORIGIN)/AX

def access(W,p,w,d,seq):
 # Locate an entrance on a contour close to the mean level of the
 # terrace. Prefer a street, leaving the steep east stairs unobstructed.
 options=[]
 for k in range(4):
  axis=AX*(1j)**k
  sx,sz=(d*.5,w*.5) if k%2 else (w*.5,d*.5)
  for sign in [1,-1]:
   for offset in [4.743,5.816,7.83]:
    side=(sx-offset)*sign
    gate=p+axis*complex(side,sz)
    point=coordinates(gate)
    if not k%2 and point.real>132 and point.imag<-335:continue
    a=gate+axis*2.51j
    d0=W.y(a)-W.y(p)
    margin=abs(d0)+.035*(offset-4.7)
    if point.real>133 and point.imag>-302:margin+=.11
    if k!=(seq*3+1)%4:margin+=.132
    if k%2==1 and w<32.4:margin+=.814
    options.append((margin,k,axis,sx,sz,sign,side,a))
 _,k,u,rx,rz,hand,entry,a=min(options,key=lambda opt:opt[0])
 high=W.y(a)
 level=high+max(-.364,min(.364,.576*(W.y(p)-high)))
 return u,rx,rz,hand,entry,level

def footings(W,p,u,rx,rz,entry,level,orig):
 # Terrain is sampled at 1 m intervals. Close the change in grade below
 # both faces with a continuous apron on each side of the retaining
 # masonry. The four corner mitres follow the same transition.
 outside=2.198
 inside=2.218
 span=plane(p,u,rx*2.,rz*2.)
 normal=[U(b-a)*1j for a,b in zip(span,span[1:]+span[:1])]
 gate=p+u*complex(entry,rz)
 for j,(a,b) in enumerate(zip(span,span[1:]+span[:1])):
  axis=U(b-a)
  M=W.batch.M((a+b)*.5);C=W.batch.C((a+b)*.5)
  aa=normal[j]+normal[j-1]
  bb=normal[j]+normal[(j+1)%4]
  steps=ceil(abs(b-a)/.775)
  def nodes(f):
   perp=mix(aa,bb,f)
   q=mix(a,b,f)
   pts=[q+perp*x for x in (-inside,-.582,.0,.582,1.247,outside)]
   def ht(x):
    out=pts[x]
    h=sample_terrain(orig,out)
    h=mix(h,level,ss(4.33,2.271,abs(q-gate))*ss(2.499,.0,abs(q-out)))
    return h
   edge=ss(1.49,2.61,abs(q-gate))
   h1=ht(3)+.096+.074*edge
   h2=ht(4)+.079
   h3=ht(5)+.019
   # The underside closes the few centimetres between the outer edge
   # and the ground at places where a cross street changes slope.
   return [v(pts[0],level+.028),v(pts[1],level+.089),v(pts[2],level+.093),
           v(pts[2],ht(2)+.082),v(pts[3],h1),v(pts[4],h2),v(pts[5],h3),v(pts[5],h3-.689)]
  prev=nodes(.0)
  for k in range(1,steps+1):
   current=nodes(k/steps)
   for i in [0,1,3,4,5,6]:
    points=[prev[i],current[i],current[i+1],prev[i+1]]
    tint=(.795,.793,.766) if i in (1,3,6) else (.813,.817,.794) if i==4 else (.859,.862,.854)
    M.face(points,STONE if i in (1,3,4,6) else PAVING,tint,hint=UP if i!=6 else v(normal[j]))
    if i!=6:C.face(points)
   prev=current

def enclosure_cut(W,p,u,rx,rz,entry,level,orig,rank,mat):
 n=u*1j
 span=5.693 if rank>1 else 4.78
 height=3.048 if rank>1 else 2.628 if rank else 2.399
 wall=.984
 gate=p+u*entry+n*rz
 # Build to the bench, carrying each outer wall down far enough to
 # retain the level court against both the cut and the fill.
 def run(a,b,direction):
  if abs(a-b)<.04:return
  half=abs(a-b)
  steps=max(1,ceil(half/5.318))
  normal=direction*1j
  def edge(x):
   external=sample_terrain(orig,x+normal*.96)
   top=max(external-.139,level)+height
   base=min(external,level)-1.418
   return top,base
  prev=a
  hi,lo=edge(prev)
  for j in range(steps):
   q=mix(a,b,(j+1)/steps)
   top,low=edge(q)
   tint=(.927,.931,.954) if mat==ASHLAR else (.921,.942,.934)
   slab(W,prev,q,hi,top,lo,low,wall,mat,tint,batter=.091)
   if max(hi-lo,top-low)>6.813:
    # A continuous lighter lip catches the light over the taller runs.
    face=U(q-prev)
    v0=prev+normal*(wall*.5-.042);v1=q+normal*(wall*.5-.042)
    M=W.batch.M((prev+q)*.5)
    M.face([v(v0,hi-.227),v(v1,top-.227),v(v1,top-.044),v(v0,hi-.044)],STONE,.747,hint=v(normal))
   prev=q
   hi=top;lo=low
 a,b,s,t=plane(p,u,2*rx,2*rz)
 run(a,gate-u*(span*.5-.129),u)
 run(gate+u*(span*.5-.129),b,u)
 run(b,s,-n)
 run(s,t,-u)
 run(t,a,n)
 W.flatten(rectpoly(gate,u,span+.33,1.48),level,.092,1.403,.996)
 gateway(W,gate,u,span,height+.724 if rank>0 else 3.384,2.332 if rank>1 else 2.01,mat,2 if rank>1 else 1)

def court(W,bounds,seq,original):
 a,z,b,t,i,j=bounds
 w=b-a;d=t-z
 p=G((a+b)*.5,(z+t)*.5)
 u,rx,rz,hand,offset,level=access(W,p,w,d,seq)
 n=1j*u
 shape=rectpoly(p,u,rx*2.,rz*2.)
 s,x,z,_=patch(shape,7.462)
 starting=W.height[s].copy()
 W.avoid(shape)
 W.paint(shape,'road',.791,1.563)
 W.zones.append(('court',shape))
 W.map_land.append(['court',[xz(vx) for vx in ring(shape)]])
 rank=[[1,0,1],[1,2,1],[2,2,1],[0,1,2],[0,1,2],[0,1,2]][i][j]
 style='royal' if rank==2 else 'court'
 craft=(i==0 and j in (1,2)) or (i+j)%3==1 and rank<2
 mat=ASHLAR if rank==2 else POLY
 grain=rnd(-.3,.33)
 def at(x,y):return p+u*x+n*y
 def room(x,y,axis,wide,depth,kind,doors,display=False,progress=1.,hip=None):
  if hip is None:hip=choose(.748,.62,.819,.0) if kind!='royal' else .797
  hall(W,at(x,y),axis,wide,depth,kind,doors=doors,y=level,hip=hip,
       decor=1 if display and rank>1 else 0,phase=progress)
 # Keep the lateral rooms apart from the principal hall. The local
 # front wing stops at a return into the patio behind the entrance.
 end=rx-2.267
 back=min(8.229,rz*.39+.114+grain)
 front=min(7.314,max(4.72,rz*.361-.66-grain))
 depth=min(7.616,max(4.442,rx*.359-.253+grain))
 rear=-rz+2.15
 near=rz-2.076
 a1=rear+back+1.934
 a2=near-front-4.554
 if a2-a1<6.334:
  a1=rear+back+1.738
  a2=near-front-3.686
 room(.0,rear+back*.5,u,end*2.-.283,back,style,3 if rx>16.9 else 2,True)
 for sign in (-1,1):
  kind=style if rank==2 and sign!=hand else 'court'
  if craft:kind=choose('work','court','store') if sign==hand else 'work'
  if rank==0 and sign==hand:kind='store'
  length=a2-a1-.043
  assert length>=4.3,(i,j,length,rx,rz)
  if length>=20.89 and (i+j+sign)%3==0:
   for y0,y1 in [(a1,(a1+a2)*.5-.992),((a1+a2)*.5+.992,a2)]:
    room(sign*(end-.5*depth),(y0+y1)*.5,n*sign,y1-y0,depth,kind,1)
  else:
   room(sign*(end-.5*depth),(a1+a2)*.5,n*sign,length,depth,kind,
        2 if length>13.722 and kind!='store' else 1,False,.56 if (i,j,sign)==(0,1,-1) else 1.)
 start=-end+.113
 finish=abs(offset)-2.615
 room((start+finish)*.5*hand,near-front*.5,-u,finish-start,front,'work' if craft else 'court',2 if finish-start>18.94 else 1)
 # Restore a narrow transition beneath the masonry. The ground at the
 # heart of the neighbouring passage keeps its original slope.
 W.flatten(shape,level,0,1.14)
 enclosure_cut(W,p,u,rx,rz,offset,level,original,rank,mat)
 pos=((x-p.real)+1j*(z-p.imag))/u
 d=np.maximum(abs(pos.real)-rx,abs(pos.imag)-rz)
 closed=np.where(starting>level,ss(.913,1.024,d),ss(-1.024,-.913,d))
 approach=ss(3.117,4.526,abs(pos.real-offset))
 entry_y=ss(rz-.053,rz+2.48,pos.imag)
 mask=mix(closed,entry_y,1.-approach)
 mask=np.where(pos.imag<.0,closed,mask)
 W.height[s]=mix(level,starting,mask)
 footings(W,p,u,rx,rz,offset,level,original)
 path=[at(offset,rz+2.535),at(offset,near-front-2.127),at(.0,near-front-2.127),p]
 for q,h in zip(path,path[1:]):W.track(q,h,2.216,rank>=1,.894)
 W.daily.append(['court',*xz(at(-hand*1.84,.116)),*xz(u),min(4.691,rx*.229)])
 W.quantity('courtyard_groups')
 W.quantity('high_compounds')
 if not hasattr(W,'upper_gateways'):W.upper_gateways=[]
 W.upper_gateways.append([i,j,path,level])
def flights(W):
 # On the upper eastern slope, successive cross streets must climb by
 # up to seven metres in one block. Two flights break the steepest part.
 for i in [1,2,3,4]:
  if i==3:
   a=mix(pt(KIS_HILL),pt(E_HER[2]),.454)
   b=mix(pt(KIS_HILL),pt(E_HER[2]),.891)
  else:a,b=G(135.665,Z[i]),G(168.471,Z[i])
  lo=W.y(a)+.052;hi=W.y(b)+.011
  width=3.125 if i==3 else 2.843
  count=max(1,round((hi-lo)/.397))
  steps_on_road(W,a,b,width,lo,hi,count,2,landing=2.991)
  W.nogutter.append((a-1.611*U(b-a),b+1.611*U(b-a)))
def make(W):
 state=r.getstate()
 r.seed(181604)
 for label in ('nazarenas','puma1'):
  W.avoid(Polygon(BLOCKS[label]))
 flights(W)
 original=W.height.copy()
 for index,group in enumerate(box_nodes()):court(W,group,index,original)
 r.setstate(state)
 W.log('lanes above the plaza and high courtyard terraces')

"""Close the top of a retaining wall against the actual planted ground.

Along a terrace the outer edge of the shoulder is straight for several
metres but the metre grid may bow away from it. Soften the transition
with a narrow strip of sloping earth. Continue the exposed ends down
in stone. Preserve the roll of the hill, including the field corners
and the separate walks that cross the terraces.
"""
from city import *

def edge(W,panel,existing=False,stone=PIRKA):
 # First edge facing downhill, last edge away from the wall.
 if not hasattr(W,'field_edges'):W.field_edges=[]
 W.field_edges.append((panel,existing,stone))

def surface(W,mid,panel):
 # In each collision batch the two triangles of the coping immediately
 # precede the two triangles of the soil. Record their vertex offsets
 # for the arrival test, using the same faces as normal walking.
 C=W.batch.C(mid)
 if not hasattr(W,'terraces'):W.terraces=defaultdict(list)
 start=len(C.tris)//3-6
 assert start>=0 and start%3==0 and len(panel)==4
 W.terraces[tile(mid)].append(start)
 C.face(panel)

def index(W):
 rows=[]
 for key,ids in sorted(getattr(W,'terraces',{}).items()):
  t=np.frombuffer(W.batch.col[key].tris,'f').reshape(-1,3)
  p=t[np.array(ids)[:,None]+np.arange(12)]
  assert np.all(p[:,0]==p[:,3]) and np.all(p[:,1]==p[:,5])
  assert np.all(p[:,6]==p[:,9]) and np.all(p[:,7]==p[:,11])
  # A point on either face lies within five metres of its cell.
  assert np.max(abs(p[:,:,[0,2]]-((np.array(key)+.5)*TILE)))<=TILE*.5+5.
  rows.append([*key,ids])
 W.log('%d solid terraces in %d cells'%(sum(len(v)for x,z,v in rows),len(rows)))
 return rows

def key(a,b):
 return tuple(round(q,3) for q in (*a,*b))

def xzpos(point):
 return complex(point[0],point[2])

def apron(start,end):
 # Roll the back edge down toward the soil. Keep this function local
 # to a cross-section so adjoining panels always meet at the same edge.
 return v(xzpos(end)+U(xzpos(end)-xzpos(start))*.448,end[1]-.227)

def skirt(W,pos,a,b,outward,stone=PIRKA):
 p=xzpos(a);q=xzpos(b)
 if abs(q-p)<.001:return
 h=min(a[1],b[1],W.y(p),W.y(q),W.y((p+q)*.5))-1.351
 side=[v(p,h),v(q,h),b,a]
 W.batch.M(pos).face(side,stone,.831,hint=v(outward))
 W.batch.C(pos).face(side)

def close(W):
 if not hasattr(W,'field_edges'):return
 count=Counter()
 for (a,b,c,d),existing,kind in W.field_edges:
  count.update((key(a,d),key(b,c)))
 returns=0
 for panel,existing,kind in W.field_edges:
  a,b,c,d=panel
  p=xzpos(a);q=xzpos(b)
  u=U(q-p);mid=.5*(p+q)
  x=apron(a,d);y=apron(b,c)
  lip=[d,c,y,x]
  n=U(xzpos(c)+xzpos(d)-p-q)
  W.batch.M(mid,GROUND).face(panel,FIELD,hint=UP,mask=[1.,1.,0.,0.])
  W.batch.M(mid,GROUND).face(lip,FIELD,hint=UP)
  W.batch.C(mid).face(lip)
  W.batch.M(mid,FAR).face([a,b,y,x],SOLID,(.558,.465,.272),hint=UP)
  skirt(W,mid,x,y,n,kind)
  for e,f,g,sign in [(a,d,x,-1.),(b,c,y,1.)]:
   if count[key(e,f)]>1:continue
   if not existing:skirt(W,mid,e,f,sign*u,kind)
   skirt(W,mid,f,g,sign*u,kind)
   returns+=1
 W.log('%d backfilled shoulders and %d ends'%(len(W.field_edges),returns))
 del W.field_edges

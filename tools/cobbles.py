"""Individual stone lids and paired shoulders on the approach to Suchuna."""
from city import *

def courses(M,a,b,ta,tb,ba,bb,width,base_color,batter,part):
 # The supporting envelope remains continuous under the joints. Keep
 # it a little below the dressed face, in the shade of the cover.
 axis=U(b-a)
 n=1j*axis
 size=abs(b-a)
 seed=random.Random(round(4144*a.real+10897*a.imag))
 lower=[v(a+n*width*.5,ba),v(b+n*width*.5,bb),v(b-n*width*.5,bb),v(a-n*width*.5,ba)]
 half=width*.5-batter
 neck=half-.019
 collar=[v(a+n*neck,ta-.112),v(b+n*neck,tb-.112),v(b-n*neck,tb-.112),v(a-n*neck,ta-.112)]
 tint=color(base_color,.397)
 for i in range(4):
  j=(i+1)%4
  M.face([lower[i],lower[j],collar[j],collar[i]],PIRKA,tint,hint=v([n,axis,-n,-axis][i]))
 M.face(collar,STONE,tint,hint=UP)
 # Each stone has clipped corners, a shoulder with a narrow bevel,
 # a separate bedding joint and a top cut along the fall of the race.
 target=.572 if part=='cover' else (.798 if part=='lip' else .69)
 first,last=(.037,.037) if part=='cover' else (.035,.035)
 count=max(1,round((size-first-last)/target))
 span=[seed.uniform(.837,1.197)for j in range(count)]
 start=first
 for step,length in enumerate(span):
  end=start+(size-first-last)*length/sum(span)
  x0=start+seed.uniform(.003,.008)
  x1=end-seed.uniform(.003,.008)
  h=half+seed.uniform(-.009,.011)
  if part=='bed':h=half
  bevel=seed.uniform(.012,.025)
  cut=[seed.uniform(.021,.053) for _ in range(4)]
  jitter=seed.uniform(-.0037,.0048)
  tone=seed.uniform(.811,1.012)
  if part=='cover':tone*=.973
  c=color((base_color,base_color*seed.uniform(.958,1.018),base_color*seed.uniform(.903,1.033)),tone)
  def ring(inset,z):
   w=h-inset
   left=x0+inset;right=x1-inset
   line=[(left+cut[0],w),(right-cut[1],w),(right,w-cut[1]),
         (right,-w+cut[2]),(right-cut[2],-w),(left+cut[3],-w),
         (left,-w+cut[3]),(left,w-cut[0])]
   return [v(a+axis*u+n*r,mix(ta,tb,u/size)+z+jitter)for u,r in line]
  foot=ring(-.002,-.202)
  rim=ring(.0,-bevel)
  face=ring(bevel,.0)
  for j in range(8):
   k=(j+1)%8
   edge=np.mean(np.array([foot[j],foot[k]]),axis=0)
   centre=a+axis*((x0+x1)*.5)
   side=v(U(complex(edge[0],edge[2])-centre))
   M.face([foot[j],foot[k],rim[k],rim[j]],STONE,c,hint=side,cs=vertex_tint(c,.497,.873))
   M.face([rim[j],rim[k],face[k],face[j]],STONE,color(c,1.047),hint=UP)
  M.face(face,STONE,c,hint=UP)
  start=end

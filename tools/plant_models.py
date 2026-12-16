"""Botanical meshes and the reusable object library."""
from city import *
import trimesh
from tempfile import NamedTemporaryFile
models={}
def model(key,kind=None):
 if key not in models:models[key]={}
 if kind is None:return models[key]
 return models[key].setdefault(kind,Mesh())
def save_models():
 root=Path('game/data/models.dat')
 zstd=zstandard.ZstdCompressor(level=7)
 with NamedTemporaryFile(dir=root.parent,prefix='library-',suffix='.tmp',delete=False) as out:
  out.write(struct.pack('<I',len(models)))
  for name,by_type in sorted(models.items()):
   assert len(by_type)
   out.write(struct.pack('<II',name,len(by_type)))
   for kind,m in by_type.items():
    raw=m.data(kind)
    comp=zstd.compress(raw)
    out.write(struct.pack('<II',len(raw),len(comp)))
    out.write(comp)
   if '--metrics' in sys.argv:print('%03d:'%name,sum(len(q.i)//3 for q in by_type.values()),'tris')
 Path(out.name).replace(root)
 print(len(models),'repeated models',round(root.stat().st_size/1e6,2),'MB',flush=True)
def leaf(m,p,y,u,w,h,image,c=WHITE,sway=.37,offset=0,gradient=True,base=0.0,normal=None,base_sway=.0):
 a=u*w*.5
 p0=p+offset
 pts=[v(p-a,y),v(p+a,y),v(p0+a,y+h),v(p0-a,y+h)]
 uv=[(.0,1.),(1.,1.),(1.,.0),(.0,.0)]
 co=color(c)
 colors=vertex_tint(co,.77 if gradient else .961,1.13)
 if normal is None:normal=unit3(v(u*1j*.3,.913))
 m.face(pts,image+1,c,uv,ns=[normal]*4,cs=colors,mask=[base_sway,base_sway,sway,sway])
def limb(m,p,h,q,y,r0,r1,stain,detail):
 # Intersecting tapered wood with a short twist and bark furrows.
 sides=8 if r0>.111 else 5 if r0>.036 else 4
 m.capsule(v(p,h),v(q,y),r0,r1,BARK,stain,sides,True,cap=False)
 if detail is not None and r0>.071:
  for i in range(3):
   a=angle(rnd(0.,pi)*i+.71)
   detail.capsule(v(p+a*r0*.81,h),v(q+a*r1*.79,y),r0*.31,r1*.32,BARK,color(stain,rnd(.7,1.25)),4,True,cap=False)
def tree(idx,species,shape=0):
 main=model(idx,OPAQUE);canopy=model(idx,FLOWER)
 fine=model(idx+10,OPAQUE);detail=model(idx+10,FLOWER)
 far=model(idx+20,FLOWER)
 # Twisted queuña, drooping molle, rounded qolle.
 bark=[(1.,.727,.614),(.802,.837,.815),(.844,.791,.826)][species]
 crown=[.95,1.17,.98][species]
 reach=[1.,1.32,.96][species]
 axis=angle(rnd(0.,tau))
 tilt=rnd(.081,.61)
 p=axis*tilt
 r0=rnd(.21,.33)
 h0=rnd(.84,1.51)
 limb(main,0j,-.69,p*.387,h0*.54,r0*1.16,r0,bark,fine)
 fork=p
 limb(main,p*.387,h0*.53,p,h0,r0,.156,bark,fine)
 for j in range(6):
  a=angle(j*tau/6+.5)
  limb(main,0j,.41,a*rnd(.51,1.02),-.136,r0*.46,.047,bark,None)
 end=[]
 # Main limbs sometimes fork just above the roots.
 trunks=4 if shape==0 else 5
 for i in range(trunks):
  a=angle(tau*i/trunks+rnd(-.43,.43))
  if i==0:a*=.38
  dz=reach*rnd(.69,1.31)
  f=1.31 if i==0 else rnd(.75,1.14)
  q=fork+a*dz*.47
  h=h0+f*rnd(.53,1.04)
  limb(main,fork,h0-.09,q,h,rnd(.112,.176),.101,bark,fine)
  q1=q+a*kangle(rnd(-.84,.84))*dz*.63
  h1=h+f*rnd(.57,1.13)*crown
  limb(main,q,h-.059,q1,h1,.109,.089,bark,fine)
  for j in range(4):
   bb=U(a)*angle((j-1.45)*.73+rnd(-.32,.32))
   bend=rnd(.34,1.26)
   e=q1+bb*bend*reach
   h2=h1+(1.62-bend)*rnd(.73,1.15)*crown
   limb(main,q1,h1-.038,e,h2,.074,.045,bark,None)
   for z in range(4):
    c=bb*angle(rnd(-1.95,1.96))
    q3=e+c*rnd(.146,1.036)
    h3=h2+rnd(.02,1.09)-abs(q3-e)*.225
    limb(fine,e,h2-.043,q3,h3,.041,.017,bark,None)
    end.append((e,h2,q3,h3,c))
 for pos,y,p,h,a in end:
  d=rnd(.71,1.05)
  c=color((1.0,.97,.91),rnd(.732,1.115))
  if species==2:c=color((.982,.963,.877),d)
  if species==1:
   dangle=p+a*.437
   leaf(canopy,dangle,h+.41,a*1j,1.42*d,-1.96*d,1,c,1.11,a*.315,False,base_sway=.43,normal=unit3(v(a*.46,.847)))
   leaf(canopy,p,h-.27,a,.98*d,1.35*d,1,c,.82,a*.465,False,normal=unit3(v(a*.35,.844)),base_sway=.41)
  else:
   leaf(canopy,p-a*.39,h-.41,a*1j,1.638*d,rnd(1.24,1.78)*d,species,c,.96,a*.583,False,base_sway=.37,normal=unit3(v(a*.52,.927)))
   leaf(canopy,pos,y-.126,a*angle(.346),1.86*d,1.97*d,species,c,.69,a*.56,False,normal=unit3(v(a*.51,.954)),base_sway=.38)
  for j in range(3):
   q=p+a*1j*rnd(-.33,.31)
   dir1=angle(rnd(-pi,pi))
   rise=rnd(.482,1.33)*d
   if species==1 and j==2:rise*=-1.31
   leaf(detail,q,h-rnd(.21,.59),dir1,rnd(1.15,1.66),rise,species,color(c,rnd(.81,1.14)),.895,a*rnd(.48,1.04),False,base_sway=.47,normal=unit3(v(a*.65,1.)))
def kangle(t):return complex(cos(t),sin(t))
BOULDER_PROXY=(37,38,39,44,45,46)
def boulder(idx,form):
 data=trimesh.creation.icosphere(subdivisions=2 if form%2==0 else 1)
 vtx=np.array(data.vertices)
 vtx[:,0]*=r.uniform(.66,1.24)
 vtx[:,2]*=r.uniform(.69,1.16)
 vtx[:,1]*=r.uniform(.61,1.13)
 for i,p in enumerate(vtx):
  p*=r.uniform(.843,1.121)
  if p[1]>.713:p[1]=.713+(p[1]-.713)*.52
  p[1]+=p[0]*.22-.21
 data.vertices=vtx
 m=model(idx,OPAQUE)
 for fid,f in enumerate(data.faces):
  n=data.face_normals[fid]
  normals=[unit3(mix(data.vertex_normals[v],n,.568)) for v in f]
  tint=(.836,.863,.887) if form%3==0 else (.948,.957,.952)
  cs=[color(tint,min(1.,max(.56,.835+vtx[v,1]*.41))) for v in f]
  m.face(vtx[f],CRAG if form%3 else STONE,tint,hint=n,ns=normals,cs=cs)
 # Retain six individual silhouettes, including the low asymmetric
 # crest. Large boulders stay at full resolution on the distant pass.
 import fast_simplification as fast
 pf,tf=fast.simplify(np.ascontiguousarray(vtx,dtype='f8'),np.ascontiguousarray(data.faces,dtype='i'),target_count=34,agg=7.2)
 reduced=trimesh.Trimesh(pf,tf,process=False)
 assert reduced.is_volume and len(tf)<=36
 proxy=model(BOULDER_PROXY[form],FAR)
 value=np.clip(.835+pf[:,1]*.41,.56,1.)
 verts=np.zeros((len(pf),14),dtype='f')
 verts[:,:3]=pf
 verts[:,3:6]=reduced.vertex_normals
 verts[:,8:10]=[CRAG,1.]
 verts[:,10:13]=np.asarray(tint)[None,:]*value[:,None]
 verts[:,13]=1.
 proxy.extend(verts,tf[:,::-1])
def shrub(idx,kind):
 m=model(idx,FLOWER)
 t=model(idx,OPAQUE)
 for i in range(9):
  u=angle(i*2.4)
  p=u*rnd(.13,.518)
  h=rnd(.196,.537)
  t.capsule(v(0j,-.14),v(p,h),.025,.007,BARK,.776,4,cap=False)
  shade=color((.97,.92,.745) if kind==2 else WHITE,rnd(.71,1.06))
  for j in range(2):
   leaf(m,p*.71,h-.27,u*(1j**j),rnd(.639,1.178),rnd(.669,1.241),kind,shade,.376,p*1.052,normal=unit3(v(u*.49,1.)))
def cabuya(idx):
 m=model(idx,FLOWER)
 for i in range(34):
  rot=angle(i*2.399)
  t=(i+.5)/34
  l=rnd(.89,1.51)
  old=None
  for j in range(6):
   f=j/5
   width=(.018+.066*sqrt(max(0.,1.-f*f)))*l*(1.-f*.46) if j<5 else .001
   p=rot*l*f*(1.09-t*.915)
   y=-.04+l*(t*.87+.58)*f-.817*l*(1.-t)*f*f
   points=[v(p+rot*1j*width*e,y+(width*.44 if e else 0)) for e in [-1,0,1]]
   if old is not None:
    c=color(choose((.354,.421,.23),(.38,.473,.251),(.332,.47,.232)),.763+.243*t+.085*j)
    for z in range(2):m.face((old[z],old[z+1],points[z+1],points[z]),0,c,hint=UP,mask=[f*.21-.042]*2+[f*.21]*2)
   old=points
def fan(idx,im,num,swidth,rise,wind):
 m=model(idx,FLOWER)
 shift=rnd(.0,pi)
 for i in range(num):
  u=angle(shift+pi*i/num)
  n=u*1j
  base=n*rnd(-.051,.056)
  c=color((1.,.983,.946),rnd(.81,1.17))
  leaf(m,base,-.061,u,swidth*rnd(.82,1.21),rise*rnd(.89,1.11),im,c,wind,n*rnd(-.27,.22)*rise,normal=unit3(v(n*.21,.94)))
def tuft(idx,height,amount,radius,dry):
 m=model(idx,FLOWER)
 base=(.538,.439,.184) if dry else (.33,.43,.138)
 for j in range(amount):
  a=angle(j*2.39996)
  u=a*angle(rnd(1.22,1.914))
  p=angle(rnd(0,tau))*radius*sqrt(rnd(.002,1.))*rnd(.59,1.26)
  w=rnd(.013,.028)*(.73+height*.63)
  h=height*rnd(.46,1.14)
  end=p+a*rnd(.12,.89)*h
  c=color(base,rnd(.754,1.389))
  tip=add(v(end,h),v(a*.01))
  n0=unit3(v(a*.389,1.))
  low=v(p-u*w,-.053)
  high=v(p+u*w,-.053)
  if j%3==1 and h>.25:
   mid=mix(p,end,.276)
   top=v(mid+u*w*.719,h*.58)
   bot=v(mid-u*w*.72,h*.58)
   m.face([low,high,top,bot],0,c,ns=[n0]*4,cs=vertex_tint(c,.51,.95),mask=[0.,0.,h*.102,h*.102])
   low=bot;high=top
   bottom=.93
   wind=h*.102
  else:bottom=.52;wind=.0
  m.face([low,high,tip],0,c,ns=[n0]*3,cs=[color(c,bottom),color(c,bottom),color(c,1.35)],mask=[wind,wind,h*.49])
def write_plants():
 r.seed(47151)
 models.clear()
 for j in range(6):tree(1+j,j//2,j%2)
 for j in range(6):boulder(31+j,j)
 for i,k in enumerate([3,0,2]):shrub(40+i,k)
 cabuya(43)
 for i,j,n,w,h,d in [
  (50,8,3,1.63,1.91,.61),(51,9,2,1.61,1.42,.536),(52,10,2,1.47,.626,.19),
  (64,4,2,1.54,.599,.23),(65,5,2,1.47,.495,.233),(66,6,3,.963,.814,.323),(67,7,2,.93,.711,.342),
  (68,4,2,1.504,.298,.127),(69,5,2,1.262,.314,.146),(70,11,2,.712,.434,.17),(71,6,2,1.362,.467,.19),
  (72,4,2,1.81,.366,.14),(73,7,2,1.31,.87,.32),(74,5,3,.922,1.286,.47)]:
  if i in (68,69,71):
   tuft(i, .265 if i==68 else (.306 if i==69 else .487), 15 if i!=71 else 21,.354 if i!=71 else .196,i!=69)
  elif i in (64,65,66):
   fan(i,j,n,.715 if i!=66 else .817,h,d)
   tuft(i,h*.95,13,.19,i!=65)
  elif i==72:
   tuft(i,.369,12,.45,True)
  else:fan(i,j,n,w,h,d)
 state=r.getstate()
 import alder
 for form in range(3):
  r.seed(441007+form)
  alder.crown(sys.modules[__name__],7+form,form)
 import canopy
 for idx in range(1,10):
  canopy.card(sys.modules[__name__],idx)
 import harvest
 harvest.write(sys.modules[__name__])
 import pasture
 pasture.plants(sys.modules[__name__])
 import montane
 montane.meshes(sys.modules[__name__])
 import cantua
 cantua.meshes(sys.modules[__name__])
 r.setstate(state)
if __name__=='__main__':
 write_plants()
 save_models()

"""Inhabitants. The hand-built unku, anaku, lliklla, chumpi, head bands,
carrying cloth and usuta are interpretations based primarily on textiles."""
from actor_mesh import *
import hm
BODY,SPINE,CHEST,HEAD,ARM,FORE,THIGH,SHIN,FOOT,HEM,SKIRT,HAND=0,1,2,3,4,6,8,10,12,14,16,18
SIMPLE,SKIN,HAIR,CLOTH,TRIM,CAPE,PATTERN,THREAD,JEWEL,LEATHER,EYE,STRIPE,FELT,HAIR2,WEFT,PEARL=range(16)
DRESS_ROWS=np.array([.168,.262,.456,.538,.684,.807,.90])
EYE_Y=1.552
EYE_Z=.082
EYE_X=.0311
HIP=.841
KNEE=.47
ANKLE=.071
SHOULDER=arr(.193,1.348,.0)
ELBOW=arr(.242,1.085,-.029)
WRIST=arr(.239,.849,.058)
NECK=arr(0.,1.411,.003)
def solve_limb(p,a,b,c,A,B,C,parameter):
 q=parameter[:,None]
 d=A+(p-a)@swing(b-a,B-A).T*(np.linalg.norm(B-A)/np.linalg.norm(b-a))
 e=C+(p-c)@swing(c-b,C-B).T*(np.linalg.norm(C-B)/np.linalg.norm(c-b))
 return mix(d,e,q)
def portrait(v,tri,height):
 # Subdivide the original quad layout once. This keeps the natural
 # edge flow around the eyelids, nose, lips and ear.
 a=tri[::2];b=tri[1::2]
 assert (a[:,0]==b[:,0]).all() and (a[:,2]==b[:,1]).all()
 quads=np.column_stack([a,b[:,2]])
 quads=quads[np.all((v[quads,1]>height-.193)&(np.abs(v[quads,0])<.164),axis=1)]
 ids,faces=np.unique(quads,return_inverse=True)
 faces=faces.reshape((-1,4));p=v[ids]
 centers=p[faces].mean(1)
 edge=np.stack([faces,np.roll(faces,-1,axis=1)],2)
 pairs,indices,count=np.unique(np.sort(edge.reshape(-1,2),axis=1),axis=0,return_inverse=True,return_counts=True)
 mid=p[pairs].mean(1)
 sides=mid*.5
 np.add.at(sides,indices,np.repeat(centers,4,axis=0)*.25)
 sides[count!=2]=mid[count!=2]
 corners=np.zeros_like(p)
 np.add.at(corners,pairs.ravel(),np.repeat(mid,2,axis=0)*2.)
 np.add.at(corners,faces.ravel(),np.repeat(centers,4,axis=0))
 n=np.bincount(pairs.ravel())[:,None]
 corners=(p*(n-3.)+corners/n)/n
 rim=np.unique(pairs[count!=2])
 corners[rim]=p[rim]
 ci=np.arange(len(faces))+len(p)+len(pairs)
 ei=indices.reshape((-1,4))+len(p)
 q=np.stack([faces,ei,np.broadcast_to(ci[:,None],faces.shape),np.roll(ei,1,axis=1)],axis=2).reshape(-1,4)
 tr=q[:,[0,1,2,0,2,3]].reshape(-1,3)
 x=np.vstack([corners,sides,centers])
 return x,tr

def collar(pos,tri,female):
 # Turn a single band of the head surface into the visible neck.
 # The lower ring sits inside the clothing and follows the upper
 # spine. There is no separate cylinder intersecting the jaw.
 from trimesh.intersections import slice_faces_plane
 y_cut=1.418 if not female else 1.426
 p,t,_=slice_faces_plane(pos,tri,np.array([0,1.,0]),np.array([0,y_cut,0]))
 mesh=trimesh.Trimesh(p,t,process=False)
 mesh.merge_vertices(digits_vertex=8)
 mesh.remove_unreferenced_vertices()
 p=np.array(mesh.vertices);t=np.array(mesh.faces)
 at=np.flatnonzero(np.abs(p[:,1]-y_cut)<.000001)
 cut=np.zeros(len(p),bool)
 cut[at]=True
 edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
 rim=edges[cut[edges].all(axis=1)]
 assert len(at)==len(rim)
 # Align the cut with an ellipse just wider than the tunic opening.
 y=p[:,1]-EYE_Y
 sign=p[:,0]
 z=p[:,2]
 phi=np.arctan2(sign,z+.005)
 back=ss(.027,-.037,z)
 taper=mix(ss(-.084,y_cut-EYE_Y,y)*ss(.099,.055,z),ss(-.044,-.106,y),back)
 xx=.0545-.002*female
 zz=.0565-.002*female
 p[:,0]=mix(p[:,0],xx*np.sin(phi),taper)
 p[:,2]=mix(p[:,2],.005+zz*np.cos(phi),taper)
 p[at,0]=xx*np.sin(phi[at])
 p[at,2]=.005+zz*np.cos(phi[at])
 layers=[p];faces=[t]
 last=rim
 key=np.zeros(len(p),int);key[at]=np.arange(len(at))
 angle=phi[at]
 for y0,w,l,z0 in [(1.406,.057,.056,.006),(1.393,.061,.058,.005),(1.345,.068,.065,.002)]:
  layer=np.column_stack([np.sin(angle)*w,np.full(len(angle),y0),z0+l*np.cos(angle)])
  now=key[rim]+sum(map(len,layers))
  faces.append(np.column_stack([last[:,1],last[:,0],now[:,0],now[:,0],now[:,1],last[:,1]]).reshape(-1,3))
  last=now
  layers.append(layer)
 return np.vstack(layers),np.vstack(faces)

def distant_face(m,female,version,age):
 # At grazing angles an aggressive decimation of a detailed face can
 # collapse the skin under the hair line. Use a closed ring around
 # each level, with a short inset at the socket and the jaw.
 rows=np.asarray([
  (1.345,.068,.065,.002),(1.398,.059,.056,.005),
  (1.438,.054,.054,.004),(1.455,.052,.073,.018),
  (1.487,.066,.089,.013),(1.526,.075,.095,.010),
  (1.550,.075,.094,.006),(1.573,.076,.094,.006),
  (1.611,.064,.081,.002),(1.637,.024,.042,.001)])
 h,a,z,d=rows.T
 count=10
 arc=(np.arange(count)*tau/count)[None,:]
 front=np.cos(arc)
 face=ss(.39,.98,front)
 y=h[:,None]+np.zeros_like(arc)
 x=a[:,None]*np.sin(arc)
 depth=d[:,None]+z[:,None]*front
 y[3]-=.006*face[0]
 y[5]-=.003*face[0]
 depth[5]+=.018*ss(.86,.996,front[0])
 depth[6]-=.005*face[0]
 x*=1.-.042*version*ss(1.436,1.509,y)
 tone=.987-.188*ss(1.493,1.449,y)-.132*ss(1.552,1.604,y)
 tone[6]-=.293*ss(.5,.764,front[0])
 tone[4]-=.121*face[0]
 pos=np.stack([x,y,depth],2).reshape(-1,3)
 tr=grid(count,len(rows),close=True)
 # Inset the top into the hair and close the crown.
 tr=np.concatenate([tr,np.array([[0,k,k+1] for k in range(1,count-1)])+(len(rows)-1)*count])
 t=pos[:,1]-EYE_Y
 follow=ss(-.091,-.146,t)*ss(.045,-.042,pos[:,2]-EYE_Z)
 m.add(pos,tr,np.tile(tone.reshape(-1,1),(1,3)),SKIN,wf(HEAD,CHEST,follow*.842),uv=[age,float(female)])

def face_setup(m,v,f,j,female,version,age=0.):
 if m.quality==0:return distant_face(m,female,version,age)
 h=j['l-eye'];ex,ey,ez=h
 q,tri=portrait(v,f,ey)
 pos=q-np.array([0,ey,ez])
 x,y,z=pos.T.copy()
 cheek=np.exp(-((abs(x)-.046)/.019)**2-((y+.028)/.02)**2)*ss(.023,-.003,z)*ss(-.076,-.04,z)
 lower=ss(-.025,-.092,y)
 pos[:,0]=x*((EYE_X/ex)*.74+.26+.035*lower+.056*cheek-.027*version)
 pos[:,1]=y*(.982+.038*female+.012*version)
 pos[:,2]+=cheek*.0027+.0038*ss(-.022,-.088,y)*version
 # Relax the lower eyelid. Form a slim, upturned outer corner,
 # keeping the lid margins well forward of the iris.
 outer=ss(.026,.052,abs(x))*ss(.06,.046,abs(x))
 orbit=ss(.024,.011,abs(abs(x)-EYE_X))*ss(-.008,.01,z)*ss(.021,.004,abs(y))
 pos[:,1]+=orbit*(.00073*ss(.0,-.005,y)-.00066*female*ss(-.001,.003,y))+.00093*outer*orbit
 pos[:,2]+=orbit*ss(.0,-.005,y)*.00113
 pos[:,1]+=.159*orbit*(pos[:,1]+.00144)
 # The corners of a relaxed mouth lift slightly.
 cheek0=ss(.004,.024,abs(x))*ss(.047,.028,abs(x))*np.exp(-((y+.066)/.017)**2)*ss(-.004,.011,z)
 pos[:,1]+=.00126*cheek0
 pos[:,2]-=.00056*np.exp(-((abs(x)-.022)/.009)**2-((y+.065)/.009)**2)*ss(.004,.019,z)
 # Keep the eye sockets faithful to the original surface.
 pos[:,2]+=.0026*version*np.exp(-((y+.023)/.023)**2-(x/.019)**2)*ss(.014,.029,z)
 center=arr(0,EYE_Y,EYE_Z)
 # Keep the scalp inside the cap. Taper the bottom ring into the
 # animated neck at the nape without disturbing cheek or chin.
 pos+=center
 scalp=ss(.021,.064,y)
 pos[:,0]*=1.-.103*scalp
 pos[:,2]=mix(pos[:,2],.0029,.102*scalp)
 rear=ss(-.011,-.071,pos[:,2])
 skull=rear*ss(-.026,.018,y)
 pos[:,0]*=1.-.107*skull
 pos[:,2]*=1.-.094*skull
 pos[:,1]-=.0057*scalp
 pos,tri=collar(pos,tri,female)
 # Avoid simplifying small features for the nearest model.
 pos,tri=simplify(pos,tri,m.q(144,1140,9832))
 x,y,z=(pos-center).T
 front=ss(.008,.025,z)
 n=normals(pos,tri)
 # Blend the smallest facets before applying cavity shading. Preserve
 # the eyelid and the lip break, avoiding a crease at each triangle.
 concave=sat(curvature(pos,tri,n)*3.71)
 if m.quality==2:
  from scipy.sparse import coo_matrix
  i,j0=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]).T
  edge=coo_matrix((np.ones(len(i)),(i,j0)),shape=(len(pos),len(pos))).tocsr()
  edge=edge+edge.T
  count=np.maximum(1.,np.asarray(edge.sum(axis=1)))
  for _ in range(3):
   n=unit(.39*n+.61*(edge@n)/count)
   concave=.433*concave+.567*(edge@concave)/count[:,0]
 occlusion=.966-.374*concave-.19*ss(-.073,-.13,y)
 left=np.abs(x)
 socket=np.exp(-((left-.031)/.024)**2-((y-.002)/.012)**2)*ss(-.016,.003,z)
 undernose=np.exp(-((left-.008)/.0069)**2-((y+.047-.005*female)/.0042)**2)*front
 line=.0709-.0082*female+.00109*age
 dy=y+line-.00161*ss(.005,.021,left)
 lip=np.exp(-(x/.0223)**4-(dy/.0097)**4)*front
 split=np.exp(-(x/.021)**4-(dy/.00241)**2)*front
 blush=np.exp(-((left-.046)/.024)**2-((y+.037)/.021)**2)*ss(-.035,.013,z)
 hairline=ss(.029,.056,y)*ss(-.078,-.035,z)
 base=occlusion-.239*socket-.516*undernose-.201*split-.28*hairline
 pigment=np.stack((base+.007*lip+.023*blush,base-.064*lip-.047*blush,base-.017*lip+.013*blush),axis=1)
 # Shadow on the upper lid with a thin dark fringe along its inside
 # edge. Use the same surface when the eye closes. All distances here
 # are in mm relative to the centre of the eye at rest.
 dx=1000*(left-EYE_X)
 dy=1000*y+1.44
 eye_width=ss(14.,9.6,abs(dx))*ss(.0,.009,z)
 top=3.52+.187*dx-.023*dx*dx+female*(1.53-.099*dx)-1.12*age-.83*version*(dx*.077)
 bottom=-3.61+.02*dx+.0154*dx*dx+.781*female-(.88-.633*female)*age
 lash=np.exp(-((dy-top-.173)/.879)**2)*eye_width
 lid=np.exp(-((dy-top-2.31)/1.05)**2)*eye_width
 rim=np.exp(-((dy-bottom+.531)/1.04)**2)*eye_width
 canthus=np.exp(-((dx+10.97)/2.03)**2-((dy+1.1)/2.1)**2)*ss(.002,.009,z)
 pigment*=1.-(.559*lash+.151*lid+.150*rim+.127*canthus)[:,None]
 pigment*=1.-(np.exp(-((left-.033)/.022)**4-((y-.0144-.0026*female)/.0048)**2)*ss(-.017,.001,z)*.149)[:,None]
 pigment=np.clip(pigment,.026,1.)
 scalp=ss(-.115,-.144,z)*ss(-.09,-.025,y)+ss(.064,.087,y)
 pigment=mix(pigment,pigment*[.219,.209,.243],sat(scalp[:,None]))
 follow=ss(-.091,-.146,y)*ss(.045,-.042,z)
 weight=wf(HEAD,CHEST,follow*.842)
 m.add(pos,tri,pigment,SKIN,weight,n,[age,float(female)])
 # Interior of the lip opening. The corners stay within the cheeks.
 if m.quality==2:
  m.ellip((0.,EYE_Y-line,EYE_Z+.0056),(.028,.011,.008),.133,SKIN,HEAD,2)
 # A single corneal surface receives the iris in its resting coordinates.
 # The iris can then turn without detached disks crossing the eyelids.
 if m.quality:
  for sign in (-1,1):
   ctr=arr(sign*EYE_X,EYE_Y-.00144,EYE_Z+.00093)
   rad=.01456 if not female else .01433
   m.ellip(ctr,(rad*1.086,rad*.864,rad),1.,EYE,HEAD,m.q(0,1,2))
   if version==1 and m.quality==2:
    ear=arr(.077*sign,EYE_Y-.044,EYE_Z-.076)
    m.ellip(ear,(.011,.013,.013),.917,JEWEL,HEAD,2)
    m.ellip(ear+arr(sign*.009,.0,.0),(.004,.01,.01),.77,JEWEL,HEAD,2)
from coiffure import headwear
def legs(m,v,f,j,female,stepping=False):
 x,y,z=v.T
 ankle=j['l-ankle'];knee=j['l-knee'];hip=j['l-upper-leg']
 k=(y<knee[1]*.738 if female else y<hip[1]*.799)
 q,tri,a=compact(v,f[k[f].all(axis=1)])
 # The neutral leg stands nearer the midline than the sculpting base.
 r=np.interp(q[:,1],[.01,ankle[1],knee[1],hip[1]],[.019,ANKLE,KNEE,HIP])
 legx=np.interp(r,[ANKLE,KNEE,HIP],[ankle[0],knee[0],hip[0]])
 legz=np.interp(r,[ANKLE,KNEE,HIP],[ankle[2],knee[2],hip[2]])
 anchor=np.interp(r,[ANKLE,KNEE,HIP],[.086,.088,.094])
 q[:,0]=(abs(q[:,0])-legx+anchor)*np.sign(q[:,0])
 q[:,2]=q[:,2]-legz+np.interp(r,[ANKLE,KNEE,HIP],[-.028,.014,.004])
 q[:,1]=r
 # The lifted leg exposes more of the thigh above a sandal stirrup.
 if stepping:q[:,1]+=.136*ss(.515,.671,r)
 shrink=(.071 if stepping else .638)*ss(.454,.59,r)
 q[:,0]=mix(q[:,0],anchor*np.sign(q[:,0]),shrink)
 q[:,2]=mix(q[:,2],.014,shrink)
 from usuta import fit
 instep=fit(q,tri)
 q,tri=simplify(q,tri,m.q(149,604,2386))
 side=(q[:,0]>0).astype(int)
 h=q[:,1]
 joint=(h<KNEE-.182)
 bones=wf(np.where(joint,FOOT,SHIN)+side,np.where(joint,SHIN,THIGH)+side,np.where(joint,ss(ANKLE-.011,ANKLE+.039,h),ss(KNEE-.043,KNEE+.073,h)))
 # Guide the concealed top of each thigh back under the waist even in a crouch.
 bones=np.where((h>.53)[:,None],wf(THIGH+side,BODY,(ss(.719,.818,h) if stepping else ss(.527,.618,h))*.633),bones)
 n=normals(q,tri)
 shade=.938-.256*sat(curvature(q,tri,n)*4.)-.123*ss(.106,.023,h)
 m.add(q,tri,np.tile(shade[:,None],(1,3)),SKIN,bones,n)
 for k,s in enumerate((-1,1)):
  dx=.086*s
  if stepping:
   # Preserve the round front of a deeply folded knee.
   m.ellip((.088*s,.47,.021),(.052,.057,.052),.943,SKIN,THIGH+k,m.q(0,1,2))
  from usuta import bind
  bind(m,instep[k],s,k)

def arms(m,v,f,j,female,wrap,grip=False):
 shoulder=j['l-shoulder'];elbow=j['l-elbow'];hand=j['l-hand']
 x,y,z=v.T
 choice=(abs(x)>shoulder[0]*.868+(shoulder[1]-y)*.405)&(y<shoulder[1]+.077)&(y>hand[1]-.211)
 q,tri,a=compact(v,f[choice[f].all(axis=1)])
 side=np.sign(q[:,0]);q[:,0]=abs(q[:,0])
 axis=unit(hand-shoulder)
 t=ss(-.047,.049,(q-elbow)@axis)
 q=solve_limb(q,shoulder,elbow,hand,SHOULDER,ELBOW,WRIST,t)
 # Relax the hands by rotating about the wrist and finger joints.
 # Keep the cross-section of the fingers and separation at the tips.
 palm=ss(.886,.818,q[:,1])
 thumb=ss(.215,.181,q[:,0])*ss(.752,.775,q[:,1])*ss(.059,.102,q[:,2])
 root=arr(.214,.821,.103)
 rot=sx(-.052)@sz(.424)
 q=mix(q,(q-root)@rot.T+root,thumb[:,None])
 curled=ss(.752,.698,q[:,1])
 pivot=arr(.224,.726,.083)
 q=mix(q,(q-pivot)@sz(-.398).T+pivot,curled[:,None])
 aligned=sz(.114)@sx(.137)
 q=mix(q,(q-WRIST)@aligned.T*(.875 if female else .91)+WRIST,palm[:,None])
 if grip:
  # Close the last two finger joints towards the palm, around the primary
  # cord. Let the thumb come down at the side of the forefinger.
  x,y,z=(q-WRIST).T
  d=-y-.078
  f=ss(-.003,.029,d)*(1.-thumb)
  theta=np.clip(d/.0215,.0,3.61)
  rad=.0215+np.clip(x+.055*d+.033*ss(.04,.079,d),-.0065,.0065)
  q[:,0]=mix(q[:,0],WRIST[0]-.022+rad*np.cos(theta),f)+thumb*.005
  q[:,1]=mix(q[:,1],WRIST[1]-.078-rad*np.sin(theta),f)+thumb*.011
  q[:,2]-=.013*thumb
 tight=.744*ss(1.214,1.321,q[:,1])
 q[:,0]=mix(q[:,0],.158,tight)
 q[:,2]=mix(q[:,2],.0,tight)
 q[:,0]=q[:,0]*side
 q,tri,_=compact(q,tri[(q[:,1][tri]<1.342).all(axis=1)])
 q,tri=simplify(q,tri,m.q(145,845,3264))
 side=(q[:,0]>0).astype(int)
 y=q[:,1]
 split=y>ELBOW[1]-.133
 bone=wf(np.where(split,ARM,FORE)+side,np.where(split,FORE,HAND)+side,np.where(split,ss(ELBOW[1]+.065,ELBOW[1]-.067,y),ss(WRIST[1]+.016,WRIST[1]-.018,y)))
 # Put a second hinge just beyond the knuckles for the grip.
 # On the custodian the same joints carry the ends of the khipu.
 if not grip:
  curl=ss(.768,.739,y)*ss(.174,.201,abs(q[:,0]))
  bone=np.where((y<.772)[:,None],wf(HAND+side,30+side,curl),bone)
 # A concealed cuff collapses inside the garment. At the shoulder
 # the upper edge follows the cloth rather than the swinging elbow.
 cap=ss(1.23,1.307,y)
 bone=np.where((y>1.23)[:,None],wf(ARM+side,CHEST,cap*.788),bone)
 n=normals(q,tri)
 tint=.958-.271*sat(curvature(q,tri,n)*2.492)-.109*ss(.245,.182,abs(q[:,0]))
 m.add(q,tri,np.tile(tint[:,None],(1,3)),SKIN,bone,n)
from garments import dress
from burdens import burden,chuspa,dress_pins
def inhabitant(m,female=False,version=0,grip=False,stepping=False):
 v,f,j=hm.human(female,.043+.221*version)
 face_setup(m,v,f,j,female,[.0,1.,.0,.43][version],version/3.)
 arms(m,v,f,j,female,version==1 or female and version!=3,grip)
 legs(m,v,f,j,female,stepping)
 dress(m,female,version)
 headwear(m,female,version,EYE_Y)
 if version==2:burden(m,female)
 if version==3:
  if female:dress_pins(m)
  else:chuspa(m)
def custodian(m):
 from khipu import strings
 inhabitant(m,False,1,True)
 strings(m)
if __name__=='__main__':
 from usuta import PeopleAtlas
 ar=PeopleAtlas('people')
 for idx in range(8):
  ar.models('p'+str(idx),lambda m:inhabitant(m,idx%2,idx//2))
 ar.models('p8',custodian)
 import fibre
 for j in (1,2):
  m=Model(j)
  fibre.spindle(m)
  ar.add('spindle'+str(j),m.encode())
 import chipping
 for j in (1,2):
  m=Model(j)
  chipping.cobble(m)
  ar.add('cobble'+str(j),m.encode())
 m=Model(1)
 chipping.flake(m)
 ar.add('flake',m.encode())
 import batan
 for j in (1,2):
  m=Model(j)
  batan.batan(m)
  ar.add('grinder'+str(j),m.encode())
 import cookery
 for i in (1,2):
  m=Model(i)
  cookery.paddle(m)
  ar.add('ladle'+str(i),m.encode())
 import tapestry
 for name,fn in [('comb',tapestry.comb),('weft',tapestry.weft),('yarn',tapestry.yarn)]:
  for j in (1,2):
   m=Model(j)
   fn(m)
   ar.add(name+str(j),m.encode())
 import taclla
 taclla.models(ar)
 ar.finish({})

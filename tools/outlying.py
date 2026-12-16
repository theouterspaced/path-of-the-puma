"""A possible landscape beyond the edge of play.

Small dispersed settlements, moist bands of aliso and open pasture continue
onto the scenic terrain. Every prop meets the actual triangular surface used
at that detail setting. Archived by sector for distance culling.
"""
from highlands import *
from meshpack import Mesh,angle,v,UP,WHITE,encode_mesh
from scipy.spatial import cKDTree
GROVE=15
OUTPOST=16
def distribution():
 high,y=load_cached()
 m=np.load(CACHE/'high-farms.npy')
 rng=np.random.default_rng(17761)
 N=MID_N
 x,z=ground_sheets(N,MID_STEP)
 def tex(b):return lookup(b.astype(np.float32),x,z)
 pitch=tex(np.hypot(high[:,:,0].astype('f')-127.5,high[:,:,1].astype('f')-127.5)/(255.*.434))
 elevation=tex(y)
 wet=tex(high[:,:,2])/255.
 stream=ndi.distance_transform_edt(m[:,:,0]<51)*MID_STEP
 path=ndi.distance_transform_edt(m[:,:,1]<63)*MID_STEP
 field=ndi.distance_transform_edt(m[:,:,2]<50)*MID_STEP
 radius=np.maximum(abs(x),abs(z))
 settled=(path>15.)&(path<355.)&(stream>24.)&(field<112.)&(radius>1556.)&(radius<2790.)&(elevation<276.)&(pitch<.16)
 # Favour level land close to fields and thoroughfares.
 candidates=np.flatnonzero(settled)
 hamlet=[];fence=[]
 for j,i in zip(*np.unravel_index(rng.choice(candidates,550,replace=False),settled.shape)):
  q=complex(x[j,i],z[j,i])
  if any(abs(p-q)<179. for p in fence):continue
  if rng.random()>.67 and path[j,i]>67.:continue
  if elevation[j,i]>170. and rng.random()>.43:continue
  a=angle(rng.uniform(.08,1.57))
  count=0
  for l in range(rng.integers(1,5)):
   center=q+a*complex(0. if l<2 else rng.uniform(12.,19.),(1 if l%2==0 else -1)*rng.uniform(7.06,9.47))
   jj,ii=round(center.imag/MID_STEP+N*.5),round(center.real/MID_STEP+N*.5)
   if pitch[jj,ii]>.223 or min(stream[jj,ii],path[jj,ii])<10.:continue
   # No farm building should obscure an active crop plot.
   if field[jj,ii]<4.:continue
   axis=a*angle(rng.uniform(-.071,.071))*(1 if l%2 else -1)
   hamlet.append((center.real,center.imag,axis.real,axis.imag,rng.uniform(6.1,9.43),rng.uniform(3.61,5.2),rng.uniform(1.96,2.71),rng.uniform(.86,1.08)))
   count+=1
  if count:fence.append(q)
 houses=np.array(hamlet)
 h,xz=np.histogram2d(houses[:,1],houses[:,0],bins=N,range=[[-3200,3200],[-3200,3200]])[:2]
 homes=ndi.distance_transform_edt(h<1.)*MID_STEP
 # Thinner crowns along exposed contours, heavier growth on stream banks.
 pocket=noise(1551,69,N)*.626+noise(632,149,N)*.45+noise(531,351,N)*.353
 field_edge=ss(14.,1.,field)
 aliso=ss(29.,3.,stream)*ss(305.,88.,elevation)
 lower=ss(355.,127.,elevation)
 cover=(.29+.96*wet)*ss(.534,.24,pitch)*(.61+.86*lower)
 chance=cover*(.0018*ss(-.27,.789,pocket)+.000154+.0027*field_edge*ss(-.35,.6,pocket)+.049*aliso+.0022*ss(23.,3.,path))
 chance+=.043*ss(29.,6.,homes)*ss(.33,.14,pitch)
 chance*=ss(3160.,2446.,radius)*ss(425.,253.,elevation)*ss(1397.,1444.,radius)
 chance[(path<3.)|(field<1.3)|(stream<3.4)|(homes<8.2)|(radius<1413.)]=0.
 pick=(rng.random(chance.shape,dtype='f')<chance)
 # Smaller, bunched scrub has a lower projected area than the adult trees.
 thicket=ss(.009,.074,pitch)*ss(.715,.367,pitch)*ss(2365.,1613.,radius)*ss(1399.,1440.,radius)
 scrub=rng.random(chance.shape,dtype='f')<(.00192+.0215*ss(.113,1.01,pocket))*thicket
 scrub[(path<1.2)|(field<1.3)|(stream<.7)|(homes<6.41)|(radius<1408.)]=False
 take=pick|scrub
 count=int(take.sum())
 pos=np.column_stack((x[take],z[take]))+rng.uniform(-1.161,1.161,(count,2))
 a=aliso[take];low=lower[take]
 tall=pick[take]
 num=rng.integers(1,7,count)
 num=np.where((low<.14)&np.isin(num,[3,4]),rng.integers(1,3,count),num)
 alder=tall&(rng.random(count)<.763*a+.176*low*field_edge[take])
 num=np.where(alder,rng.integers(7,10,count),num)
 size=rng.uniform(.574,1.134,count)
 size*=np.where(tall,1.,rng.uniform(.157,.49,count))
 shade=rng.uniform(.774,1.083,count)
 # Thin crowded pairs, retaining the larger of two crowns.
 pairs=cKDTree(pos).query_pairs(5.85,output_type='ndarray')
 a,b=pairs.T
 gap=np.linalg.norm(pos[a]-pos[b],axis=1)
 reject=np.where(size[a]<size[b],a,b)[gap<(size[a]+size[b])*2.69]
 keep=np.ones(count,dtype=bool);keep[reject]=False
 trees=np.column_stack((pos,num,size,shade,tall))[keep]
 # Principally dormant plants on bare outcrops.
 px=ss(1408.,1436.,radius)*ss(1748.,1497.,radius)*ss(.044,.42,pitch)
 exposed=(rng.random(px.shape,dtype='f')<(.052+.087*ss(.04,1.1,-pocket))*px)&(path>2.)&(field>1.)&(stream>1.81)
 count=exposed.sum()
 rocks=np.column_stack((x[exposed],z[exposed],rng.uniform(.285,1.174,count),rng.uniform(.57,1.253,count)))
 # Baked diffuse contact shadows carry through to the distant mip levels.
 t=trees
 def heat(x,z,v):
  return np.histogram2d(z,x,bins=N,weights=v,range=[[-3200,3200],[-3200,3200]])[0].astype('f')
 bed=heat(t[:,0],t[:,1],t[:,3]**1.53)
 pen=heat(rocks[:,0],rocks[:,1],rocks[:,2]**2)
 occlusion=3.2*ndi.gaussian_filter(bed,1.07)+.315*pen+12.*ndi.gaussian_filter(h.astype('f'),1.98)
 m[:,:,3]=np.uint8(np.round(m[:,:,3]*(.33+.67*np.exp(-occlusion))))
 np.savez(CACHE/'manor.npz',homes=houses,trees=trees,rocks=rocks)
 progress('Dispersed groups',len(fence),'buildings',len(houses),'trees',int(t[:,-1].sum()),'scrub',int(len(t)-t[:,-1].sum()),'outcrops',len(rocks))
 rootshade(houses,trees,rocks)
 maps(high,m)
def rootshade(houses,trees,rocks):
 """Sparse lists of analytical occluders for the basin shader.

 Index an 800 x 800 grid of eight-metre squares in the start of a
 1024 x 1024 data texture. Cells span the full extent of every shadow
 that can possibly reach them. The remaining texels hold pairs for
 relative coordinates in signed millimetres and for dimensions. The
 last byte distinguishes objects absent on the two lightest profiles.
 """
 import hashlib
 from collections import defaultdict
 cells=defaultdict(list)
 def add(x,z,radius,params):
  if max(abs(x),abs(z))+radius<1439.:return
  for iz in range(floor((z-radius)/8.),floor((z+radius)/8.)+1):
   for ix in range(floor((x-radius)/8.),floor((x+radius)/8.)+1):
    assert max(abs(ix),abs(iz))<400
    dx=x-ix*8.-4.
    dz=z-iz*8.-4.
    if hypot(max(.0,abs(dx)-4.),max(.0,abs(dz)-4.))>radius:continue
    packed=struct.pack('<HH4B',round(32768+1000.*dx),round(32768+1000.*dz),*params)
    cells[(iz+400)*800+ix+400].append(packed)
 for x,z,s,dye in rocks:
  add(x,z,3.06*s+.041,(round(s*200.),0,0,int(s<=.795)))
 for x,z,k,s,dye,adult in trees:
  add(x,z,15.04*s+.069,(round(s*200.),0,1+int(k>=7),int(adult<.5 and s<=.355)))
 for x,z,a,b,L,W,H,dye in houses:
  rotation=(atan2(b,a)/pi)%1.
  add(x,z,20.4,(round(L*25.),round(W*25.),round(255*rotation),2))
 table=bytearray(1024*1024*4)
 pos=800*800
 for cell,items in sorted(cells.items()):
  assert 1<=len(items)<=16 and pos+2*len(items)<=1024*1024
  struct.pack_into('<I',table,cell*4,pos+(len(items)<<24))
  for item in items:
   table[pos*4:pos*4+8]=item
   pos+=2
 payload=zstandard.ZstdCompressor(level=12).compress(table)
 raw=b'QRT1'+struct.pack('<II',len(table),len(payload))+payload
 (OUT/'rootshade.dat').write_bytes(raw+hashlib.sha256(raw).digest())
 progress('Upland shade',len(cells),'cells',pos,'texels',len(payload),'bytes')
def ground(fan,p):
 # Use the same triangles as the panorama. Near a sector seam a
 # corner can land in the adjacent sector. Fall back to the DEM there.
 g=fan.sample(p.real,p.imag)
 m=~np.isfinite(g)
 if m.any():g[m]=fan.vars.height(p.real[m],p.imag[m])
 return g

def project(mesh,n,center,axis,L,W,H,dye,fan):
 # These are scenic continuations of farmsteads beyond the playable
 # ground. Use each grade's actual triangulation at the door and corners.
 from meshpack import CLAY,PIRKA,STRAW,WOOD,color,wuv,DOWN
 f=axis*1j
 hw=L*.5
 hd=W*.5
 def at(x,z):return center+axis*x+f*z
 door=.32
 offsets=[at(door,hd),at(door+.57,hd),at(door-.57,hd)]
 for x in (-hw-.103,.0,hw+.103):
  for z in (-hd-.103,.0,hd+.103):offsets.append(at(x,z))
 g=ground(fan,np.array(offsets))
 floor_y=max(n-.26,max(g[:3])+.064,max(g)-.916)
 bottom=min(n-1.08,min(g)-.38)
 h=2.42+.69*(H-2.) if H>2.15 else 2.25+.48*(H-2.)
 value=sin(center.real*647.3+center.imag*86.2)
 earth=(.941,.858,.717)
 if value>.801:earth=(.860,.564,.394)
 if value<-.695:earth=(.864,.923,.982)
 stone=color((.886,.843,.806),min(1.08,dye))
 earth=color(earth,dye)
 straw=color((.905,.876,.815),.32+.68*dye)
 soffit=color(straw,.451)
 wall=PIRKA if H<2.08 or -.16<value<.037 else CLAY
 if wall==PIRKA:earth=stone
 jamb=.534
 throat=.421
 height=1.709 if H>2.21 else 1.538
 eave=.49
 end=.399
 half=hw+end
 width=hd+eave
 pitch=1.253+.101*value
 rise=pitch*width
 top=floor_y+h+rise
 thick=.316+.054*width
 recess=h*.036
 # The ends include the sloping infill directly under the projecting rake.
 ledge=h+pitch*(eave+recess)
 def draw(pts,material,tint,side,lighting,uv=None):
  mesh.face(pts,material,tint,uv,v(side),cs=[color(tint,s)for s in lighting])
 mesh.box(center,axis,L+.185,W+.185,bottom,floor_y,PIRKA,color(stone,.742),top=True)
 def corner(tx,tz,y):
  k=min(h,max(.0,y))*.036
  return v(at(tx*(hw-k),tz*(hd-k)),floor_y+y)
 def front(x,y):
  return v(at(x,hd-min(y,h)*.036),floor_y+y)
 def edge(sign,y):
  return front(door+sign*(jamb-(jamb-throat)*min(y/height,1.)),y)
 def inner(sign,y):
  a=edge(sign,y)
  return v(complex(a[0],a[2])-f*.385,a[1])
 rows=[.0,.396,height,h-.29,ledge]
 bands=[.597,.845,1.,.735,.338]
 for j in range(len(rows)-1):
  a,b=rows[j:j+2]
  mat=wall if j else PIRKA
  tint=earth if j else stone
  light=[bands[j],bands[j],bands[j+1],bands[j+1]]
  def panel(p,q,normal):
   draw([p(a),q(a),q(b),p(b)],mat,tint,normal,light)
  for side in (1,-1):
   panel(lambda y:corner(side,-1,y),lambda y:corner(side,1,y),axis*side)
   if b<=height:panel(lambda y:corner(side,1,y),lambda y:edge(side,y),f)
  panel(lambda y:corner(-1,-1,y),lambda y:corner(1,-1,y),-f)
  if a>=height:panel(lambda y:corner(-1,1,y),lambda y:corner(1,1,y),f)
 for sign in (-1,1):
  draw([corner(sign,-1,ledge),corner(sign,1,ledge),v(at(sign*(hw-recess),.0),top)],wall,earth,axis*sign,[.338,.338,.709])
  draw([edge(sign,.0),inner(sign,.0),inner(sign,height),edge(sign,height)],PIRKA,stone,-axis*sign,[.649,.232,.132,.398])
 # A protected opening with recessed inner shade. Keep the lintel and
 # threshold as geometry, visible at the camera's longest lens setting.
 mesh.face([inner(-1,.0),inner(1,.0),inner(1,height),inner(-1,height)],WOOD,(.269,.225,.198),hint=v(f))
 mesh.face([edge(-1,height),edge(1,height),inner(1,height),inner(-1,height)],WOOD,.327,hint=DOWN)
 mesh.box(at(door,hd-.218),axis,1.453,.396,floor_y+height,floor_y+height+.173,WOOD,.777)
 # Count from the front of the plinth down the actual hillside, then
 # divide the drop equally between risers, including the last one.
 tread=.292
 span=np.arange(21)
 approach=ground(fan,at(door+np.array([.0,-.7,.7])[None,:],hd+.0925+tread*span[:,None]))
 drops=(floor_y-approach[:,0])/(span+1)
 valid=np.flatnonzero(drops<=.191)
 if not valid.size:raise ValueError('Exposed door step at '+str(center))
 count=int(valid[0])
 dy=drops[count]
 if count and dy<.04:raise ValueError('Hidden landing at '+str(center))
 if count:
  base=min(np.min(approach[:count+1])-.312,bottom)
  for j in range(count):
   # The raking sides narrow slightly towards the bottom of the flight.
   # This keeps successive side faces from sharing a plane.
   mesh.box(at(door,hd+.089+(j+.5)*tread),axis,1.394-.013*j,tread+.007,
            base,floor_y-(j+1)*dy,PIRKA,color(stone,.752+.083*(j%2)))
 # Thatch is continuous from ridge to eave. Stagger one texture origin
 # per house, preserving the grain direction across each sloping panel.
 E=floor_y+h
 span=hypot(width,rise)
 x0=sin(dye*27.1)*.576
 crest=top+thick
 for sign in (-1,1):
  a=at(-half,width*sign);b=at(half,width*sign)
  c=at(half,.0);d=at(-half,.0)
  uv=wuv(half*.49,span/4.51,x0,1.-span/4.51)
  mesh.face([v(a,E+thick),v(b,E+thick),v(c,crest),v(d,crest)],STRAW,straw,uv,hint=UP,
            cs=[color(straw,1.018),color(straw,1.018),color(straw,.807),color(straw,.807)])
  mesh.face([v(a,E),v(b,E),v(c,top),v(d,top)],STRAW,soffit,uv,hint=DOWN)
  draw([v(a,E),v(b,E),v(b,E+thick),v(a,E+thick)],STRAW,straw,f*sign,[.526,.526,.826,.826],wuv(half*.49,thick/3.12,x0))
  for start,finish,side in [(a,d,-axis),(b,c,axis)]:
   draw([v(start,E),v(finish,top),v(finish,crest),v(start,E+thick)],STRAW,straw,side,[.537,.48,.79,.782],wuv(span*.341,thick*.356,x0))
 mesh.capsule(v(at(-half,.0),crest-.055),v(at(half,.0),crest-.055),.161,.161,STRAW,color(straw,.877),6,round=True)
def crowns(trees,Y):
 x,z,k,s,dye,adult=trees.T
 index=k.astype(int)-1
 w=np.array([9.,10.,9.75,10.25,9.75,9.5,10.5,8.75,10.25])[index]*s*.5
 h=np.array([7.,7.5,7.5,7.75,7.25,7.,11.5,12.25,9.75])[index]*s
 n=len(w)
 vv=np.zeros((n,4,14),'f')
 vv[:,:,0]=x[:,None]
 vv[:,:,2]=z[:,None]
 vv[:,:,1]=(Y-.337*s-.041)[:,None]+h[:,None]*np.array([0,0,1,1])
 vv[:,:,4]=1.
 vv[:,:,6:8]=np.array([[0,1],[1,1],[1,0],[0,0]])
 vv[:,:,8]=k[:,None]+19.
 vv[:,:,9]=w[:,None]*np.array([-1,1,1,-1])
 vv[:,:,10:13]=np.array([1.,1.,.872])[None,None,:]*dye[:,None,None]*np.array([.75,.75,1.,1.])[None,:,None]
 vv[:,:,13]=1.
 elements=4*np.arange(n)[:,None]+np.array([0,2,1,0,3,2])
 return encode_mesh(GROVE,vv.reshape(-1,14),elements.ravel())
def crags(mesh,rock,y,fan):
 # The scattered outcrops continue just past the limits of play. An
 # embedded footprint and a tilted break in the crown keep the horizon
 # irregular without instancing the much denser rocks of the near ground.
 from meshpack import CRAG
 if not len(y):return
 x,z,w,shade=rock.T
 a=x*.87+z*.274
 u=np.exp(1j*a)*w
 v=u*(.84+.196*np.sin(z+7.*x))*1j
 p=x+1j*z
 k=np.sin(z*.32-5.53*x)
 t=np.cos(x+1.442*z)
 # Four corners and a rough split face across the crown.
 loc=np.stack([u+v*(.14+.07*t),-.18*t*u+v,-u+.108*t*v,u*(.12+.16*t)-v,
               (.42+.117*k)*u+.264*v,(-.38+.072*k)*u+(.311+.052*t)*v,.127*k*u-.42*v],axis=1)
 pt=p[:,None]+loc
 h=np.empty_like(pt.real)
 anchor=ground(fan,pt[:,:4])
 # Account for the computed valley boundary on the final 32 m strip.
 skirt=np.where(np.max(np.abs(rock[:,:2]),axis=1)<=1442.,.18,.0)
 h[:,:4]=np.minimum(anchor-.173*w[:,None],y[:,None]-.146*w[:,None])-skirt[:,None]
 mag=.653+.187*t
 h[:,4:]=y[:,None]+w[:,None]*np.stack([mag+.131*k,mag-.144*k-.036,mag-.111+.094*t],axis=1)
 vert=np.zeros((len(y),7,14),'f')
 vert[:,:,0]=pt.real
 vert[:,:,1]=h
 vert[:,:,2]=pt.imag
 verts=vert[:,:,0:3].astype(float)
 # Smooth the ridges under a low sun, retaining a distinct light break.
 # The ordering below is clockwise viewed from outside, as in Godot.
 facets=np.array([[0,1,4],[4,1,5],[5,1,2],[2,3,5],[5,3,6],[6,3,0],[6,0,4],[4,5,6]])
 norm=np.zeros_like(verts)
 for i,j,k in facets:
  delta=np.cross(verts[:,k]-verts[:,i],verts[:,j]-verts[:,i])
  norm[:,[i,j,k]]+=delta[:,None,:]
 norm[:,4:,1]+=(.63*w*w)[:,None]
 norm/=np.maximum(1.e-12,np.linalg.norm(norm,axis=-1))[:,:,None]
 vert[:,:,3:6]=norm
 vert[:,:,6]=(pt.real-.308*(h-y[:,None]))/2.37
 vert[:,:,7]=(pt.imag+.845*(h-y[:,None]))/2.37
 vert[:,:,8]=CRAG
 pigment=np.array([.913,.878,.86])
 vert[:,:,10:13]=pigment[None,None,:]*shade[:,None,None]*np.array([.521,.583,.546,.547,1.098,1.061,1.023])[None,:,None]
 vert[:,:,13]=1.
 mesh.extend(vert.reshape(-1,14),np.arange(len(y))[:,None]*7+facets.ravel())

def nearby(fan):
 from escarpment import sector
 side=fan.side
 library=np.load(CACHE/'manor.npz')
 def ground(key):
  data=library[key]
  x,z=data[:,0],data[:,1]
  valid=sector(x,z)==side
  if key=='trees' and fan.grade==0:
   valid&=(data[:,5]>.5)|(data[:,3]>.355)
  if key=='rocks' and fan.grade==0:
   valid&=data[:,2]>.795
  x=x[valid];z=z[valid]
  yy=fan.sample(x,z)
  inside=np.isnan(yy)
  assert np.all(np.maximum(abs(x[inside]),abs(z[inside]))<=1440.0001)
  yy[inside]=fan.vars.height(x[inside],z[inside])
  assert np.isfinite(yy).all()
  return data[valid],yy
 trees,y=ground('trees')
 yield crowns(trees,y)
 mesh=Mesh()
 houses,y=ground('homes')
 for (x,z,a,b,L,W,H,dye),h in zip(houses,y):
  project(mesh,h,complex(x,z),complex(a,b),L,W,H,dye,fan)
 rocks,y=ground('rocks')
 crags(mesh,rocks,y,fan)
 yield mesh.data(OUTPOST)
if __name__=='__main__':distribution()

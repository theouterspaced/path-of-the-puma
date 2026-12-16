"""Engrave a contemporary reference sheet and a scale-dependent gazetteer.

The modern sheet has its own source data and its own unaltered terrain.
The same geographic projection and 2,880 m square as the historical atlas
make the sheets coincide exactly. Run from the root after extract_today.py.
"""
from pathlib import Path
from collections import defaultdict
from math import hypot,atan2,cos,sin,ceil,dist,pi
import numpy as np,os,json,contourpy
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter
from dem import demread,sample
from shapely.geometry import LineString,MultiLineString
from shapely.ops import linemerge

N=4096
W=1440
S=N/W
def sheet(pt):
 return [(round((x+W)*S),round((z+W)*S)) for x,z in pt]
def color(v):return tuple(bytes.fromhex(v))
def ink(d,p,w,c):
 if len(p)>1:d.line(sheet(p),color(c),width=max(1,round(w*S)),joint='curve')
def area(d,p,c,edge=None,width=.59):
 if len(p)>2:d.polygon(sheet(p),color(c),outline=color(edge) if edge else None,width=max(1,round(width*S)))
def traverse(d,p,step,half,pen,sw,l=0):
 for (x,z),(e,f) in zip(p,p[1:]):
  u,v=e-x,f-z
  n=hypot(u,v)
  if n<.01:continue
  a,b=-half*v/n,half*u/n
  while l<n:
   x0,y0=x+u*l/n,z+v*l/n
   ink(d,[(x0-a,y0-b),(x0+a,y0+b)],sw,pen)
   l+=step
  l-=n

def bed():
 x=np.linspace(-W,W,1793)
 dem=demread()
 a=gaussian_filter(sample(dem,x[None,:],x[:,None],order=3),4.14)
 dz,dx=np.gradient(a,1.5)
 shade=(.86+dx*.765+dz*.62)/np.sqrt(1.+dx*dx+dz*dz)
 shade=(shade-.86)*.89+np.clip((a-gaussian_filter(a,16.8))*.019,-.12,.12)
 f=np.clip((a-3370.)/226.,.0,1.)
 c=np.zeros((*a.shape,3),'f')
 for i,(u,v,g) in enumerate([(21.,27.,28.),(48.,68.,58.),(55.,68.,59.)]):
  c[:,:,i]=u+(v-u)*f+g*shade
 img=Image.fromarray(np.clip(c,8,126).astype('u1')).resize((2*N,2*N),Image.Resampling.BICUBIC)
 graph=contourpy.contour_generator(x=x,y=x,z=a,name='serial')
 d=ImageDraw.Draw(img,'RGBA')
 for h in range(int(a.min()/10)*10,int(a.max())+1,10):
  for line in graph.lines(h):
   ink(d,line,.68 if h%50==0 else .43,'75a69962' if h%50==0 else '92bfa938')
 return img

def draw(db):
 img=bed()
 d=ImageDraw.Draw(img,'RGBA')
 groups=defaultdict(list)
 network=[]
 roads={'trunk':9.1,'primary':7.1,'secondary':6.,'tertiary':5.2,'residential':4.28,'living_street':3.5,'unclassified':4.12,'service':2.6,'footway':1.52,'pedestrian':3.85,'cycleway':1.8,'steps':2.7,'path':1.72,'track':2.31}
 for k,n,p in db['ways']:
  if k.startswith('street'):
   a=k[7:]
   b=a.split('_')[0]
   w=roads[b]*(.697 if '_' in a else 1.)
   network.append((w,b,p))
  else:groups[k].append(p)
 network.sort()
 print('Features',len(network),{k:len(v) for k,v in groups.items()},flush=True)
 for kind,c,e in [('urban','1029355d',None),('wood','396952ee','233d39'),('green','50856e','284e43'),('court','89aaa5','414f54'),('grass','659571','325849'),('rock','4c6462','182f34'),('heritage','766d53b0','d5b273'),('water','2886a4','81c8d7')]:
  for p in groups[kind]:area(d,p,c,e)
 for p in groups['channel']:ink(d,p,2.,'3989af')
 for k in ['building','landmark']:
  for p in groups[k]:area(d,[(x+1.63,z+2.12) for x,z in p],'07151abd')
 for k in ['building','landmark']:
  for p in sorted(groups[k],key=lambda pp:max(x for x,y in pp)-min(x for x,y in pp),reverse=True):
   area(d,p,'44636c' if k=='building' else '985f42','839e9f' if k=='building' else 'f2c986',.71 if k=='building' else 1.06)
 for p in groups['rail']:
  ink(d,p,2.33,'10262c')
  traverse(d,p,3.1,2.1,'96abc2',.82)
  ink(d,p,1.47,'96abc2')
  ink(d,p,.72,'213849')
 for w,k,p in network:ink(d,p,w+(1.61 if w>2.7 else .96),'102833e3')
 for w,k,p in network:
  if k in ('steps','path','footway','cycleway','track'):fill='88c7bf'
  elif k in ('pedestrian',):fill='beede1'
  elif k in ('primary','trunk','secondary'):fill='efc477'
  elif w<3.:fill='94b5b6'
  else:fill='c8d7ca'
  ink(d,p,w,fill)
  if k=='steps':traverse(d,p,2.03,1.66,'2a5654',.77,.53)
 for w,k,p in network:
  if k in ('primary','trunk','secondary') and w>5.2:ink(d,p,w-3.25,'fce2a0')
 # Light print grain. All labels are separate vector text in the game.
 img=img.resize((N,N),Image.Resampling.LANCZOS)
 r=np.random.default_rng(1203)
 a=np.asarray(img).astype('i2')
 a+=r.normal(0.,1.56,(N,N,1)).astype('i2')
 img=Image.fromarray(np.clip(a,1,255).astype('u1'))
 tmp=Path('cache/streets.webp')
 img.save(tmp,format='WEBP',quality=94,method=4)
 print('Encoded',tmp.stat().st_size)
 tmp.replace('game/data/today.art')
 img.resize((1120,1120),Image.Resampling.LANCZOS).save('cache/streets.jpg',quality=93)
 img.crop((1480,1680,2690,2870)).save('cache/streetscore.jpg',quality=92)

# A selection of contemporary way labels. The modern name of the central
# plaza and shortened display names identify it at low magnification.
SITES=[
 ('Plaza de Armas',-3.,51.,.0,2),
 ('Santo Domingo',345.,421.,.0,2),
 ('Mercado de San Pedro',-405.,539.,.0,2),
 ('San Blas',483.,-155.,.0,2),
 ('San Cristóbal',-147.,-317.,.0,2),
 ('Santa Ana',-761.,-174.,.0,2),
 ('Plaza Santiago',-493.,997.,.0,2),
 ('Plaza de la Almudena',-949.,1119.,.34,2),
 ('Plaza Túpac Amaru',1327.,710.,.42,2),
 ('Plaza Limacpampa Grande',560.,363.,.68,1),
 ('Catedral del Cusco',101.,-4.,.66,1),
 ('San Francisco de Asís',-360.,218.,.52,1),
 ('Plaza Regocijo',-154.,86.,.57,1),
 ('Plaza de Nazarenas',168.,-121.,.79,1),
 ('La Merced',-70.,214.,.76,1),
 ('La Compañía',83.,144.,1.18,1),
 ('Santa Teresa',-293.,-103.,1.1,1),
 ('Plazoleta de Belén',-251.,1139.,.77,1),
 ('Mercado de Rosaspata',1342.,207.,.8,1),
 ('Capilla San Antonio Abad',205.,-131.,2.98,1),
 ('Plaza San Blas',496.,-126.,2.13,1),
 ('Plazoleta Espinar',-91.,193.,2.58,1),
 ('Limacpampa Chico',457.,349.,1.85,1),
 ('Plazoleta de Santo Domingo',368.,380.,2.51,1),
 ('Plazoleta Santa Teresa',-239.,-84.,2.48,1),
 ('El Triunfo',140.,13.,2.55,1),
 ('La Sagrada Familia',83.,-33.,2.79,1),
 ('Nuestra Señora de Belén',-289.,1220.,1.41,1)]
def strength(name):
 if name in ('Avenida El Sol','Avenida Tullumayo','Saphi','Avenida del Ejército','Avenida Garcilaso','Avenida de la Cultura','Avenida Grau','Avenida Pardo','Avenida Pachacútec','Avenida Antonio Lorena'):return 4
 if name in ('Loreto','Choqechaka','Santa Clara','Hatunrumiyoc','Maruri','Pampa del Castillo','Resbalosa','Siete Culebras','Ahuacpinta','Calle Triunfo','Calle Suecia','Plateros','Pumacurco','Cuesta de San Blas','San Agustín','Calle Mantas','Calle Marqués'):return 3
 if name.startswith('Avenida'):return 2
 return 1
def gazetteer(db):
 allroads=defaultdict(list)
 for k,n,p in db['ways']:
  if not n or not k.startswith('street.') or len(n)>42:continue
  if n in ['Plaza San Blas','Hauqaypata','Plazoleta de Nazarenas','Limacpampa Grande']:continue
  allroads[n].append(p)
 data=[]
 for name,p in allroads.items():
  priority=strength(name)
  display=name.replace('Avenida ','Av. ')
  length=11.+(8.34 if priority<3 else 9.11)*len(display)
  ring=linemerge(MultiLineString(p))
  lines=list(ring.geoms) if hasattr(ring,'geoms') else [ring]
  accepted=[]
  for line in sorted(lines,key=lambda l:-l.length):
   L=line.length
   if L<length*.19:continue
   for ht in [L*.5]+[L*.5+j*k*108. for k in range(1,1+int(L/216.)) for j in [-1,1]]:
    if ht<length*.088 or L-ht<length*.088:continue
    for w in (188.,117.,79.,51.,36.,24.,14.):
     half=min(ht,L-ht,w*.5)
     if half<length*.097:break
     a=line.interpolate(ht-half)
     b=line.interpolate(ht+half)
     c=line.interpolate(ht)
     z=LineString([a,b])
     if z.length<1.948*half:continue
     off=max(z.distance(line.interpolate(ht+half*t)) for t in [-.66,-.33,.0,.33,.66])
     if off>half*.098+.67:continue
     angle=atan2(b.y-a.y,b.x-a.x)
     angle=(angle+pi/2)%pi-pi/2
     scale=max([0.,1.18,.847,.68,.449][priority],length/(half*2.08))
     if scale>5.2 or max(abs(c.x),abs(c.y))>1448:break
     accepted.append([round(scale,3),round(c.x,1),round(c.y,1),round(angle,4)])
     break
  kept=[]
  for s,x,z,a in sorted(accepted):
   if any(hypot(x-x0,z-z0)<65. for x0,z0 in kept):continue
   kept.append((x,z))
   data.append([-priority,s,display,x,z,a])
 entries=[[name,x,z,.0,s,k] for name,x,z,s,k in SITES]+[[name,x,z,a,s,0 if k>-3 else -1] for k,s,name,x,z,a in sorted(data)]
 f=Path('game/data/today.json')
 f.write_text(json.dumps({'source':db['copyright'],'utc':db['utc'],'license':db['license'],'labels':entries},ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
 print(len(entries),'labels',f.stat().st_size,'bytes')
if __name__=='__main__':
 db=json.load(open('tools/today.json',encoding='utf-8'))
 if not os.getenv('LABELS_ONLY'):draw(db)
 gazetteer(db)
